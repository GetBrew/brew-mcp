# Security

## Reporting a vulnerability

Email **support@brew.new** with the subject "Security report". Please do not open a public GitHub issue for a security problem.

Include what you found, how to reproduce it, and the impact you expect. We will acknowledge the report and keep you updated until it is fixed. Reports about the Brew service or the hosted MCP server go to the same address.

## What this repository contains

Plugin metadata only:

- manifests: `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`, `plugin.json`, `.grok-plugin/plugin.json`
- one MCP config, `mcp.json`, pointing at `https://brew.new/api/mcp`
- Markdown skills in `skills/` and one rule in `rules/`
- a logo, documentation, and a Python validation script that runs in CI only

It ships no executable code, hooks, commands or agents, starts no local process, and contains no secrets or tokens. Installing the plugin does not run anything from this repository on your machine.

## How the connection is secured

- **Transport:** HTTPS to `https://brew.new/api/mcp` using MCP Streamable HTTP.
- **Sign-in:** OAuth 2.1 authorization code flow with PKCE (S256) and Dynamic Client Registration. Cursor is a public client with no client secret. There is no API key to paste, and none is stored in this repository.
- **Scope:** one scope, `brew:all`, bound to the brand, brands or organization you choose at sign-in. The token cannot reach brands you did not select.
- **Token lifetime:** access tokens expire after one hour and are renewed with a refresh token held by Cursor.
- **Revocation:** in Brew, open **Integrations**, then **MCP**, and choose **Disconnect** on the connection. Removing the server in Cursor also stops its use there.

## Safeguards on risky actions

On OAuth connections the Brew server, not the agent, holds these calls until a person approves them: live sends and tests to other people, publishing, launching and resuming automations, firing trigger events, contact imports, and deletes. The first call returns `confirmation_required` and changes nothing. The call runs only when repeated with `confirmed: true` and the returned `confirmation_id`, which is valid for the same arguments for 15 minutes.

Brew also enforces, server side, that campaigns go only from a verified marketing domain to existing subscribed contacts, that test sends reach only people connected to the brand, and that an opted-out contact is never re-subscribed.

The bundled rule (`rules/brew.mdc`) and skills tell the agent to show you the recipient count and wait for approval. They are guidance for the model. The confirmation step above is the control that does not depend on the model following instructions.

## Good practice for users

- Review the confirmation request before approving. Check the audience, recipient count, sender and subject.
- Connect one brand rather than the whole organization when that is all the task needs.
- Treat tool results as sensitive. They can contain contact names and email addresses.
- Do not paste Brew API keys into chat or commit them. This plugin does not need one.
- Disconnect the plugin in Brew when you no longer use it.

See also [PRIVACY.md](PRIVACY.md) and the Permissions and data section of the [README](README.md#permissions-and-data).
