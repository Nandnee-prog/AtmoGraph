# GNN Module Guide (SYNTHETIC / SIMULATED data)

Owner: Nandnee Jain | Branch: feature/gnn-training

All data and delay labels are synthetic or simulated. Scores measure how well the models
recover the simulation rule, not real-world accuracy.

## Pipeline (run from the project root, with .venv active)

1. python backend/scripts/generate_mock_graph.py --n 300
   Creates data/raw/nodes.csv and edges.csv (synthetic supply chain, 5 layers).
2. python backend/scripts/data_loader.py
   Applies config/schema.yaml and config/column_map.yaml, handles nulls, writes a cleaning report.
3. python backend/scripts/ripple_simulation.py
   Demo of the ripple rule: delay spreads along lead-time paths and fades at each hop.
4. python backend/scripts/build_gnn_dataset.py --scenarios 500
   Builds data/processed/gnn_dataset.npz (features, edge_index, 30/60/90 day targets).
5. Upload the .npz to Google Drive and run colab/02_gnn_training.ipynb
   Trains GCN and GraphSAGE and compares them with MLP, XGBoost and mean baselines.
6. uvicorn backend.app.main:app --port 8000
   API with /nodes, /edges, /predict, /simulate-ripple, /events and a WebSocket at /ws.

## Switching to another dataset
Write the column names in config/column_map.yaml, rerun steps 2 and 4, then retrain in Colab.
The Python code stays the same.

## Results
See docs/evaluation/RESULTS.md and docs/evaluation/metrics.csv.

## Limitations
- Labels come from a simple simulation rule.
- /predict serves pre-computed single-origin predictions from Colab.
- Neo4j load and dashboard integration are pending.
