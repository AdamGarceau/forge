#!/bin/sh
# mac_ship_check.sh: evidence for gate 10 (references/mvp90-gates.md), run on a Mac.
#   scripts/mac_ship_check.sh path/to/App.app [--mcp "<command that starts the MCP server>"]
# Writes proof/ship-check-<date>.txt in the current folder. Reads only; signs, notarizes and
# installs nothing. The MCP check runs MCP Inspector's CLI through npx, which downloads it the
# first time; leave --mcp off to skip it.
set -u
APP="${1:-}"
[ -n "$APP" ] && [ -d "$APP" ] || { echo "usage: $0 path/to/App.app [--mcp \"<server command>\"]" >&2; exit 1; }
shift
MCP=""
if [ "${1:-}" = "--mcp" ]; then MCP="${2:-}"; fi
mkdir -p proof
OUT="proof/ship-check-$(date +%Y-%m-%d).txt"
fail=0
{
  echo "# ship check: $APP ($(date '+%Y-%m-%d %H:%M'))"
  echo
  echo "## Signing: codesign --verify --deep --strict --verbose=2"
  codesign --verify --deep --strict --verbose=2 "$APP" 2>&1 || fail=1
  codesign -dv --verbose=2 "$APP" 2>&1 | grep -E "Authority=Developer ID|TeamIdentifier|Timestamp" || fail=1
  echo
  echo "## Notarization: spctl -a -vv, xcrun stapler validate"
  spctl -a -vv "$APP" 2>&1 || fail=1
  xcrun stapler validate "$APP" 2>&1 || fail=1
  if [ -n "$MCP" ]; then
    echo
    echo "## MCP server: MCP Inspector tools/list"
    # shellcheck disable=SC2086
    npx -y @modelcontextprotocol/inspector --cli $MCP --method tools/list 2>&1 || fail=1
  fi
  echo
  [ "$fail" = 0 ] && echo "RESULT: pass" || echo "RESULT: FAIL (see above)"
} > "$OUT"
cat "$OUT"
echo "wrote $OUT"
exit "$fail"
