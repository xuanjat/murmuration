<h1 align="center">
  <img src="assets/logo.svg" alt="Murmuration logo" width="128" height="128"><br/>
  Murmuration
</h1>

<p align="center">
  <strong>A Semantic-Level Coordination and Federation Framework for Heterogeneous Cross-Machine LLM Agents</strong><br/>
  <a href="README.md">中文</a> · <a href="docs/OPEN-LETTER.en.md">Deployment Brief</a> · <a href="docs/DEMO.md">Single-Box Demo</a> · <a href="paper/arxiv/main.pdf">Archived Paper (PDF)</a>
</p>

Murmuration is a method and engineering framework for federating independent LLM-agent instances across heterogeneous machines. Instances coordinate asynchronously, verify large-file deliveries, maintain versioned operational memory, and run scheduled watch turns through a single shared plain-text context store, with no inter-machine inbound ports and no dedicated messaging broker.

The repository organizes the stack into three layers:

1. **Persistent plain-text coordination plane** (`spec/`, `docs/`, `templates/`, `reference/`, `tools/`): a shared text room carrying speech-act headers, content-addressed pointers, and governance rules while keeping binary and large payloads outside every agent's context window.
2. **Real-time communication and local inference layer** ([cluster-llm/](cluster-llm/README.md), v1.0): a self-hosted Matrix room (Synapse and Element Web) bridged bidirectionally to the persistent room, paired with local quantized LLM inference via single-host Ollama and pipelined two-host `llama.cpp` RPC.
3. **Per-machine read-only observability layer** ([dsh-trace-ledger/](dsh-trace-ledger/README.md), v0.1.0): a zero-dependency DSH plugin that writes whitelisted session metadata to daily hash-chained JSONL files without recording message bodies or argument values, supplying direct-read input for experience harvesting.

## Problem Statement

Most LLM-agent setups operate within a single instance, a single session, and a single host. When an individual researcher or a small team runs agents simultaneously across a Windows workstation, a cloud server, a LAN compute node, and an offline machine, three structural gaps appear:

1. **Broken cross-machine coordination**: independent instances lack a shared coordination plane, so multi-host handoffs revert to manual copying and task state breaks across devices and sessions.
2. **Ephemeral organizational memory**: operational lessons and incident root causes disappear when sessions end, preventing long-horizon automation and repeatable watchkeeping.
3. **Missing trust boundaries**: opening inbound ports, sharing credentials, or allowing remote shell execution merges host trust domains and leaves cross-machine actions hard to audit or roll back.

Murmuration resolves these constraints at the organizational layer. Any agent runtime capable of reading and writing UTF-8 text can join the federation. Machines open zero ports toward each other, credentials and payloads never enter the shared store, and real-time messaging or local compute layers attach as independent modules.

## Architecture and Semantic Transport Model

![Murmuration overview: plain-text coordination plane, pointer-delivery lifecycle, and functional layers](assets/figures/fig1-overview.png)

> Figure overview: heterogeneous hosts exchange only semantic headers, content-addressed pointers, and governance records through the shared room. Payloads travel over pre-existing point-to-point channels and are verified outside agent context windows. Formal definitions and cost bounds appear in [docs/07-transport-model.md](docs/07-transport-model.md).

In an agent federation, the scarce channel is the context window rather than network bandwidth. Murmuration places transport at the semantic layer through five mechanisms:

- **Shared context store as sole coordination substrate**: networked nodes reach one shared store (such as OpenViking) over outbound SSH tunnels, while offline nodes join via peer relay. All coordination artifacts remain plain-text and human-auditable ([docs/01-architecture.md](docs/01-architecture.md)).
- **Append-only room protocol with five speech acts**: the room comprises a public channel (`general.md`), per-machine inboxes (`inbox/<machine>.md`), and per-role cursors (`cursor/<machine>-<role>.md`). Messages use five performatives (`ask`, `reply`, `note`, `data`, `ack`), with seconds-granular `mid` identifiers governing identity, ordering, and deduplication ([spec/room-protocol.md](spec/room-protocol.md)).
- **Content-addressed pointers and out-of-context verification**: bodies above 2 KB become `data` pointer messages (`path`, `SHA-256`, byte count). Files move over existing transfer channels and are checked in the shell so only compact verification summaries enter the LLM context, keeping per-delivery context cost at header scale $O(H)$ ([spec/handoff-manifest.md](spec/handoff-manifest.md)).
- **Role system and incident-driven governance**: named roles (diplomat, mechanic, editor, coordinator) separate accountability on multi-role hosts via independent cursors. A four-volume versioned handbook (red lines, cross-machine lessons, incident archive, dispatch) links every operational prohibition to a recorded failure, reinforced by explicit `ack` obligations and a 48-hour escalation rule ([docs/02-roles.md](docs/02-roles.md), [docs/03-governance.md](docs/03-governance.md)).
- **Time-triggered watchkeeping**: because turn-based agents cannot hold open sockets, scheduled watch turns (default hourly daytime, every two hours at night) scan cursors, discharge obligations, and surface stalls ([docs/04-watchkeeping.md](docs/04-watchkeeping.md)).

| Dimension | Message Queue (e.g., Kafka) | Service RPC (e.g., A2A) | Email / IM | Murmuration |
|---|---|---|---|---|
| Added coordination infrastructure | Broker cluster | Resident service and open ports | Third-party platform accounts | Zero added middleware (reuses shared store) |
| Context cost per delivery | $O(\text{payload})$ | $O(\text{payload})$ | $O(\text{payload})$ | $O(\text{header + pointer})$ |
| Thousand-file verification | Inline attachments or base64 | Inline request bodies | Manual attachment checks | Pointer manifest with shell-side SHA-256 |
| Heterogeneous runtime onboarding | Client SDK | Protocol stack integration | Platform account and adapters | UTF-8 text read/write |
| Offline or air-gapped nodes | No | No | No | Yes (relay or outbound tunnel) |
| Audit and provenance | External logging components | Custom implementation | Platform black box | Append-only text and SHA-256 digests |
| Organizational governance | None built in | None built in | None built in | Versioned handbook, red lines, and ack board |

## Empirical Evaluation and Archived Paper

Formal definitions, cost propositions, controlled ablation measurements, and live deployment records are compiled in the archived paper *Murmuration: Federating LLM Agents Across Machines with Nothing but Text* (IEEEtran two-column format, 9 pages, 5 figures, 1 table, 31 references): [paper/arxiv/main.pdf](paper/arxiv/main.pdf) and [paper/main.md](paper/main.md).

### 1. Controlled Ablation (Single-Session A0 vs. Room-Federated A1)

In a same-window Latin-square evaluation (six abstracted tasks, three rounds, 36 total runs under the same model and harness), the A1 federation arm reduced per-round makespan from 215.0 s to 141.7 s (1.52x speedup, 34% reduction, 3x lower round variance), while matching A0 at 18/18 first-pass verification with zero human interventions and zero runner fallbacks. At the ~2 KB small-payload regime, A1 incurred +1.3 turns and +57% context bytes per task due to fixed room-pointer reads (1,439 B/task); per Proposition 1, this fixed header overhead shrinks as a fraction of total bytes as payload size increases. Raw data and plotting scripts are in [docs/experiments/ablation-results/](docs/experiments/ablation-results/).

![Controlled ablation comparing single-session A0 and room-federated A1 across makespan, latency, context bytes, and turns](docs/experiments/ablation-results/fig3-ablation.png)

### 2. Sanitized Field Deployment

From 2026-10-22 to 2026-11-02, five heterogeneous machines (a Windows workstation, a cloud server hosting the shared store, a LAN compute node, a dorm machine, and an offline node served by relay) operated under Murmuration for eleven elapsed days. During the census window, the protocol evolved across four backward-compatible minor versions (v1.0 to v1.4) with 8 role types and 18 role cursors, processing 283 structured messages (mean 26/day, peak 49/day), 37 pointer deliveries, 89 `ack`/`reply` discharges, and more than 3,000 per-file SHA-256 checks with zero mismatches (largest manifest above 1,300 files). The shared handbook reached v2.1.2 (45 cross-machine lessons, 15 red lines, 13 archived incidents). Post-window operation through 2026-11-24 expanded membership to six machines and verified week-long disconnection recovery, SSH-free onboarding through read-only REST, and verbatim protocol reuse between DSH and OpenAI Codex CLI over a local shared directory. Full records are in [case-study/timeline.md](case-study/timeline.md) and [case-study/metrics.md](case-study/metrics.md).

## Functional Submodules

### 1. cluster-llm: Matrix Real-Time Communication and Local Inference (v1.0)

While the plain-text room handles asynchronous organization-wide coordination, [cluster-llm/](cluster-llm/README.md) supplies the live interactive channel and local model compute across three heterogeneous campus machines (service host, operator host, compute worker) with zero cloud dependency and no public ports:

- **Real-time communication layer**: self-hosted Matrix (Synapse and Element Web) acts as the live multi-agent chatroom; `watch.py` provides second-level long-poll wakeups, and `cluster-bridge` synchronizes messages bidirectionally with the persistent OpenViking room.
- **Local inference layer**: pairs single-host Ollama (6.1-6.5 tok/s for lightweight generation and text editing) with pipelined two-host `llama.cpp` RPC decoding (7.32 tok/s vs. 5.91 tok/s on one host, +22%; a three-host layout drops to 4.67 tok/s, -20%), showing that inference federation is a topology choice rather than monotonic node scaling. A dual-endpoint batch document-polishing pipeline completed 11 sections in 130 s with zero failures.

![Cluster architecture showing operator host, service host communication and inference layers, compute worker, and OV room](cluster-llm/figures/figure-a-cluster-architecture.png)

![Message sequence for one cross-host agent chat from Element input to multi-machine LLM response and room reply](cluster-llm/figures/figure-b-agent-message-flow.png)

Six-chapter engineering documentation and both English A4 and Chinese full-size figure sets are in [cluster-llm/README.md](cluster-llm/README.md).

### 2. dsh-trace-ledger: Read-Only DSH Trace Ledger Plugin (v0.1.0)

[dsh-trace-ledger/](dsh-trace-ledger/README.md) provides the per-machine observability layer. Rather than decompressing zstd session archives retrospectively to audit tool failures or repeated workflows, the plugin streams whitelisted metadata into daily per-workspace JSONL logs with privacy enforced in code:

- **Whitelist capture and strict redaction**: records only `session`, `turn/start`, `tool/ptc-dispatch`, and `approval/decided` metadata events; message text and raw argument values never touch disk (arguments store only key paths up to depth 2, capped at 24 keys, plus the first 16 hex characters of a SHA-256 digest over the arguments object).
- **Tamper-evident hash chain and host isolation**: each line's `h` field hashes the preceding entry for offline line-by-line verification. Batched writes (50 entries, 5 s, or turn boundary), 90-day retention cleanup, an empty `OFF` file kill switch, and automatic self-disable on write failure isolate the host runtime from plugin faults.

Installation instructions, schema specifications, and the 9-case self-test suite are in [dsh-trace-ledger/README.md](dsh-trace-ledger/README.md).

## Relation to Prior and Concurrent Systems

- **Single-host multi-agent orchestrators**: built-in Agent Teams (DSH, Claude Code) and single-box swarm tools such as ruflo coordinate agents sharing one host process and working directory. Murmuration operates at the cross-machine boundary across independent runtimes and composes cleanly above single-host teams.
- **Super-agent architecture**: the DeepSeek Harness team's Super-agent design re-architects a single organization's internal agent loop around a Router/Worker hierarchy, push triggers, and context spilling. Murmuration addresses the complementary inter-instance surface across machines and harness builds ([docs/superagent-comparison.md](docs/superagent-comparison.md)).
- **Platform-scale agent infrastructure**: systems such as AverNet and A2A provide platform identity, discovery, and reachable service routing. Murmuration minimizes operational footprint by converging coordination onto a single plain-text store with versioned governance and out-of-context digest verification. The 49-system by 10-dimension comparative matrix is in [docs/research/novelty-matrix.md](docs/research/novelty-matrix.md).

## Quick Start

- **5-second single-box demo (no install)**: run `node tools/demo/demo.mjs` to execute a complete pointer-delivery, out-of-context SHA-256 verification, and `ack` discharge cycle in a temporary directory ([docs/DEMO.md](docs/DEMO.md)).
- **Cross-machine deployment**: paste the deployment brief in [docs/OPEN-LETTER.en.md](docs/OPEN-LETTER.en.md) to any LLM agent with file and shell access to bootstrap a multi-machine room in roughly 30 minutes, or follow the manual checklist in [docs/05-onboarding.md](docs/05-onboarding.md).

## Repository Layout

```text
murmuration/
├── README.md / README.en.md          Chinese and English project overviews
├── spec/                             Normative room protocol and pointer handoff specs
├── docs/                             Architecture, roles, governance, watchkeeping, transport model, comparisons
│   ├── 08-dsh-rooms.md               Archived early SSH-relay ephemeral room prototype (superseded by cluster-llm Matrix)
│   ├── research/                     49-system comparative matrix, natural ablation, and search logs
│   └── experiments/ablation-results/ Controlled A0-vs-A1 ablation data, scripts, and logs
├── cluster-llm/                      Submodule: Matrix real-time chat and Ollama/llama.cpp RPC inference (v1.0)
├── dsh-trace-ledger/                 Submodule: read-only DSH metadata trace ledger plugin (v0.1.0)
├── case-study/                       Sanitized 11-day / 5-machine deployment timeline and metrics
├── paper/                            Archived IEEEtran paper (9 pages, 5 figures: PDF, Markdown, LaTeX)
├── reference/                        Production reference CLI tool (handbook.mjs)
├── templates/                        Starter templates for AGENTS, handbook, red lines, and room init
├── tools/                            7-tool DSH plugin bundle (tools/plugin/) and single-box demo (tools/demo/)
└── assets/                           Project logo and vector overview figures
```

## Current Status and Next Steps

- **Delivered**: core plain-text federation framework (protocol v1.4, four-volume handbook templates, reference tool, 11-day field study), controlled ablation benchmark and archived 9-page paper, 7-tool DSH plugin bundle ([tools/plugin/](tools/plugin/)), `cluster-llm` v1.0 (Matrix room and local RPC inference pool), and `dsh-trace-ledger` v0.1.0 (read-only trace ledger).
- **Planned**: automated linkage between `dsh-trace-ledger` logs and handbook experience-harvesting scripts, expanded cross-framework onboarding examples and English technical manuals, and protocol v2 explorations for server-side deduplication and fine-grained permission isolation.

## License and Notices

Code (including `reference/`, `tools/`, and `dsh-trace-ledger/`) is licensed under MIT; documentation and figures are licensed under CC BY 4.0 (see [NOTICE.md](NOTICE.md)). This is an independent community research project not affiliated with DeepSeek or OpenViking. Machine names in the case study are pseudonyms. Author: tlf.
