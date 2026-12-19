
from backend.nlp.company_matching import match_company
from backend.nlp.preprocessing import clean_text
from backend.nlp.disruption_detection import detect_disruption
from backend.nlp.entity_extraction import extract_entities


def process_news(text):
    cleaned_text = clean_text(text)
    disruption = detect_disruption(cleaned_text)
    entities = extract_entities(text)

    company_matches = [
        match_company(company)
        for company in entities["companies"]
    ]

    return {
        "original_text": text,
        "cleaned_text": cleaned_text,
        "disruption": disruption,
        "companies": entities["companies"],
        "locations": entities["locations"],
        "company_matches": company_matches
    }
