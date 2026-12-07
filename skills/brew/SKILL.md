---
name: brew
description: Use when working with Brew, the AI email marketing platform, over its hosted MCP server. Covers connecting, choosing a brand, designing emails, sending campaigns, automations, audiences, contacts, sending domains and analytics. Always use this skill when the user mentions Brew, even for a simple task like "send a campaign", then follow the more specific Brew skill if one matches.
---

# Brew

Brew is an AI-native email platform. Agents use it through the hosted MCP server at `https://brew.new/api/mcp` (Streamable HTTP). The connection is OAuth 2.1 with the single scope `brew:all`: the user signs in with Brew and chooses one brand, several brands, or their organization.

## Start here

1. If the Brew tools are not connected, ask the user to open Cursor's MCP settings, select Brew and sign in.
2. A one-brand connection acts on that brand. Any other connection needs a `brand_id` on brand tools: call `list_brands` and ask the user which brand to use. There is no default brand.
3. Use `get_brew_capabilities` when you need the current tool list, or pass `tool` or `topic` for one schema. Do not guess tool names or fields.
4. `get_brand` shows whether the brand is `ready`. Do not design or send while it is still extracting.

## Pick the matching skill

| Task | Skill |
| --- | --- |
| Draft, test and send or schedule a campaign | `brew-send-campaign` |
| Welcome or onboarding series | `brew-welcome-flow` |
| Abandoned cart, trial conversion and other event flows | `brew-event-flows` |
| Create a brand from a website, set up its sending domain | `brew-import-brand` |
| Contacts, imports, audiences and segments | `brew-audiences` |
| Audit, rendering, domain health and inbox placement before a send | `brew-pre-send-check` |
| Move from Mailchimp, Klaviyo or another platform | `brew-migrate` |
| Campaign and automation performance report | `brew-performance-report` |

## Create then send, in short

1. `create_email` from the user's request, passed word for word as `prompt`. Change it with `edit_email`. Each edit makes a new version; `restore_email_version` goes back.
2. `send_email` with the `emailId`, a `subject`, `test: true` and one `to` address. A test reaches only a teammate with access to the brand, an address on a verified sending domain of the brand, or, on an OAuth connection, the signed-in person's own address or one on their company domain. Anyone else is refused with `TEST_RECIPIENT_NOT_ALLOWED`.
3. `list_domains` for a verified marketing domain and `list_audiences` for the audience.
4. For the live send, call `send_email` with the `emailId`, `subject`, `audienceId`, `domainId` and a unique `idempotency_key`, and leave out `confirmed`.
5. Brew returns `confirmation_required` with the recipient count. Show it to the user. Only after they approve, call again with the same inputs, `confirmed: true` and the returned `confirmation_id`.
6. `get_email_analytics` with `report: { kind: "sends" }` once it has gone out.

Never send to a live audience without that confirmation step. Campaigns need a verified marketing domain and subscribed contacts. Transactional mail goes through an event-triggered automation on a transactional sending domain, which is set up in the Brew app.

## Other things Brew can do

- **Import a design:** `import_email` takes HTML, MJML, React Email JSX, a .eml file, a Figma frame or a picture of an email.
- **Templates and flows:** `search_templates` and `list_flows` browse public examples. `create_email` takes a template's `emailId` as `referenceEmailId`.
- **Images:** `create_email` and `edit_email` make imagery inside a design. `search_brand_images` and `add_image` manage the brand library. Standalone image tools are listed by `get_brew_capabilities` when the connection has them.
- **Export:** `export_email` sends a design as a template to an email provider already connected in Brew (`list_integrations`).
- **Feedback:** `report_tool_issue` files a diagnostic report for a failed call, and `submit_feedback` sends the user's own message to the Brew team. Use them only when the user asks.

Docs: https://docs.brew.new/api-reference/mcp/overview
