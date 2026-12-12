---
name: brew-performance-report
description: Report on email campaign and automation performance in Brew. Covers delivery, opens, clicks, bounces, unsubscribes, per-link and per-day breakdowns, automation step performance and Brew Insights. Use when the user asks "how did the campaign do", "weekly email report", "which emails perform best", "why did opens drop" or "what should we try next".
---

# Campaign performance report

Every tool here is read-only. Nothing is sent or changed.

## 1. Scope

Ask what the report covers if it is not clear: one campaign, a date range, or everything recent. On a connection with more than one brand, call `list_brands` and report on one brand at a time.

## 2. Gather

1. **Totals:** `get_email_analytics` with `report: { kind: "overview", from, to }` returns totals, rates and a timeseries. The window defaults to the last 7 days. Filters include `emailId`, `domain`, `audienceIds` and `source`.
2. **Campaigns:** `report: { kind: "sends" }` lists sends with their status and lifetime stats. Add `sendId` to read one send.
3. **Engagement detail:** `report: { kind: "events" }` returns recipient events. `groupBy` or `bucket` counts them per link, per day, per email or per unsubscribe reason.
4. **Automations:** `list_automations` with `analytics: {}` for all flows, or `get_automation` with `analytics: {}` for one. `list_automation_runs` shows executions when a flow looks broken.
5. **Deliverability context:** `get_domain_health` for the sending domain when bounce or complaint rates look high.
6. **Brew Insights:** `list_insights` returns Brew's own ranked findings, most severe first.

Recipient-level events contain personal data. Report aggregates unless the user asks about specific recipients.

## 3. Check coverage before comparing results

- For grouped events, check `truncated` before reporting a total, even when `groups` is empty. If true, label the result partial, give `coveredFrom` when present and narrow the window or filter by `eventType` before drawing conclusions. A partial scan cannot establish zero activity for the whole period.
- Use `count` for events. Repeat opens count separately. The response lists up to 200 groups. `otherCount` sums the omitted groups, and one unsubscribe can have several reasons. Use the reported recipient count when available. Never add group recipient counts to estimate unique people.
- Use the overview for rates within a time window. Label send statistics as lifetime figures. Check for another page before ranking campaigns or claiming a list is complete.

## 4. Write the report

Keep it short and specific:

- **Summary:** two or three sentences on what happened in the period.
- **Numbers:** sent, delivered, open rate, click rate, bounce rate, unsubscribe rate, for the period and against the previous one if the user wants a comparison (run the overview twice with different windows).
- **Best and worst:** the campaigns or automation steps at each end, with the likely reason (subject, audience, timing, content).
- **Problems:** bounces, complaints, a paused send, a domain health warning, an automation with failing runs.
- **Next:** two or three concrete experiments, such as a subject line test, a resend to people who did not open, or a smaller, more engaged audience.

Only state numbers the tools returned. Opens are affected by mail privacy features, so treat clicks as the stronger signal. If a number is missing, say so instead of estimating.

## 5. Follow-ups the user may ask for

- **Resend to people who did not open:** `create_audience` with `cohort` and `cohort.exclude` builds that audience. Sending to it is a new campaign and needs the test and confirmation steps in `brew-send-campaign`.
- **Usage:** `get_usage` shows the plan, AI credits and monthly send allowance.
