
import csv
from pathlib import Path
from rapidfuzz import process, fuzz


# Locate the processed Sectivia company dataset
DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "companies_processed.csv"
)


def load_companies():
    """Load company records from the Sectivia CSV dataset."""
    with open(DATASET_PATH, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def match_company(extracted_name, companies=None, threshold=85):
    """Match an extracted company name with a Sectivia company."""
    if companies is None:
        companies = load_companies()

    if not extracted_name or not extracted_name.strip():
        return None

    extracted_name = extracted_name.strip()

    # First try exact matching
    for company in companies:
        if extracted_name.casefold() == company["name"].strip().casefold():
            return {
                "matched": True,
                "match_type": "exact",
                "extracted_name": extracted_name,
                "official_name": company["name"],
                "ticker": company["ticker"],
                "entity_id": company["canonical_id"],
                "country": company["country"]
            }

    # If exact matching fails, try fuzzy matching
    company_names = [company["name"] for company in companies]

    result = process.extractOne(
        extracted_name,
        company_names,
        scorer=fuzz.WRatio,
        score_cutoff=threshold
    )

    if result is None:
        return {
            "matched": False,
            "extracted_name": extracted_name
        }

    matched_name, score, index = result
    company = companies[index]

    return {
        "matched": True,
        "match_type": "fuzzy",
        "extracted_name": extracted_name,
        "official_name": company["name"],
        "ticker": company["ticker"],
        "entity_id": company["canonical_id"],
        "country": company["country"],
        "confidence": round(score / 100, 2)
    }
