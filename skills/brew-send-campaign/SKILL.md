---
name: brew-send-campaign
description: Draft, test and send or schedule a one-off email campaign or newsletter with Brew, with a confirmation step before anything reaches real recipients. Use when the user says "send a campaign", "newsletter", "email blast", "announce this to my list", "schedule an email" or "send this to my subscribers".
---

# Send a campaign safely

A campaign sends a design to subscribed contacts from a sendable marketing domain. A test sends real email and counts toward the monthly send allowance when delivered. The live send needs the user's explicit approval.

## 1. Set up

1. On a connection that covers more than one brand, call `list_brands` and ask which brand. Pass that `brand_id` on every step.
2. `get_brand` to confirm the brand is `ready` and to read its name and voice.

## 2. Draft

1. `create_email` with the user's request passed word for word as `prompt`. Keep every line of copy, offer, date and link they gave. Optional: `contentUrls` (up to 8 pages to build from), `referenceEmailId` (a past design or a `search_templates` result), `subjectLine`.
2. If the result says it is still generating, read it with `get_email`; that read waits. A ready result already shows the preview and an Open-in-Brew link.
3. Apply changes with `edit_email`. `update_email_metadata` renames a design or sets its subject without a new version. For an exact copy use `clone_email`, not `create_email`.

Creating and editing use AI credits. Do not regenerate a design the user already approved.

## 3. Test

1. Use the intended test address. If it is unclear, ask. Call `send_email` with `emailId`, `subject`, `test: true`, one `to` address and a new `idempotency_key`. Reuse the key for retries of this test. Leave out `domainId` to use Brew's test sender.
2. A test to anyone other than the signed-in person returns `confirmation_required` first. Handle it as in step 5.
3. Ask the user to check the test in their inbox before going on.

For a fuller check (rules audit, inbox client screenshots, spam placement) use the `brew-pre-send-check` skill.

## 4. Choose audience and sender

1. `list_audiences` to find the audience, then read it again with its `audienceId` and `include: ["count"]` for the size a send would target. For `audienceId: "all"` use `search_contacts` with `count: true`.
2. Choose a domain from `list_domains` with `sendable: true` and `sendingPurpose: "marketing"`. A verified domain can have sending disabled. Check remaining pages before concluding there is no eligible sender. If there is none, stop and use `brew-import-brand` to set one up.
3. Show the user: the preview or Open-in-Brew link, subject, preview text, from address, audience name, recipient count, and send time.

## 5. Send or schedule

1. Call `send_email` with `emailId`, `subject`, `audienceId` (or `to` with up to 50 existing subscribed contacts), `domainId` and a new `idempotency_key`. Do not pass `confirmed`.
2. On OAuth and organization connections Brew returns `confirmation_required` with the recipient count and sends nothing. Show the request to the user.
3. Only after the user approves, repeat the same call with `confirmed: true` and the returned `confirmation_id`. The id works for these exact arguments for 15 minutes.
4. Options: `scheduledAt` (ISO 8601 with a UTC offset, in the user's timezone), `gradualSend` (percentage batches, useful on a new domain), or `smartSend` (per-recipient send time, not combined with `gradualSend`).
5. If the call times out, retry with the same `idempotency_key`. Never create a new key for a retry.

## 6. After sending

- `get_email_analytics` with `report: { kind: "sends", sendId }` for delivery and engagement.
- `cancel_email_send` stops a scheduled, queued or in-flight send. `pause_email_send` and `resume_email_send` control a gradual send. Email already delivered cannot be recalled, and resuming needs confirmation.

## Do not

- Do not send to a live audience without the confirmation step, even if the user approved an earlier send.
- Do not use `send_email` for recurring or event mail. Use an automation (`brew-welcome-flow`, `brew-event-flows`).
- Do not add recipients who are not existing subscribed contacts. `send_email` never creates contacts.
