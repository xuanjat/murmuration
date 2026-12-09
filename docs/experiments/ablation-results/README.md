# Controlled Ablation Results: Single-Session (A0) vs. Room-Federated (A1)

This directory archives the controlled ablation executed on 2026-11-09 from 13:26:49 to 13:47:15 (`Asia/Shanghai`) in a single continuous window with Latin-square arm interleaving (R1: A0 then A1; R2: A1 then A0; R3: A0 then A1), covering 3 rounds of 6 abstracted tasks (36 runs total). All runs completed with zero human interventions (`E6 = 0`) and zero runner fallbacks.

![fig3-ablation](./fig3-ablation.png)

## 1. Summary Metrics (Task-Level Means, n = 18 per Arm)

| Metric | A0 (Single-Session) | A1 (Room-Federated) | Comparative Observation |
|---|---|---|---|
| E1 makespan per round | 215.0 s (142 / 242 / 261) | **141.7 s (132 / 146 / 147)** | 34% lower makespan (1.52x speedup); range 15 s vs. 119 s |
| E2 per-task latency | 34.0 s | 37.9 s | A1 includes room-ack queueing window |
| E3 context bytes per task | 1,908 B (payload 1,219 B) | 2,992 B (payload 986 B + pointers 1,439 B) | Lower payload read under A1; fixed pointer floor dominates at ~2 KB seed scale |
| E4 turns per round | 7.0 | 8.3 | +1.3 turns/round; 57 room messages total |
| E5 first-pass verification | 18/18 | 18/18 | Zero retries in both arms |
| E6 human interventions | 0 | 0 | Fully autonomous execution |

## 2. Empirical Findings (Descriptive Results Across n = 3 Rounds)

- **Parallelism gain (H1)**: A1 finished faster than A0 in every round (132-147 s vs. 142-261 s, 1.52x mean speedup) while reducing round-to-round spread by more than 3x (15 s vs. 119 s).
- **Payload-scale context crossover (H2)**: A1 reduced raw payload reads per task (986 B vs. 1,219 B), while incurring a fixed 1,439 B/task room-pointer overhead. Because the synthetic seeds in this benchmark were approximately 2 KB, total bytes per task were higher for A1 (2,992 B vs. 1,908 B), directly exposing the fixed-header crossover regime predicted by Proposition 1.
- **Bounded coordination tax (H3)**: Federation added 1.3 turns per round, 57 total room messages across 3 rounds, and 7.9 vs. 5.9 tool calls per task.
- **Verification parity (H4)**: Both arms achieved 18/18 first-pass artifact verification with all SHA-256 checks passing.

## 3. Measurement Scope and Definitions

1. **Minimal local federation**: A1 ran two independent headless DSH sessions on one host over a local plain-text room with production-identical protocol fields, isolating coordination-protocol behavior from wide-area network jitter.
2. **Context byte classification (E3)**: Computed from session-transcript `tool_result` byte counts split into room/pointer reads (`pointer`), seed/output reads (`payload`), shell output (`bash`), and other. A1 aggregates both sessions attributed to tasks by time window.
3. **Latency definition (E2)**: A1 measures wall-clock duration from `data` posting timestamp to `ack` timestamp (inclusive of room queueing); A0 measures turn start to task completion.
4. **Full logs**: Round-level details appear in [实验记录.md](./实验记录.md), raw task rows in [summary.csv](./summary.csv), and the benchmark design in [../ablation-plan-v1.md](../ablation-plan-v1.md).

## 4. Provenance and Artifacts

- **Runner**: `tools/run_ablation.py --rounds 3` on `nuomi` under `dsh 0.2.1-rc.2` headless profile with identical model configuration (`deepseek-account` / `deepseek-flash` / `reasoningEffort=max`).
- **Integrity**: Transferred from `nuomi` to `mixian` via OpenViking resources with per-hop SHA-256 verification. Only quantitative metrics are published; task content stays excluded.

| File | Description |
|---|---|
| `summary.csv` | 36 task-level rows covering E1-E6 and payload/pointer byte splits |
| `实验记录.md` | Round-level metrics, execution environment, and measurement definitions |
| `fig3-ablation.pdf` / `.png` | Four-panel figure (E1-E4) generated directly from `summary.csv` |
| `render_fig3.py` | Matplotlib script reproducing Figure 3 |
