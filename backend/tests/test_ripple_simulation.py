"""
test_ripple_simulation.py
Tests for the ripple simulation on a tiny SYNTHETIC graph: P (Port) -> W (Warehouse) -> R (Retailer),
plus X (isolated node). Run:  python -m pytest backend/tests/test_ripple_simulation.py -q
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ripple_simulation import (HOP_TRANSMISSION, HORIZONS, MAX_ORIGIN_DELAY_DAYS, TARGET_BUFFER,  # noqa: E402
                               build_graph, precompute_reach, simulate_scenario)

NODES = pd.DataFrame({"node_id": ["P", "W", "R", "X"],
                      "node_type": ["Port", "Warehouse", "Retailer", "Retailer"]})
EDGES = pd.DataFrame({"source": ["P", "W"], "target": ["W", "R"],
                      "lead_time_days": [20.0, 25.0], "capacity": [100.0, 100.0]})
INDEX = {n: i for i, n in enumerate(NODES["node_id"])}


def make_reach():
    return precompute_reach(build_graph(NODES, EDGES))


def test_arrival_time_is_sum_of_lead_times():
    reach = make_reach()
    assert reach["P"]["W"][0] == 20.0
    assert reach["P"]["R"][0] == 45.0          # 20 + 25 days


def test_attenuation_multiplies_per_hop():
    reach = make_reach()
    expected_w = HOP_TRANSMISSION * TARGET_BUFFER["Warehouse"]
    expected_r = expected_w * HOP_TRANSMISSION * TARGET_BUFFER["Retailer"]
    assert abs(reach["P"]["W"][1] - expected_w) < 1e-9
    assert abs(reach["P"]["R"][1] - expected_r) < 1e-9


def test_simulation_respects_time_horizons():
    y = simulate_scenario(make_reach(), ["P"], [1.0], INDEX, len(NODES), np.random.default_rng(0))
    assert y.shape == (4, len(HORIZONS))
    assert 45 < y[INDEX["P"], 0] < 75                          # origin: about severity x 60 days
    assert y[INDEX["R"], 0] == 0                               # arrives at day 45, not within 30
    assert y[INDEX["R"], 1] > 0 and y[INDEX["R"], 2] > 0       # affected at 60 and 90 days


def test_isolated_node_is_never_affected():
    y = simulate_scenario(make_reach(), ["P"], [1.0], INDEX, len(NODES), np.random.default_rng(0))
    assert (y[INDEX["X"]] == 0).all()


def test_delay_never_decreases_with_horizon():
    y = simulate_scenario(make_reach(), ["P"], [0.7], INDEX, len(NODES), np.random.default_rng(1))
    assert (y[:, 0] <= y[:, 1] + 1e-6).all() and (y[:, 1] <= y[:, 2] + 1e-6).all()


def test_delay_fades_downstream():
    y = simulate_scenario(make_reach(), ["P"], [1.0], INDEX, len(NODES), np.random.default_rng(2))
    assert y[INDEX["P"], 2] > y[INDEX["W"], 2] > y[INDEX["R"], 2] > 0
    assert y[INDEX["P"], 2] <= MAX_ORIGIN_DELAY_DAYS * 1.3     # noise can add at most a few percent
