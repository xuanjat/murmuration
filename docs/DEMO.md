# Single-Box Demo (Zero Install, ~5 Seconds)

```bash
node tools/demo/demo.mjs
```

This script requires only Node.js >= 18, writes strictly inside a temporary directory, and needs no DSH installation. It initializes a minimal two-role room (`lark/diplomat` as producer and `finch/diplomat` as consumer) alongside a one-line stub of the tool-definition API, then executes one full pointer-delivery cycle:

| Step | Action | Protocol Rule Exercised |
|---|---|---|
| 1 | `lark` writes a payload file to local disk | Payloads stay outside the shared store |
| 2 | `lark` appends a `data` message containing only a pointer manifest | Room carries pointers rather than payload bytes |
| 3 | `finch` runs a watch turn, compares the `mid` timestamp suffix against its cursor, and flags one candidate | One cursor per `(machine, role)`; novelty uses tail comparison |
| 4 | `finch` reads the payload over its local data channel (same disk in this demo) | Data plane reuses existing transport |
| 5 | `finch` verifies the SHA-256 digest and byte count outside the LLM context | Consumer-side corruption check |
| 6 | `finch` appends an `ack`; both obligation boards return to zero and cursors advance | Referent-bound `ack` within 48 h |

Reference transcript (2026-11-09 run):

```text
[2] lark posts data message lark-diplomat-20261109T100941 (pointer only)
[3] finch watch turn: trigger candidates=1 reasons=[["to-me"]]
[5] finch verifies: {"verified":1,"mismatch":0,"missing":0,"skip":0,"total":1, ...}
[6] finch posts ack finch-diplomat-20261109T100941; finch inbound uncleared=0; lark outbound awaiting=0
DEMO OK - obligation discharged, trail append-only
```

The script pauses for one second before posting because `mid` timestamps carry one-second resolution, making tail ordering strictly total across distinct seconds (see Section 8 of the archived paper). The pause preserves exact protocol ordering semantics under single-process execution.
