#!/usr/bin/env bash
# Reproducible dependency-vulnerability checks (BR-106 / AC-SEC-024) + security-focused test run.
# Usage (repo root, dev venv active):  bash scripts/security_check.sh  -> reports in build/security/
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build/security"; mkdir -p "$OUT"
STAMP="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
status=0
echo "== Python dependencies (pip-audit $(pip-audit --version 2>/dev/null)) $STAMP"
# 2.6.2: reviewed exceptions (scripts/audit-exceptions.txt) - an advisory with no fix yet that doesn't apply here.
# Each is printed; one past its review-by date fails the check again.
ignore=()
today="$(date -u +%Y-%m-%d)"
while read -r id review pkg why; do
  [[ -z "${id:-}" || "$id" == \#* ]] && continue
  if [[ "$today" > "$review" ]]; then
    echo "EXPIRED audit exception: $id ($pkg) - review-by $review has passed; update $pkg or re-review it"
    status=1
  else
    echo "Accepted audit exception: $id ($pkg) until $review - $why"
    ignore+=(--ignore-vuln "$id")
  fi
done < "$ROOT/scripts/audit-exceptions.txt"
pip-audit -r "$ROOT/backend/requirements.txt" --desc "${ignore[@]}" 2>&1 | tee "$OUT/pip-audit.txt" || status=1
echo "== JavaScript dependencies (npm $(npm --version)) $STAMP"
(cd "$ROOT/frontend" && npm audit --audit-level=low 2>&1) | tee "$OUT/npm-audit.txt" || status=1
echo "== Security negative tests (AC-SEC-*)"
(cd "$ROOT/backend" && python -m pytest -q -p no:warnings tests/test_attachments_audit_security.py tests/test_rbac.py \
   tests/test_init_auth.py 2>&1 | grep -vE "^(INFO|WARNING)" | tail -3) | tee "$OUT/security-tests.txt"
exit $status
