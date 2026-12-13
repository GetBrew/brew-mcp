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
2. `send_email` with the `emailId`, a `subject`, `test: true` and one `to` address. A delivered test counts toward monthly sends. A test reaches only a teammate with access to the brand, an address on a verified sending domain of the brand, or, on an OAuth connection, the signed-in person's own address or one on their company domain. Anyone else is refused with `TEST_RECIPIENT_NOT_ALLOWED`.
3. Choose a domain from `list_domains` with `sendable: true` and `sendingPurpose: "marketing"`. Confirm audience consent, get an estimate from `list_audiences` and check the remaining monthly send allowance with `get_usage` (omit `brand_id`).
4. For the live send, call `send_email` with the `emailId`, `subject`, `audienceId`, `domainId` and a unique `idempotency_key`, and leave out `confirmed`.
5. On the plugin’s OAuth connection, show the `confirmation_required` preview and its eligible recipient count. If the count is unavailable, say the final count is unknown. Only after they approve, call again with the same inputs, `confirmed: true` and the returned `confirmation_id`.
6. `get_email_analytics` with `report: { kind: "sends" }` once it has gone out.

Never send to a live audience without that confirmation step. Campaigns need a sendable marketing domain and subscribed contacts. Transactional mail goes through an event-triggered automation on a transactional sending domain, which is set up in the Brew app.

## Other things Brew can do

- **Import a design:** `import_email` takes HTML, MJML, React Email JSX, a .eml file, a Figma frame or a picture of an email.
- **Templates and flows:** `search_templates` and `list_flows` browse public examples. `create_email` takes a template's `emailId` as `referenceEmailId`.
- **Images:** `create_email` and `edit_email` create imagery inside a design (also saved to the Assets page in Brew). `search_brand_images`, `add_image` and `create_image_upload` manage logos and uploaded or website brand images.
- **Export:** `export_email` sends a design as a template to an email provider already connected in Brew (`list_integrations`).

Docs: https://docs.brew.new/api-reference/mcp/overview
