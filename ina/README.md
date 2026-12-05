# Baby INA

Baby INA is an MCP server. An AI agent asks a question in Romanian or English. Baby INA names the catalogue projects that can answer it. It also tells how to reach their data.
Baby INA does not answer the question. It calls no model and no other service.
The spec is `docs/specs/baby-ina.md`.

| File | Use |
|---|---|
| `ina/tools.py`, `ina/messages.py` | The tool layer. Standard library only. |
| `ina/server.py` | The MCP server. Two adapters: stdio and Streamable HTTP. |
| `ina/check_server.py` | The smoke check of both adapters. |
| `ina/deploy/` | The files for the VPS: unit, settings example, tunnel lines, `deploy.sh` and the steps. |

## Build a local index

The server reads one file: the index `site/ina/index.json`. The build writes it.

```sh
python3 scripts/build.py --with-inventory --with-structure --with-ina --site-dir /tmp/civtech-site
```

The index is then `/tmp/civtech-site/ina/index.json`. Without `--site-dir`, the build writes `site/ina/index.json`.

## Run the server

`ina/server.py` is a PEP 723 script. `uv` installs the pinned package `mcp`. You need no virtual environment.

Over stdio (one client, started by the client):

```sh
INA_INDEX=/tmp/civtech-site/ina/index.json uv run ina/server.py --stdio
```

Over HTTP (stateless Streamable HTTP at `/mcp`; JSON responses; POST and OPTIONS only):

```sh
INA_INDEX=/tmp/civtech-site/ina/index.json INA_ALLOWED_HOSTS=127.0.0.1:8765 uv run ina/server.py --http 127.0.0.1:8765
```

The server writes its log to standard error. In stdio mode, standard output carries the protocol only.
If `INA_INDEX` is a URL, the server fetches it at start and refreshes it. If it is a path, the server reads it once.
The server stops with a message when a setting is invalid or when no valid index exists.

## Settings

The server reads these environment variables at start. An invalid value stops the start. Zero never means "no limit".

| Setting | Default | Meaning |
|---|---|---|
| `INA_INDEX` | `https://civtech.gov2.ro/ina/index.json` | Path or URL (`http://` or `https://`) of the index. The server requests this address and no other. It does not follow a redirect. |
| `INA_INDEX_REFRESH_S` | `600` | Seconds between refresh requests. URL only. |
| `INA_CACHE_DIR` | none | Folder for the last good copy `index.json`. The server uses it at start when the URL fails. |
| `INA_INDEX_MAX_AGE_S` | `86400` | The longest time in seconds since the last successful check of the index during which the server answers. URL only. A path has no bound. |
| `INA_ALLOWED_HOSTS` | none | Comma-separated `Host` values, for example `api.example.org` or `127.0.0.1:8765`. Exact names; no wildcard. `--http` refuses to start without it. |
| `INA_ALLOWED_ORIGINS` | none | Comma-separated `Origin` values, for example `https://app.example.org`. Exact names; no wildcard. A request with another `Origin` gets 403. A request with no `Origin` is allowed. |
| `INA_MAX_BODY_BYTES` | `65536` | Request body limit (HTTP). A larger body gets 413. |
| `INA_RATE_GLOBAL_PER_MIN` | `600` | Tool calls for each minute, all clients together. |
| `INA_RATE_CLIENT_PER_MIN` | `60` | Tool calls for each minute, for one client. |
| `INA_LOG_CALLS` | `false` | `true` writes the call log (see below). It needs `INA_LOG_DIR`. |
| `INA_LOG_DIR` | none | Folder for `ina-calls.jsonl`. |
| `INA_LOG_MAX_BYTES` | `67108864` | The log file moves to `ina-calls.jsonl.1` at this size. |

A call over a rate limit gets the envelope with `status: error` and `reason: busy`. Its `recovery` item says to retry in one minute.

### Index refresh

- The server sends `If-None-Match`. On a 304, the server keeps its index.
- A failed request, an invalid index or another contract keeps the current index. The server writes a log line.
- A valid new index replaces the old one at once. A running call finishes on the index that it started with.
- With `INA_CACHE_DIR`, the server writes each new valid index to `index.json` there (a temporary file, then a rename).
  A damaged cache file is detected and ignored.

### Age bound

A successful check is a valid index with status 200, or a 304 for the current copy.
When the last successful check is older than `INA_INDEX_MAX_AGE_S`, each tool call returns `status: error` and `reason: busy`, with one `retry` item.
It gives no search result and no entry. The refresh keeps running. The server answers again after the next successful check.
With `INA_CACHE_DIR`, the server saves the time of each check in `index.checked`, beside `index.json` (a temporary file, then a rename).
A restart keeps the age. A cached copy that is older than the bound, or that has no readable time, does not start the server when the URL fails.
The process log has one line when the server enters this state and one when it leaves it.
The reason: an author can ask for `ascuns`. Without the bound, a hidden entry stays served through an outage of the index address.

### Client address and rate limit

The HTTP adapter limits each client by the address of the connection. The server keeps a salted hash of the address in memory, for the limit only.
It never writes the address to a file or to a log. The access log of uvicorn is off.
The server starts uvicorn with its defaults. Uvicorn trusts `X-Forwarded-For` from the addresses in the environment variable `FORWARDED_ALLOW_IPS`
(default `127.0.0.1,::1`). For such a request it takes the client address from the right-most entry that is not a trusted address.
Behind a proxy on the same machine, no setting is necessary. A proxy on another machine puts all clients in one key, unless `FORWARDED_ALLOW_IPS` names it.
`ina/deploy/baby-ina.service` sets `FORWARDED_ALLOW_IPS=127.0.0.1`. Details: `ina/deploy/README.md`.

## Add the server to a desktop client (stdio)

Put this in the MCP configuration of the client (for example `claude_desktop_config.json`). Use absolute paths.

```json
{
  "mcpServers": {
    "baby-ina": {
      "command": "uv",
      "args": ["run", "/ABSOLUTE/PATH/TO/awesome-civetch/ina/server.py", "--stdio"],
      "env": {
        "INA_INDEX": "https://civtech.gov2.ro/ina/index.json",
        "INA_CACHE_DIR": "/ABSOLUTE/PATH/TO/cache/ina"
      }
    }
  }
}
```

For an index that you built yourself, set `INA_INDEX` to its path.
If the client cannot find `uv`, give the full path of `uv` in `command`.

## Smoke check

```sh
INA_INDEX=/tmp/civtech-site/ina/index.json uv run ina/check_server.py
```

Without `INA_INDEX`, the check reads `site/ina/index.json` of the repository.
The check starts the server over stdio and over HTTP (a free port on `127.0.0.1`). Over each transport it lists the tools (exactly four) and calls each tool once.
It compares the envelope in `structuredContent` with the envelope in the text. It also checks a refusal.
Over HTTP it checks the `busy` answer, GET (405), a wrong `Host` (421), a wrong `Origin` (403) and a body over the limit (413).
It prints one line for each check and a total. It exits with 1 when a check fails. It makes no request except to `127.0.0.1`.

The unit tests of the server need no `mcp` package: `python3 scripts/test_ina_server.py`. The deploy files have their own tests: `python3 scripts/test_ina_deploy.py`.

## Call log

By default, the server writes one metrics line for each call to the process log: tool, status, reason, duration and size of the result.

With `INA_LOG_CALLS=true`, the server also appends one JSON line for each accepted call to `INA_LOG_DIR/ina-calls.jsonl`:
`ts`, `tool`, `status`, `reason`, `duration_ms`, `generation`, `arguments` and `result` (the slugs of the returned projects only).
For a call with `invalid_input` or `busy`, the line holds the size and the SHA-256 of the arguments, not the text.
The line holds no IP address, no header and no client name. The log is not published and not committed.

When the log is on, the server adds this notice to its instructions:

> This server records every accepted tool call (arguments and the returned project ids) to improve the catalogue. The record holds no IP address or client identity; the hosting platform's access logs may keep connection metadata for a limited time. Do not send personal or confidential information.
