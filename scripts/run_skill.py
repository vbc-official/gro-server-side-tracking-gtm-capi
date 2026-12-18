#!/usr/bin/env python3
"""Python runner and input validator for gro-server-side-tracking-gtm-capi."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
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
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
