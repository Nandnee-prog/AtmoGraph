r"""
test_api.py
===========
Tests for the FastAPI backend (SYNTHETIC / SIMULATED data, pre-computed predictions).
No server is needed: FastAPI's TestClient calls the app directly.

Run from the project root:   python -m pytest backend/tests/test_api.py -q
Needs: data/processed/nodes_clean.csv, edges_clean.csv and backend/models/precomputed_predictions.npz
"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.main import app  # noqa: E402  (loads CSVs and predictions at import time)

ORIGIN = "P0001"   # Port of Rotterdam in the synthetic graph


@pytest.fixture(scope="module")
def client():
    # "with" keeps one event loop alive, so the WebSocket and POST tests can talk to each other
    with TestClient(app) as c:
        yield c


def test_health_reports_counts_and_label(client):
    data = client.get("/health").json()
    assert data["status"] == "ok"
    assert "SYNTHETIC" in data["data_label"]
    assert data["n_nodes"] > 0 and data["n_edges"] > 0
    assert data["predictions_loaded"] is True


def test_nodes_match_health_and_filter_by_type(client):
    n_nodes = client.get("/health").json()["n_nodes"]
    nodes = client.get("/nodes").json()
    assert len(nodes) == n_nodes
    assert {"node_id", "name", "node_type"} <= set(nodes[0])
    ports = client.get("/nodes", params={"node_type": "Port"}).json()
    assert len(ports) > 0 and all(n["node_type"] == "Port" for n in ports)


def test_edges_have_required_fields(client):
    n_edges = client.get("/health").json()["n_edges"]
    edges = client.get("/edges").json()
    assert len(edges) == n_edges
    assert {"source", "target", "lead_time_days", "capacity"} <= set(edges[0])


def test_predict_returns_sorted_prediction(client):
    r = client.get("/predict", params={"origin": ORIGIN, "severity": 0.8})
    assert r.status_code == 200
    body = r.json()
    assert body["type"] == "prediction"
    assert body["horizons_days"] == [30, 60, 90]
    assert "SYNTHETIC" in body["data_label"]
    assert body["event"]["origin"] == ORIGIN
    assert len(body["nodes"]) > 0
    delays = [n["delay_90d"] for n in body["nodes"]]
    assert delays == sorted(delays, reverse=True)           # sabse zyada delay pehle
    assert {"node_id", "delay_30d", "delay_60d", "delay_90d", "at_risk"} <= set(body["nodes"][0])


def test_predict_unknown_node_is_404(client):
    assert client.get("/predict", params={"origin": "NOPE", "severity": 0.5}).status_code == 404


@pytest.mark.parametrize("sev", [-0.1, 1.5])
def test_predict_severity_out_of_range_is_422(client, sev):
    assert client.get("/predict", params={"origin": ORIGIN, "severity": sev}).status_code == 422


def test_simulate_ripple_origin_delay_matches_rule(client):
    r = client.post("/simulate-ripple", json={"origins": [{"node_id": ORIGIN, "severity": 0.8}]})
    assert r.status_code == 200
    body = r.json()
    assert "rule-based" in body["source"]
    origin = next(n for n in body["nodes"] if n["node_id"] == ORIGIN)
    assert abs(origin["delay_90d"] - 0.8 * 60) < 0.11        # rule: severity x 60 days, no noise here
    assert abs(origin["delay_30d"] - 0.8 * 60) < 0.11        # origin delay is there from day 0


def test_simulate_ripple_validation(client):
    assert client.post("/simulate-ripple", json={"origins": [{"node_id": "NOPE", "severity": 0.5}]}).status_code == 404
    assert client.post("/simulate-ripple", json={"origins": []}).status_code == 422
    four = [{"node_id": ORIGIN, "severity": 0.5}] * 4
    assert client.post("/simulate-ripple", json={"origins": four}).status_code == 422


def test_websocket_ping_and_unknown_origin(client):
    with client.websocket_connect("/ws") as ws:
        assert ws.receive_json()["type"] == "hello"
        ws.send_json({"action": "ping"})
        assert ws.receive_json()["type"] == "pong"
        ws.send_json({"action": "predict", "origin": "NOPE", "severity": 0.5})
        assert ws.receive_json()["type"] == "error"


def test_event_is_broadcast_to_websocket_clients(client):
    with client.websocket_connect("/ws") as ws:
        ws.receive_json()                                    # hello
        r = client.post("/events", json={"origin": ORIGIN, "severity": 0.8, "headline": "Test strike"})
        assert r.status_code == 200 and r.json()["broadcast_to"] == 1
        msg = ws.receive_json()
        assert msg["type"] == "prediction"
        assert msg["event"]["headline"] == "Test strike"
