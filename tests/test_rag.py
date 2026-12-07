from unittest import mock

from imotko import rag, store
from imotko.agent import tools
from tests.helpers import TempDatabase


class RankTest(TempDatabase):
    def test_best_first_and_at_most_top(self):
        rows = [{"score": 0.3}, {"score": 0.5}, {"score": 0.4}]
        self.assertEqual(rag.rank(rows, 2), [{"score": 0.5}, {"score": 0.4}])


class SearchToolTest(TempDatabase):
    def test_returns_closest_description_from_the_city(self):
        listings = [
            {"id": i, "url": f"u-{i}", "title": "", "location": location, "price_eur": 1, "description": text}
            for i, location, text in [("a", "град София", "шумно"), ("b", "град София", "тихо"), ("c", "град Варна", "тихо")]
        ]
        vectors = {"шумно": [0.0, 1.0], "тихо": [1.0, 0.0]}
        store.record_prices(listings, "продажба")
        with mock.patch.object(rag, "embed", side_effect=lambda texts: [vectors[text] for text in texts]):
            rag.index(listings)
            answer = tools.search_descriptions("тихо", "София", top=1)
        self.assertIn("u-b", answer)
        self.assertNotIn("u-a", answer)
        self.assertNotIn("u-c", answer)
        self.assertIn("Няма индексирани", tools.search_descriptions("тихо", "Русе"))


class IndexTest(TempDatabase):
    def test_indexes_only_new_or_changed_descriptions(self):
        listings = [{"id": "a", "description": "тихо"}, {"id": "b"}]
        with mock.patch.object(rag, "embed", side_effect=lambda texts: [[1.0] for _ in texts]):
            self.assertEqual(rag.index(listings), 1)
            self.assertEqual(rag.index(listings), 0)
            listings[0]["description"] = "шумно"
            self.assertEqual(rag.index(listings), 1)
