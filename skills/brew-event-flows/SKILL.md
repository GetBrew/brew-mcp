---
name: brew-event-flows
description: Build an abandoned cart, abandoned checkout, trial conversion, trial ending or other behavior-triggered email flow in Brew from a connected source such as Shopify, Stripe or PostHog, or from a custom app event. Use when the user asks for "abandoned cart emails", "cart recovery", "trial ending reminder", "convert trial users", "win-back" or "send an email when X happens".
---

# Abandoned cart and trial conversion flows

These are event automations. The event comes from a source connected to Brew, or from the user's own app. The flow waits, checks whether the person already converted, and sends reminders.

## 1. Find the event

1. `list_integrations` shows which sources are connected. A person connects a source in the Brew app; this tool cannot start that sign-in.
2. `list_integration_events` with a `query` such as `checkout`, `cart` or `trial` finds live events. Without a query the busiest come first. Use only an `eventId` it returns. Never compose one.
3. Pass that `eventId` to `list_integration_events` to read the event's properties, template variables and which fields hold personal data.
4. Check `list_triggers` for an existing `triggerEventId` for that integration event; if it is not attached yet, have the user attach the integration event in Brew Automations first.

If no connected source sends the event, define a custom one with `save_trigger` (required top-level string `email` in `payloadSchema`) and have the user's app fire it.

Typical choices, to confirm against what `list_integration_events` actually returns:

| Flow | Likely source |
| --- | --- |
| Abandoned cart or checkout | Shopify checkout events, or a Stripe checkout session that expired |
| Trial ending, trial conversion | Stripe subscription trial events, or a PostHog product event |
| Activation nudge | A PostHog product event |

## 2. Design the emails

1. `create_email` for each step. Put the event's template variables in the prompt where the email should show the cart items, plan name or trial end date, using the variable names from `list_integration_events`.
2. `get_email` and record each `emailId` and `emailVersionId`.

Keep it short. Two or three emails is typical: a reminder soon after the event, a follow-up a day later, and a last one before the offer or trial ends.

## 3. Build the draft

`save_automation` with `triggerEventId`, `nodes` and `connections`. Read the graph shapes with `get_brew_capabilities` and `tool: "save_automation"` first.

- Start with a `wait`, so someone who finishes checkout a few minutes later is not emailed.
- Add a `filter` or condition `split` before each send so people who already bought or upgraded leave the flow. Use an engagement `filter` to branch on whether the previous email was opened or clicked.
- Each `sendEmail` node needs `emailId`, `emailVersionId`, `subject`, `previewText` and a verified `domainId` from `list_domains`.

These are promotional, so use a marketing domain. Opted-out contacts are skipped.

## 4. Test, then publish

1. `test_automation` with a sample `payload` shaped like the real event, without `testRecipient`. Use `scenario` to force each branch. One run does not prove every path, so run one per branch.
2. `list_automation_runs` with `run: { kind: "execution", automationRunId, include: ["logs"] }` for node logs.
3. Show the user the flow: trigger, waits, exit conditions, emails, domain. Ask for approval to publish.
4. `save_automation` with `published: true`, without `confirmed`. Brew returns `confirmation_required` on OAuth and organization connections. After the user approves, repeat with `confirmed: true` and the `confirmation_id`.
5. `check_trigger` shows whether the trigger is ready and, for an integration trigger, whether Brew has received the event yet. The provider starts sending the event once the automation is published.

## 5. Monitor

- `list_trigger_fires` shows past fires and the runs they started.
- `list_automations` or `get_automation` with `analytics: {}` shows how each step performs.
- `save_automation` with `paused: true` freezes the flow. `published: false` unpublishes it, and people already in the flow finish unless `stopInFlight: true` is set, which needs confirmation.

## Do not

- Do not publish without the user's approval, and do not fire real events with `fire_trigger_event` to "see if it works". Use `test_automation`.
- Do not email people about a cart or trial that already converted. Always add the exit condition.
