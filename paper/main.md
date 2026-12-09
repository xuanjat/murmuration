# Murmuration: Federating LLM Agents Across Machines with Nothing but Text

**Authors:** Lifeng Tian (corresponding author, xuanjat77@gmail.com) and Chengxu Han (chengxuhan0313@163.com).
**Discussion:** Questions and comments via GitHub Issues on this repository.
**Status:** Archived research manuscript (IEEEtran journal layout, 9 pages, 5 figures, 1 table, 31 references).
**License:** CC BY 4.0, consistent with the repository NOTICE.

---

## Abstract

Personal LLM-agent harnesses now run concurrently across heterogeneous machines (workstations, cloud servers, LAN nodes, and offline hosts), yet each instance remains isolated: sessions, files, and operational lessons do not cross machine boundaries, while granting one agent direct shell access to another host violates basic security boundaries. We present **Murmuration**, a method framework that federates independent agent instances through a single shared plain-text context database without adding a broker or messaging middleware. Its core is a **semantic-level transport model**: messages carry only speech-act headers (five performatives), wire-level identities, and monotonic timestamps, while payloads exceeding a small threshold travel as content-addressed pointers (`path`, `SHA-256`, byte count) verified outside every agent's context window. From a formal message calculus we derive three cost properties: per-delivery context cost scales with the pointer list rather than payload bytes and collapses to constant header cost when the manifest travels as a file; novelty detection takes $O(1)$ fixed-width timestamp comparisons per channel; and $k$-hop relay incurs zero repeated payload context cost because pointer forwarding and digest verification are idempotent. Around this transport we specify an organizational governance layer consisting of a versioned incident-driven handbook with operational red lines, role-scoped acknowledgment obligations, and time-triggered watchkeeping for turn-based agents. We evaluate Murmuration through three empirical studies. First, an eleven-day sanitized field deployment across five heterogeneous machines (protocol v1.0 to v1.4, eight role types, 45 cross-machine lessons, 13 archived incidents) processed 283 structured messages (mean 26/day, peak 49/day), 37 pointer deliveries, 89 acknowledgment discharges, and more than 3,000 per-file SHA-256 checks with zero mismatches (largest manifest above 1,300 files). Second, a same-window Latin-square controlled ablation (three rounds of six abstracted tasks, 36 total runs) cut makespan by 34% (215.0 s to 141.7 s, 1.52x speedup) with three-times-lower round variance and 18/18 first-pass verification parity, while isolating the small-payload fixed-pointer baseline (+1.3 turns and +57% context bytes at ~2 KB seeds). Third, a three-machine local inference deployment confirms that the same no-broker design extends to model serving: two-host pipelined decoding reaches 7.3 tok/s versus 5.9 tok/s on one host (+22%), whereas adding a third host drops throughput to 4.7 tok/s (-20%), showing that inference federation depends on topology choice rather than monotonic node count. Across a 49-system comparative review, no public scheme combines heterogeneous cross-machine instances, a shared plain-text context store as sole coordination substrate, incident-driven handbook governance, out-of-context pointer verification, turn-driven watchkeeping, and live deployment evidence.

**Keywords:** multi-agent systems, LLM agents, agent communication, semantic communication, content addressing, coordination artifacts, organizational governance, local inference, field deployment.

---

## 1. Introduction

An individual researcher or small team routinely operates multiple LLM-agent instances [1] across a laptop, a cloud server, a LAN compute box, and an air-gapped machine. Each instance is turn-based (it executes a turn, returns, and awaits re-invocation), context-bounded (its working memory is a token window that incurs billing cost and degrades with length), and host-privileged (it holds credentials and shell access on exactly one machine). Three operational bottlenecks follow.

1. **Knowledge silos.** Lessons learned on host A (a command pitfall, a configuration hazard, or an incident root cause) stay invisible to host B unless copied manually.
2. **Context scarcity as the binding channel.** When agents collaborate, the scarce channel is the context window rather than network bandwidth [2,3,4]. Every byte inserted into a prompt consumes token budget and competes with task reasoning.
3. **Cross-host trust boundaries.** Allowing agent A to open an SSH shell on host B merges host trust domains and violates the operational rule that no agent executes commands on another machine's behalf.

Prior systems target either single-host multi-agent orchestration (built-in agent teams, swarm runners, conversation frameworks) [5,6,7,8,9] or organization-scale platform infrastructure and service-endpoint protocols (identity, discovery, and container orchestration) [10,11]. Personal and small-team deployments face a different operating envelope: heterogeneous hosts behind NAT or offline links, zero open inter-machine ports, no broker cluster or platform operations budget, and a requirement that a human operator audit all coordination state directly in plain text.

**Positioning across harness builds.** Murmuration enables multi-agent collaboration and work relay across machine architectures and builds of the DeepSeek Harness (DSH) family [9], achieving structured cross-host coordination at near-zero marginal infrastructure cost. Concurrently, the DeepSeek Harness team's Super-agent exploration [12] identifies the same human attention bottleneck (an operator sustains only 3-5 active sessions) and addresses it inside one organization's stack through a Router/Worker hierarchy, event triggers with thread subscription, Inline & Spill and Chain-of-Recall context mechanics, speculative execution, and a Watchdog loop, while flagging cross-instance agent-to-agent (A2A [10]) communication and cross-session human collaboration as open problems. Murmuration addresses that complementary boundary from the outside: rather than modifying one agent's internal loop, it federates already-deployed independent instances across machines and harness builds using plain-text coordination artifacts while payload bytes travel over pre-existing point-to-point channels.

**Contributions.**
(i) A coordination framework that federates heterogeneous, independent LLM-agent instances over one shared plain-text context store with zero added broker or middleware (§3).
(ii) A semantic-level transport model with a formal message calculus and three cost propositions (§4), grounded in speech-act communication, tuple spaces, offset-based logs, content addressing, and provenance standards.
(iii) An organizational governance layer combining a versioned incident-driven handbook, monotonic red lines, role-scoped acknowledgment obligations, and time-triggered watchkeeping for turn-based agents (§5).
(iv) Empirical evidence spanning an eleven-day five-machine field study, a 36-run Latin-square controlled ablation, a three-machine local inference topology benchmark, and a 49-system by 10-dimension comparative assessment (§6, §7).

## 2. Setting and Constraints

**Agents.** Each participating node runs a turn-based LLM-agent harness. All five nodes in the primary field window run DeepSeek Harness (DSH) builds [9], while the protocol itself requires only UTF-8 file I/O and is independent of harness internals (verified post-window with OpenAI Codex CLI). Because turn-based agents cannot hold open listening sockets between turns, liveness relies on scheduled re-invocation.

**Substrate.** All nodes access one shared context store through an available path: an outbound SSH tunnel, a local or SSHFS mount, or a human/peer relay for offline hosts. The store carries UTF-8 text exclusively; binary and large files remain in pre-existing file channels and enter the store only as pointers.

**Threat and audit model.** Hosts expose zero inter-machine inbound ports, and no agent runs shell commands on another host. All active coordination logs (the public channel, machine inboxes, and role cursors) are append-only plain text readable end to end by a human operator, whereas read-only governance documents update by version-numbered replacement. Delivery integrity relies on SHA-256 digests verified outside agent contexts as a corruption check under a shared administrative trust root (§8). Credentials never enter the shared store.

**Heterogeneity.** Participating nodes differ in operating system, model backend, network reachability, and uptime. The sole onboarding interface is reading and writing UTF-8 text.

## 3. The Room: Coordination Artifact as Transport

Federation coordination state resides in a *room*, a directory of append-only Markdown logs:

- `general.md`: public channel;
- `inbox/<machine>.md`: per-machine inbound log;
- `cursor/<machine>-<role>.md`: per-role consumption offset;
- role and governance texts stored in companion read-only directories.

Each **message** is a fenced block containing a YAML-style header and a concise body:

```text
---
mid: <machine>-<role>-<YYYYMMDDTHHMMSS>
from: <machine>
role: <role>
to: <machine> | general
ts: <ISO-8601>
type: ask | reply | note | data | ack
re: <mid>            # mandatory for reply and ack
---
<body, or pointer lines for type=data>
```

**Field authority.** The identifier `mid` is the sole authority for identity, ordering, and deduplication. The human-readable `ts` header serves as audit metadata and is never compared by consumers. The uniqueness scope of `mid` is `(producer, second)`: two messages minted by one `(machine, role)` within the same second would share an identifier.

Six design rules govern room operation; R1, R2, R3, and R5 directly patch recorded field incidents, while R4 and R6 encode core design constraints (§6):

- **R1 (append-only).** Logs are never edited or truncated; corrections arrive as new messages citing the original `mid`.
- **R2 (seconds-granular ids).** `mid` embeds a fixed-width timestamp to the second; omitting seconds caused collisions when two roles on one host posted within the same minute.
- **R3 (tail-timestamp novelty).** Consumers determine novelty by comparing only the fixed-width timestamp suffix of `mid`. Lexicographic comparison over full ids misorders messages across machine-name prefixes.
- **R4 (payload threshold).** Bodies exceeding 2 KB become `data` messages containing pointer lines `data: <path>  sha256=<hex>  bytes=<n>`.
- **R5 (one cursor per role).** Cursors are isolated per `(machine, role)` pair. Sharing one cursor across roles on a multi-role machine lost messages. A role's single cursor governs all channels it scans in a fixed order.
- **R6 (no secrets).** Tokens, keys, passwords, and personal data never enter the shared store.

![**Figure 1.** Murmuration overview. (a) Heterogeneous nodes coordinate through one shared plain-text store (public log, per-machine inboxes, per-role cursors) under a versioned governance handbook and time-triggered watchkeeping, while payloads remain outside the store and travel over pre-existing point-to-point channels. (b) Pointer-delivery lifecycle: manifests and digests travel as compact text inside the context budget, while files move out-of-band and are verified in the shell.](figures/fig1-overview.pdf)

**Figure 2** traces one live cross-host message turn under these rules: an operator message lands in the room, `watch.py` wakes the addressed agent, the local or RPC-pipelined LLM generates a reply returned as `@agent-bot`, and the bridge synchronizes the message with the persistent room.

![**Figure 2.** Message sequence for one cross-host turn. An operator posts into the self-hosted Matrix room; `watch.py` detects the event and wakes the addressee agent (Nuomi); that agent invokes its local Ollama model or the two-host `llama-server` RPC pipeline and replies as `@agent-bot`; the bridge mirrors events to the persistent OpenViking room for another host agent (Tangyuan); and the monitor (Mixian) observes the channel. Steps 1-8 trace the end-to-end plain-text flow.](figures/figure-b-agent-message-flow.png)

## 4. Semantic-Level Transport Model

### 4.1 Message Calculus

**Definition 1 (semantic message).** A message is a triple $d = (a, p, r)$. The act header $a$ comprises a performative $\pi \in \{\text{ask}, \text{reply}, \text{note}, \text{data}, \text{ack}\}$, an identifier $\mathit{mid}$ unique per `(producer, second)`, a wire identity $(m_{\text{from}}, \rho_{\text{from}}, m_{\text{to}})$ where target role resolves at delivery from the addressed inbox, a producer wall-clock timestamp $t$ with bounded NTP-grade skew, and an optional referent $re$. The field $p$ is an optional content-addressed pointer $(\text{path}, h, n)$ with $h = \text{SHA-256}$ and byte count $n$, and $r$ is an optional inline residue satisfying $|r| \le B$ (deployment value $B = 2$ KB).

**Definition 2 (channel).** A channel $C$ is an append-only sequence $d_1, d_2, \dots$; its semantic projection retains headers and pointers while omitting external payloads.

**Definition 3 (cursor).** For consumer $(m, \rho)$, cursor $\kappa(m, \rho)$ records the identifier and embedded fixed-width timestamp of its latest consumed message. Novelty uses R3's suffix comparison against that timestamp. One file per `(machine, role)` is compared across all channels the role scans in a fixed order, remaining well-defined under partial replication for offline nodes.

**Definition 4 (delivery manifest).** Delivering a payload set $P = \{f_1, \dots, f_k\}$ produces one `data` message listing pointers $(\text{path}_i, h_i, n_i)$. Acceptance requires out-of-context verification $\text{SHA-256}(f_i) = h_i \land |f_i| = n_i$ for every $i$, followed by posting an `ack`.

**Definition 5 (watch schedule).** A schedule $W: \text{time} \to \{\text{invoke}, \text{skip}\}$ re-invokes each role periodically (1 h daytime, 2 h night in deployment), providing time-triggered liveness for non-blocking turn-based agents.

### 4.2 Cost Model

Let $H$ denote header-plus-pointer byte length (hundreds of bytes) and $|P|$ denote total payload bytes.

**Proposition 1 (context cost).** Assume manifests are generated and digest-verified entirely outside LLM context, with only compact summary lines entering context (the *manifest assumption* realized by the deployment scripts). Then sender and receiver context cost for delivering $k$ files is $O(k \cdot H)$, independent of $|P|$. When the manifest itself exceeds threshold $B$, it travels as a file referenced by a single pointer, restoring constant $O(H)$ context cost at any $k$.
*Proof sketch.* By R4, payload bytes never enter context; only $a$, $p$, and verifier summary lines do. Applying R4 recursively to an oversized manifest yields the constant-$O(H)$ bound. $\blacksquare$

**Proposition 2 ($O(1)$ novelty).** Given cursor $\kappa$, and assuming distinct messages from one producer do not share the same second (§8), determining whether a channel holds unseen messages requires one fixed-width suffix comparison per scanned channel rather than scanning message bodies.
*Proof sketch.* Under per-second uniqueness, the R3 suffix defines a total order key independent of body length. $\blacksquare$

**Proposition 3 (relay idempotence).** Forwarding a pointer across $k$ hops charges $O(H)$ context per hop and zero repeated payload context beyond initial posting: the pointer names the same content at every hop and end-to-end verification reduces to digest equality.
*Proof sketch.* Content addressing decouples $p$ from location; collision resistance of SHA-256 binds pointer identity to content across hops. $\blacksquare$

These mechanisms align directly with the Multi-Agent System Failure Taxonomy (MAST) [13]: five performatives with mandatory referents constrain specification ambiguity; explicit `ack` obligations counter inter-agent misalignment (§5); append-only logging exposes silent failures; and Proposition 1 bounds context overflow. Every room and operational rule traces back to a recorded deployment incident or onboarding failure (§5, §6).

### 4.3 Lineage

Murmuration draws performatives from speech-act theory [14], KQML [15], and FIPA-ACL [16]; shared coordination artifacts from Linda and blackboards [17,18]; consumer-offset logs from publish/subscribe and Kafka [19,20]; content-addressed pointers and provenance from Merkle trees, IPFS, and W3C PROV [21,22,23]; periodic activation from time-triggered real-time architecture [24]; intent-over-bits framing from goal-oriented semantic communication [25,26]; and indirect coordination from stigmergy and coordination theory [27,28]. Classical agent communication languages assume receiving content is inexpensive and transmit payloads inline. Murmuration inverts that cost assumption for context-bounded LLM receivers by replacing inline payloads with out-of-context content-addressed pointers capped by R4, and reduces the universal interoperability waist to plain UTF-8 files.

## 5. Organizational Governance

Transport without governance degrades over time as roles blur and lessons vanish across sessions. Drawing on electronic institutions and multi-agent organizational models [29,30], Murmuration specifies four operational instruments.

**Roles.** Named roles per machine (`diplomat`, `mechanic`, `editor`, `coordinator`, and task roles) allow multi-role hosts with independent accountability. Every message header records the posting role.

**Versioned incident-driven handbook.** Cross-machine lessons reside in a versioned, editor-maintained handbook with monotonically numbered entries and an index. Operational prohibitions (*red lines*) are never renumbered and are strictly incident-driven: each of the 13 archived incidents from the deployment record produced at least one operational rule (for example, a concurrent session-registry overwrite produced the rule against modifying live runtime registries, and a tunnel drop produced automated watchdog checks).

**Acknowledgment obligations.** Following commitment-based MAS semantics [31], every `data` or `ask` creates an obligation on the addressee discharged only by an explicit `ack` or `reply` citing its `mid`. A derived **ack board** (inbound obligations open; outbound messages awaiting discharge) is computable purely from the logs and guides every watch turn.

**Time-triggered watchkeeping.** Because turn-based agents remain inert between invocations (Definition 5), liveness is governed by a day/night watch schedule executing a fixed checklist: scan cursors, discharge obligations, update the board, and escalate items open beyond 48 hours.

**Recovery.** All coordination state rebuilds deterministically from the append-only logs. A lost cursor recovers via one linear channel scan; any resulting duplicate delivery is benign because `ack` discharge is idempotent per referent. A restarted watcher with a missing cursor adopts the channel tail only after appending a visible `note` announcing the reset so the operator can inspect state continuity.

## 6. Empirical Evaluation

### 6.1 Sanitized Eleven-Day Field Study

Five heterogeneous machines (a Windows workstation, a cloud Linux server hosting the shared store, a LAN node, a dorm node, and an offline host served by a relay courier) operated under Murmuration for eleven elapsed days (2026-10-22 to 2026-11-02; twelve calendar days inclusive). Machine names are pseudonyms, and all paths, identifiers, and task contents are sanitized.

- **Protocol evolution:** Four backward-compatible minor versions (v1.0 to v1.4) within eleven days, each addressing a recorded operational incident or onboarding bottleneck.
- **Organization:** Eight role types across multi-role hosts; one editor-in-chief maintained the four-volume shared handbook to v2.1.2 (45 cross-machine lessons, 15 red lines, 13 archived incidents).
- **Verified deliveries:** Multi-thousand-file packages moved as pointer manifests with shell-side SHA-256 and byte verification, recording more than 3,000 per-file checks at byte equality and zero mismatches (largest single manifest exceeding 1,300 files).
- **Traffic volume:** 283 structured messages across one public channel, five machine inboxes, and 18 role cursors (mean 26/day over active days, peak 49/day): 37 `data` deliveries, 29 `ask`s, 89 `ack`/`reply` discharges, 120 status notes, and 8 governance posts.
- **Liveness and failure pedagogy:** Watch cadence converged to 1 h daytime / 2 h night (31 night-watch turns in 00:00-07:00), paired with a 48-hour escalation rule and weekly digest. Room rules R2, R3, and R5 each eliminated a recorded message-loss or misordering failure; a fence-parsing guard added post-window (2026-11-08) resolved a local smoke-test regression before reaching production.

**Natural ablation.** Because every rule patches a recorded failure, deployment history forms a before/after counterfactual record: within the window, incident-derived room rules (R2, R3, R5) showed zero recurrence after adoption, and no archived operational incident recurred after its corresponding host-layer red line took effect. Full counterfactual tables ship in `docs/research/natural-ablation.md`.

![**Figure 3.** Field-study dashboard over the eleven-day census window (five machines, 2026-10-22 to 2026-11-02). (a) Daily structured-message volume by performative class ($n = 283$, mean 26/day over active days, peak 49 on Oct 30). (b) Speech-act mix: 37 data deliveries, 29 asks, 89 ack/reply discharges, 120 notes, and 8 governance posts. (c) Producers by machine (offline fifth host served by relay). (d) Message block sizes ($n = 265$ parsed blocks, log scale), keeping coordination acts at hundred-byte scale while payloads stay out-of-band. (e) Arrival-hour distribution showing 31 turns during the 00:00-07:00 night watch. (f) Ten-dimension coverage against the five closest public systems.](figures/fig2-field-dashboard.pdf)

### 6.2 Controlled Ablation (2026-11-09)

To isolate the coordination substrate from model or task variance, we executed a same-window Latin-square ablation (R1 A0 first, R2 A1 first, R3 A0 first) over six abstracted tasks across three rounds (36 total runs) using the same model and harness: single-session execution (A0) versus a two-agent federation over the room protocol (A1). All 36 runs completed with zero human interventions, zero runner fallbacks, and 18/18 first-pass verification parity per arm.

A1 reduced per-round makespan by 34% (215.0 s to 141.7 s, 1.52x speedup), finishing faster in every round while cutting round-to-round spread by more than 3x (15 s vs. 119 s). On per-task context reads, A1 reduced raw payload reads (986 B vs. 1,219 B) while incurring 1,439 B/task of fixed room-pointer metadata reads (total 2,992 B vs. 1,908 B) and +1.3 turns per round. Because benchmark seeds were ~2 KB, this result directly exposes the small-payload fixed-header floor predicted by Proposition 1, whose share decreases monotonically as payload size grows. Per-round metrics and scripts are archived in `docs/experiments/ablation-results/`.

![**Figure 4.** Controlled ablation comparing single-session A0 and room-federated A1 (same-window Latin square, $n = 3$; zero interventions, 18/18 first-pass parity). (a) E1 makespan per round: A1 finishes faster in every round (means 141.7 s vs. 215.0 s, 1.52x / 34% faster, >3x lower spread). (b) E2 per-task latency (mean of $n = 3$; A1 includes room-ack queueing). (c) E3 context bytes per task by class, isolating the 1,439 B/task fixed pointer floor at ~2 KB seed scale. (d) E4 turns per round with room-message counts (+1.3 turns/round, 57 total room messages).](figures/fig3-ablation.pdf)

### 6.3 Second Deployment: Federating the Inference Layer (2026-12)

The coordination protocol specifies how agents collaborate without constraining where their models run. A follow-on three-machine campus deployment (`cluster-llm/`) extends the same zero-public-port principle to interactive chat and local model serving. Three hosts (a Windows operator node, an Ubuntu service host, and an Ubuntu compute worker) share a self-hosted Matrix room (Synapse and Element Web) bridged to the persistent OpenViking room, backed by two local quantized serving shapes: a single-host Ollama endpoint for lightweight edits and a pipelined two-host `llama-server` streaming tensor operations to `ggml-rpc-server` on the worker. Coordination remains plain text end to end; no host calls a cloud inference API or exposes public ports. Table 1 and Figure 5 summarize the benchmarked topologies.

| Topology | Decode (tok/s) | Prefill (tok/s) | Decode vs. One Host |
|---|---|---|---|
| One host (Ollama) | 5.91 / 5.92 | 31.0 | Baseline |
| Two hosts (+ RPC worker) | **7.32 / 7.16** | 21.7 | **+22%** |
| Three hosts | 4.67 / 4.84 | 7.6 | -20% |

*Table 1: Local quantized inference pool on one campus network (2026-12-03, two repetitions per topology on a fixed prompt battery). Two-host pipelining accelerates decoding by 22%, while adding a third host lowers throughput.*

![**Figure 5.** Three-host inference-layer deployment (`cluster-llm`). A Windows operator host (Element Web) posts into a self-hosted Matrix room (Synapse) mirrored to the OpenViking room via `cluster-bridge`, while consuming single-host Ollama and a pipelined two-host `llama-server` connected to a `ggml-rpc-server` worker over a static overlay subnet.](figures/figure-a-cluster-architecture.png)

Repeated sanity checks kept two-host decoding within 6.9-7.3 tok/s, and an operator consuming the endpoint through an SSH tunnel measured 6.72 tok/s, confirming that the speedup persists across host boundaries. Prefill throughput moves inversely (31.0, 21.7, and 7.6 tok/s), reflecting the communication trade-off between prompt ingestion and pipelined decoding. Inference federation is therefore a topology selection problem rather than a monotone scaling curve: two hosts optimize interactive decode latency, whereas a third host introduces net overhead on this interconnect.

Two machine-layer faults during this deployment followed the same incident-to-rule pattern established in Section 5. First, an unattended-upgrade reboot cascade terminated an unsupervised `llama-server`; moving the service into a systemd unit (`Restart=always`, `RestartSec=15`) achieved validated 15 s recovery under `kill -TERM`. Second, a campus DHCP lease rotation reassigned one host from `<old-campus-ip>` to `<new-campus-ip>` and broke a hard-coded endpoint, motivating room-level endpoint naming with call-time resolution. In both incidents, the coordination layer absorbed host-level failures into durable operational rules.

**Artifact availability.** Protocol specs, plugin tools, the 49-system comparative matrix, ablation data, and both production submodules (`cluster-llm/` and `dsh-trace-ledger/`) are published at `https://github.com/xuanjat/murmuration` under MIT (code) and CC BY 4.0 (documentation).

## 7. Comparative Assessment

We evaluated 49 public systems across 10 dimensions: (1) cross-machine topology, (2) coordination substrate, (3) organizational longevity, (4) role systems including multi-role hosts, (5) governance mechanisms, (6) delivery-integrity protocols, (7) watchkeeping/wake-up models, (8) human-in-the-loop boundaries, (9) privacy-boundary discipline, and (10) real operational evidence. The full matrix and source logs ship in `docs/research/`.

Closest architectural neighbors separate cleanly from Murmuration:

- **AverNet** [11] provides enterprise platform infrastructure for persistent multi-agent organizations (identity, discovery, routing, container orchestration, plus a DSH channel plugin since 2026-09). The contrast is architectural footprint and auditability: AverNet operates a dedicated coordination network and component-based permissions, whereas Murmuration requires only one append-only plain-text store, versioned incident-driven handbooks, and out-of-context SHA-256 pointer checks.
- **ruflo** (formerly `claude-flow`) [8], built-in single-host Agent Teams [9], and conversation orchestrators [5,6,7] coordinate agents inside a single host process or workspace. They compose beneath Murmuration's cross-machine federation layer.
- **Concurrent Super-agent architectures** [12] re-engineer one organization's internal agent loop around Router/Worker dispatch, push triggers, Inline & Spill context management, and a Watchdog loop. Murmuration leaves agent internals untouched and specifies the cross-instance organizational layer across machines and harness builds, directly addressing the inter-instance A2A and cross-session collaboration surfaces left open by single-stack designs.
- **Cross-machine service protocols** such as A2A [10] standardize task exchange across reachable HTTP endpoints but do not address offline hosts, turn-based watchkeeping, versioned incident handbooks, or out-of-context file verification.
- **Dimension-specific neighbors** cover isolated elements without combining them: Letta shared memory blocks and `mcp-agent-mail` operate on single hosts without delivery-integrity protocols; enterprise governance toolkits target retrospective policy compliance rather than receiver-side digest acceptance; cron batch runners lack persistent roles and `ack` boards; and multi-agent civilization studies such as Project Sid evaluate simulated worlds rather than production engineering workflows.

Across our November 2026 search, no public scheme combines heterogeneous cross-machine instances, a shared plain-text context store as sole coordination substrate, versioned incident-driven handbook governance, out-of-context SHA-256 pointer delivery, time-triggered watchkeeping, and live deployment plus controlled ablation evidence. Out-of-context delivery integrity (dimension 6) is the sharpest single gap among prior systems, while the end-to-end combination defines Murmuration's contribution.

## 8. Scope and Design Boundaries

Murmuration inherits the operational guarantees of append-only text files and shifts higher-level guarantees into protocol discipline.

- **Write serialization and trust root.** Network filesystems do not guarantee lock-free multi-writer ordering, so Murmuration serializes writes through per-machine inboxes, diplomat-mediated public posts, and per-role cursors. Because the store lacks server-side deduplication and per-user ACLs, SHA-256 digests verify corruption under a single mutually trusted administrative root rather than defending against adversarial writers with store write access. Similarly, plain-text message bodies enter peer contexts directly; procedural red lines and human readability bound prompt-steering risk, while formal data/instruction separation remains an open area across LLM federations.
- **Schedule-bounded liveness and clock assumptions.** Worst-case obligation latency equals the watch cadence plus the 48-hour escalation window. Scanning channels in a fixed order narrows cross-channel cursor-skip windows. Because `mid` timestamps resolve to one second, two messages from the same `(machine, role)` within one second share an identifier, and offline nodes without NTP synchronization can experience skew under R3 tail comparisons. Blank-line padding and tail read-backs prevent header-body gluing when storage backends strip trailing newlines.
- **Scaling and calibration.** Append-only logs without compaction grow linearly over time, and offline replica reconciliation follows cursor discipline rather than a formal CRDT merge protocol. Deployment parameters (2 KB threshold, 1 h/2 h cadences) should be recalibrated for different turn costs and payload profiles. Field metrics reflect one multi-machine organization over eleven days, and comparisons with concurrent Super-agent designs [12] are architectural rather than head-to-head because their published benchmarks run on synthetic scheduling loads.

## 9. Conclusion

Independent, heterogeneous LLM-agent instances can coordinate reliably across machine and network boundaries using nothing but plain text in the coordination plane. Semantic speech-act headers and content-addressed pointers decouple context-window cost from payload size, while a versioned incident-driven handbook, explicit `ack` obligations, and time-triggered watchkeeping sustain multi-day operation across turn-based hosts. Eleven days of five-machine deployment (including an offline node served by relay) processed 283 structured messages, 37 pointer deliveries, and more than 3,000 verified SHA-256 checks with zero mismatches. A same-window controlled ablation reduced makespan by 34% (1.52x) with over 3x lower variance at 18/18 verification parity, and a follow-on three-machine deployment extended the same zero-public-port design to local inference, accelerating two-host decoding by 22% (7.3 vs. 5.9 tok/s). Together with the published protocol specs, plugin bundle, and observability tooling, these artifacts provide an auditable foundation for personal and small-team agent federations.

## References

1. Guo, T., et al. (2024). Large language model based multi-agents: a survey of progress and challenges. *arXiv:2402.01680* (IJCAI 2024).
2. Zhang, Z., et al. (2024). A survey on the memory mechanism of large language model based agents. *arXiv:2404.13501*.
3. Liu, N. F., et al. (2024). Lost in the middle: how language models use long contexts. *TACL* (arXiv:2307.03172).
4. Chen, L., Zaharia, M., & Zou, J. (2023). FrugalGPT: how to use large language models while reducing cost and improving performance. *arXiv:2305.05176*.
5. Wu, Q., et al. (2023). AutoGen: enabling next-gen LLM applications via multi-agent conversation. *arXiv:2308.08155*.
6. Hong, S., et al. (2023). MetaGPT: meta programming for a multi-agent collaborative framework. *arXiv:2308.00352*.
7. Qian, C., et al. (2023). Communicative agents for software development. *arXiv:2307.07924*.
8. ruflo (formerly claude-flow) (2026). *Single-box agent swarm orchestration with hierarchical memory*. https://github.com/ruvnet/ruflo (repository, accessed 2026-11).
9. DeepSeek (2026). *DeepSeek Harness (DSH): a local-first LLM-agent harness with built-in single-host Agent Teams, and OpenViking, its shared context database*. npm package `@deepseek-ai/dsh`: https://www.npmjs.com/package/@deepseek-ai/dsh (accessed 2026-11).
10. Linux Foundation (2025). *Agent2Agent (A2A) protocol specification*.
11. inclusionAI (2026). *AverNet: infrastructure for persistent, organization-scale multi-agent systems*. https://github.com/inclusionAI/Avernet (repository documentation, accessed 2026-11).
12. DeepSeek Harness Team (2026). *Super-agent design exploration: toward more autonomous agent systems* (in Chinese) (architecture exploration article, 2026-11-01; prototype: `dsh-superagent-prototype`). Coverage: DoNews, https://www.donews.com/news/detail/1/6760986.html; PChome, https://article.pchome.net/news/16524.html (both 2026-11-01).
13. Cemri, M., et al. (2025). Why do multi-agent LLM systems fail? *arXiv:2503.13657* (NeurIPS 2025 Datasets & Benchmarks).
14. Searle, J. R. (1969). *Speech Acts: An Essay in the Philosophy of Language*. Cambridge University Press.
15. Finin, T., Fritzson, R., McKay, D., & McEntire, R. (1994). KQML as an agent communication language. In *Proceedings of CIKM '94*. ACM.
16. FIPA (2002). *FIPA Communicative Act Library Specification*, document no. SC00037F. Foundation for Intelligent Physical Agents. http://www.fipa.org/specs/fipa00037/.
17. Gelernter, D. (1985). Generative communication in Linda. *ACM TOPLAS*, 7(1).
18. Nii, H. P. (1986). Blackboard systems. *AI Magazine*, 7(2).
19. Eugster, P. Th., Felber, P. A., Guerraoui, R., & Kermarrec, A.-M. (2003). The many faces of publish/subscribe. *ACM Computing Surveys*, 35(2).
20. Kreps, J., Narkhede, N., & Rao, J. (2011). Kafka: a distributed messaging system for log processing. *NetDB '11*.
21. Merkle, R. C. (1980). Protocols for public key cryptosystems. *IEEE Symposium on Security and Privacy*.
22. Benet, J. (2014). IPFS: content addressed, versioned, P2P file system. *arXiv:1407.3561*.
23. Moreau, L., et al. (2013). *PROV-Overview: An Overview of the PROV Family of Documents*. W3C.
24. Kopetz, H. (1991). Event-triggered versus time-triggered real-time systems. In *Operating Systems of the 90s and Beyond* (Dagstuhl Seminar), LNCS 563. Springer.
25. Shannon, C. E., & Weaver, W. (1949). *The Mathematical Theory of Communication*. University of Illinois Press.
26. Luo, J., Delfani, E., Salimnejad, M., & Pappas, N. (2025). From information freshness to semantics of information and goal-oriented communications. *arXiv:2512.12758*.
27. Theraulaz, G., & Bonabeau, E. (1999). A brief history of stigmergy. *Artificial Life*, 5(2).
28. Malone, T. W., & Crowston, K. (1994). The interdisciplinary study of coordination. *ACM Computing Surveys*, 26(1).
29. Esteva, M., Rodríguez-Aguilar, J. A., Sierra, C., García, P., & Arcos, J. L. (2001). On the formal specification of electronic institutions. *AMEC III*, Springer.
30. Hübner, J. F., Sichman, J. S., & Boissier, O. (2007). Moise+: towards a structural, functional, and deontic model for multi-agent organizations. *International Journal of Agent-Oriented Software Engineering*, 1(3/4).
31. Singh, M. P. (1999). An ontology for commitments in multiagent systems. *Artificial Intelligence and Law*, 7(1).
