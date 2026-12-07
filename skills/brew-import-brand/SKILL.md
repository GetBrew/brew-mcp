---
name: brew-import-brand
description: Create a Brew brand by extracting it from a website, review and adjust the brand identity and email design guide, and set up a verified sending domain. Use when the user says "import my brand", "set up Brew for example.com", "add a new brand", "update our brand voice" or "set up our sending domain".
---

# Import a brand from a website

Brew reads a website and builds a brand: name, description, links, logos, an email design guide and an image style. Emails are then designed from that brand.

## 1. Check what exists

1. `list_brands`. If the brand is already there, reuse it. Do not create a duplicate.
2. Creating a brand needs an organization connection. `create_brand` is not listed on a connection bound to one brand. In that case ask the user to add the brand in the Brew app, or to reconnect and choose their organization.

## 2. Create

1. `create_brand` with `url` (a website URL or bare domain). Optional: `instructions` for anything the extraction should treat as authoritative (brand name, colors, fonts, voice), `includePaths` for extra pages, `excludePaths` and `excludeSubdomains` for parts of the site to skip.
2. Keep the returned `brandId` and pass it as `brand_id` from here on.
3. Extraction takes minutes. Read `get_brand` and tell the user it is in progress. Check again later rather than in a tight loop. Do not design or send until `ready` is true. If extraction fails, report it instead of creating a second brand.

## 3. Review

1. `get_brand` with `include: ["emailDesign", "imageStyle", "logos"]`.
2. Show the user the name, tagline, links, the main points of the design guide and the logos. Ask what is wrong or missing.
3. `update_brand` changes identity fields by partial merge. `emailDesign` and `imageStyle` are Markdown documents that are replaced in full, so read the current one, edit it and send the whole document back. Colors and logos are managed in the Brew app.
4. `search_brand_images` lists logos and brand images. `add_image` adds one from a public URL.

## 4. Sending domain

1. `list_domains`. If a marketing domain is already sendable, reuse it.
2. Otherwise `create_domain` with `name`, usually a subdomain such as `mail.example.com`.
3. Show every DNS record it returns with type, host, value and priority. The user publishes them at their DNS provider. Brew cannot edit their DNS.
4. After the user confirms the records are in place, `verify_domain`. If it is not sendable yet, show what is still pending and wait for propagation. Do not loop or claim it is verified.
5. `update_domain` sets the default sender name, from address and reply-to.

Registering or verifying a domain can queue a first measurement that sends a real email to Brew's own seed inboxes. Tell the user. Transactional domains are set up in the Brew app.

## 5. First email

Once the brand is ready, `create_email` with a short prompt and show the result so the user can judge whether the brand came through. Then continue with `brew-send-campaign`.
