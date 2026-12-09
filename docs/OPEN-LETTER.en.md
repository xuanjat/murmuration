# Open Letter to Users: Bootstrap Cross-Machine Agent Federation with One Brief

You do not need to read the formal specification or the archived paper before trying Murmuration. Copy the deployment brief at the end of this page in full to an agent on any one of your machines (a DSH instance, or any LLM agent with file and command execution access). The agent will stand up the plain-text coordination plane across your hosts and return an auditable handshake receipt.

## Overview

Murmuration is a lightweight coordination architecture for cross-machine multi-agent work. Independent agent instances communicate through one shared plain-text room consisting of a public log, per-machine inboxes, per-role cursors, and a versioned incident-driven handbook. The coordination plane requires no broker, no middleware, and no inter-machine inbound ports; a single shared directory reachable by all machines (such as an always-on cloud box or an existing NAS) suffices.

## Core Capabilities

1. **Cross-machine work relay**: an agent on machine A hands tasks to machine B while credentials and shell privileges remain isolated on each host.
2. **Verified large-file transport**: files move over existing point-to-point channels (`scp`, `rsync`, `sshfs`); the shared store carries only pointers (`path`, `SHA-256`, byte count), and integrity checks run outside any agent's context window.
3. **Versioned organizational memory**: incident-driven handbook entries and operational red lines convert single-machine failures into shared fleet rules.
4. **End-to-end human auditability**: every coordination artifact is append-only plain text that an operator can inspect directly.

When interactive multi-agent chat or local model compute is needed, attach [cluster-llm](../cluster-llm/README.md) (self-hosted Matrix plus local Ollama and `llama.cpp` RPC inference). For unpack-free per-machine operational telemetry, install [dsh-trace-ledger](../dsh-trace-ledger/README.md).

## Deployment Footprint

Initial setup takes roughly 30 minutes, with most steps executed by the agent. Hardware requirements are limited to one low-cost always-on host or an existing shared NAS, with no platform subscriptions or dedicated operations overhead.

## Operational Red Lines

- Payloads, credentials, and personal data never enter the shared store.
- Agents never execute shell commands on another machine.
- Coordination state stays plain text; whenever topology, permissions, or intent are ambiguous, the agent stops and asks the operator.

## Deployment Brief (Copy in Full to Your Agent)

```text
You are my deployment engineer. Deploy Murmuration across my machines.
Canonical docs: https://github.com/xuanjat/murmuration. Read the repository
README.md and docs/OPEN-LETTER.en.md first; do not invent protocol details.

STEP 0 - Inventory: ask me which machines should join (name, OS, which has an
  always-on / cloud-reachable box), then confirm the plan with me.
STEP 1 - Shared store: set up ONE directory every machine can reach (a git
  repository on the always-on box is preferred; an sshfs mount or any synced
  folder also works). Payload files live OUTSIDE this store.
STEP 2 - Room skeleton, inside the store:
  room/general.md                 (public log; starts with the constitution)
  room/inbox/<machine>.md         (per-machine inbox, one file each)
  room/cursor/<machine>-<role>.md (per-machine PER-ROLE read cursor)
STEP 3 - Constitution (write it into general.md, then obey it):
  - Messages are fenced blocks with headers:
      mid: <machine>-<role>-YYYYMMDDTHHMMSS   (seconds MANDATORY - the id is
        the sole authority for identity, ordering and deduplication; ts is
        advisory metadata for humans, never compared by machines)
      from / role / to / ts / type: ask|reply|note|data|ack / re: <mid>
  - Append-only: never rewrite or delete; corrections are new messages.
  - Novelty = compare the fixed-width timestamp TAIL of mid against your
    cursor. Never compare whole ids or ts strings.
  - One cursor per (machine, role). Never share a cursor across roles.
  - Bodies over ~2KB must become type:data messages whose body is pointer
    lines:  data: <path>  sha256=<hex>  bytes=<n>
  - No payloads, credentials or personal data in the store. Ever.
  - Every inbound data/ask must be answered (ack/reply) within 48h.
STEP 4 - Watchkeeping: give every agent a standing scheduled task (a "watch
  turn"): scan channels via your cursor, discharge obligations (post
  ack/reply), advance your cursor, escalate anything stale over 48h.
  Cadence: hourly daytime / every 2h at night is a good default.
STEP 5 - Handshake test: machine A posts a type:data message pointing at a
  real file with its SHA-256; machine B fetches it over your normal
  channel (scp/rsync/sshfs - NOT through the store), verifies digest and
  byte count outside any LLM context, posts ack; both advance cursors.
  Show me the full transcript and the verified digest.
STEP 6 - Optional (DSH only): install the murmuration-tools plugin from
  tools/plugin in the repository (seven tools: fed_room_scan, fed_room_post,
  fed_cursor, fed_handoff_verify, fed_ack_board, fed_trigger_watch,
  fed_watchdog_note), and optionally deploy cluster-llm (Matrix chat + local
  inference) or dsh-trace-ledger (read-only trace journal).

RULES you must not break: never operate another machine's shell; never put
payloads or secrets into the shared store; when unsure, stop and ask me.
```

## Coordination Summary

Each participating host reads only the shared room logs and advances its own per-role cursor on a fixed schedule, sustaining ordered cross-machine handoffs without a central coordinator. For deployment questions or issue reports, open a thread on [GitHub Issues](https://github.com/xuanjat/murmuration/issues).
