---
name: brew-migrate
description: Move email marketing from Mailchimp, Klaviyo or another email platform to Brew. Covers brand setup, sending domain, importing opted-in contacts and unsubscribes, bringing over email designs, rebuilding flows and a gradual first send. Use when the user says "migrate from Mailchimp", "switch from Klaviyo", "move our list to Brew" or "bring our templates over".
---

# Migrate from Mailchimp, Klaviyo or another platform

The Brew MCP tools work on data the user exports from the old platform. They do not read a Mailchimp or Klaviyo account directly. Plan the move in stages and keep the old platform running until the first Brew send has gone well.

## 1. Inventory

Ask the user for, or help them export from the old platform:

- subscribed contacts as CSV, with the fields they segment on,
- unsubscribed, bounced and complained addresses as CSV,
- the HTML of the emails they want to keep,
- a list of live automations: trigger, delays, emails, exit conditions,
- the sending domain they use today.

## 2. Brand and domain

1. Follow `brew-import-brand` to create or confirm the brand and review its design guide.
2. `create_domain` for the sending domain or subdomain. The user publishes the DNS records, then `verify_domain`. Brew cannot edit DNS.

## 3. Contacts

1. Import only people who opted in. Do not import the unsubscribed, bounced or complained exports as subscribed contacts.
2. `list_contact_fields`, then `create_contact_field` for each custom property to keep (plan, signup date, last order).
3. `import_contacts` with `csv` and `dryRun: true` on a first batch. Check the mapping and the counts with the user. Each call takes up to 1,000 rows; set `fileName` so batches are easy to find in Import History.
4. Run the real import. Brew returns `confirmation_required` with the number of subscribed contacts it will create. Show it, and after approval repeat with `confirmed: true` and the `confirmation_id`.
5. For domain-level suppressions, upload the unsubscribed, bounced and complained addresses to the marketing domain's unsubscribe list in Brew (or via the public API) so that domain never sends to them. Existing individual contacts can also be opted out with `update_contact` (`subscribed: false`).
6. `search_contacts` with `count: true` and the old platform's subscriber count should roughly match. Explain any gap.

## 4. Segments

Recreate each segment with `create_audience` and filters on the imported fields. See `brew-audiences`. Compare each audience's count with the old segment.

## 5. Emails

- **Keep a design as it is:** `import_email` with `source: { kind: "content", format: "html", content, baseUrl }`. MJML, React Email JSX and .eml also work. Replace the old platform's merge tags and unsubscribe links, since they will not resolve in Brew: `edit_email` can do it.
- **Redesign on brand:** `create_email` with the old email's copy in the prompt, or with `referenceEmailId` pointing at an imported design.
- **Keep sending from the old platform for now:** `export_email` pushes a Brew design as a template to an email provider connected in Brew. `list_integrations` shows which are connected.

## 6. Flows

Rebuild each automation with `brew-welcome-flow` or `brew-event-flows`. Publish a flow in Brew and switch off its counterpart in the old platform at the same time, so nobody gets both.

## 7. First send

1. Run `brew-pre-send-check` on the first campaign.
2. Send to the most engaged segment first, and use `gradualSend` on `send_email` so volume on the new domain ramps up.
3. Follow `brew-send-campaign` for the test send and the confirmed live send.
4. Watch bounces and complaints in `get_email_analytics` and `get_domain_health` before sending to the full list.

## Do not

- Do not import contacts without consent, or re-add people who unsubscribed on the old platform.
- Do not ask the user for their Mailchimp or Klaviyo API key. Work from exports.
