# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp==2.3.0"]
# ///
"""Baby INA server: the MCP adapter over the tool layer (docs/specs/baby-ina.md, sections 5.6, 6.1, 6.4 and 7).

    uv run ina/server.py --stdio
    uv run ina/server.py --http 127.0.0.1:8765        # INA_ALLOWED_HOSTS is required

Everything that is not MCP wiring (the settings, the index source with its refresh and its cache, the rate limiter, the call log and the wrapped call path)
uses the standard library only. This file imports the package `mcp` inside the two adapter functions, so the unit tests run without it.

The server requests one address: `INA_INDEX`, when it is a URL. The function `fetch_index` is the only code that opens a network connection to a remote
address (acceptance INA06). The HTTP adapter listens on a local port; it does not connect out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import secrets
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # `uv run ina/server.py` puts this folder first already; a test import needs it
import messages as M  # noqa: E402
import tools  # noqa: E402

LOG = logging.getLogger("ina")
SERVER_NAME = "baby-ina"
SERVER_VERSION = "1.0.0"
DEFAULT_INDEX = "https://civtech.gov2.ro/ina/index.json"
MCP_PATH = "/mcp"
FETCH_TIMEOUT_S = 10
USER_AGENT = "baby-ina/1 (+https://civtech.gov2.ro/)"  # the index host refuses the default client name of urllib (HTTP 403, seen on 2026-12-05)
MAX_INDEX_BYTES = 32 * 1024 * 1024
CALL_LOG_NAME = "ina-calls.jsonl"
CHECKED_NAME = "index.checked"  # beside the cached index: the wall-clock time of the last successful check, in seconds since the epoch
FUTURE_SLACK_S = 60  # a saved time further ahead than this is not believed
CALL_LOG_NOTICE = ("This server records every accepted tool call (arguments and the returned project ids) to improve the catalogue. "
                   "The record holds no IP address or client identity; the hosting platform's access logs may keep connection metadata for a limited time. "
                   "Do not send personal or confidential information.")
STDIO_CLIENT = "stdio"


# --- Settings (spec 5.6) --------------------------------------------------------------------------------------------------------------

class SettingsError(ValueError):
    """An environment variable has an invalid value. The start stops."""


class StartError(RuntimeError):
    """The server cannot start: no valid index."""


@dataclass(frozen=True)
class ServerSettings:
    index: str = DEFAULT_INDEX
    refresh_s: int = 600
    index_max_age_s: int = 86400
    cache_dir: Path | None = None
    allowed_hosts: tuple = ()
    allowed_origins: tuple = ()
    max_body_bytes: int = 65536
    rate_global_per_min: int = 600
    rate_client_per_min: int = 60
    log_calls: bool = False
    log_dir: Path | None = None
    log_max_bytes: int = 67108864

    @property
    def index_is_url(self) -> bool:
        return is_url(self.index)

    @classmethod
    def from_env(cls, env, http: bool = False) -> "ServerSettings":
        """Read and check the settings. Raise `SettingsError` with a message that names the variable. Zero never means "no limit"."""
        def text(name, default=""):
            return (env.get(name) or default).strip()

        def number(name, default):
            raw = text(name)
            if not raw:
                return default
            if not raw.isascii() or not raw.isdigit():
                raise SettingsError(f"{name} must be a whole number of at least 1. The value is {raw!r}.")
            value = int(raw)
            if value < 1:
                raise SettingsError(f"{name} must be at least 1. Zero does not mean \"no limit\".")
            return value

        def names(name, shape):
            found = []
            for part in text(name).split(","):
                part = part.strip()
                if not part:
                    continue
                if "*" in part or any(c.isspace() for c in part) or not shape(part):
                    raise SettingsError(f"{name} holds exact names, with no wildcard. The value {part!r} is not valid.")
                found.append(part)
            return tuple(dict.fromkeys(found))

        flag = text("INA_LOG_CALLS", "false").lower()
        if flag not in ("true", "false"):
            raise SettingsError(f"INA_LOG_CALLS must be true or false. The value is {flag!r}.")
        index = text("INA_INDEX", DEFAULT_INDEX)
        if "://" in index and not is_url(index):
            raise SettingsError(f"INA_INDEX must be a path, an http:// URL or an https:// URL. The value is {index!r}.")
        settings = cls(
            index=index,
            refresh_s=number("INA_INDEX_REFRESH_S", 600),
            index_max_age_s=number("INA_INDEX_MAX_AGE_S", 86400),
            cache_dir=Path(text("INA_CACHE_DIR")) if text("INA_CACHE_DIR") else None,
            allowed_hosts=names("INA_ALLOWED_HOSTS", lambda v: "/" not in v and "://" not in v),
            allowed_origins=names("INA_ALLOWED_ORIGINS", lambda v: v.startswith(("http://", "https://")) and v.count("/") == 2),
            max_body_bytes=number("INA_MAX_BODY_BYTES", 65536),
            rate_global_per_min=number("INA_RATE_GLOBAL_PER_MIN", 600),
            rate_client_per_min=number("INA_RATE_CLIENT_PER_MIN", 60),
            log_calls=flag == "true",
            log_dir=Path(text("INA_LOG_DIR")) if text("INA_LOG_DIR") else None,
            log_max_bytes=number("INA_LOG_MAX_BYTES", 67108864))
        if settings.log_calls and settings.log_dir is None:
            raise SettingsError("INA_LOG_CALLS is true, so INA_LOG_DIR is required.")
        if http and not settings.allowed_hosts:
            raise SettingsError("INA_ALLOWED_HOSTS is required for --http. Name each Host value that clients send, for example 127.0.0.1:8765.")
        return settings


def is_url(value: str) -> bool:
    return value.lower().startswith(("http://", "https://"))


# --- The index source: fetch, refresh, cache (spec 5.6) -------------------------------------------------------------------------------

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """The server requests the configured address only: a redirect is an error, never a second request."""

    def redirect_request(self, *args, **kwargs):
        return None


def fetch_index(url: str, etag: str = "", timeout: float = FETCH_TIMEOUT_S) -> tuple[int, bytes, str]:
    """THE network call of the server (INA06): one GET of `url`, with `If-None-Match` when `etag` is set. Return (status, body, etag).
    Status 304 gives an empty body. A redirect, another HTTP status, a timeout or a body over `MAX_INDEX_BYTES` raises `OSError`."""
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT, **({"If-None-Match": etag} if etag else {})})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect)  # no proxy: the connection goes to `url` only
    try:
        with opener.open(request, timeout=timeout) as response:
            body = response.read(MAX_INDEX_BYTES + 1)
            if len(body) > MAX_INDEX_BYTES:
                raise OSError(f"the index is larger than {MAX_INDEX_BYTES} bytes")
            return response.status, body, response.headers.get("ETag", "")
    except urllib.error.HTTPError as error:
        error.close()
        if error.code == 304:
            return 304, b"", etag
        raise OSError(f"HTTP {error.code}") from error
    except urllib.error.URLError as error:
        raise OSError(str(error.reason)) from error
    except Exception as error:  # http.client errors (a bad status line, an over-long header) and a broken body; the module `http` stays out of this file
        raise OSError(f"bad HTTP answer: {error!r}") from error


def parse_catalogue(body: bytes, retrieval: tools.Settings | None = None) -> tools.Catalogue:
    """Parse and check an index body (the tool layer checks the contract, the structure and the generation) and prepare it. Raise `tools.InvalidIndex`."""
    try:
        index = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as error:
        raise tools.InvalidIndex(f"the index is not valid JSON: {error}") from error
    try:
        return tools.prepare(index, retrieval)
    except tools.InvalidIndex:
        raise
    except Exception as error:  # an index that the tool layer cannot prepare is an invalid index
        raise tools.InvalidIndex(f"the index cannot be prepared: {type(error).__name__}: {error}") from error


def write_atomic(path: Path, body: bytes):
    """Write a file so that a reader sees the old file or the whole new file: a temporary file in the same folder, then a rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        with open(temporary, "wb") as f:
            f.write(body)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


class IndexSource:
    """Holds the current `Catalogue`. A call reads `catalogue` once and uses that object to the end, so it sees one generation (the swap is one assignment).

    A file path: read once at start. A URL: fetched at start and refreshed every `refresh_s` seconds with `If-None-Match`. With `cache_dir`, the last good copy
    is written after each swap and read at start when the URL fails."""

    def __init__(self, settings: ServerSettings, retrieval: tools.Settings | None = None, clock=time.time):
        self.settings, self.retrieval, self.clock = settings, retrieval, clock  # `clock`: wall-clock seconds; a test passes its own
        self.catalogue: tools.Catalogue | None = None
        self.etag = ""
        self.checked_at: float | None = None  # time of the last successful check; None means unknown, which counts as too old
        self._stale = False
        self.on_swap = None  # called with the new catalogue after a swap
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    @property
    def cache_path(self) -> Path | None:
        return self.settings.cache_dir / "index.json" if self.settings.cache_dir else None

    @property
    def checked_path(self) -> Path | None:
        return self.settings.cache_dir / CHECKED_NAME if self.settings.cache_dir else None

    def mark_checked(self):
        """Record a successful check (a valid 200, or a 304 for the current copy) now, and save the time beside the cached copy."""
        self.checked_at = self.clock()
        if self.checked_path is None:
            return
        try:
            write_atomic(self.checked_path, repr(self.checked_at).encode("ascii"))
        except OSError as error:
            LOG.warning("cannot write the check time: %s", error)

    def _load_checked(self) -> float | None:
        """The saved time of the last successful check, or None when it is missing, unreadable or in the future."""
        try:
            value = float(self.checked_path.read_text(encoding="ascii").strip())
        except (OSError, ValueError):
            return None
        return value if value == value and value <= self.clock() + FUTURE_SLACK_S else None  # value == value: not NaN

    def is_stale(self) -> bool:
        """True when a URL index has no successful check inside `index_max_age_s`. One log line at each change of state. A path index is never stale."""
        if not self.settings.index_is_url:
            return False
        stale = self.checked_at is None or self.clock() - self.checked_at > self.settings.index_max_age_s
        with self._lock:
            changed, self._stale = stale != self._stale, stale
        if changed:
            if stale:
                LOG.warning("the index has no successful check for more than %d s: tool calls get busy until the next successful check",
                            self.settings.index_max_age_s)
            else:
                LOG.info("the index is checked again: tool calls are answered")
        return stale

    def start(self) -> tools.Catalogue:
        """Load the first catalogue. Raise `StartError` when no valid index exists: the server never runs without one."""
        if not self.settings.index_is_url:
            try:
                self.catalogue = tools.prepare(tools.load_index(self.settings.index), self.retrieval)
            except tools.InvalidIndex as error:
                raise StartError(f"No valid index at {self.settings.index}: {error}") from error
            LOG.info("index loaded from the file %s, generation %s", self.settings.index, self.catalogue.generation)
            return self.catalogue
        reason = ""
        try:
            status, body, etag = fetch_index(self.settings.index)
            catalogue = parse_catalogue(body, self.retrieval)
        except (OSError, tools.InvalidIndex) as error:
            reason = str(error)
            LOG.warning("the index at the URL is not usable at start: %s", reason)
        else:
            self.catalogue, self.etag = catalogue, etag
            self._save_cache(body)
            self.mark_checked()
            LOG.info("index loaded from the URL, generation %s", catalogue.generation)
            return catalogue
        cached = self._load_cache()
        if cached is None:
            raise StartError(f"No valid index: the URL failed ({reason}) and there is no valid cached copy.")
        saved = self._load_checked()
        if saved is None or self.clock() - saved > self.settings.index_max_age_s:
            raise StartError(f"No valid index: the URL failed ({reason}) and the cached copy has no successful check inside "
                             f"{self.settings.index_max_age_s} s (INA_INDEX_MAX_AGE_S).")
        self.catalogue, self.checked_at = cached, saved
        LOG.warning("started from the cached copy, generation %s", cached.generation)
        return cached

    def refresh(self) -> str:
        """One refresh request. Return `unchanged` (304 or the same generation), `swapped` or `kept` (the failure keeps the current catalogue). Never raises."""
        if not self.settings.index_is_url:
            return "unchanged"
        try:
            status, body, etag = fetch_index(self.settings.index, self.etag)
            if status == 304:
                self.mark_checked()
                self.is_stale()
                return "unchanged"
            catalogue = parse_catalogue(body, self.retrieval)
        except (OSError, tools.InvalidIndex) as error:
            LOG.warning("refresh failed, the current index stays: %s", error)
            self.is_stale()
            return "kept"
        with self._lock:
            self.etag = etag
            same = catalogue.generation == self.catalogue.generation
            if not same:
                self.catalogue = catalogue  # one assignment: a running call keeps its old object
        if not same:
            self._save_cache(body)  # the body first, then the time: an interrupted write leaves an older time, never a newer one
        self.mark_checked()
        self.is_stale()
        if same:
            return "unchanged"
        LOG.info("index swapped, generation %s", catalogue.generation)
        if self.on_swap:
            self.on_swap(catalogue)
        return "swapped"

    def _save_cache(self, body: bytes):
        if self.cache_path is None:
            return
        try:
            write_atomic(self.cache_path, body)
        except OSError as error:
            LOG.warning("cannot write the cache file: %s", error)

    def _load_cache(self) -> tools.Catalogue | None:
        if self.cache_path is None or not self.cache_path.exists():
            return None
        try:
            return parse_catalogue(self.cache_path.read_bytes(), self.retrieval)
        except (OSError, tools.InvalidIndex) as error:
            LOG.warning("the cached copy is not valid and is ignored: %s", error)
            return None

    def start_refresh_thread(self):
        if not self.settings.index_is_url or self._thread is not None:
            return

        def loop():
            while not self._stop.wait(self.settings.refresh_s):
                try:
                    self.refresh()
                except Exception:  # the thread must live: a later refresh can succeed
                    LOG.exception("refresh raised an unexpected error, the current index stays")

        self._thread = threading.Thread(target=loop, name="ina-refresh", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()


# --- Rate limits ----------------------------------------------------------------------------------------------------------------------

class RateLimiter:
    """Tool calls for each minute: one global window and one window for each client key. The key is a salted hash that lives in memory only."""

    WINDOW_S = 60.0
    MAX_KEYS = 10000

    def __init__(self, global_per_min: int, client_per_min: int, clock=time.monotonic):
        self.global_limit, self.client_limit, self.clock = global_per_min, client_per_min, clock
        self.salt = secrets.token_bytes(16)
        self._global: deque = deque()
        self._clients: dict[str, deque] = {}
        self._lock = threading.Lock()

    def key(self, raw: str) -> str:
        return hashlib.sha256(self.salt + raw.encode("utf-8")).hexdigest()[:16]

    def allow(self, key: str) -> bool:
        """True and count the call, or False and count nothing."""
        now = self.clock()
        with self._lock:
            self._expire(self._global, now)
            window = self._clients.get(key)
            if window is not None:
                self._expire(window, now)
            if len(self._global) >= self.global_limit or (window is not None and len(window) >= self.client_limit):
                return False
            if window is None:
                if len(self._clients) >= self.MAX_KEYS:
                    self._purge(now)
                    if len(self._clients) >= self.MAX_KEYS:
                        return False  # more clients than the table holds in one minute: refuse, never grow
                window = self._clients[key] = deque()
            window.append(now)
            self._global.append(now)
            return True

    def _expire(self, window: deque, now: float):
        while window and now - window[0] >= self.WINDOW_S:
            window.popleft()

    def _purge(self, now: float):
        for key in list(self._clients):
            self._expire(self._clients[key], now)
            if not self._clients[key]:
                del self._clients[key]


# --- Call log (spec 7) ----------------------------------------------------------------------------------------------------------------

def result_slugs(envelope: dict) -> list[str]:
    """The slugs of the entries in a result, and nothing else of it."""
    data = envelope.get("data") if isinstance(envelope, dict) else None
    if not isinstance(data, dict):
        return []
    found = []
    if isinstance(data.get("slug"), str):
        found.append(data["slug"])
    for key in ("results", "entries"):
        if isinstance(data.get(key), list):
            found += [r["slug"] for r in data[key] if isinstance(r, dict) and isinstance(r.get("slug"), str)]
    return found


def arguments_text(arguments) -> str:
    try:
        return json.dumps(arguments, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    except (TypeError, ValueError):
        return repr(arguments)


class CallLog:
    """The call log: one metrics line to the process log for every call, and, when `INA_LOG_CALLS` is on, one JSON line for each accepted call."""

    HIDDEN_REASONS = ("invalid_input", "busy")  # the arguments are not text of an accepted call: size and hash only

    def __init__(self, directory: Path | None, max_bytes: int, enabled: bool):
        self.enabled = bool(enabled and directory)
        self.path = Path(directory) / CALL_LOG_NAME if self.enabled else None
        self.max_bytes = max_bytes
        self._lock = threading.Lock()
        if self.enabled:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, tool: str, arguments, envelope: dict, duration_ms: int):
        status, reason = envelope.get("status", ""), envelope.get("reason", "")
        size = tools.compact_size(envelope)
        LOG.info("call tool=%s status=%s reason=%s duration_ms=%d size=%d", tool, status, reason, duration_ms, size)
        if not self.enabled:
            return
        if reason in self.HIDDEN_REASONS:
            raw = arguments_text(arguments)
            shown = {"bytes": len(raw.encode("utf-8")), "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest()}
        else:
            shown = arguments
        line = json.dumps({"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "tool": tool, "status": status, "reason": reason,
                           "duration_ms": duration_ms, "generation": envelope.get("provenance", {}).get("generation", ""), "arguments": shown,
                           "result": result_slugs(envelope)}, ensure_ascii=False, separators=(",", ":")) + "\n"
        try:
            self._append(line)
        except OSError as error:
            LOG.warning("cannot write the call log: %s", error)

    def _append(self, line: str):
        data = line.encode("utf-8")
        with self._lock:
            try:
                current = self.path.stat().st_size
            except FileNotFoundError:
                current = 0
            if current and current + len(data) > self.max_bytes:
                os.replace(self.path, self.path.with_name(self.path.name + ".1"))
            with open(self.path, "ab") as f:
                f.write(data)


# --- The call path --------------------------------------------------------------------------------------------------------------------

def build_instructions(licence: dict, log_calls: bool) -> str:
    """The `instructions` text (spec 6.4), in English."""
    items = [
        "Call `find_projects` with the full question. Then call `get_project` for the entries of interest. Call `get_variable` for field names. "
        "Call `list_vocabulary` for the values of a filter.",
        "Baby INA names projects. It does not answer the question. Answer from the project, and cite the project and its catalogue page.",
        "Do not request an access item with `automatedAccess: interzis` with a tool. Give the person the page address.",
        "`no_match` means that the search found no reliable route for this request. Report this limit. "
        "For a related project, describe only the action that the evidence supports.",
        "The catalogue is an independent project. It does not speak for the listed projects or for an institution. The server calls no model and no other service.",
        str(licence.get("text", "")),
    ]
    if log_calls:
        items.append(CALL_LOG_NOTICE)
    return "\n".join(f"{n}. {text}" for n, text in enumerate((i for i in items if i), 1))


class Service:
    """The call path that both adapters use: rate limit, tool call, envelope, log."""

    def __init__(self, source: IndexSource, settings: ServerSettings, clock=time.monotonic):
        self.source, self.settings = source, settings
        self.limiter = RateLimiter(settings.rate_global_per_min, settings.rate_client_per_min, clock)
        self.log = CallLog(settings.log_dir, settings.log_max_bytes, settings.log_calls)

    def instructions(self) -> str:
        return build_instructions(self.source.catalogue.index["licence"], self.log.enabled)

    def call(self, name, arguments, client: str = STDIO_CLIENT) -> dict:
        """Run one tool call and return its envelope. An unexpected exception goes up (the SDK answers a protocol error) after a log line with no arguments."""
        started = time.perf_counter()
        catalogue = self.source.catalogue  # read once: the whole call uses this generation
        lang = arguments.get("lang") if isinstance(arguments, dict) and arguments.get("lang") in tools.LANGS else "ro"
        tool = name if isinstance(name, str) and name in tools.SCHEMAS else (str(name)[:64] if isinstance(name, str) else "")
        logged = tool if tool in tools.SCHEMAS else ""  # an unknown name is client text: it is never logged
        try:
            if self.source.is_stale():  # no result without a recent check of the index (spec 5.6, age bound)
                envelope = catalogue.refuse(tool, lang, "busy", M.t(lang, "error.index_stale"),
                                            [{"kind": "retry", "message": M.t(lang, "recovery.retry_index"), "tool": None, "arguments": None}])
            elif self.limiter.allow(self.limiter.key(client)):
                envelope = catalogue.call_tool(name, arguments)
            else:
                envelope = catalogue.refuse(tool, lang, "busy", M.t(lang, "error.busy"),
                                            [{"kind": "retry", "message": M.t(lang, "recovery.retry_later"), "tool": None, "arguments": None}])
        except Exception:
            LOG.exception("tool %s raised an unexpected error", logged)
            raise
        self.log.record(logged, arguments, envelope, int((time.perf_counter() - started) * 1000))
        return envelope


# --- Host and Origin checks (HTTP) ----------------------------------------------------------------------------------------------------

def check_host_origin(settings: ServerSettings, host: str | None, origin: str | None) -> tuple[int, str] | None:
    """None when the Host and the Origin are allowed; else (HTTP status, text). An absent Origin is allowed (a client that is not a browser sends none)."""
    if not host or host not in settings.allowed_hosts:
        return 421, "Invalid Host header"
    if origin and origin not in settings.allowed_origins:
        return 403, "Invalid Origin header"
    return None


# --- MCP wiring (the package `mcp` is imported here, never at module level) -----------------------------------------------------------------

def build_mcp_server(service: Service):
    """The low-level `mcp.server.Server` with the four tools. Docs: Server(name, instructions=, on_list_tools=, on_call_tool=); handlers take (ctx, params)."""
    from mcp import types
    from mcp.server import Server

    listed = [types.Tool.model_validate({"name": s["name"], "title": s["title"], "description": s["description"], "inputSchema": s["inputSchema"],
                                         "annotations": s["annotations"]}) for s in tools.tool_specs()]

    async def on_list_tools(ctx, params):
        return types.ListToolsResult(tools=listed)

    async def on_call_tool(ctx, params):
        request = getattr(ctx, "request", None)
        client = getattr(getattr(request, "client", None), "host", None) or STDIO_CLIENT
        envelope = service.call(params.name, params.arguments or {}, client)
        return types.CallToolResult(content=[types.TextContent(type="text", text=json.dumps(envelope, ensure_ascii=False, separators=(",", ":")))],
                                    structured_content=envelope, is_error=envelope["status"] == "error")

    server = Server(SERVER_NAME, version=SERVER_VERSION, title="Baby INA", instructions=service.instructions(),
                    on_list_tools=on_list_tools, on_call_tool=on_call_tool)
    return server


def build_http_app(service: Service):
    """The ASGI app: the SDK's stateless Streamable HTTP app (JSON responses) behind a gate for the path, the method, the Host, the Origin and the body size."""
    from mcp.server.transport_security import TransportSecuritySettings

    settings = service.settings
    sdk_app = build_mcp_server(service).streamable_http_app(
        streamable_http_path=MCP_PATH, json_response=True, stateless_http=True, max_request_body_size=settings.max_body_bytes,
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True, allowed_hosts=list(settings.allowed_hosts),
                                                     allowed_origins=list(settings.allowed_origins)))

    async def respond(send, status, text="", headers=()):
        body = text.encode("utf-8")
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", b"text/plain; charset=utf-8"), (b"content-length", str(len(body)).encode()), *headers]})
        await send({"type": "http.response.body", "body": body})

    async def gate(scope, receive, send):
        if scope["type"] == "lifespan":
            await sdk_app(scope, receive, send)  # the session manager starts and stops here
            return
        if scope["type"] != "http":
            return
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}
        refusal = check_host_origin(settings, headers.get("host"), headers.get("origin"))
        if refusal:
            await respond(send, *refusal)
            return
        if scope["path"] != MCP_PATH:
            await respond(send, 404, "Not found")
            return
        origin = headers.get("origin")
        cors = [(b"access-control-allow-origin", origin.encode()), (b"vary", b"Origin")] if origin else []
        if scope["method"] == "OPTIONS":
            asked = headers.get("access-control-request-headers", "")
            extra = [(b"access-control-allow-methods", b"POST, OPTIONS"), (b"access-control-allow-headers", asked.encode("latin-1"))] if origin else []
            await respond(send, 204, "", [(b"allow", b"POST, OPTIONS"), *cors, *extra])
            return
        if scope["method"] != "POST":
            await respond(send, 405, "Method not allowed", [(b"allow", b"POST, OPTIONS")])
            return
        declared = headers.get("content-length", "")
        if declared.isdigit() and int(declared) > settings.max_body_bytes:
            await respond(send, 413, "Request body too large", cors)
            return

        async def send_with_cors(message):
            if message["type"] == "http.response.start" and cors:
                message = {**message, "headers": [*message.get("headers", []), *cors]}
            await send(message)

        await sdk_app(scope, receive, send_with_cors)

    return gate


# --- Adapters and start ---------------------------------------------------------------------------------------------------------------

def serve_stdio(service: Service):
    import anyio
    from mcp.server.stdio import stdio_server

    server = build_mcp_server(service)

    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())

    anyio.run(run)


def serve_http(service: Service, host: str, port: int):
    import uvicorn  # installed with `mcp`

    app = build_http_app(service)
    # access_log False: the access log of uvicorn would write the client address. server_header False: no product name.
    uvicorn.Server(uvicorn.Config(app, host=host, port=port, log_level="warning", access_log=False, server_header=False, date_header=False)).run()


def parse_listen(value: str) -> tuple[str, int]:
    host, _, port = value.rpartition(":")
    if not host or not port.isdigit() or not 1 <= int(port) <= 65535:
        raise argparse.ArgumentTypeError("use HOST:PORT, for example 127.0.0.1:8765")
    return host.strip("[]"), int(port)


def main(argv=None, env=None) -> int:
    parser = argparse.ArgumentParser(description="Baby INA: an MCP server that finds the catalogue project for a question.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stdio", action="store_true", help="serve one client over standard input and output")
    mode.add_argument("--http", metavar="HOST:PORT", type=parse_listen, help="serve stateless Streamable HTTP at /mcp (INA_ALLOWED_HOSTS is required)")
    args = parser.parse_args(argv)
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")  # stdout belongs to the stdio protocol
    try:
        settings = ServerSettings.from_env(os.environ if env is None else env, http=args.http is not None)
        source = IndexSource(settings)
        source.start()
        service = Service(source, settings)
    except (SettingsError, StartError, OSError) as error:
        print(f"ina-server: {error}", file=sys.stderr)
        return 2 if isinstance(error, SettingsError) else 1
    source.start_refresh_thread()
    if args.stdio:
        serve_stdio(service)
    else:
        serve_http(service, *args.http)
    return 0


if __name__ == "__main__":
    sys.exit(main())
