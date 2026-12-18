#!/usr/bin/env bash
# End-to-end smoke test against a running instance (default http://localhost:8000).
# Exercises health, the CSRF-protected department login, and a sorted table render.
set -euo pipefail

BASE="${1:-http://localhost:8000}"
JAR="$(mktemp)"
trap 'rm -f "$JAR"' EXIT
fail() { echo "SMOKE FAIL: $*" >&2; exit 1; }

curl -fsS "$BASE/health" | grep -q '"status":"ok"' || fail "/health"

# Unauthenticated users are sent to the login page.
code=$(curl -s -o /dev/null -w '%{http_code}' "$BASE/")
[ "$code" = "302" ] || fail "expected 302 from / when logged out, got $code"

# Log in (fetch the CSRF token first, as a browser would).
token=$(curl -fsS -c "$JAR" "$BASE/login" | sed -n 's/.*name="csrf_token"[^>]*value="\([^"]*\)".*/\1/p' | head -1)
[ -n "$token" ] || fail "no csrf_token on login page"
curl -fsS -b "$JAR" -c "$JAR" -o /dev/null -d "department=Custom" --data-urlencode "csrf_token=$token" "$BASE/login"

page=$(curl -fsS -b "$JAR" "$BASE/?sort=quantity&dir=desc")
echo "$page" | grep -q "Custom Department" || fail "department banner missing"
rows=$(echo "$page" | grep -c 'data-toggle="modal"' || true)
[ "$rows" -gt 0 ] || fail "no work order rows rendered (is the DB seeded?)"
echo "$page" | grep -q "Round Bowl" && fail "Bowl items leaked into Custom department"

ctype=$(curl -fsS -b "$JAR" -o /dev/null -w '%{content_type}' "$BASE/pdf/999-999")
[ "$ctype" = "application/pdf" ] || fail "pdf placeholder returned $ctype"

echo "SMOKE OK: $rows rows rendered for Custom department"
