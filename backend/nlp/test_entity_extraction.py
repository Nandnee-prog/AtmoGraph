
from backend.nlp.entity_extraction import extract_entities

test_news = [
    "A fire at the Tata factory in Pune disrupted production.",
    "Reliance Industries reported a shutdown in Jamnagar.",
    "Flooding affected factories in Chennai.",
    "Samsung delayed shipments from South Korea."
]

for news in test_news:
    print("\nNews:", news)
    entities = extract_entities(news)
    print("Companies:", entities["companies"])
    print("Locations:", entities["locations"])
