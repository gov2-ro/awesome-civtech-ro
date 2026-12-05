# Baby INA: deploy files

These files install Baby INA on the Hetzner VPS. The public address is `https://api-civtech.gov2.ro/mcp`.
Brief: `docs/briefs/baby-ina-deploy.md` (its part B has four steps; here step 3 and step 4 are split in three, so step 5 here is the smoke check of its step 4). Spec: `docs/specs/baby-ina.md`, sections 5.6 and 7.
The owner runs every step below. Each step is marked. The commands need root: put `sudo` before each one.
First install: 2026-12-05, steps 0 to 5, from the clone `~/g2-dev/awesome-civtech-ro` on the VPS. The tunnel is `tempo-api`; the INS API uses the same tunnel.

Baby INA is a separate service. It has its own user, its own folders and its own settings. It shares no process and no file with another project.
The pattern is `tempo-ins-dump/scripts/deploy/hetzner/`. Only the shape is copied.

| File | Install as |
|---|---|
| `baby-ina.service` | `/etc/systemd/system/baby-ina.service` |
| `ina.env.example` | `/etc/baby-ina/ina.env` (owner root, group `baby-ina`, mode 0640) |
| `cloudflared-ingress.yml` | two lines for the existing `cloudflared` configuration; not a file to install |
| `deploy.sh` | none; run it from a checkout on the VPS |

Layout on the VPS:

| Path | Content |
|---|---|
| `/opt/baby-ina/app/` | `server.py`, `tools.py`, `messages.py`, `check_server.py`. The service user only reads them. |
| `/opt/baby-ina/venv/` | The virtual environment with the pinned `mcp`. |
| `/etc/baby-ina/ina.env` | The settings. |
| `/var/cache/baby-ina/` | The last good index (`index.json`) and the time of its last successful check (`index.checked`). |
| `/var/log/baby-ina/` | The call log `ina-calls.jsonl`. |

## Steps

### 0. Get the files. The owner runs this.

The catalogue site stays on GitHub Pages. Only this service runs on the VPS. The VPS needs a clone of this repository as the source of the files:

```sh
git clone https://github.com/gov2-ro/awesome-civtech-ro.git
cd awesome-civtech-ro
curl -sI https://civtech.gov2.ro/ina/index.json | head -1     # must say 200: the service does not start without the index
ss -ltnp | grep 8771                                          # must print nothing: the port is free
```

The service does not run from the clone. `deploy.sh` copies four files to `/opt/baby-ina/app/`. The VPS needs no build, no data and no key.
You can do step 1 before or after steps 2 to 4.

### 1. DNS and tunnel route. The owner runs this.

1. Create the DNS name `api-civtech.gov2.ro` as a route of the existing tunnel: `cloudflared tunnel route dns <TUNNEL> api-civtech.gov2.ro` (`cloudflared tunnel list` gives the name). The command creates the DNS record in Cloudflare.
   If the dashboard manages the tunnel (no `ingress:` list in `/etc/cloudflared/config.yml`), add a public hostname there instead: subdomain `api-civtech`, domain `gov2.ro`, service `http://127.0.0.1:8771`. Then skip item 2.
2. Make a copy of the configuration: `sudo cp /etc/cloudflared/config.yml /etc/cloudflared/config.yml.bak`.
   Add the two lines of `cloudflared-ingress.yml` to the ingress list of `/etc/cloudflared/config.yml`. Put them before the last rule `http_status:404`.
3. Do not change any other host name or any other rule. Check the file: `sudo cloudflared tunnel --config /etc/cloudflared/config.yml ingress validate`.
4. Restart only after the check says OK: `sudo systemctl restart cloudflared`. The restart stops each host name of the tunnel for some seconds.
5. Check that the other host name still answers: `curl -s -o /dev/null -w '%{http_code}\n' https://api-ins.gov2.ro/`.

### 2. User, folders and settings. The owner runs this, as root.

```sh
useradd --system --home-dir /opt/baby-ina --shell /usr/sbin/nologin baby-ina
install -d -m 0755 /opt/baby-ina
install -d -m 0750 -o root -g baby-ina /etc/baby-ina
apt install -y python3-venv curl
install -m 0640 -o root -g baby-ina ina/deploy/ina.env.example /etc/baby-ina/ina.env
```

Edit `/etc/baby-ina/ina.env`. Check these settings: `INA_INDEX`, `INA_ALLOWED_HOSTS`, `INA_CACHE_DIR`, `INA_INDEX_MAX_AGE_S`, `INA_LOG_CALLS` and `INA_LOG_DIR`.
systemd creates `/var/cache/baby-ina` and `/var/log/baby-ina` when the service starts.

### 3. Install the unit. The owner runs this, as root.

```sh
install -m 0644 ina/deploy/baby-ina.service /etc/systemd/system/baby-ina.service
systemctl daemon-reload
```

Do not start the service before step 4.

### 4. Deploy and start. The owner runs this, as root, in a checkout of the repository.

```sh
bash ina/deploy/deploy.sh --dry-run     # print the steps; change nothing
bash ina/deploy/deploy.sh
```

`deploy.sh` stops at the first problem. It refuses to run when `INA_INDEX`, `INA_ALLOWED_HOSTS`, `INA_CACHE_DIR` or `INA_LOG_DIR` is missing.
It reads the `mcp` version from the header of `ina/server.py`. It stops when `ina/check_server.py` pins another version.
It copies the four files, creates the virtual environment once, installs the pinned `mcp`, restarts the service and runs the smoke check on `127.0.0.1`.
The service start needs no network access for packages. A new `mcp` version needs a new run of `deploy.sh`.
The smoke check of `deploy.sh` checks GET `/mcp` (405), a wrong `Host` (421) and `tools/list` (four tools).
`ina/check_server.py` is copied for a manual run: `/opt/baby-ina/venv/bin/python /opt/baby-ina/app/check_server.py`. It needs `INA_INDEX` set to a local index file.

### 5. Smoke check from outside. The owner runs this.

Run it from any machine, after step 1 and step 4:

```sh
U=https://api-civtech.gov2.ro/mcp
H='Content-Type: application/json'; A='Accept: application/json, text/event-stream'
curl -s -H "$H" -H "$A" -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"smoke","version":"1"}}}' $U
curl -s -H "$H" -H "$A" -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' $U
curl -s -H "$H" -H "$A" -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"find_projects","arguments":{"question":"elevi școli","lang":"ro"}}}' $U
curl -s -o /dev/null -w '%{http_code}\n' $U                               # 405
curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: other.example' http://127.0.0.1:8771/mcp   # on the VPS: 421
```

### 6. Add the server to clients. The owner runs this.

Add the server to one desktop client and to one web client. Ask three questions of the evaluation set.

## Update

- A change of the catalogue needs no step. The server gets the new index by itself, at most `INA_INDEX_REFRESH_S` after the site deploy.
- A change of the server code: in the clone, `git checkout main && git pull`, then `sudo bash ina/deploy/deploy.sh`.

## Problems seen

| Sign | Cause | Action |
|---|---|---|
| `useradd: Permission denied` | The command ran without root. | Put `sudo` before the command. |
| `smoke: GET /mcp gave 000` | The service did not start. | Read `sudo journalctl -u baby-ina -n 40 --no-pager`. The journal needs root. |
| `No valid index: the URL failed (HTTP 403)` | The index host (Cloudflare) refuses a request with no client name. Versions before v0.95.1 sent none. | Update the clone and run `deploy.sh` again. |
| `No valid index`, with HTTP 404 or a redirect | The site did not publish `ina/index.json`, or `INA_INDEX` is not the final address. | Check the `curl` command of step 0. |
| `curl -s` prints nothing for the public address | The DNS name does not exist yet. `-s` hides the error. | Use `curl -sS`. Run the `route dns` command of step 1; it must print "Added CNAME". A new name can need some minutes. |
| `error: pathspec ... did not match` after a merge | GitHub deleted the merged branch. | Use `main`. |

## Settings

`ina.env.example` lists every setting with a comment. The spec (section 5.6) is the reference. An invalid value stops the start.

- `INA_INDEX` must be the final address, `https://civtech.gov2.ro/ina/index.json`. The server follows no redirect. A redirect is an error.
- `INA_INDEX_MAX_AGE_S` (default 86400, 24 hours) is the longest time since the last successful check of the index during which the server answers.
  After it, every tool call gets `status: error` and `reason: busy` until the next successful check. The server keeps the refresh running.
  The server saves the time of the last check in `INA_CACHE_DIR/index.checked`. A restart keeps the age.
  A cached copy that is older than the bound, or that has no readable time, does not start the server when the index address fails.
- `INA_ALLOWED_HOSTS` is `api-civtech.gov2.ro` (decision O1). A request with another `Host` gets 421.

## Logs

- The process log goes to the journal: `journalctl -u baby-ina`. It has one line for each call (no arguments) and one line when the age bound starts and when it ends.
  The journal has its own size limit (`SystemMaxUse` in `journald.conf`). No logrotate rule is needed.
- The call log `/var/log/baby-ina/ina-calls.jsonl` rotates itself: it moves to `ina-calls.jsonl.1` at `INA_LOG_MAX_BYTES`. One older file stays.
  The pattern of the other project has a logrotate rule only for a file that its application does not rotate. A logrotate rule here would rotate the file twice.

## Client address and rate limit

The per-client limit uses a key. The key is a salted hash of the address of the connection (`request.client.host`). The hash lives in memory only.
Behind the tunnel, `cloudflared` connects to the service from the loopback address. Without a proxy setting, every request would show that one address, and all clients would share one limit.

What the code does today:

- `serve_http` calls `uvicorn.Config` with no `proxy_headers` and no `forwarded_allow_ips`. Uvicorn then uses its defaults: `proxy_headers=True`, and the trusted addresses come from the environment variable `FORWARDED_ALLOW_IPS`, else `127.0.0.1,::1`.
- A request from a trusted address with an `X-Forwarded-For` header gets its client address from that header: the right-most entry that is not a trusted address.
  `cloudflared` appends the address of the visitor at the end. A client can write earlier entries, but it cannot write the last one.
- `baby-ina.service` sets `FORWARDED_ALLOW_IPS=127.0.0.1`. No Baby INA setting is necessary, and none was added.

Assumption: `cloudflared` sends `X-Forwarded-For` to Baby INA as it does to the other service (checked there on 2026-11-17). The owner checks it for this service (acceptance `DEP04-limits`).
If the header is missing, the per-client limit sees one client, and only the global limit protects the service.

## Rollback. The owner runs this.

1. `systemctl stop baby-ina` and `systemctl disable baby-ina`. The service stops. No other service on the VPS changes.
2. Remove the two ingress lines of `api-civtech.gov2.ro` from `/etc/cloudflared/config.yml`. Restart `cloudflared`. The host name then gets 404.
3. Optional: remove the DNS route, `/opt/baby-ina`, `/etc/baby-ina`, `/var/cache/baby-ina`, `/var/log/baby-ina` and the user `baby-ina`.

## Acceptance checks

| Id | Evidence command |
|---|---|
| `DEP01-up` | The two `initialize` and `tools/list` commands of step 5. The second answer lists four tools. |
| `DEP02-refresh` | After a catalogue deploy, call a tool twice with a gap of at most `INA_INDEX_REFRESH_S`. Compare `provenance.generation` and the times: `curl -s -H "$H" -H "$A" -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"list_vocabulary","arguments":{"kind":"access"}}}' $U \| grep -o '"generation":"[^"]*"'`. |
| `DEP03-offline-index` | Stop the service. Block the index address in `/etc/hosts` for the test (`127.0.0.1 civtech.gov2.ro`). Start it: `journalctl -u baby-ina -n 20` shows "started from the cached copy". Remove `/var/cache/baby-ina/index.json`, start again: the log shows "No valid index" and the service does not start. Restore both. Within `INA_INDEX_MAX_AGE_S` only: an older cache does not start. |
| `DEP04-limits` | `curl -s -o /dev/null -w '%{http_code}\n' -H "$H" -H "$A" --data-binary @<(head -c 70000 /dev/zero) $U` gives 413. A burst of 70 `tools/call` requests from one machine gives `reason: busy` after the 60th: `for i in $(seq 70); do curl -s -H "$H" -H "$A" -d '<tools/call>' $U \| grep -o '"reason":"[a-z_]*"'; done \| sort \| uniq -c`. |
| `DEP05-log` | `tail -n 5 /var/log/baby-ina/ina-calls.jsonl`, and `grep -cE '[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+' /var/log/baby-ina/ina-calls.jsonl` gives 0. One line for each accepted call. |
| `DEP06-rollback` | `systemctl stop baby-ina`, then `systemctl is-active baby-ina` and `systemctl --failed`. The owner checks that the other services are unchanged: compare `systemctl list-units --state=running` before and after. |
