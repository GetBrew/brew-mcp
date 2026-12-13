# Brew: AI Email Marketing for Cursor

Official Cursor plugin for [Brew](https://brew.new), an AI-native email platform. It connects Cursor's agent to Brew's hosted [Model Context Protocol](https://modelcontextprotocol.io/) server, and adds skills and a safety rule so the agent uses it well.

With it, the agent can design on-brand emails from a prompt, send and schedule campaigns, build automations, import contacts and build segments, check deliverability, and report on results, inside the Brew brand or organization you choose at sign-in. Brew asks for your confirmation before anything reaches real recipients.

## What is in the plugin

| Part | Path | What it does |
| --- | --- | --- |
| MCP server | [`mcp.json`](mcp.json) | Points Cursor at `https://brew.new/api/mcp` (Streamable HTTP, OAuth). No local process, no API key. |
| Skills | [`skills/`](skills) | Nine task guides the agent loads when a request matches. |
| Rule | [`rules/brew.mdc`](rules/brew.mdc) | Safety rules for sending, importing, deleting and handling contact data. |
| Manifest | [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json) | Name, version, logo and explicit paths to the parts above. |

### Skills

| Skill | Use it for |
| --- | --- |
| `brew` | Connecting, choosing a brand, and routing to the right skill |
| `brew-send-campaign` | Draft, test, then send or schedule a campaign with confirmation |
| `brew-welcome-flow` | Welcome and onboarding series as an automation |
| `brew-event-flows` | Abandoned cart, trial conversion and other event-triggered flows |
| `brew-import-brand` | Create a brand from a website and set up its sending domain |
| `brew-audiences` | Contact imports, custom fields, audiences and segments |
| `brew-pre-send-check` | Content audit, inbox rendering, domain health, inbox placement |
| `brew-migrate` | Moving from Mailchimp, Klaviyo or another platform |
| `brew-performance-report` | Campaign and automation performance reports |

## Setup

You need a Brew account. Create one at [brew.new](https://brew.new). New accounts start with a 7-day free trial that needs a card and can be cancelled any time; current plans are on the [pricing page](https://brew.new/pricing).

### Option 1: install the full plugin from this repository

This gives you the MCP server, the skills and the rule together.

Clone the repository into Cursor's local plugins folder, then restart Cursor or run **Developer: Reload Window**:

```bash
git clone https://github.com/GetBrew/brew-mcp ~/.cursor/plugins/local/brew
```

Open **Customize** and confirm the Brew MCP server, skills and rule are listed. On Enterprise plans an admin may need to allow local plugin imports.

Teams can instead import this repository as a team marketplace: **Dashboard**, **Plugins & MCPs**, **New marketplace**, **Import from a repository**.

### Option 2: one-click MCP install

This adds only the Brew MCP server to Cursor, without the skills and rule. Open this link on a machine with Cursor installed:

[Add Brew to Cursor](cursor://anysphere.cursor-deeplink/mcp/install?name=brew&config=eyJ1cmwiOiJodHRwczovL2JyZXcubmV3L2FwaS9tY3AifQ%3D%3D)

If your Markdown viewer does not open `cursor://` links, paste this into your browser's address bar:

```text
cursor://anysphere.cursor-deeplink/mcp/install?name=brew&config=eyJ1cmwiOiJodHRwczovL2JyZXcubmV3L2FwaS9tY3AifQ%3D%3D
```

The `config` value is the base64 encoding of `{"url":"https://brew.new/api/mcp"}`, URL-encoded, as described in Cursor's [MCP install links](https://cursor.com/docs/context/mcp/install-links) documentation.

### Option 3: add the MCP server by hand

Merge this into `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "brew": {
      "url": "https://brew.new/api/mcp"
    }
  }
}
```

### Sign in

1. Open Cursor's MCP settings (**Customize**, then **MCP**; older builds call it **Tools & MCP**).
2. Select Brew and use its sign-in action.
3. Sign in with Brew in the browser and choose one brand, several brands, or your organization.
4. Back in Cursor, ask: `Use Brew to list my brands.` A list of your brands means the connection works.

Sign-in is OAuth 2.1 with Dynamic Client Registration and PKCE. Cursor registers itself; there is no API key or client ID to configure.

## Example prompts

Start read-only:

```text
Use Brew to list my brands and show the sending domains for the first one.
```

Then try a task:

```text
Draft a launch announcement for our new pricing page with Brew. Send a test to me only. Do not send to subscribers until I approve.
```

```text
Build a three-email welcome series in Brew for new signups. Show me the flow and test it without delivering anything before you publish.
```

```text
Set up an abandoned checkout flow from our Shopify events in Brew: a reminder after one hour and a follow-up the next day, skipping anyone who bought.
```

```text
Import contacts.csv into Brew as a dry run first and tell me what would change. These people all opted in on our website.
```

```text
Create a Brew audience of contacts on the pro plan who signed up in the last 30 days, and tell me how many there are.
```

```text
Is the "Spring sale" email ready to send? Check the domain health and run the content audit in Brew.
```

```text
Write a short report on how our Brew campaigns performed in the last 30 days and suggest two things to try next.
```

```text
We are moving from Mailchimp to Brew. Make a migration plan and start with a dry-run import of this subscriber export.
```

## What the agent can do

The Brew MCP server exposes 73 tools on a brand connection and 74 on an organization connection, which adds `create_brand` (MCP contract `5.0.0`). The live server is the source of truth: `get_brew_capabilities` returns the current catalog, and the full list is in the [tool reference](https://docs.brew.new/api-reference/mcp/tools).

| Area | Examples of tools |
| --- | --- |
| Email design | `create_email`, `edit_email`, `import_email` (HTML, MJML, React Email, .eml, Figma, image), `clone_email`, `restore_email_version`, `search_templates` |
| Sending | `send_email` (test, campaign, scheduled, gradual), `pause_email_send`, `resume_email_send`, `cancel_email_send` |
| Contacts and audiences | `search_contacts`, `import_contacts` (JSON or CSV), `validate_contacts`, `create_audience` (filters, copy or event cohort), `list_contact_fields` |
| Automations | `save_trigger`, `save_automation`, `test_automation`, `run_automation`, `fire_trigger_event`, `list_integration_events` |
| Domains and deliverability | `create_domain`, `verify_domain`, `get_domain_health`, `audit_email`, `test_email_rendering`, `create_inbox_placement_test`, `get_email_check` |
| Analytics | `get_email_analytics`, `list_automations`, `list_automation_runs`, `list_trigger_fires`, `list_insights` |
| Brand and media | `list_brands`, `get_brand`, `update_brand`, `create_brand`, `search_brand_images`, `add_image`, `create_image_upload` |
| Account | `get_usage`, `list_integrations`, `list_webhooks`, `get_brew_capabilities` |

The server also offers guided workflow prompts, including `launch_email_campaign`, `build_segment_and_send`, `set_up_automation`, `improve_deliverability` and `analyze_campaign_performance`.

## Send safety

On the OAuth connection this plugin uses, these calls stop and ask before they act:

- **Sending:** `send_email` for a campaign, and for a test to anyone other than the signed-in person.
- **Automations:** publishing or resuming with `save_automation`, launching with `run_automation`, firing with `fire_trigger_event`, and `test_automation` with a real test recipient.
- **Resuming delivery:** `resume_email_send`, `resume_audience_run`, and `verify_domain` when it would release held campaigns.
- **Contact imports:** `import_contacts` (JSON rows or CSV text).
- **Deletes:** contacts, contact fields, designs, folders, audiences, automations, triggers and domains.

The first call returns `confirmation_required` with what would happen, for example the recipient count, and changes nothing. The agent shows that to you. Only after you approve does it repeat the same call with `confirmed: true` and the returned `confirmation_id`, which is valid for those exact arguments for 15 minutes. An `idempotency_key` makes a retry replay the original result instead of sending twice.

Other limits enforced by Brew, not by the agent:

- A campaign goes only from a sendable marketing domain (`sendable: true`, `sendingPurpose: "marketing"`) to existing subscribed contacts. `send_email` never creates contacts.
- A delivered test counts toward your monthly send allowance. A test send reaches only a teammate with access to the brand, an address on one of the brand's verified sending domains, or your own address or company domain.
- A contact who opted out is never re-subscribed by an import or update.

Details: [Authentication and scoping](https://docs.brew.new/api-reference/mcp/authentication-and-scoping).

## Permissions and data

**What you grant.** At sign-in you choose one brand, several brands, or your organization. Brew issues an OAuth token with the single scope `brew:all`, bound to that choice. The agent cannot reach brands you did not select. Within that scope it can read and change email designs, contacts, audiences, automations, triggers and sending domains, send test and live email subject to the confirmation step above, and read analytics, usage and connected integrations.

**What it cannot do over MCP.** It cannot edit your DNS, change billing, connect third-party integrations (a person does that in the Brew app), create or change webhook endpoints, read webhook signing secrets, delete brand images (managed on the Assets page), or manage domain unsubscribe lists.

**Data that passes through Cursor.** Tool results are returned to the agent in your Cursor session and can include contact names and email addresses, subscription status, custom contact fields, email content, brand details, and engagement and delivery records. Cursor's own privacy settings apply to that conversation.

**What Brew receives.** Only the tool calls the agent makes and their arguments. The plugin does not send Brew your code, files or chat unless the agent puts them in a tool argument, for example a CSV you ask it to import.

**Costs.** Some tools use AI credits or plan allowance (design generation, audits, rendering tests, inbox placement tests, address validation). `get_usage` shows what is left.

**Tokens.** Access tokens last one hour and are refreshed by Cursor. This repository contains no secrets and runs no code on your machine.

**Revoke access.** In Brew, open **Integrations**, then **MCP**, find the connection under "Connected via OAuth" and choose **Disconnect**. You can also remove the server in Cursor's MCP settings.

More: [PRIVACY.md](PRIVACY.md) and [SECURITY.md](SECURITY.md).

## Docs and support

- Brew MCP page: https://brew.new/mcp
- MCP overview: https://docs.brew.new/api-reference/mcp/overview
- Quickstart: https://docs.brew.new/api-reference/mcp/quickstart
- Connect your client: https://docs.brew.new/api-reference/mcp/connect-your-client
- Tool reference: https://docs.brew.new/api-reference/mcp/tools
- Support: https://brew.new/support or support@brew.new
- Talk to the team: https://cal.com/team/brewdotnew/brew-intro

## Development

```bash
python3 scripts/check-metadata.py
```

checks the manifests, MCP config, logo, skills, rule and copy rules. With `--catalog <file>` it also checks every tool name mentioned in the skills, rule and README against Brew's published tool catalog. CI runs both on every pull request. See [CHANGELOG.md](CHANGELOG.md) for releases.

The logo in `assets/logo.svg` is Brew's app icon. The same repository also carries a root `plugin.json` (Agent Plugins format) and `.grok-plugin/plugin.json`, kept at the same version.

## License

[MIT](LICENSE)
