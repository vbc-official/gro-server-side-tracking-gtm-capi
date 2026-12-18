import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
  "id": "333",
  "slug": "gro-server-side-tracking-gtm-capi",
  "title": "Server-Side GTM and Conversions API Event Deduplication",
  "description": "Implements Server-Side Google Tag Manager (sGTM) and Meta/TikTok/Google Conversions APIs with deterministic event_id deduplication and high Event Match Quality.",
  "category": "Growth, Paid Ads & CRO",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Current Tagging Stack",
      "detail": "Web GTM container, CMS/ecommerce platform (Shopify, WooCommerce, custom), and Consent Management Platform (CMP)."
    },
    {
      "field": "Server Hosting Target",
      "detail": "Preferred sGTM hosting (Google Cloud Run, Stape, AWS, Cloudflare) and custom subdomain (e.g., metrics.domain.com)."
    },
    {
      "field": "Priority Conversion Events",
      "detail": "Standard events to track (PageView, ViewContent, AddToCart, InitiateCheckout, Purchase, Lead)."
    },
    {
      "field": "Ad Platform Credentials",
      "detail": "Meta Pixel ID + CAPI Access Token, Google Ads Conversion ID/Label, TikTok Pixel + Events API token."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Provision First-Party sGTM Endpoint",
      "actions": [
        "Deploy the sGTM container on a custom subdomain (CNAME/A record on the root domain) so cookies remain first-party.",
        "Configure GA4 Client in sGTM as the unified ingestion stream from the Web GTM container."
      ]
    },
    {
      "stepTitle": "Implement Deterministic event_id Generation",
      "actions": [
        "Generate a unique event_id (e.g., UUID + timestamp or order_id + event_name) in the dataLayer or Web GTM.",
        "Pass the exact same event_id AND event_name to both the browser Pixel tag and the sGTM server tag."
      ]
    },
    {
      "stepTitle": "Enrich Customer Match Parameters",
      "actions": [
        "Capture email, phone, first/last name, city, state, zip, country, fbp, and fbc (click ID) when available.",
        "Normalize (trim, lowercase, E.164 phone format) and SHA-256 hash PII before transmission to ad APIs."
      ]
    },
    {
      "stepTitle": "Enforce Consent Mode & Privacy Filtering",
      "actions": [
        "Gate tag firing on CMP consent signals (ad_storage, ad_user_data, ad_personalization, analytics_storage).",
        "Strip unnecessary PII from server logs and honor opt-out flags before forwarding to third-party endpoints."
      ]
    },
    {
      "stepTitle": "Validate Deduplication and Match Quality",
      "actions": [
        "Test end-to-end checkout in GTM Preview + Meta Test Events Tool to confirm 'Deduplicated' status on every event.",
        "Monitor Event Match Quality (EMQ >= 7.0/10 for Purchase) and compare 7-day backend orders vs. platform conversions."
      ]
    }
  ],
  "rules": [
    "Deduplication Contract: Same `event_name` + identical `event_id` within 48 hours = 1 counted event.",
    "Target Event Match Quality (Meta Purchase): >= 7.0/10; PageView >= 5.0/10.",
    "Variance Tolerance: Platform-reported Purchase count should reconcile within +/- 5-10% of backend order count (excluding consent opt-outs)."
  ],
  "pitfalls": [
    "Generating separate event_ids in the browser tag and server tag, causing 2x conversion inflation.",
    "Sending raw unhashed emails or improperly formatted phone numbers, lowering match quality.",
    "Using a third-party sGTM domain instead of a first-party subdomain, losing Safari ITP cookie longevity."
  ],
  "checklist": [
    "sGTM architecture diagram with first-party subdomain DNS configuration.",
    "DataLayer schema specifying event_name, event_id, and user_data fields.",
    "Deduplication test screenshot/log from Meta Events Manager and Google Tag Assistant.",
    "Post-launch reconciliation report comparing backend orders vs. Pixel/CAPI counts."
  ]
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
