---
name: gro-server-side-tracking-gtm-capi
description: >-
  Use when: Browser ad-blockers, iOS ATT, and Safari ITP cause 15-35% under-reporting of conversions in ad platforms. Implements Server-Side Google Tag Manager (sGTM) and Meta/TikTok/Google Conversions APIs with deterministic event_id deduplication and high Event Match Quality. Produces: sGTM architecture diagram with first-party subdomain DNS configuration. | Kích hoạt khi cần: Triển khai Server-Side GTM và khử trùng lặp sự kiện Conversions API - Cài đặt Google Tag Manager phía máy chủ (sGTM) và Conversions API của Meta/TikTok/Google với cơ chế khử trùng lặp event_id chính xác và chỉ số Event Match Quality cao..
---

# Server-Side GTM and Conversions API Event Deduplication (Triển khai Server-Side GTM và khử trùng lặp sự kiện Conversions API)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Growth, Paid Ads & CRO | **Repository:** `vbc-official/gro-server-side-tracking-gtm-capi`
> **VI Summary:** Cài đặt Google Tag Manager phía máy chủ (sGTM) và Conversions API của Meta/TikTok/Google với cơ chế khử trùng lặp event_id chính xác và chỉ số Event Match Quality cao.

## 1. When to Use / Khi nào kích hoạt
- Browser ad-blockers, iOS ATT, and Safari ITP cause 15-35% under-reporting of conversions in ad platforms.
- Enabling Meta CAPI or Google Enhanced Conversions resulted in double-counted purchases.
- Preparing first-party server-side tagging infrastructure to improve signal resilience and page speed.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Never send browser Pixel and server CAPI events without a shared deterministic event_id for deduplication.
- Hash all PII (email, phone, name, zip) using SHA-256 after lowercase and whitespace normalization.
- Verify first-party cookie persistence and consent mode compliance before routing traffic to sGTM.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Current Tagging Stack** | Web GTM container, CMS/ecommerce platform (Shopify, WooCommerce, custom), and Consent Management Platform (CMP). |
| **Server Hosting Target** | Preferred sGTM hosting (Google Cloud Run, Stape, AWS, Cloudflare) and custom subdomain (e.g., metrics.domain.com). |
| **Priority Conversion Events** | Standard events to track (PageView, ViewContent, AddToCart, InitiateCheckout, Purchase, Lead). |
| **Ad Platform Credentials** | Meta Pixel ID + CAPI Access Token, Google Ads Conversion ID/Label, TikTok Pixel + Events API token. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
### Step 1: Provision First-Party sGTM Endpoint
  - Deploy the sGTM container on a custom subdomain (CNAME/A record on the root domain) so cookies remain first-party.
  - Configure GA4 Client in sGTM as the unified ingestion stream from the Web GTM container.

### Step 2: Implement Deterministic event_id Generation
  - Generate a unique event_id (e.g., UUID + timestamp or order_id + event_name) in the dataLayer or Web GTM.
  - Pass the exact same event_id AND event_name to both the browser Pixel tag and the sGTM server tag.

### Step 3: Enrich Customer Match Parameters
  - Capture email, phone, first/last name, city, state, zip, country, fbp, and fbc (click ID) when available.
  - Normalize (trim, lowercase, E.164 phone format) and SHA-256 hash PII before transmission to ad APIs.

### Step 4: Enforce Consent Mode & Privacy Filtering
  - Gate tag firing on CMP consent signals (ad_storage, ad_user_data, ad_personalization, analytics_storage).
  - Strip unnecessary PII from server logs and honor opt-out flags before forwarding to third-party endpoints.

### Step 5: Validate Deduplication and Match Quality
  - Test end-to-end checkout in GTM Preview + Meta Test Events Tool to confirm 'Deduplicated' status on every event.
  - Monitor Event Match Quality (EMQ >= 7.0/10 for Purchase) and compare 7-day backend orders vs. platform conversions.

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Deduplication Contract: Same `event_name` + identical `event_id` within 48 hours = 1 counted event.
- Target Event Match Quality (Meta Purchase): >= 7.0/10; PageView >= 5.0/10.
- Variance Tolerance: Platform-reported Purchase count should reconcile within +/- 5-10% of backend order count (excluding consent opt-outs).

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Generating separate event_ids in the browser tag and server tag, causing 2x conversion inflation.
- [!] Sending raw unhashed emails or improperly formatted phone numbers, lowering match quality.
- [!] Using a third-party sGTM domain instead of a first-party subdomain, losing Safari ITP cookie longevity.

### Verification Checklist
- [ ] sGTM architecture diagram with first-party subdomain DNS configuration.
- [ ] DataLayer schema specifying event_name, event_id, and user_data fields.
- [ ] Deduplication test screenshot/log from Meta Events Manager and Google Tag Assistant.
- [ ] Post-launch reconciliation report comparing backend orders vs. Pixel/CAPI counts.
