from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["resume_ranker"]
analyses_collection = db["analyses"]


def save_analysis(job_description, results):
    """Save one analyze run into MongoDB."""
    doc = {
        "job_description": job_description,
        "results": results,
    }
    analyses_collection.insert_one(doc)