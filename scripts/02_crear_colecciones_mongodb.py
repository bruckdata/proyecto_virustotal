# -*- coding: utf-8 -*-

import os
from dotenv import load_dotenv
from pymongo import MongoClient


load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB = os.getenv("MONGO_DB", "VirusTotal")

COL_RAW = "vt_raw"
COL_SAMPLES = "vt_samples"
COL_SCANS = "vt_scans"
COL_RISK = "vt_risk"
COL_RISK_ENRICHED = "vt_risk_enriched"


def main():
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB]

    col_raw = db[COL_RAW]

    pipeline_samples = [
        {
            "$project": {
                "_id": 0,
                "sample_id": 1,
                "vhash": 1,
                "sha256": 1,
                "md5": 1,
                "sha1": 1,
                "community_reputation": 1,
                "first_seen": 1,
                "last_seen": 1,
                "scan_date": 1,
                "positives": 1,
                "total": 1,
                "submission_date": "$submission.date",
                "submitter_country": "$submission.submitter_country",
                "tags": 1,
                "submission_names": 1
            }
        },
        {
            "$out": COL_SAMPLES
        }
    ]

    list(col_raw.aggregate(pipeline_samples))


    pipeline_scans = [
        {
            "$project": {
                "_id": 0,
                "sample_id": 1,
                "vhash": 1,
                "scans_array": {
                    "$objectToArray": "$scans"
                }
            }
        },
        {
            "$unwind": "$scans_array"
        },
        {
            "$project": {
                "_id": 0,
                "sample_id": 1,
                "vhash": 1,
                "antivirus": "$scans_array.k",
                "detected": "$scans_array.v.detected",
                "version": "$scans_array.v.version",
                "result": "$scans_array.v.result",
                "update": "$scans_array.v.update"
            }
        },
        {
            "$out": COL_SCANS
        }
    ]

    list(col_raw.aggregate(pipeline_scans))


    pipeline_risk = [
        {
            "$group": {
                "_id": {
                    "sample_id": "$sample_id",
                    "vhash": "$vhash"
                },
                "total_av": {
                    "$sum": 1
                },
                "detected_av": {
                    "$sum": {
                        "$cond": [
                            "$detected",
                            1,
                            0
                        ]
                    }
                }
            }
        },
        {
            "$project": {
                "_id": 0,
                "sample_id": "$_id.sample_id",
                "vhash": "$_id.vhash",
                "total_av": 1,
                "detected_av": 1,
                "risk_score": {
                    "$divide": [
                        "$detected_av",
                        "$total_av"
                    ]
                }
            }
        },
        {
            "$addFields": {
                "risk_level": {
                    "$switch": {
                        "branches": [
                            {
                                "case": {
                                    "$lte": [
                                        "$risk_score",
                                        0.25
                                    ]
                                },
                                "then": "bajo"
                            },
                            {
                                "case": {
                                    "$lt": [
                                        "$risk_score",
                                        0.35
                                    ]
                                },
                                "then": "medio"
                            }
                        ],
                        "default": "alto"
                    }
                }
            }
        },
        {
            "$sort": {
                "risk_score": -1
            }
        },
        {
            "$out": COL_RISK
        }
    ]

    list(db[COL_SCANS].aggregate(pipeline_risk))


    pipeline_risk_enriched = [
        {
            "$lookup": {
                "from": COL_SAMPLES,
                "localField": "sample_id",
                "foreignField": "sample_id",
                "as": "sample_info"
            }
        },
        {
            "$unwind": "$sample_info"
        },
        {
            "$project": {
                "_id": 0,
                "sample_id": 1,
                "vhash": 1,
                "total_av": 1,
                "detected_av": 1,
                "risk_score": 1,
                "risk_level": 1,
                "sha256": "$sample_info.sha256",
                "community_reputation": "$sample_info.community_reputation",
                "first_seen": "$sample_info.first_seen",
                "scan_date": "$sample_info.scan_date",
                "submission_date": "$sample_info.submission_date",
                "submitter_country": "$sample_info.submitter_country",
                "positives": "$sample_info.positives",
                "total": "$sample_info.total",
                "tags": "$sample_info.tags"
            }
        },
        {
            "$out": COL_RISK_ENRICHED
        }
    ]

    list(db[COL_RISK].aggregate(pipeline_risk_enriched))

    db[COL_SAMPLES].create_index("sample_id")
    db[COL_SAMPLES].create_index("vhash")
    db[COL_SAMPLES].create_index("submitter_country")

    db[COL_SCANS].create_index("sample_id")
    db[COL_SCANS].create_index("vhash")
    db[COL_SCANS].create_index("antivirus")
    db[COL_SCANS].create_index("detected")

    db[COL_RISK].create_index("sample_id")
    db[COL_RISK].create_index("risk_score")
    db[COL_RISK].create_index("risk_level")

    db[COL_RISK_ENRICHED].create_index("sample_id")
    db[COL_RISK_ENRICHED].create_index("risk_score")
    db[COL_RISK_ENRICHED].create_index("risk_level")
    db[COL_RISK_ENRICHED].create_index("submitter_country")

    print("Colecciones generadas correctamente:")
    print("vt_samples:", db[COL_SAMPLES].count_documents({}))
    print("vt_scans:", db[COL_SCANS].count_documents({}))
    print("vt_risk:", db[COL_RISK].count_documents({}))
    print("vt_risk_enriched:", db[COL_RISK_ENRICHED].count_documents({}))


if __name__ == "__main__":
    main()