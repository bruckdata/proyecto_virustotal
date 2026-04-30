# -*- coding: utf-8 -*-

import os
import json
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB", "VirusTotal")

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "VTAndroid"

COL_RAW = "vt_raw"


def main():
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB]
    col_raw = db[COL_RAW]

    col_raw.delete_many({})

    documentos = []

    for fichero in DATA_DIR.iterdir():
        if fichero.suffix == ".json":
            with open(fichero, "r", encoding="utf-8") as f:
                data = json.load(f)

            data["sample_id"] = fichero.stem
            documentos.append(data)

    if documentos:
        col_raw.insert_many(documentos)

    print("Carga finalizada correctamente.")
    print("Documentos insertados en vt_raw:", col_raw.count_documents({}))


if __name__ == "__main__":
    main()