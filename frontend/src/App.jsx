import { useEffect, useMemo, useState } from "react";
import axios from "axios";

const API_BASE_URL = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");
import { ReactFlow,
  Background,
  Controls,
  MiniMap,
  Handle,
  Position,
  ReactFlowProvider
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

const COLORS = {
  supplier: "#38bdf8",
  manufacturer: "#a78bfa",
  port: "#f59e0b",
  warehouse: "#34d399",
  retailer: "#fb7185"
};

function getRows(data, key) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.[key])) return data[key];
  if (Array.isArray(data?.data)) return data.data;
  return [];
}

function getType(node) {
  return String(node.node_type || node.type || "other").toLowerCase();
}

function getNodeId(node) {
  return String(node.node_id ?? node.id ?? node.name ?? "");
}

function NetworkNode({ data, selected }) {
  return (
    <div className={`network-node ${selected ? "selected" : ""}`}
      style={{ "--node-color": data.color }}>
      <Handle type="target" position={Position.Left} />
      <div className="node-top">
        <span className="node-indicator" />
        <span>{data.type}</span>
      </div>
      <strong>{data.label}</strong>
      <small>{data.id}</small>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}

const nodeTypes = { networkNode: NetworkNode };

function Dashboard() {
  const [health, setHealth] = useState(null);
  const [nodes, setNodes] = useState([]);
  const [edges, setEdges] = useState([]);
  const [selected, setSelected] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [severity, setSeverity] = useState(0.7);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [error, setError] = useState("");
  const [activeTab, setActiveTab] = useState("overview");

  useEffect(() => {
    async function loadDashboard() {
      try {
        setLoading(true);
        const [healthRes, nodesRes, edgesRes] = await Promise.all([
          axios.get(`${API_BASE_URL}/health`),
          axios.get(`${API_BASE_URL}/nodes`),
          axios.get(`${API_BASE_URL}/edges`)
        ]);

        setHealth(healthRes.data);
        setNodes(getRows(nodesRes.data, "nodes"));
        setEdges(getRows(edgesRes.data, "edges"));
        setError("");
      } catch (err) {
        setError("Unable to load supply chain data. Check that the FastAPI backend is running.");
      } finally {
        setLoading(false);
      }
    }
    loadDashboard();
  }, []);

  const filteredNodes = useMemo(() => {
    const term = search.trim().toLowerCase();
    if (!term) return nodes;
    return nodes.filter((node) =>
      `${node.name || ""} ${getNodeId(node)} ${getType(node)}`
        .toLowerCase().includes(term)
    );
  }, [nodes, search]);

  const graph = useMemo(() => {
    const visible = filteredNodes.slice(0, 180);
    const ids = new Set(visible.map(getNodeId));
    const groups = {};

    visible.forEach((node) => {
      const type = getType(node);
      if (!groups[type]) groups[type] = [];
      groups[type].push(node);
    });

    const types = Object.keys(groups);
    const positions = {};
    types.forEach((type, column) => {
      groups[type].forEach((node, index) => {
        positions[getNodeId(node)] = {
          x: column * 270,
          y: index * 105
        };
      });
    });

    const flowNodes = visible.map((node) => {
      const id = getNodeId(node);
      const type = getType(node);
      const color = COLORS[type] || "#94a3b8";
      return {
        id,
        type: "networkNode",
        position: positions[id],
        data: {
          id,
          label: node.name || id,
          type: type.toUpperCase(),
          color
        }
      };
    });

    const flowEdges = edges
      .filter((edge) => {
        const source = String(edge.source ?? edge.source_id ?? "");
        const target = String(edge.target ?? edge.target_id ?? "");
        return ids.has(source) && ids.has(target);
      })
      .slice(0, 450)
      .map((edge, index) => ({
        id: `edge-${index}`,
        source: String(edge.source ?? edge.source_id),
        target: String(edge.target ?? edge.target_id),
        animated: false,
        style: { stroke: "#52647e", strokeWidth: 1.3 }
      }));

    return { nodes: flowNodes, edges: flowEdges };
  }, [filteredNodes, edges]);

  async function runPrediction() {
    if (!selected) {
      setError("Select a supply chain node first.");
      return;
    }

    try {
      setPredicting(true);
      setError("");
      const response = await axios.get(`${API_BASE_URL}/predict`, {
        params: {
          origin: getNodeId(selected),
          severity
        }
      });
      setPrediction(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Prediction request failed.");
    } finally {
      setPredicting(false);
    }
  }

  const riskNodes = prediction?.nodes || [];
  const affectedCount = riskNodes.filter(
    (node) => node.at_risk
  ).length;

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">A</div>
          <div>
            <strong>ATMO<span>GRAPH</span></strong>
            <small>SUPPLY CHAIN INTELLIGENCE</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <button className={`nav-item ${activeTab === "overview" ? "active" : ""}`}
          onClick={() => setActiveTab("overview")}>
          <span>◫</span> Overview
        </button>
        <button className={`nav-item ${activeTab === "network" ? "active" : ""}`}
          onClick={() => setActiveTab("network")}>
          <span>⌘</span> Supply Network
        </button>
        <button className={`nav-item ${activeTab === "analysis" ? "active" : ""}`}
          onClick={() => setActiveTab("analysis")}>
          <span>◈</span> Disruption Analysis
        </button>

        <div className="sidebar-bottom">
          <div className="sidebar-status">
            <span className={`pulse ${health ? "" : "offline"}`} />
            <div>
              <strong>{health ? "System operational" : "Connecting..."}</strong>
              <small>API connection</small>
            </div>
          </div>
          <div className="version">ATMOGRAPH · MVP 1.0</div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <div className="breadcrumb">WORKSPACE <span>/</span> {activeTab.toUpperCase()}</div>
            <h1>
              {activeTab === "overview" ? "Command Center" :
               activeTab === "network" ? "Supply Network" : "Disruption Analysis"}
            </h1>
          </div>
          <div className="topbar-right">
            <span className="data-tag">SYNTHETIC DATA</span>
            <div className="connection">
              <span className={`pulse ${health ? "" : "offline"}`} />
              {health ? "Live connection" : "Offline"}
            </div>
          </div>
        </header>

        {error && <div className="error-banner">{error}</div>}

        {activeTab === "overview" && (
          <>
            <section className="welcome">
              <div>
                <div className="eyebrow">SUPPLY CHAIN RISK INTELLIGENCE</div>
                <h2>See the connections.<br /><span>Anticipate the impact.</span></h2>
                <p>Understand network dependencies and explore how disruptions ripple across your supply chain.</p>
                <button className="primary-button" onClick={() => setActiveTab("network")}>
                  Explore network <span>→</span>
                </button>
              </div>
              <div className="welcome-graphic">
                <div className="orbit orbit-one" />
                <div className="orbit orbit-two" />
                <div className="orbit-core">A</div>
                <span className="orbit-dot dot-one" />
                <span className="orbit-dot dot-two" />
                <span className="orbit-dot dot-three" />
                <span className="orbit-dot dot-four" />
              </div>
            </section>

            <div className="section-heading">
              <div>
                <div className="eyebrow">NETWORK OVERVIEW</div>
                <h3>System metrics</h3>
              </div>
              <span className="muted-label">CURRENT DATASET</span>
            </div>

            <section className="metrics-grid">
              <article className="metric-card">
                <div className="metric-top"><span>Total network nodes</span><span className="metric-icon blue">◉</span></div>
                <strong>{loading ? "—" : health?.n_nodes ?? nodes.length}</strong>
                <small>Entities in the network</small>
              </article>
              <article className="metric-card">
                <div className="metric-top"><span>Network connections</span><span className="metric-icon purple">⌘</span></div>
                <strong>{loading ? "—" : health?.n_edges ?? edges.length}</strong>
                <small>Supply chain relationships</small>
              </article>
              <article className="metric-card">
                <div className="metric-top"><span>Prediction engine</span><span className="metric-icon green">✳</span></div>
                <strong className="metric-word">{health?.mode || "—"}</strong>
                <small>{health?.predictions_loaded ? "Precomputed model available" : "Model status unavailable"}</small>
              </article>
              <article className="metric-card">
                <div className="metric-top"><span>Data environment</span><span className="metric-icon amber">◇</span></div>
                <strong className="metric-word">Simulation</strong>
                <small>{health?.data_label || "Synthetic dataset"}</small>
              </article>
            </section>

            <section className="overview-grid">
              <article className="content-card network-preview">
                <div className="card-heading">
                  <div><span className="eyebrow">CONNECTED ECOSYSTEM</span><h3>Supply chain network</h3></div>
                  <button className="text-button" onClick={() => setActiveTab("network")}>View network →</button>
                </div>
                <div className="mini-network">
                  {["Supplier", "Manufacturer", "Port", "Warehouse", "Retailer"].map((type, i) => (
                    <div className="mini-node" key={type}>
                      <span style={{ background: COLORS[type.toLowerCase()] }} />
                      <small>{type}</small>
                      {i < 4 && <i />}
                    </div>
                  ))}
                </div>
                <div className="network-caption">Supply chain entity types · Illustrative flow</div>
              </article>

              <article className="content-card status-card">
                <span className="eyebrow">PLATFORM STATUS</span>
                <h3>System health</h3>
                <div className="health-row"><span>Backend API</span><strong className={health ? "good" : "bad"}>{health ? "Operational" : "Unavailable"}</strong></div>
                <div className="health-row"><span>Prediction data</span><strong className={health?.predictions_loaded ? "good" : "muted"}>{health?.predictions_loaded ? "Available" : "Unknown"}</strong></div>
                <div className="health-row"><span>Graph dataset</span><strong className={nodes.length ? "good" : "muted"}>{nodes.length ? "Loaded" : "Loading"}</strong></div>
                <div className="classification">ⓘ &nbsp; Results are based on synthetic / simulated data.</div>
              </article>
            </section>
          </>
        )}

        {activeTab === "network" && (
          <section className="content-card network-workspace">
            <div className="card-heading">
              <div><span className="eyebrow">ENTITY RELATIONSHIPS</span><h3>Interactive supply chain map</h3></div>
              <span className="muted-label">{graph.nodes.length} NODES SHOWN</span>
            </div>
            <div className="network-toolbar">
              <input value={search} onChange={(e) => setSearch(e.target.value)}
                placeholder="Search entity by name, ID or type..." />
              <span className="muted-label">{graph.edges.length} CONNECTIONS</span>
            </div>
            <div className="graph-canvas">
              {loading ? <div className="graph-message">Loading network data...</div> :
               !graph.nodes.length ? <div className="graph-message">No network nodes found.</div> :
                <ReactFlow
                  nodes={graph.nodes}
                  edges={graph.edges}
                  nodeTypes={nodeTypes}
                  fitView
                  fitViewOptions={{ padding: 0.2 }}
                  onNodeClick={(_, node) => {
                    const found = nodes.find((item) => getNodeId(item) === node.id);
                    setSelected(found || null);
                    setPrediction(null);
                  }}
                  proOptions={{ hideAttribution: true }}
                >
                  <Background color="#26364c" gap={24} />
                  <MiniMap nodeColor={(node) => node.data.color} maskColor="rgba(5,12,24,0.72)" />
                  <Controls />
                </ReactFlow>
              }
            </div>
            <div className="legend">
              {Object.entries(COLORS).map(([type, color]) => (
                <span key={type}><i style={{ background: color }} />{type}</span>
              ))}
            </div>
            {selected && (
              <div className="selected-entity">
                <div><span className="eyebrow">SELECTED ENTITY</span><strong>{selected.name || getNodeId(selected)}</strong><small>{getType(selected)} · {getNodeId(selected)}</small></div>
                <button className="primary-button" onClick={() => setActiveTab("analysis")}>Analyze disruption →</button>
              </div>
            )}
          </section>
        )}

        {activeTab === "analysis" && (
          <section className="analysis-layout">
            <article className="content-card analysis-controls">
              <span className="eyebrow">SCENARIO CONFIGURATION</span>
              <h3>Disruption analysis</h3>
              <p className="muted-copy">Select a supply chain entity and configure disruption severity to explore its predicted downstream impact.</p>

              <label>ORIGIN ENTITY</label>
              <select value={selected ? getNodeId(selected) : ""}
                onChange={(e) => {
                  const found = nodes.find((node) => getNodeId(node) === e.target.value);
                  setSelected(found || null);
                  setPrediction(null);
                }}>
                <option value="">Choose a network entity</option>
                {nodes.map((node) => (
                  <option key={getNodeId(node)} value={getNodeId(node)}>
                    {node.name || getNodeId(node)} ({getType(node)})
                  </option>
                ))}
              </select>

              <div className="severity-heading"><label>DISRUPTION SEVERITY</label><strong>{Math.round(severity * 100)}%</strong></div>
              <input className="severity-slider" type="range" min="0" max="1" step="0.05"
                value={severity} onChange={(e) => setSeverity(Number(e.target.value))} />
              <div className="range-labels"><span>Low impact</span><span>Critical impact</span></div>

              <button className="primary-button run-button" disabled={!selected || predicting}
                onClick={runPrediction}>
                {predicting ? "Running prediction..." : "Run impact prediction →"}
              </button>
              <p className="footnote">Predictions use the project's precomputed GNN model and severity-grid interpolation.</p>
            </article>

            <article className="content-card results-card">
              <span className="eyebrow">PREDICTION OUTPUT</span>
              <h3>Impact assessment</h3>
              {!prediction ? (
                <div className="empty-results">
                  <div className="empty-icon">◈</div>
                  <strong>Awaiting analysis</strong>
                  <p>Configure a disruption scenario and run the prediction to view affected entities.</p>
                </div>
              ) : (
                <>
                  <div className="result-summary">
                    <div><small>AFFECTED ENTITIES</small><strong>{riskNodes.length}</strong></div>
                    <div><small>AT-RISK ENTITIES</small><strong className="risk-number">{affectedCount}</strong></div>
                  </div>
                  <div className="result-origin">Origin: {prediction.event?.origin_name || prediction.event?.origin || "Selected entity"}</div>
                  <div className="risk-list">
                    {riskNodes.slice(0, 12).map((node, index) => (
                      <div className="risk-row" key={node.node_id || index}>
                        <div><strong>{node.name || node.node_id}</strong><small>{node.node_type || "Entity"}</small></div>
                        <span className={node.at_risk ? "risk-tag" : "safe-tag"}>{node.at_risk ? "At risk" : "Lower risk"}</span>
                      </div>
                    ))}
                  </div>
                  <div className="footnote">Source: {prediction.source || "Prediction API"} · Synthetic / simulated results.</div>
                </>
              )}
            </article>
          </section>
        )}

        <footer className="footer">
          <span>ATMO<span className="footer-accent">GRAPH</span> · SUPPLY CHAIN INTELLIGENCE</span>
          <span>Research prototype · Synthetic data environment</span>
        </footer>
      </main>
    </div>
  );
}

export default function App() {
  return <ReactFlowProvider><Dashboard /></ReactFlowProvider>;
}

