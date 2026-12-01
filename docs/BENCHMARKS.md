# Reproducible Simulation Benchmarks (`fuli-yingmeng-wip`)

Run locally in headless Node.js:

```bash
npm run bench   # or: node scripts/bench_sim.js
```

## Measured Baseline (`Node.js v24.23.0 · linux/x64`)

- **Connectome**: `MaleCNS-600b` (**600 neurons**, **37,462 synaptic edges**)
- **Loop**: `DanmakuGame.getBiologicalSensoryInput()` → `MaleCNSConnectome.step()` → `ReadoutPolicy.forward()` → `DanmakuGame.update()`
- **600 Frames Elapsed**: **256.12 ms** (**0.427 ms/frame**, **2,343 headless FPS**)
