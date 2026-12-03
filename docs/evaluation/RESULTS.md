# GNN Evaluation Results (SYNTHETIC / SIMULATED data)

Delay labels come from a ripple propagation simulation, so these scores show how well
the models recover that rule. They are NOT real-world accuracy.

Test scenarios (never seen in training). Horizon: 90 days. Full tables: metrics.csv

| Model | MAE affected (days) | RMSE affected (days) | R2 affected | R2 all nodes |
|---|---|---|---|---|
| Mean baseline | 14.35 | 17.09 | -2.39 | 0.00 |
| MLP (no graph) | 11.19 | 13.85 | -1.23 | 0.29 |
| XGBoost (no graph) | 10.91 | 13.66 | -1.17 | 0.30 |
| SAGE-2L | 7.16 | 8.68 | 0.12 | 0.71 |
| GCN-4L | 4.31 | 7.00 | 0.43 | 0.84 |
| SAGE-4L (saved model) | 2.73 | 3.53 | 0.86 | 0.96 |

Notes:
- Affected = nodes whose true delay is above zero. Most nodes have zero delay in a scenario,
  so all-node scores look better than affected-node scores.
- The saved model was chosen by validation loss, not by test score.
- Baselines ignore the graph, so they cannot tell which nodes a disruption reaches.
- Single training run and one random seed: no confidence intervals.
