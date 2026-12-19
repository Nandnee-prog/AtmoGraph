
from backend.nlp.company_matching import match_company

test_companies = [
    "Apple",
    "Agilent Technologies",
    "Abbott Laboratories",
    "Tata",
    "Reliance",
    "Apple Inc"
]

for name in test_companies:
    result = match_company(name)
    print(f"\nInput: {name}")
    print(result)
