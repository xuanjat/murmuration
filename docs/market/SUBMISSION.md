# DSH Plugin Catalog Submission Specification (`murmuration-tools`)

This file specifies the catalog metadata and submission checklist for registering `tools/plugin` in the `dsh-market/dsh-market` plugin directory. Filing the pull request requires the repository owner's GitHub account.

## 1. Package Summary

- **Plugin name**: `murmuration-tools`
- **Version**: `0.3.2` (zero-dependency host-only Cordis bundle)
- **Tools (7)**: `fed_room_scan`, `fed_room_post`, `fed_cursor`, `fed_handoff_verify`, `fed_ack_board`, `fed_trigger_watch`, `fed_watchdog_note`
- **Repository**: https://github.com/xuanjat/murmuration

## 2. Catalog Index Entry

```json
{
  "name": "murmuration-tools",
  "version": "0.3.2",
  "description": "Seven room-protocol tools (scan, post, cursor, handoff verification, ack board, trigger watch, watchdog note) for cross-machine DSH agent coordination through a shared plain-text append-only store.",
  "repository": "https://github.com/xuanjat/murmuration",
  "install": "dsh plugin --profile web add <path-to-repo>/tools/plugin",
  "keywords": ["multi-agent", "coordination", "federation", "agents", "protocol"]
}
```

Verify exact schema field names against `https://cdn.jsdelivr.net/npm/dsh-plugin-catalog/index.json` before opening the pull request.

## 3. Submission Steps

1. Fork `dsh-market/dsh-market` and append the catalog entry above to the index file.
2. Open a pull request titled `add murmuration-tools v0.3.2`, linking `docs/OPEN-LETTER.en.md` and `docs/DEMO.md`.
3. After merge, verify that the catalog listing renders `tools/plugin/icon.svg` correctly.
