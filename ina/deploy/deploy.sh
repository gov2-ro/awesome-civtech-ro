#!/usr/bin/env bash
# Install Baby INA on the VPS. Run it ON the VPS, as root, from a checkout of the repository. The owner runs it (README, step 4).
#
# Usage: bash ina/deploy/deploy.sh [--dry-run] [--env-file FILE]
#
# Steps:
#   1. Check the files, the settings and the pinned `mcp` version. Stop at the first problem.
#   2. Copy the server files to /opt/baby-ina/app.
#   3. Create the virtual environment /opt/baby-ina/venv with the pinned `mcp` (once; the start of the service needs no network).
#   4. Restart the service baby-ina.
#   5. Run the smoke check on the loopback port.
# --dry-run prints each step and changes nothing. The check of step 1 still runs.
set -euo pipefail

DRY=0
ENV_FILE=/etc/baby-ina/ina.env
while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY=1 ;;
        --env-file) ENV_FILE="${2:?--env-file needs a file}"; shift ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
    shift
done

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$(cd "$HERE/.." && pwd)"
BASE=/opt/baby-ina
APP="$BASE/app"
VENV="$BASE/venv"
UNIT=baby-ina
FILES=(server.py tools.py messages.py check_server.py)

say() { printf '%s\n' "$*"; }
die() { echo "ERROR: $*" >&2; exit 1; }
run() { if [ "$DRY" = 1 ]; then say "[dry-run] $*"; else "$@"; fi; }

# --- 1. Checks (read only)
for f in "${FILES[@]}"; do [ -f "$SRC/$f" ] || die "missing $SRC/$f"; done
[ -f "$HERE/baby-ina.service" ] || die "missing $HERE/baby-ina.service"
[ -f "$ENV_FILE" ] || die "missing the settings file $ENV_FILE (copy ina/deploy/ina.env.example there and edit it)"

# The value of one setting in the settings file: the last line that sets it, with no quotes.
setting() { sed -n "s/^$1=//p" "$ENV_FILE" | tail -n 1 | tr -d "\"'" | sed 's/[[:space:]]*$//'; }
for name in INA_INDEX INA_ALLOWED_HOSTS INA_CACHE_DIR INA_LOG_DIR; do
    [ -n "$(setting "$name")" ] || die "the setting $name is missing or empty in $ENV_FILE"
done

# One source of truth for the `mcp` version: the PEP 723 header of server.py. check_server.py must pin the same version.
pin() { sed -n 's/^# dependencies = \[.*"\(mcp==[0-9][0-9A-Za-z.]*\)".*$/\1/p' "$1" | head -n 1; }
MCP="$(pin "$SRC/server.py")"
[ -n "$MCP" ] || die "no pinned mcp version in the header of $SRC/server.py"
[ "$MCP" = "$(pin "$SRC/check_server.py")" ] || die "server.py pins $MCP and check_server.py pins $(pin "$SRC/check_server.py")"

PORT="$(sed -n 's/^ExecStart=.*--http 127\.0\.0\.1:\([0-9][0-9]*\).*$/\1/p' "$HERE/baby-ina.service" | head -n 1)"
[ -n "$PORT" ] || die "no port on the line ExecStart of baby-ina.service"
HOST="$(setting INA_ALLOWED_HOSTS | cut -d, -f1 | tr -d ' ')"

say "=== Deploy Baby INA ($([ "$DRY" = 1 ] && echo dry run || echo apply)) ==="
say "Source: $SRC   Target: $APP   Settings: $ENV_FILE"
say "Pinned: $MCP   Port: 127.0.0.1:$PORT   Host header for the smoke check: $HOST"
if [ "$DRY" = 0 ]; then
    [ "$(id -u)" = 0 ] || die "run as root"
    id baby-ina >/dev/null 2>&1 || die "the user baby-ina does not exist (README, step 2)"
    [ -f "/etc/systemd/system/$UNIT.service" ] || die "the unit is not installed (README, step 3)"
    cmp -s "$HERE/baby-ina.service" "/etc/systemd/system/$UNIT.service" || die "the installed unit differs from ina/deploy/baby-ina.service"
fi

# --- 2. Copy the files (the service user only reads them)
say "Copying the server files..."
run install -d -m 0755 "$APP"
for f in "${FILES[@]}"; do run install -m 0644 "$SRC/$f" "$APP/$f"; done

# --- 3. The virtual environment with the pinned mcp
say "Creating the virtual environment..."
if [ "$DRY" = 1 ] || [ ! -x "$VENV/bin/python" ]; then run python3 -m venv "$VENV"; fi
INSTALLED=none
if [ "$DRY" = 0 ]; then
    INSTALLED="$("$VENV/bin/python" -c 'import importlib.metadata as m; print("mcp==" + m.version("mcp"))' 2>/dev/null || echo none)"
fi
if [ "$INSTALLED" != "$MCP" ]; then run "$VENV/bin/python" -m pip install --no-cache-dir -q "$MCP"; else say "$MCP is installed."; fi

# --- 4. Restart
say "Restarting the service..."
run systemctl daemon-reload
run systemctl enable "$UNIT"
run systemctl restart "$UNIT"

# --- 5. Smoke check on the loopback port
smoke() {
    local url="http://127.0.0.1:$PORT/mcp" body status
    for _ in $(seq 1 30); do
        curl -s -o /dev/null --max-time 2 -H "Host: $HOST" "$url" && break
        sleep 1
    done
    status="$(curl -s -o /dev/null -w '%{http_code}' -H "Host: $HOST" "$url")"
    [ "$status" = 405 ] || { echo "smoke: GET /mcp gave $status, not 405" >&2; return 1; }
    status="$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: other.example' "$url")"
    [ "$status" = 421 ] || { echo "smoke: a wrong Host gave $status, not 421" >&2; return 1; }
    body="$(curl -s --max-time 10 -H "Host: $HOST" -H 'Content-Type: application/json' -H 'Accept: application/json, text/event-stream' \
        -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' "$url")"
    printf '%s' "$body" | "$VENV/bin/python" -c 'import json,sys; t=json.load(sys.stdin)["result"]["tools"]; sys.exit(0 if len(t)==4 else 1)' \
        || { echo "smoke: tools/list does not give four tools" >&2; return 1; }
    say "smoke: GET 405, wrong Host 421, four tools listed."
}
say "Smoke check on 127.0.0.1:$PORT..."
if [ "$DRY" = 1 ]; then
    say "[dry-run] GET /mcp must give 405; a wrong Host must give 421; tools/list must list four tools"
else
    smoke || die "the smoke check failed. Read: journalctl -u $UNIT -n 50"
fi
say "=== Done ==="
