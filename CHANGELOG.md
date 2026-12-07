# Changelog

## 1.1.0 - 2026-12-07

Prepared for Cursor Marketplace review and brought in line with the current Brew MCP server.

- Logo: `assets/logo.svg` is now Brew's real app icon. The previous file was a plain orange square with no mark.
- Skills: eight new task skills next to the core `brew` skill: `brew-send-campaign`, `brew-welcome-flow`, `brew-event-flows`, `brew-import-brand`, `brew-audiences`, `brew-pre-send-check`, `brew-migrate` and `brew-performance-report`. Each uses current tool names and the confirmation step for sends, imports and publishing.
- Rule: new `rules/brew.mdc` with safety rules for sending, contact data, deletes, paid checks and secrets.
- Manifest: `displayName` is "Brew: AI Email Marketing", a fuller description and keywords, `homepage` points at https://brew.new/mcp, and `mcpServers`, `skills` and `rules` paths are declared explicitly.
- README: rewritten with setup, a one-click MCP install link, example prompts, send safety, and a Permissions and data section. Removed wording that implied a Marketplace listing.
- New `SECURITY.md`. `PRIVACY.md` expanded.
- Fixed stale facts: access is revoked under Integrations, then MCP (not Settings); the tool count and the list of calls that need confirmation match the current server.
- Validator: `scripts/check-metadata.py` now checks every skill and rule, manifest paths, the logo, the install link encoding, copy rules, and all tool names against the published catalog.

## 1.0.0 - 2026-08-31

- Initial Cursor Marketplace plugin for the hosted Brew MCP server
- OAuth 2.1 with Dynamic Client Registration (no API key to paste)
- Remote Streamable HTTP endpoint at https://brew.new/api/mcp
