
import spacy

# Load the English NLP model
nlp = spacy.load("en_core_web_sm")


# Additional supply-chain locations
KNOWN_LOCATIONS = [
    "Port of Rotterdam",
    "Rotterdam",
    "Shanghai",
    "Los Angeles",
    "Long Beach",
    "Hamburg",
    "Jebel Ali",
    "Singapore",
    "South Korea",
    "Antwerp",
    "Panama Canal"
]


def extract_entities(text):
    doc = nlp(text)

    companies = []
    locations = []

    # Extract entities using spaCy
    for entity in doc.ents:
        if entity.label_ == "ORG":
            if entity.text not in companies:
                companies.append(entity.text)

        elif entity.label_ in ["GPE", "LOC"]:
            if entity.text not in locations:
                locations.append(entity.text)

    # Identify additional known supply-chain locations
    text_lower = text.lower()

    for location in KNOWN_LOCATIONS:
        if location.lower() in text_lower:
            if location not in locations:
                locations.append(location)

    return {
        "companies": companies,
        "locations": locations
    }
     