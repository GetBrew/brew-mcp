# Privacy and terms

This plugin connects Cursor (and Grok clients that load the same manifests) to Brew's hosted MCP server at https://brew.new/api/mcp.

- Privacy policy: https://docs.brew.new/legal/privacy-policy
- Terms of service: https://docs.brew.new/legal/terms-of-service
- Acceptable use: https://docs.brew.new/legal/acceptable-use-policy

## What the plugin itself collects

Nothing. This repository is static metadata. It has no telemetry, no analytics and no code that runs on your machine.

## What Brew receives

Brew receives the tool calls the agent makes and their arguments, for the brand or organization you selected at sign-in. Brew does not receive your Cursor conversation, code or files, except content the agent places in a tool argument, such as an email prompt or a CSV you asked it to import.

## What comes back to Cursor

Tool results can include personal data held in your Brew account: contact names and email addresses, subscription and suppression state, custom contact fields, and per-recipient engagement and delivery events. They also include email content, brand details, analytics and plan usage. How that conversation is stored or used is governed by your Cursor privacy settings.

## Access and revocation

Sign-in is OAuth 2.1. You sign in with Brew and choose a brand, several brands or your organization. The issued token carries the scope `brew:all` and is bound to that choice. Revoke it in Brew under **Integrations**, then **MCP**, with **Disconnect**.

The plugin repository contains no secrets.

## Your responsibilities

You are responsible for having consent to email the contacts you import and send to, and for following the acceptable use policy above. Brew requires a confirmation before imports and live sends on this connection.
