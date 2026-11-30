r"""
run_nlp.py  -  news -> disruption -> entities -> graph nodes -> (API / Neo4j)
⚠️ Severity heuristic hai; graph aur predictions SYNTHETIC / SIMULATED.

  python backend\nlp_pipeline\run_nlp.py                 # sample news, sirf analysis
  python backend\nlp_pipeline\run_nlp.py --source rss    # free RSS (fail ho to sample)
  python backend\nlp_pipeline\run_nlp.py --post          # FastAPI /events par bhejo (API chalu ho)
  python backend\nlp_pipeline\run_nlp.py --neo4j         # AuraDB mein risk_score update
"""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

from disruption import analyze
from entities import NodeMatcher, extract_mentions
from news_source import get_news

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / "backend" / ".env")

RISK_QUERY = """
UNWIND $rows AS row
MATCH (n:SupplyNode {node_id: row.node_id})
SET n.risk_score = CASE WHEN n.risk_score IS NULL OR n.risk_score < row.severity
                        THEN row.severity ELSE n.risk_score END,
    n.last_event = row.headline, n.last_event_type = row.event_type, n.last_event_time = row.time
"""


def update_neo4j(rows):
    uri, user, pw = os.getenv("NEO4J_URI"), os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD")
    if not (uri and user and pw):
        print("Neo4j skip: backend\\.env mein credentials nahi (Stage 4 ke baad).")
        return
    from neo4j import GraphDatabase
    with GraphDatabase.driver(uri, auth=(user, pw)) as driver:
        driver.verify_connectivity()
        with driver.session() as s:
            s.run(RISK_QUERY, rows=rows).consume()
    print(f"Neo4j: {len(rows)} nodes ka risk_score update hua.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=["sample", "rss"], default="sample")
    ap.add_argument("--hf", action="store_true", help="HuggingFace classifier (transformers + torch chahiye)")
    ap.add_argument("--post", action="store_true", help="har match par POST /events")
    ap.add_argument("--api", default="http://127.0.0.1:8000")
    ap.add_argument("--neo4j", action="store_true")
    a = ap.parse_args()

    nodes = pd.read_csv(ROOT / "data" / "processed" / "nodes_clean.csv")
    matcher = NodeMatcher(nodes)
    items, used = get_news(a.source)
    print(f"News source: {used} ({len(items)} items)\n")

    results, passed, checked = [], 0, 0
    for i, it in enumerate(items, 1):
        text = it["headline"] + (". " + it["summary"][:300] if it.get("summary") else "")
        d = analyze(text, use_hf=a.hf)
        matches = matcher.match(text, extract_mentions(text)) if d["is_disruption"] else []
        results.append({"headline": it["headline"], "source": it.get("source"), **d, "matches": matches})

        tag = f"DISRUPTION {d['event_type']} (sev {d['severity']})" if d["is_disruption"] else "no disruption"
        ports = ", ".join(f"{m['city']}({m['method']})" for m in matches) or "-"
        print(f"[{i}] {tag} | ports: {ports}\n     {it['headline'][:95]}")

        if used == "sample" and "expected" in it:         # smoke test: haath se likhe answers se
            checked += 1
            exp = it["expected"]
            ok = d["event_type"] == exp["event_type"] and sorted(m["city"] for m in matches) == sorted(exp["ports"])
            passed += ok
            if not ok:
                print(f"     FAIL: expected {exp}, got type={d['event_type']} ports={[m['city'] for m in matches]}")

    if checked:
        print(f"\nSmoke test (10 hand-written samples, generalization accuracy NAHI): {passed}/{checked} passed")

    (ROOT / "data" / "processed" / "nlp_results.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8")

    events = [{"origin": m["node_id"], "severity": r["severity"], "headline": r["headline"]}
              for r in results for m in r["matches"]]
    if a.post:
        for ev in events:
            resp = requests.post(f"{a.api}/events", json=ev, timeout=15)
            print("POST /events", ev["origin"], "->", resp.status_code, resp.text[:80])
    if a.neo4j and events:
        now = datetime.now(timezone.utc).isoformat()
        rows = [{"node_id": e["origin"], "severity": e["severity"], "headline": e["headline"],
                 "event_type": next(r["event_type"] for r in results if r["headline"] == e["headline"]),
                 "time": now} for e in events]
        update_neo4j(rows)