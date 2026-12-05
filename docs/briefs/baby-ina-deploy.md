# Brief — Baby INA: hosting on the VPS

Date: 2026-12-04. Owner: pax. Writer: Fable. Branch: `baby-ina`.
Status: the build is accepted (2026-12-05, [`baby-ina-build.md`](baby-ina-build.md)) and part A is written (`ina/deploy/`). Part B waits for the owner. The host name (O1) and the licence sentence (O2) are decided in the spec, section 12.
Spec: [`docs/specs/baby-ina.md`](../specs/baby-ina.md), sections 5.6 and 7. The spec wins over this brief.

## 1. Goal

Serve Baby INA at one public address, as a stateless Streamable HTTP endpoint, on the owner's Hetzner VPS.
The server reads the published index; a catalogue change needs no deploy.

## 2. Read first

- The spec, sections 5.6 (settings), 6.4 (instructions) and 7 (call log).
- The pattern, read only: `../tempo-ins-dump/scripts/deploy/hetzner/` (`tempo-api.service`, `api.env`, `cloudflared.yml`, `deploy.sh`, `README.md`) and `../tempo-ins-dump/docs/plans/hosting-hetzner.md`.
  Baby INA is a separate service with its own user, folder and settings. It shares no process and no file with another project.

## 3. Parts

### A. Files in the repository (the builder writes them)

`ina/deploy/`: `baby-ina.service` (systemd; own user; `MemoryMax`; listens on `127.0.0.1` only), `ina.env.example` (the settings of spec 5.6, with no secret), the ingress lines for `cloudflared`, `deploy.sh` (copies `ina/`, creates the environment with the pinned `mcp`, restarts the service, runs the smoke check), a log rotation rule, and `README.md` with the steps of part B.

### B. Steps on the VPS (the owner runs them, or approves each one)

Decision (owner, 2026-12-05): a cached index serves for at most 24 hours since the last successful check of the remote index (a valid 200 or a matching 304). The setting is `INA_INDEX_MAX_AGE_S` (default 86400). The server saves the time with the cache, and a restart keeps the age. After the bound every tool call gets `busy` until the next successful check. Built and tested in `scripts/test_ina_server.py`, class `AgeBound`: `test_the_setting_default_invalid_and_zero`, `test_older_than_the_bound_with_the_url_down_every_tool_is_busy_and_the_log_holds_no_text`, `test_recovery_after_a_later_200`, `test_recovery_after_a_later_304_and_a_200_of_the_same_generation`, `test_a_restart_from_the_cache_keeps_the_age`, `test_a_cache_older_than_the_bound_with_the_url_down_does_not_start`, `test_a_cache_without_a_readable_time_counts_as_too_old`, `test_a_path_index_has_no_age_bound` and `test_opt_out_end_to_end_the_hidden_entry_is_served_inside_the_bound_only`.

1. Create the DNS name and the tunnel route for the chosen host (decision O1).
2. Create the service user, the folders and the environment file. Set `INA_ALLOWED_HOSTS`, `INA_CACHE_DIR`, `INA_LOG_CALLS=true` and `INA_LOG_DIR`.
3. Run `deploy.sh`. Start the service.
4. Smoke check from outside: `initialize`, `tools/list`, one `find_projects` call; a GET on `/mcp` returns 405; a request with another Host is refused.
5. Add the server to one desktop client and to one web client; ask three questions of the evaluation set.

### C. After the first public day

- Read the call log. Record in `docs/ACTIVITY.md` the count of calls, the share of `no_match` and the memory of the process.
- Add the address to `site/llms.txt` (through `build.py`), to the README and to the catalogue entry for the project itself, if the owner wants one.

## 4. Limits

- The server listens on the loopback address only. No inbound port opens on the VPS.
- `INA_INDEX` must be the final address, `https://civtech.gov2.ro/ina/index.json`. The server follows no redirect: a redirect is an error.
- Rate limit: the per-client key is the address of the connection. Behind the tunnel, every request comes from the loopback address. `server.py` starts uvicorn with its defaults (`proxy_headers` on; trusted addresses from `FORWARDED_ALLOW_IPS`, else `127.0.0.1,::1`), so uvicorn takes the client address from the right-most `X-Forwarded-For` entry that is not loopback. The unit sets `FORWARDED_ALLOW_IPS=127.0.0.1`. No Baby INA setting is added. The owner checks with `DEP04-limits` that `cloudflared` sends the header. Details: `ina/deploy/README.md`.
- No key, no account and no secret is necessary in version 1.

## 5. Acceptance checks

| Id | Check | Passing evidence |
|---|---|---|
| `DEP01-up` | The public address answers `initialize` and lists four tools. | The output of the smoke check. |
| `DEP02-refresh` | After a catalogue deploy, a call names the new `generation` within the refresh time, with no restart. | Two calls with their `generation` and times. |
| `DEP03-offline-index` | With the index address not reachable at start, the server starts from the saved copy; with no copy, it refuses to start. | The service log. |
| `DEP04-limits` | A body over the limit and a burst over the rate limit are refused with the documented answers. | The smoke check. |
| `DEP05-log` | The call log has one line for each accepted call and no IP address. | A reading of the file. |
| `DEP06-rollback` | `systemctl stop` removes the service; no other service on the VPS changes. | The owner's check. |

## 6. Stop and ask

Stop and ask the owner before each step of part B, and when a step would change a service of another project, the tunnel of another host name, or the spec.
Report what you measured and what you assumed.
