---
name: brew-welcome-flow
description: Build, test and publish a welcome or onboarding email series as a Brew automation started by a signup event. Use when the user asks for a "welcome email", "welcome series", "onboarding sequence", "drip for new users" or "nurture flow for signups".
---

# Welcome and onboarding flow

A welcome flow is an event automation: a trigger fires when someone signs up, then Brew sends a few emails with waits between them. Draft, test and publish are separate stages, and publishing needs the user's approval.

## 1. Plan with the user

Agree on the number of emails, the gap between them, and the goal of each (for example: welcome, first key action, social proof). `list_flows` and `get_flow` show public sequences from other brands for reference.

## 2. Trigger

Pick one:

- **Event from the user's app:** `save_trigger` with a `title` such as `User signed up` and a `payloadSchema` that includes a required top-level string `email`, then `set_trigger_contract` if you need typed fields, dates or enums.
- **Event from a connected source** (for example PostHog, Stripe or Shopify): `list_integration_events` to find it and pass its `eventId` to inspect its variables. Attach the integration event as a trigger in Brew Automations (or reuse an existing `triggerEventId` from `list_triggers`). Do not use `save_trigger` for these.

Check `list_triggers` first so you reuse an existing signup trigger instead of creating a duplicate. Keep the `triggerEventId`.

## 3. Emails

1. `create_email` once per step, with the user's wording as `prompt` and a `groupName` such as `Welcome series` to keep them together.
2. `get_email` for each design and record its `emailId` and `emailVersionId`.

## 4. Domain

`list_domains` and choose a verified domain. A marketing domain adds an unsubscribe link and skips opted-out contacts, which is right for a welcome series. Transactional domains are for receipts, password resets and account notices only.

## 5. Build the draft

`save_automation` with `name`, `triggerEventId`, `nodes` and `connections`:

- one `trigger` node,
- a `sendEmail` node per email with `emailId`, `emailVersionId`, `subject`, `previewText` and `domainId`,
- `wait` nodes with `duration` and `unit` between sends,
- optional `filter` or `split` nodes, for example to skip the second email for people who clicked the first.

Read the node and connection shapes with `get_brew_capabilities` and `tool: "save_automation"` before writing the graph. Do not invent node fields. `dryRun: true` validates without saving. Saving a graph does not publish it.

## 6. Test

1. `test_automation` with the `automationId` and a sample `payload` that contains `email` and every field the emails use. Leave out `testRecipient`: nothing is delivered.
2. Read failures with `list_automation_runs` and `run: { kind: "execution", automationRunId, include: ["logs"] }`. Fix and test again.
3. Only if the user asks for real test emails, add `testRecipient`. This sends every email in the flow to that inbox, and a recipient other than the signed-in person returns `confirmation_required` first.

## 7. Publish

1. Summarize the trigger, each step, the waits, the sending domain and the test result. Ask the user to approve publishing.
2. `save_automation` with the `automationId` and `published: true`. Do not pass `confirmed`.
3. On OAuth and organization connections Brew returns `confirmation_required`. Show it, and after approval repeat the same call with `confirmed: true` and the `confirmation_id`.
4. `check_trigger` confirms the trigger is ready and which published automations listen to it.

## 8. Go live and monitor

- For an app event, the user's backend fires the trigger through the Brew API. `list_triggers` with `triggerEventId` and `contractFormat: "ts"`, `"zod"` or `"jsonschema"` returns the payload type to paste into their code.
- `fire_trigger_event` starts the flow for a real contact and sends real email. Use it only when the user asks, with an `idempotency_key`, and follow the confirmation step.
- `list_automations` with `analytics: {}` shows performance. `save_automation` with `paused: true` freezes a live flow without unpublishing it.
