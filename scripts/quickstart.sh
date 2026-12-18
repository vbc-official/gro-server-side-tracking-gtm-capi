#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="333"
SKILL_SLUG="gro-server-side-tracking-gtm-capi"
REPO_URL="https://github.com/vbc-official/gro-server-side-tracking-gtm-capi.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Current Tagging Stack" "Web GTM container, CMS/ecommerce platform (Shopify, WooCommerce, custom), and Consent Management Platform (CMP)."
  printf '  - %s: %s\n' "Server Hosting Target" "Preferred sGTM hosting (Google Cloud Run, Stape, AWS, Cloudflare) and custom subdomain (e.g., metrics.domain.com)."
  printf '  - %s: %s\n' "Priority Conversion Events" "Standard events to track (PageView, ViewContent, AddToCart, InitiateCheckout, Purchase, Lead)."
  printf '  - %s: %s\n' "Ad Platform Credentials" "Meta Pixel ID + CAPI Access Token, Google Ads Conversion ID/Label, TikTok Pixel + Events API token."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] sGTM architecture diagram with first-party subdomain DNS configuration."
  printf '%s\n' "2. [ ] DataLayer schema specifying event_name, event_id, and user_data fields."
  printf '%s\n' "3. [ ] Deduplication test screenshot/log from Meta Events Manager and Google Tag Assistant."
  printf '%s\n' "4. [ ] Post-launch reconciliation report comparing backend orders vs. Pixel/CAPI counts."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
