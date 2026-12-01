# System Architecture (`fuli-yingmeng-wip`)

```mermaid
flowchart LR
    GAME["DanmakuGame + Touhou ECL VM (src/game/)"] -->|8-dim Biological Sensory Input| BRAIN["MaleCNS-600b Connectome (600 neurons · 37,462 synapses)"]
    BRAIN -->|16-dim Descending Neuron (DN) Output| POLICY["ReadoutPolicy (320 trainable params)"]
    POLICY -->|moveX / moveY Motor Command| GAME
    BRAIN --> VIZ["BrainVisualizer Canvas (src/visualizer/)"]
    GAME --> CTRL["Maslov-Sneppen Matched Control & Causal Ablation Tests"]
```

## Scientific & Engineering Integrity

- **Data Integrity Chain**: Every connectome topology (`graph.json`, `graph600.json`, `graph600a.json`, `graph600b.json`) is SHA-256 verified against its manifest before simulation (`test_integration.js`).
- **Causal Controls**: Automated tests verify both **causal ablation** (silencing brain output produces zero motor signal) and **Maslov-Sneppen degree-preserving rewiring** controls.
- **Hardened Dev Server**: `server.js` defaults to `127.0.0.1` with strict root-containment path resolution (blocking `..` / `%2e%2e` traversal with HTTP `403`, verified by `tests/test_server_security.js`).
- **Reproducible Benchmarks**: Run `npm run bench` (`docs/BENCHMARKS.md`).
