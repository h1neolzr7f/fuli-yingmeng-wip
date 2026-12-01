#!/usr/bin/env node
/**
 * Reproducible headless simulation benchmark for fuli-yingmeng-wip:
 *  - MaleCNS-600b Connectome (600 neurons, 37,462 synaptic edges) + ReadoutPolicy + DanmakuGame
 *  - Measures closed-loop simulation throughput (headless FPS) across 600 frames.
 */
import fs from 'node:fs';
import path from 'node:path';
import { performance } from 'node:perf_hooks';
import { fileURLToPath } from 'node:url';
import { MaleCNSConnectome } from '../src/brain/connectome.js';
import { ReadoutPolicy } from '../src/brain/policy.js';
import { DanmakuGame } from '../src/game/danmaku.js';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const graphPath = path.join(root, 'public', 'data', 'connectome', 'graph600b.json');
const graph = JSON.parse(fs.readFileSync(graphPath, 'utf8'));

const noop = () => {};
const mockCanvas = {
  width: 460,
  height: 580,
  getContext: () => ({
    clearRect: noop, fillRect: noop, strokeRect: noop, beginPath: noop, arc: noop,
    fill: noop, stroke: noop, moveTo: noop, lineTo: noop, closePath: noop, fillText: noop,
    measureText: (t) => ({ width: (t || '').length * 5.2 }), drawImage: noop, save: noop,
    restore: noop, rotate: noop, translate: noop, scale: noop, setLineDash: noop,
    createRadialGradient: () => ({ addColorStop: noop }),
    createLinearGradient: () => ({ addColorStop: noop }),
  }),
};

const brain = new MaleCNSConnectome(graph);
const policy = new ReadoutPolicy();
const game = new DanmakuGame(mockCanvas, { difficulty: 'Normal' });

// Warmup 30 frames
for (let i = 0; i < 30; i++) {
  const obs = game.getBiologicalSensoryInput();
  const dn = brain.step(obs, false);
  game.update(policy.forward(dn));
}

const frames = 600;
const t0 = performance.now();
for (let i = 0; i < frames; i++) {
  const obs = game.getBiologicalSensoryInput();
  const dn = brain.step(obs, false);
  game.update(policy.forward(dn));
}
const elapsedMs = performance.now() - t0;

console.log(JSON.stringify({
  runtime: `Node.js ${process.version} (${process.platform}/${process.arch})`,
  connectome: { nodes: graph.nodes?.length ?? 600, edges: graph.edges?.length ?? 37462 },
  frames,
  elapsed_ms: +elapsedMs.toFixed(2),
  avg_frame_ms: +(elapsedMs / frames).toFixed(3),
  headless_fps: Math.round((frames / elapsedMs) * 1000),
}, null, 2));
