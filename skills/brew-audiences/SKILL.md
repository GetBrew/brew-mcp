---
name: brew-audiences
description: Import contacts, manage contact fields, and build audiences and segments in Brew. Use when the user says "import this CSV", "add these contacts", "build a segment", "create an audience of...", "who opened but did not click", "how many subscribers do we have" or "clean my list".
---

# Contacts, audiences and segments

In Brew an audience is a saved filter over contacts, not a stored list. Members are matched against current contact data each time it is read or sent to.

## Look before changing anything

- `search_contacts` reads contacts. `count: true` returns an exact total, and `groupBy` or `bucket` adds a breakdown. It never changes data.
- `list_contact_fields` shows built-in and custom fields and their types.
- `list_audiences` lists saved audiences. Read one with its `audienceId` and `include: ["count"]` for its current size.

These results contain personal data. Show the user summaries and counts unless they ask for rows, and do not write contact lists into project files.

## Import contacts

Import only people who agreed to receive email from this brand.

1. Use `import_contacts_csv` for CSV text (headers map by name, `mapping` overrides columns) or `import_contacts` for JSON rows. Each call takes up to 1,000 rows, so split larger files into batches.
2. Run it with `dryRun: true` first. Show the user how many contacts would be created, updated and skipped, and any warnings such as `DATE_ORDER_ASSUMED`.
3. Create any missing custom field with `create_contact_field` before importing values into it.
4. Run the real import without `confirmed`. On OAuth and organization connections Brew returns `confirmation_required` with how many rows create a subscribed contact and the consent record. Show it, and after the user approves repeat with `confirmed: true` and the `confirmation_id`. Passing `consent` does not skip this step.
5. Existing contacts are updated unless `onConflict: "skip"`. A contact who opted out is never re-subscribed (`RESUBSCRIBE_SKIPPED`).
6. `validate: true` checks deliverability and costs credits per address. Ask before using it. `validate_contacts` checks up to 100 addresses on its own.

## Build a segment

1. `create_audience` with a `name` and `filters: { filters: [...], logicalOperator: "and" | "or" }`. Each clause has `field`, `operator` and usually `value`. Operators are spelled out, for example `equals`, `contains`, `in`, `gt`, `between`, `before`, `after`, `is_empty`, `is_true`.
2. To target named people, add a clause with `field: "email"`, `operator: "in"` and an array of addresses. It selects existing contacts only.
3. To group people no field describes (webinar attendees, a customer tier), create one categorical field with `create_contact_field`, set it with an import or `update_contact`, then filter on it. Prefer one field with many values over a boolean field per group.
4. Show the user the filter in plain words and the resulting count before using the audience in a send.

`update_audience` renames an audience, replaces its filter, or adds and removes specific contacts by email. `create_audience` with `sourceAudienceId` copies one.

## Engagement segments

`create_audience_from_events` saves a frozen cohort from email events: `cohort.eventTypes` such as `opened`, `clicked` or `bounced`, within a time window or for one `sendId`. `cohort.exclude` builds the complement, for example everyone in an audience who did not open a send. Read `list_audiences` with the returned `audienceId` and `include: ["build"]` until the build is ready before sending to it.

## Unsubscribes and deletion

- `update_contact` with `subscribed: false` unsubscribes one contact. `add_domain_unsubscribes` adds addresses to one marketing domain's unsubscribe list.
- `delete_contacts` is permanent and returns `confirmation_required` first. List exactly who will be deleted and get approval. `delete_audience` removes the saved filter, not the contacts in it.
