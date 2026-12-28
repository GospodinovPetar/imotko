"""Настройките на проекта на едно място: .env, папка за данните и моделите."""

import os
import tomllib
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# версията на imotko, за да се знае коя версия е дала даден отговор (Dockerfile копира pyproject.toml)
VERSION = tomllib.loads((PROJECT_ROOT / "pyproject.toml").read_text())["project"]["version"]

# IMOT_DATA_DIR позволява базите да са извън кода (напр. volume в Docker)
DATA_DIR = Path(os.getenv("IMOT_DATA_DIR", PROJECT_ROOT))

MAIN_MODEL = os.getenv("IMOT_MODEL", "google/gemma-4-31b-it:free")
# безплатните модели често връщат 429 и понякога изчезват (404); openrouter/free избира сам свободен безплатен модел
FALLBACK_MODEL = os.getenv("IMOT_FALLBACK_MODEL", "openrouter/free")

# Само мултимодални модели. Gemma 4 приема снимки, Nemotron Ultra - не.
VISION_MODEL = os.getenv("IMOT_VISION_MODEL", "google/gemma-4-31b-it:free")
VISION_FALLBACK_MODEL = os.getenv("IMOT_VISION_FALLBACK_MODEL", "nvidia/nemotron-3.5-super-vl:free")

EMBEDDING_MODEL = os.getenv("IMOT_EMBEDDING_MODEL", "nvidia/nemotron-3.5-embed-8b:free")
