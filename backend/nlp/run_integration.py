import argparse
import requests
import csv

from pathlib import Path

from backend.nlp.pipeline import process_news
from backend.nlp.news_source import get_news

ROOT = Path(__file__).resolve().parents[2]

API_URL = "https://atmograph-api.onrender.com"

def calculate_severity(disruptions, headline):
    if not disruptions or disruptions == ["No disruption detected"]:
        return 0.0

    severity = 0.5

    if len(disruptions) >= 2:
        severity += 0.15

    strong_keywords = [
        "severe", "major", "critical", "massive",
        "shutdown", "closed", "destroyed"
    ]

    if any(word in headline.lower() for word in strong_keywords):
        severity += 0.15

    return min(severity, 1.0)

def load_port_nodes():
    file_path = ROOT / "data" / "processed" / "nodes_clean.csv"

    port_lookup = {}

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["node_type"].strip() == "Port":
                name = row["name"].strip()
                node_id = row["node_id"].strip()

                location = name.replace("Port of ", "", 1).strip()

                port_lookup[location.lower()] = {
                    "node_id": node_id,
                    "name": name
                }

    return port_lookup
def match_port_locations(locations, port_lookup):
    matches = []

    for location in locations:
        key = location.strip().lower()

        if key in port_lookup:
            matches.append(port_lookup[key])

    return matches
def process_news_items(news_items, port_lookup):
    results = []
    events = []

    for item in news_items:
        headline = item.get("headline", "")
        summary = item.get("summary", "")

        text = f"{headline}. {summary}"

        result = process_news(text)

        severity = calculate_severity(
            result["disruption"],
            text
        )

        matches = match_port_locations(
            result["locations"],
            port_lookup
        )

        result["headline"] = headline
        result["severity"] = severity
        result["port_matches"] = matches

        results.append(result)

        if severity > 0:
            for match in matches:
                events.append({
                    "origin": match["node_id"],
                    "severity": severity,
                    "headline": headline
                })

    return results, events
def main():
    parser = argparse.ArgumentParser(
        description="AtmoGraph NLP Integration Runner"
    )

    parser.add_argument(
        "--source",
        choices=["sample", "rss"],
        default="sample"
    )

    parser.add_argument(
        "--post",
        action="store_true",
        help="Send detected events to FastAPI"
    )

    args = parser.parse_args()

    print("\nLoading graph port nodes...")
    port_lookup = load_port_nodes()
    print(f"Loaded {len(port_lookup)} ports.")

    print("\nFetching news...")
    news_items, source_used = get_news(args.source)
    print(f"News source: {source_used}")
    print(f"Total news: {len(news_items)}")

    print("\nProcessing news through NLP...")
    results, events = process_news_items(news_items, port_lookup)

    print(f"\nProcessed articles: {len(results)}")
    print(f"Detected graph events: {len(events)}")

    for event in events:
        print(event)

    if args.post:
        print("\nSending events to FastAPI...")

        for event in events:
            try:
                response = requests.post(
                    f"{API_URL}/events",
                    json=event,
                    timeout=15
                )

                print(
                    f"{event['origin']}: "
                    f"HTTP {response.status_code}"
                )

            except requests.RequestException as error:
                print(f"Request failed: {error}")


if __name__ == "__main__":
    main()