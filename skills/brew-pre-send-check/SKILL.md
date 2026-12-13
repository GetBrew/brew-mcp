---
name: brew-pre-send-check
description: Check an email and its sending domain before a send with Brew. Covers the content audit, inbox client rendering, domain DNS and reputation, and seed-based inbox placement tests. Use when the user asks "is this ready to send", "check deliverability", "will this land in spam", "test in Outlook", "check my domain" or "why are my emails going to promotions".
---

# Pre-send and deliverability check

Run the free checks first. Ask before any check that costs credits or sends a real seed email.

## 1. Free checks

1. `get_email` with the `emailId` shows the current design and its subject. Confirm this is the version the user means.
2. `list_domains` shows each domain's verification state and sending purpose. For a campaign, require both `sendable: true` and `sendingPurpose: "marketing"`. A verified domain can have sending disabled.
3. `get_domain_health` with the `domainId` gives a verdict with DNS and authentication signals (SPF, DKIM, DMARC), bounce and complaint rates, and placement history. Fix what it flags first.
4. `list_audiences` with the `audienceId` and `include: ["count"]` confirms who would receive it.
5. `get_usage` shows remaining AI credits and monthly send allowance, so the send is not refused part way.

## 2. Content audit (5 credits for a complete audit)

`audit_email` with the `emailId`, the `subject` to judge, and `sendingPurpose` (`marketing` requires an unsubscribe link and postal address). A partial result is free and does not establish readiness. `get_email_check` with `check: { kind: "audit", auditId }` reads a saved audit again without paying. Fix findings with `edit_email`, then audit again.

## 3. Inbox client rendering (10 credits)

`test_email_rendering` with the `emailId` returns screenshots for popular Gmail, Outlook, Apple Mail and iOS clients, or the `clients` you list. The call waits while screenshots render. Read any that are still rendering with `get_email_check` (`check: { kind: "rendering", previewId }`). For a plain preview, `get_email` is free.

## 4. Inbox placement (10 credits, sends a real seed email)

Tell the user this sends a real email from their domain to Brew's seed inboxes, and get a yes first.

1. `create_inbox_placement_test` with `emailId` and a verified `domainId`. Optional `subject`, `previewText` and `providers`.
2. Results take several minutes. `get_email_check` with `check: { kind: "placement", emailId, testId }` reads them. While it is queued or running, tell the user and read again later, not in a loop.
3. Read inbox versus spam per provider, Gmail tab placement, authentication on the received mail, and the spam filter verdict with the rules that fired.
4. To compare variants, run another test that changes only the `subject` or `previewText`. Reading results with no `testId` lists a design's tests side by side.

## 5. Fix and re-check

- **DNS or authentication:** show the user the records to publish, then `verify_domain`. Brew cannot edit their DNS.
- **Spam-heavy placement:** `edit_email` toward fewer links, lighter images and plainer copy, then test again.
- **High bounces:** `validate_contacts` (credits per address) to find bad addresses.
- **New or recovering domain:** send with `gradualSend` on `send_email` instead of the whole list at once.

## 6. Report

Give the user a short verdict: ready or not, what was checked, what was skipped and why, and what to fix. A clean audit and a good seed test are evidence, not a guarantee of inbox placement. Then hand over to `brew-send-campaign` for the test send and the confirmed live send.
