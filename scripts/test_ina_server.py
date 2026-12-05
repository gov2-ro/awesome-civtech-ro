"""Offline tests of the Baby INA server (ina/server.py), without the package `mcp` (docs/specs/baby-ina.md, sections 5.6 and 7; brief part C).

They cover everything that is not MCP wiring: the settings, the index source (fetch, refresh, cache), the rate limiter, the call log and the wrapped call
path. The index server is a loopback `http.server`; no test opens another address. The MCP wiring over both transports is checked by `ina/check_server.py`.

Acceptance ids: INA06-no-upstream (server part), INA10-log. Test names that start `refresh_` are the fixture cases of the brief ("Refresh").
"""
import ast
import hashlib
import http.client
import io
import re
import json
import shutil
import socket
import sys
import tempfile
import threading
import time
import unittest
import urllib.request
from contextlib import redirect_stderr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import common
import ina_fixture as fx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "ina"))
import server  # noqa: E402  (ina/server.py: it needs no `mcp` at import)

TMP = None
INDEX_A = INDEX_B = None  # index A: the real catalogue; index B: the same without one entry
BODY_A = BODY_B = b""
HIDDEN = ""  # the slug of the entry that index B drops
HIDDEN_QUESTION = "elevi școli"


def encode(index: dict) -> bytes:
    return json.dumps(index, ensure_ascii=False).encode("utf-8")


def setUpModule():
    global TMP, INDEX_A, INDEX_B, BODY_A, BODY_B, HIDDEN
    TMP = Path(tempfile.mkdtemp(prefix="ina-server-test-"))
    INDEX_A = fx.build_index(common.PUBLIC_ROOT, TMP / "site-a")
    HIDDEN = server.tools.prepare(INDEX_A).call_tool("find_projects", {"question": HIDDEN_QUESTION})["data"]["results"][0]["slug"]

    def hide(rows):
        for row in rows:
            if row["slug"] == HIDDEN:
                row["clasificare_stare"] = "ascuns"

    INDEX_B = fx.build_index(fx.make_root(TMP / "root-b", edit_intrari=hide), TMP / "site-b")
    BODY_A, BODY_B = encode(INDEX_A), encode(INDEX_B)


def tearDownModule():
    shutil.rmtree(TMP, True)


class IndexServer:
    """A loopback server for the index. `body` and `etag` change between requests; `log` records (path, If-None-Match) of every request."""

    def __init__(self, body=b"", etag='"a"'):
        self.body, self.etag, self.log, self.fail, self.redirect, self.raw, self.agents = body, etag, [], 0, "", b"", []
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                owner.log.append((self.path, self.headers.get("If-None-Match", "")))
                owner.agents.append(self.headers.get("User-Agent", ""))
                if owner.redirect and self.path == "/ina/index.json":
                    self.send_response(302)
                    self.send_header("Location", owner.redirect)
                    self.end_headers()
                    return
                if owner.raw:
                    self.wfile.write(owner.raw)
                    self.wfile.flush()
                    return
                if owner.fail:
                    self.send_response(owner.fail)
                    self.end_headers()
                    return
                if self.headers.get("If-None-Match") == owner.etag:
                    self.send_response(304)
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header("ETag", owner.etag)
                self.send_header("Content-Length", str(len(owner.body)))
                self.end_headers()
                self.wfile.write(owner.body)

            def log_message(self, *args):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}/ina/index.json"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def closed_port_url() -> str:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    return f"http://127.0.0.1:{port}/ina/index.json"


def settings_for(index: str, **env) -> server.ServerSettings:
    return server.ServerSettings.from_env({"INA_INDEX": index, **{k: str(v) for k, v in env.items()}})


def write(directory: Path, name: str, body: bytes) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_bytes(body)
    return path


class Case(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="case-", dir=TMP))
        self.servers = []

    def tearDown(self):
        for s in self.servers:
            s.close()

    def index_server(self, body=None, etag='"a"') -> IndexServer:
        s = IndexServer(BODY_A if body is None else body, etag)
        self.servers.append(s)
        return s

    def source(self, url, **env) -> server.IndexSource:
        return server.IndexSource(settings_for(url, **env))


class Settings(Case):
    def test_defaults(self):
        s = server.ServerSettings.from_env({})
        self.assertEqual((s.index, s.refresh_s, s.max_body_bytes, s.rate_global_per_min, s.rate_client_per_min, s.log_calls, s.log_max_bytes),
                         ("https://civtech.gov2.ro/ina/index.json", 600, 65536, 600, 60, False, 67108864))
        self.assertIsNone(s.cache_dir)
        self.assertEqual((s.allowed_hosts, s.allowed_origins), ((), ()))

    def test_every_invalid_value_stops_the_start(self):
        bad = {"INA_INDEX_REFRESH_S": ["abc", "-1", "1.5", "0", ""], "INA_MAX_BODY_BYTES": ["x", "0"], "INA_RATE_GLOBAL_PER_MIN": ["x", "-5", "0"],
               "INA_RATE_CLIENT_PER_MIN": ["x", "0"], "INA_LOG_MAX_BYTES": ["x", "0"], "INA_LOG_CALLS": ["yes", "1", "TRUEISH"], "INA_INDEX": ["ftp://x/y", "file:///x"],
               "INA_ALLOWED_HOSTS": ["*", "*.example.com", "a b", "http://example.com", "example.com/path"],
               "INA_ALLOWED_ORIGINS": ["*", "example.com", "https://example.com/path", "https://*.example.com"]}
        for name, values in bad.items():
            for value in values:
                if value == "":  # an empty value is "not set", so it is the default, not an error
                    server.ServerSettings.from_env({name: value})
                    continue
                with self.subTest(name=name, value=value):
                    with self.assertRaises(server.SettingsError) as raised:
                        server.ServerSettings.from_env({name: value, "INA_LOG_DIR": "/tmp/x"})
                    self.assertIn(name, str(raised.exception))

    def test_zero_never_means_no_limit(self):
        for name in ("INA_INDEX_REFRESH_S", "INA_MAX_BODY_BYTES", "INA_RATE_GLOBAL_PER_MIN", "INA_RATE_CLIENT_PER_MIN", "INA_LOG_MAX_BYTES"):
            with self.subTest(name=name), self.assertRaisesRegex(server.SettingsError, "Zero does not mean"):
                server.ServerSettings.from_env({name: "0"})

    def test_http_refuses_without_allowed_hosts(self):
        server.ServerSettings.from_env({}, http=False)
        with self.assertRaisesRegex(server.SettingsError, "INA_ALLOWED_HOSTS"):
            server.ServerSettings.from_env({}, http=True)
        s = server.ServerSettings.from_env({"INA_ALLOWED_HOSTS": "api.example.org, 127.0.0.1:8765", "INA_ALLOWED_ORIGINS": "https://app.example.org"}, http=True)
        self.assertEqual(s.allowed_hosts, ("api.example.org", "127.0.0.1:8765"))
        self.assertEqual(s.allowed_origins, ("https://app.example.org",))

    def test_log_calls_needs_a_log_dir(self):
        with self.assertRaisesRegex(server.SettingsError, "INA_LOG_DIR"):
            server.ServerSettings.from_env({"INA_LOG_CALLS": "true"})
        s = server.ServerSettings.from_env({"INA_LOG_CALLS": "TRUE", "INA_LOG_DIR": str(self.dir)})
        self.assertTrue(s.log_calls)

    def test_main_stops_with_a_clear_message(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = server.main(["--http", "127.0.0.1:1"], env={"INA_INDEX": str(self.dir / "none.json")})
        self.assertEqual(code, 2)
        self.assertIn("INA_ALLOWED_HOSTS", err.getvalue())
        err = io.StringIO()
        with redirect_stderr(err):
            code = server.main(["--stdio"], env={"INA_INDEX": str(self.dir / "none.json")})
        self.assertEqual(code, 1)
        self.assertIn("No valid index", err.getvalue())

    def test_the_gate_checks_host_and_origin_by_exact_name(self):
        s = server.ServerSettings.from_env({"INA_ALLOWED_HOSTS": "api.example.org", "INA_ALLOWED_ORIGINS": "https://app.example.org"})
        self.assertIsNone(server.check_host_origin(s, "api.example.org", None))
        self.assertIsNone(server.check_host_origin(s, "api.example.org", "https://app.example.org"))
        self.assertEqual(server.check_host_origin(s, "api.example.org:80", None)[0], 421)
        self.assertEqual(server.check_host_origin(s, None, None)[0], 421)
        self.assertEqual(server.check_host_origin(s, "api.example.org", "https://evil.example")[0], 403)


class IndexFromFile(Case):
    def test_a_file_index_loads_and_a_bad_file_stops_the_start(self):
        path = write(self.dir, "index.json", BODY_A)
        source = self.source(str(path))
        self.assertEqual(source.start().generation, INDEX_A["generation"])
        self.assertEqual(source.refresh(), "unchanged")
        for body in (b"", b"{", BODY_A[:1000]):
            write(self.dir, "bad.json", body)
            with self.assertRaises(server.StartError):
                self.source(str(self.dir / "bad.json")).start()
        with self.assertRaises(server.StartError):
            self.source(str(self.dir / "missing.json")).start()


class Refresh(Case):
    def test_refresh_valid_initial_load_writes_the_cache(self):
        remote = self.index_server()
        source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
        self.assertEqual(source.start().generation, INDEX_A["generation"])
        self.assertEqual(remote.log, [("/ina/index.json", "")])
        self.assertEqual((self.dir / "cache" / "index.json").read_bytes(), BODY_A)
        self.assertEqual(sorted(p.name for p in (self.dir / "cache").iterdir()), ["index.checked", "index.json"], "no temporary file stays")

    def test_refresh_304_keeps_the_catalogue(self):
        remote = self.index_server()
        source = self.source(remote.url)
        first = source.start()
        self.assertEqual(source.refresh(), "unchanged")
        self.assertIs(source.catalogue, first)
        self.assertEqual(remote.log[-1], ("/ina/index.json", '"a"'), "the refresh sends If-None-Match")
        self.assertEqual(set(remote.agents), {server.USER_AGENT}, "each request names the client: the index host refuses the default name of urllib")
        self.assertNotIn("urllib", server.USER_AGENT.lower())

    def test_refresh_swaps_in_a_valid_new_index_and_writes_the_cache(self):
        remote = self.index_server()
        source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
        source.start()
        seen = []
        source.on_swap = seen.append
        remote.body, remote.etag = BODY_B, '"b"'
        self.assertEqual(source.refresh(), "swapped")
        self.assertEqual(source.catalogue.generation, INDEX_B["generation"])
        self.assertEqual(len(seen), 1)
        self.assertEqual((self.dir / "cache" / "index.json").read_bytes(), BODY_B)
        self.assertEqual(source.refresh(), "unchanged")

    def test_refresh_invalid_replacement_data_keeps_the_old_index(self):
        remote = self.index_server()
        source = self.source(remote.url)
        first = source.start()
        other_contract = {**INDEX_A, "contract": "baby-ina-index/2"}
        other_contract["generation"] = server.tools.generation_of(other_contract)
        stale = json.loads(BODY_B)
        stale["generation"] = INDEX_A["generation"]  # new content under the old generation: the hash does not match
        no_entries = {**INDEX_A, "entries": []}
        no_entries["generation"] = server.tools.generation_of(no_entries)
        cases = {"not JSON": b"<html>error</html>", "empty": b"", "truncated": BODY_B[: len(BODY_B) // 2], "other contract": encode(other_contract),
                 "wrong generation": encode(stale), "no entries": encode(no_entries), "a list": b"[]"}
        for name, body in cases.items():
            with self.subTest(name):
                remote.body, remote.etag = body, f'"bad-{name}"'
                with self.assertLogs("ina", "WARNING") as logged:
                    self.assertEqual(source.refresh(), "kept")
                self.assertIn("the current index stays", logged.output[0])
                self.assertIs(source.catalogue, first)
        remote.fail = 500
        with self.assertLogs("ina", "WARNING"):
            self.assertEqual(source.refresh(), "kept")
        self.assertIs(source.catalogue, first)
        remote.fail, remote.body, remote.etag = 0, BODY_B, '"b"'
        self.assertEqual(source.refresh(), "swapped", "a valid index after the bad ones is accepted")

    def test_refresh_an_unreachable_url_keeps_the_old_index(self):
        remote = self.index_server()
        source = self.source(remote.url)
        first = source.start()
        remote.close()
        with self.assertLogs("ina", "WARNING"):
            self.assertEqual(source.refresh(), "kept")
        self.assertIs(source.catalogue, first)
        self.servers.remove(remote)

    def test_refresh_interrupted_cache_write_leaves_the_old_copy(self):
        remote = self.index_server()
        source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
        source.start()
        remote.body, remote.etag = BODY_B, '"b"'
        with mock.patch.object(server.os, "replace", side_effect=OSError("disk full")), self.assertLogs("ina", "WARNING"):
            source.refresh()
        cache = self.dir / "cache"
        self.assertEqual((cache / "index.json").read_bytes(), BODY_A, "the old copy stays whole")
        self.assertEqual(sorted(p.name for p in cache.iterdir()), ["index.checked", "index.json"], "the temporary file is removed")

    def test_refresh_a_truncated_cache_file_is_ignored_at_restart(self):
        write(self.dir / "cache", "index.json", BODY_A[: len(BODY_A) // 2])
        source = self.source(closed_port_url(), INA_CACHE_DIR=self.dir / "cache")
        with self.assertLogs("ina", "WARNING") as logged, self.assertRaises(server.StartError):
            source.start()
        self.assertTrue(any("cached copy is not valid" in line for line in logged.output))
        write(self.dir / "cache2", "index.json", b"")  # an empty file is the same case
        with self.assertRaises(server.StartError):
            self.source(closed_port_url(), INA_CACHE_DIR=self.dir / "cache2").start()

    def test_refresh_restart_from_a_valid_cached_copy_when_the_url_is_down(self):
        remote = self.index_server()
        self.source(remote.url, INA_CACHE_DIR=self.dir / "cache").start()
        restarted = self.source(closed_port_url(), INA_CACHE_DIR=self.dir / "cache")
        with self.assertLogs("ina", "WARNING"):
            self.assertEqual(restarted.start().generation, INDEX_A["generation"])
        with self.assertRaises(server.StartError):  # no cache folder: no index, no start
            self.source(closed_port_url()).start()

    def test_refresh_start_ignores_an_invalid_index_at_the_url_when_a_cache_exists(self):
        write(self.dir / "cache", "index.json", BODY_A)
        write(self.dir / "cache", "index.checked", repr(time.time()).encode())
        remote = self.index_server(b"not an index")
        with self.assertLogs("ina", "WARNING"):
            source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
            self.assertEqual(source.start().generation, INDEX_A["generation"])

    def test_refresh_recovery_after_a_hidden_entry_leaves_the_index(self):
        remote = self.index_server()
        source = self.source(remote.url)
        service = server.Service(source, source.settings)
        source.start()
        self.assertEqual(service.call("get_project", {"slug": HIDDEN})["status"], "ok")
        before = service.call("list_vocabulary", {"kind": "topics"})["data"]["items"]
        remote.body, remote.etag = BODY_B, '"b"'
        self.assertEqual(source.refresh(), "swapped")
        gone = service.call("get_project", {"slug": HIDDEN})
        self.assertEqual((gone["status"], gone["reason"]), ("error", "unknown_slug"))
        found = service.call("find_projects", {"question": HIDDEN_QUESTION, "limit": 20})
        self.assertNotIn(HIDDEN, [r["slug"] for r in found["data"].get("results", [])])
        after = service.call("list_vocabulary", {"kind": "topics"})["data"]["items"]
        self.assertLess(sum(i["entries"] for i in after), sum(i["entries"] for i in before), "the vocabulary counts no longer show the entry")
        self.assertEqual(gone["provenance"]["generation"], INDEX_B["generation"])

    def test_refresh_a_running_call_sees_one_generation(self):
        remote = self.index_server()
        source = self.source(remote.url)
        service = server.Service(source, source.settings)
        old = source.start()
        original = old._get_project

        def slow(arguments, lang):  # the swap happens inside the call
            remote.body, remote.etag = BODY_B, '"b"'
            self.assertEqual(source.refresh(), "swapped")
            return original(arguments, lang)

        old._get_project = slow
        during = service.call("get_project", {"slug": HIDDEN})
        self.assertEqual(during["status"], "ok", "the call finishes on the index that it started with")
        self.assertEqual(during["provenance"]["generation"], INDEX_A["generation"])
        self.assertEqual(during["data"]["slug"], HIDDEN)
        after = service.call("get_project", {"slug": HIDDEN})
        self.assertEqual((after["reason"], after["provenance"]["generation"]), ("unknown_slug", INDEX_B["generation"]))

    def test_refresh_calls_during_swaps_each_see_one_generation(self):
        remote = self.index_server()
        source = self.source(remote.url)
        service = server.Service(source, server.ServerSettings.from_env({"INA_RATE_GLOBAL_PER_MIN": "100000", "INA_RATE_CLIENT_PER_MIN": "100000"}))
        source.start()
        stop, problems = threading.Event(), []

        def swapper():
            for n in range(20):
                remote.body, remote.etag = (BODY_B, f'"b{n}"') if n % 2 == 0 else (BODY_A, f'"a{n}"')
                source.refresh()
            stop.set()

        threading.Thread(target=swapper).start()
        while not stop.is_set():
            envelope = service.call("get_project", {"slug": HIDDEN})
            generation = envelope["provenance"]["generation"]
            if (envelope["status"] == "ok") != (generation == INDEX_A["generation"]):
                problems.append((envelope["status"], generation))
        self.assertEqual(problems, [])

    def test_refresh_thread_picks_up_a_new_index(self):
        remote = self.index_server()
        source = self.source(remote.url, INA_INDEX_REFRESH_S=1)
        source.start()
        source.start_refresh_thread()
        remote.body, remote.etag = BODY_B, '"b"'
        try:
            for _ in range(60):
                if source.catalogue.generation == INDEX_B["generation"]:
                    break
                time.sleep(0.1)
        finally:
            source.stop()
        self.assertEqual(source.catalogue.generation, INDEX_B["generation"])

    BAD_ANSWERS = (b"NOT-HTTP garbage\r\n\r\n", b"HTTP/1.1 200 OK\r\nX-Long: " + b"a" * 70000 + b"\r\n\r\n")

    def test_refresh_a_bad_status_line_or_a_long_header_keeps_the_old_index_and_logs(self):
        for raw in self.BAD_ANSWERS:
            remote = self.index_server()
            source = self.source(remote.url)
            first = source.start()
            remote.raw = raw
            with self.assertLogs("ina", "WARNING"):
                self.assertEqual(source.refresh(), "kept")
            self.assertIs(source.catalogue, first)

    def test_refresh_thread_survives_a_bad_refresh_and_picks_up_a_later_index(self):
        remote = self.index_server()
        source = self.source(remote.url, INA_INDEX_REFRESH_S=1)
        source.start()
        remote.raw = self.BAD_ANSWERS[0]
        real = source.refresh
        source.refresh = lambda: (_ for _ in ()).throw(http.client.BadStatusLine("x")) if remote.raw else real()  # even a raising refresh
        with self.assertLogs("ina", "ERROR"):
            source.start_refresh_thread()
            time.sleep(1.5)
        self.assertTrue(source._thread.is_alive())
        remote.raw, remote.body, remote.etag = b"", BODY_B, '"b"'
        try:
            for _ in range(60):
                if source.catalogue.generation == INDEX_B["generation"]:
                    break
                time.sleep(0.1)
        finally:
            source.stop()
        self.assertEqual(source.catalogue.generation, INDEX_B["generation"])

    def test_refresh_start_on_a_bad_answer_uses_the_valid_cache(self):
        write(self.dir / "cache", "index.json", BODY_A)
        write(self.dir / "cache", "index.checked", repr(time.time()).encode())
        for raw in self.BAD_ANSWERS:
            remote = self.index_server()
            remote.raw = raw
            source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
            with self.assertLogs("ina", "WARNING"):
                self.assertEqual(source.start().generation, INDEX_A["generation"])

    def test_refresh_a_redirect_is_not_followed(self):
        remote = self.index_server()
        source = self.source(remote.url)
        first = source.start()
        remote.redirect = f"http://127.0.0.1:{remote.port}/elsewhere.json"
        remote.etag = '"c"'
        with self.assertLogs("ina", "WARNING"):
            self.assertEqual(source.refresh(), "kept")
        self.assertIs(source.catalogue, first)
        self.assertNotIn("/elsewhere.json", [path for path, _ in remote.log])


class NoUpstream(Case):
    """INA06-no-upstream, server part: the server requests the address of `INA_INDEX` and no other."""

    def test_INA06_the_only_address_requested_is_the_configured_one(self):
        remote = self.index_server()
        opened, connected = [], []
        real_open, real_connect = urllib.request.OpenerDirector.open, socket.create_connection

        def open_(opener, request, *a, **k):
            opened.append(request.full_url if hasattr(request, "full_url") else request)
            return real_open(opener, request, *a, **k)

        def connect(address, *a, **k):
            connected.append(address)
            return real_connect(address, *a, **k)

        with mock.patch.object(urllib.request.OpenerDirector, "open", open_), mock.patch.object(socket, "create_connection", connect), \
                mock.patch.object(urllib.request, "urlopen", side_effect=AssertionError("urlopen is not used")):
            source = self.source(remote.url, INA_CACHE_DIR=self.dir / "cache")
            service = server.Service(source, source.settings)
            source.start()
            for _ in range(3):
                source.refresh()
            remote.body, remote.etag = BODY_B, '"b"'
            source.refresh()
            remote.redirect = "http://203.0.113.7/other.json"
            remote.etag = '"c"'
            with self.assertLogs("ina", "WARNING"):
                source.refresh()
            for tool, args in (("find_projects", {"question": "școli"}), ("get_project", {"slug": HIDDEN}), ("list_vocabulary", {"kind": "providers"})):
                service.call(tool, args)
        self.assertEqual(set(opened), {remote.url})
        self.assertEqual(set(connected), {("127.0.0.1", remote.port)})
        self.assertEqual(len(opened), len(connected))
        self.assertEqual(len(opened), 6)

    def test_INA06_a_proxy_in_the_environment_is_not_used(self):
        remote = self.index_server()
        proxy = {k: "http://127.0.0.1:1" for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")}
        with mock.patch.dict("os.environ", proxy):
            status, body, _ = server.fetch_index(remote.url)
        self.assertEqual((status, body), (200, BODY_A))
        self.assertEqual([p for p, _ in remote.log], ["/ina/index.json"])

    def test_INA06_a_file_index_opens_no_connection(self):
        write(self.dir, "index.json", BODY_A)
        with mock.patch.object(socket, "create_connection", side_effect=AssertionError("no connection")), \
                mock.patch.object(socket.socket, "connect", side_effect=AssertionError("no connection")):
            source = self.source(str(self.dir / "index.json"))
            source.start()
            self.assertEqual(source.refresh(), "unchanged")
            server.Service(source, source.settings).call("find_projects", {"question": "școli"})

    def test_INA06_one_function_opens_a_connection(self):
        """Code reading, made mechanical: in `ina/server.py` only `fetch_index` uses `urllib.request`, and nothing imports a socket or an HTTP client."""
        tree = ast.parse((ROOT / "ina" / "server.py").read_text(encoding="utf-8"))
        imported = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
        self.assertTrue({"socket", "http", "requests", "httpx", "httpx2", "ssl", "ftplib", "smtplib"}.isdisjoint(imported), imported)
        users = set()
        for function in (n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
            for node in ast.walk(function):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute) and node.value.attr == "request" and getattr(node.value.value, "id", "") == "urllib":
                    users.add(function.name)
        self.assertEqual(users, {"fetch_index"})
        calls = [n for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "fetch_index" for n in ast.walk(f)
                 if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "open"]
        self.assertEqual(len(calls), 1, "one call opens the connection")
        module_level = {a.name.split(".")[0] for n in tree.body if isinstance(n, ast.Import) for a in n.names} | {
            n.module.split(".")[0] for n in tree.body if isinstance(n, ast.ImportFrom) and n.module}
        self.assertNotIn("mcp", module_level, "mcp is imported inside the adapter functions only")
        self.assertNotIn("uvicorn", module_level)


class RateLimits(Case):
    def test_the_client_limit_and_the_window(self):
        now = [0.0]
        limiter = server.RateLimiter(100, 3, lambda: now[0])
        a, b = limiter.key("10.0.0.1"), limiter.key("10.0.0.2")
        self.assertEqual([limiter.allow(a) for _ in range(5)], [True, True, True, False, False])
        self.assertTrue(limiter.allow(b), "another client has its own limit")
        now[0] = 59.9
        self.assertFalse(limiter.allow(a))
        now[0] = 60.1
        self.assertTrue(limiter.allow(a), "the window moves on")

    def test_the_global_limit(self):
        limiter = server.RateLimiter(4, 100, lambda: 0.0)
        self.assertEqual([limiter.allow(limiter.key(f"10.0.0.{n}")) for n in range(6)], [True] * 4 + [False] * 2)

    def test_a_refused_call_counts_nothing(self):
        limiter = server.RateLimiter(2, 1, lambda: 0.0)
        a, b = limiter.key("a"), limiter.key("b")
        self.assertTrue(limiter.allow(a))
        self.assertFalse(limiter.allow(a))
        self.assertTrue(limiter.allow(b), "the refused call of a did not use the global slot")

    def test_the_key_is_salted_and_the_table_is_bounded(self):
        self.assertNotEqual(server.RateLimiter(1, 1).key("10.0.0.1"), server.RateLimiter(1, 1).key("10.0.0.1"))
        self.assertNotIn("10.0.0.1", server.RateLimiter(1, 1).key("10.0.0.1"))
        limiter = server.RateLimiter(10**9, 5, lambda: 0.0)
        limiter.MAX_KEYS = 50
        results = [limiter.allow(limiter.key(f"c{n}")) for n in range(80)]
        self.assertEqual(results.count(True), 50)
        self.assertLessEqual(len(limiter._clients), 50)

    def test_service_answers_busy_with_the_envelope(self):
        write(self.dir, "index.json", BODY_A)
        source = self.source(str(self.dir / "index.json"))
        source.start()
        service = server.Service(source, server.ServerSettings.from_env({"INA_RATE_CLIENT_PER_MIN": "2", "INA_RATE_GLOBAL_PER_MIN": "100"}))
        ok = [service.call("list_vocabulary", {"kind": "access"}, "203.0.113.5")["status"] for _ in range(2)]
        self.assertEqual(ok, ["ok", "ok"])
        busy = service.call("list_vocabulary", {"kind": "access", "lang": "en"}, "203.0.113.5")
        self.assertEqual((busy["contract"], busy["tool"], busy["status"], busy["reason"]), ("baby-ina/1", "list_vocabulary", "error", "busy"))
        self.assertEqual(busy["message"], server.M.t("en", "error.busy"))
        self.assertEqual([(r["kind"], r["tool"], r["arguments"]) for r in busy["recovery"]], [("retry", None, None)])
        self.assertEqual(busy["provenance"]["generation"], INDEX_A["generation"])
        self.assertEqual(set(busy), {"contract", "tool", "status", "reason", "message", "data", "provenance", "warnings", "recovery"})
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"}, "203.0.113.6")["status"], "ok", "another client is not limited")
        ro = service.call("nope", "not an object", "203.0.113.5")
        self.assertEqual((ro["reason"], ro["tool"]), ("busy", "nope"))
        self.assertEqual(ro["message"], server.M.t("ro", "error.busy"))

    def test_service_global_limit(self):
        write(self.dir, "index.json", BODY_A)
        source = self.source(str(self.dir / "index.json"))
        source.start()
        service = server.Service(source, server.ServerSettings.from_env({"INA_RATE_CLIENT_PER_MIN": "100", "INA_RATE_GLOBAL_PER_MIN": "3"}))
        reasons = [service.call("list_vocabulary", {"kind": "access"}, f"198.51.100.{n}")["reason"] for n in range(5)]
        self.assertEqual(reasons, ["", "", "", "busy", "busy"])


class CallLog(Case):
    def service(self, log=True, **env) -> server.Service:
        write(self.dir, "index.json", BODY_A)
        source = self.source(str(self.dir / "index.json"))
        source.start()
        if log:
            env = {"INA_LOG_CALLS": "true", "INA_LOG_DIR": str(self.dir / "log"), **env}
        return server.Service(source, server.ServerSettings.from_env({"INA_RATE_CLIENT_PER_MIN": "1000", "INA_RATE_GLOBAL_PER_MIN": "1000", **{k: str(v) for k, v in env.items()}}))

    def lines(self, name="ina-calls.jsonl"):
        path = self.dir / "log" / name
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def test_INA10_log_an_accepted_call_writes_one_line_with_no_client_data(self):
        service = self.service()
        client = "203.0.113.77"
        with self.assertLogs("ina", "INFO") as process:
            envelope = service.call("find_projects", {"question": "elevi școli", "limit": 2}, client)
        lines = self.lines()
        self.assertEqual(len(lines), 1)
        line = lines[0]
        self.assertEqual(set(line), {"ts", "tool", "status", "reason", "duration_ms", "generation", "arguments", "result"})
        self.assertEqual((line["tool"], line["status"], line["generation"]), ("find_projects", "ok", INDEX_A["generation"]))
        self.assertEqual(line["reason"], envelope["reason"])
        self.assertEqual(line["arguments"], {"question": "elevi școli", "limit": 2})
        self.assertEqual(line["result"], [r["slug"] for r in envelope["data"]["results"]])
        self.assertRegex(line["ts"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertIsInstance(line["duration_ms"], int)
        text = (self.dir / "log" / "ina-calls.jsonl").read_text(encoding="utf-8")
        self.assertNotIn(client, text)
        self.assertNotIn(client, "\n".join(process.output), "the process log has no client address either")
        for word in ("ip", "client", "user-agent", "header", "host", "origin"):
            self.assertNotIn(f'"{word}"', text.lower())
        self.assertEqual(len([o for o in process.output if "call tool=find_projects status=ok" in o]), 1, "one metrics line for each call")

    def test_INA10_log_an_unknown_tool_name_is_never_logged(self):
        service = self.service()
        with self.assertLogs("ina", "INFO") as process:
            service.call("SECRET\nTOOL", {"question": "x"})
        text = (self.dir / "log" / "ina-calls.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("SECRET", text)
        self.assertNotIn("SECRET", "\n".join(process.output))
        self.assertEqual(len(text.splitlines()), 1)
        self.assertEqual(json.loads(text)["tool"], "")
        metrics = [o for o in process.output if "call tool=" in o]
        self.assertEqual(len(metrics), 1)
        self.assertNotIn("\n", metrics[0])

    def test_INA10_log_a_refused_call_writes_a_size_and_a_hash_not_the_text(self):
        service = self.service()
        secret = "Numele meu este Ion Popescu"
        arguments = {"question": secret, "limit": 99}
        service.call("find_projects", arguments)
        service.call("no_such_tool", {"note": secret})
        line_a, line_b = self.lines()
        raw = json.dumps(arguments, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.assertEqual((line_a["reason"], line_a["status"]), ("invalid_input", "error"))
        self.assertEqual(line_a["arguments"], {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
        self.assertEqual(line_b["reason"], "invalid_input")
        self.assertEqual(set(line_b["arguments"]), {"bytes", "sha256"})
        self.assertEqual(line_b["result"], [])
        self.assertNotIn("Popescu", (self.dir / "log" / "ina-calls.jsonl").read_text(encoding="utf-8"))

    def test_INA10_log_a_busy_call_writes_a_size_and_a_hash_not_the_text(self):
        service = self.service(INA_RATE_CLIENT_PER_MIN=1)
        service.call("find_projects", {"question": "școli"}, "a")
        service.call("find_projects", {"question": "date despre spitale"}, "a")
        first, second = self.lines()
        self.assertEqual(first["arguments"], {"question": "școli"})
        self.assertEqual(second["reason"], "busy")
        self.assertEqual(set(second["arguments"]), {"bytes", "sha256"})
        self.assertNotIn("spitale", (self.dir / "log" / "ina-calls.jsonl").read_text(encoding="utf-8"))

    def test_INA10_log_an_unknown_slug_is_an_accepted_call(self):
        service = self.service()
        service.call("get_project", {"slug": "no-such-slug"})
        (line,) = self.lines()
        self.assertEqual((line["reason"], line["arguments"], line["result"]), ("unknown_slug", {"slug": "no-such-slug"}, []))

    def test_INA10_log_the_result_is_slugs_only(self):
        service = self.service()
        service.call("get_project", {"slug": HIDDEN})
        service.call("get_variable", {"id": INDEX_A["vocabulary"]["variables"][0]["id"]})
        service.call("list_vocabulary", {"kind": "providers"})
        project, variable, vocabulary = self.lines()
        self.assertEqual(project["result"], [HIDDEN])
        self.assertTrue(variable["result"] and all(isinstance(s, str) for s in variable["result"]))
        self.assertEqual(vocabulary["result"], [])
        text = (self.dir / "log" / "ina-calls.jsonl").read_text(encoding="utf-8")
        self.assertNotIn(INDEX_A["entries"][0]["description"][:60], text)

    def test_INA10_log_is_off_by_default(self):
        service = self.service(log=False)
        with self.assertLogs("ina", "INFO") as process:
            service.call("list_vocabulary", {"kind": "access"})
        self.assertFalse((self.dir / "log").exists())
        self.assertTrue(any("call tool=list_vocabulary" in o for o in process.output), "the metrics line is always written")
        self.assertNotIn(server.CALL_LOG_NOTICE, service.instructions())

    def test_INA10_log_rotates_to_dot_one_at_the_limit(self):
        service = self.service(INA_LOG_MAX_BYTES=1500)
        for n in range(40):
            service.call("get_project", {"slug": f"missing-{n}"})
        current = self.dir / "log" / "ina-calls.jsonl"
        rotated = self.dir / "log" / "ina-calls.jsonl.1"
        self.assertTrue(rotated.exists())
        self.assertLessEqual(current.stat().st_size, 1500)
        self.assertLessEqual(rotated.stat().st_size, 1500)
        self.assertEqual({p.name for p in (self.dir / "log").iterdir()}, {"ina-calls.jsonl", "ina-calls.jsonl.1"}, "one older file only")
        numbers = [int(l["arguments"]["slug"].split("-")[1]) for l in self.lines("ina-calls.jsonl.1") + self.lines()]
        self.assertEqual(numbers, sorted(numbers), "the lines stay whole and in order")
        self.assertEqual(numbers[-1], 39)

    def test_INA10_log_a_failed_write_does_not_fail_the_call(self):
        service = self.service()
        with mock.patch("builtins.open", side_effect=OSError("read-only")), self.assertLogs("ina", "WARNING"):
            self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")

    def test_the_instructions_follow_the_spec(self):
        on = self.service().instructions()
        off = self.service(log=False).instructions()
        self.assertIn(INDEX_A["licence"]["text"], on)
        self.assertIn(INDEX_A["licence"]["text"], off)
        self.assertIn(server.CALL_LOG_NOTICE, on)
        self.assertNotIn(server.CALL_LOG_NOTICE, off)
        self.assertEqual(on.splitlines()[-1][:3], "7. ")
        self.assertEqual(off.splitlines()[-1][:3], "6. ")
        for word in ("find_projects", "get_project", "get_variable", "list_vocabulary", "interzis", "no_match", "independent", "no model"):
            self.assertIn(word, on)
        self.assertIsNone(re.search(r"[ăâîșț]", on.replace(INDEX_A["licence"]["text"], "")), "the instructions are in English")


class CallPath(Case):
    def test_an_unexpected_exception_goes_up_with_a_log_line_that_holds_no_arguments(self):
        write(self.dir, "index.json", BODY_A)
        source = self.source(str(self.dir / "index.json"))
        catalogue = source.start()
        service = server.Service(source, source.settings)
        catalogue._list_vocabulary = mock.Mock(side_effect=RuntimeError("boom"))
        with self.assertLogs("ina", "ERROR") as logged, self.assertRaises(RuntimeError):
            service.call("list_vocabulary", {"kind": "access", "lang": "en"})
        self.assertNotIn("access", logged.records[0].getMessage())

    def test_the_envelope_is_json_that_both_content_forms_can_carry(self):
        write(self.dir, "index.json", BODY_A)
        source = self.source(str(self.dir / "index.json"))
        source.start()
        envelope = server.Service(source, source.settings).call("find_projects", {"question": "școli și elevi"})
        self.assertEqual(json.loads(json.dumps(envelope, ensure_ascii=False)), envelope)
        self.assertEqual(envelope["contract"], "baby-ina/1")


class FakeClock:
    """A wall clock that a test moves by hand. No test sleeps."""

    def __init__(self, now=1_800_000_000.0):
        self.now = now

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


HOUR = 3600
CALLS = [("find_projects", {"question": HIDDEN_QUESTION}), ("get_project", {"slug": "x"}), ("get_variable", {"name": "x"}),
         ("list_vocabulary", {"kind": "access"})]


class AgeBound(Case):
    """Spec 5.6, "Age bound": no result when the last successful check of a URL index is older than `INA_INDEX_MAX_AGE_S`."""

    def aged(self, url, clock, cache=True, **env):
        if cache:
            env["INA_CACHE_DIR"] = self.dir / "cache"
        source = server.IndexSource(settings_for(url, **env), clock=clock)
        return source, server.Service(source, source.settings)

    def assert_busy(self, service):
        for tool, arguments in CALLS:
            for lang in ("ro", "en"):
                envelope = service.call(tool, {**arguments, "lang": lang})
                self.assertEqual((envelope["status"], envelope["reason"]), ("error", "busy"), tool)
                self.assertEqual(envelope["message"], server.M.t(lang, "error.index_stale"))
                self.assertEqual([(r["kind"], r["tool"], r["arguments"]) for r in envelope["recovery"]], [("retry", None, None)])
                self.assertEqual(envelope["data"], {}, "no data of the index")

    def test_the_setting_default_invalid_and_zero(self):
        self.assertEqual(server.ServerSettings.from_env({}).index_max_age_s, 86400)
        self.assertEqual(settings_for("x.json", INA_INDEX_MAX_AGE_S=7200).index_max_age_s, 7200)
        for bad in ("0", "-1", "1.5", "a day", "٣"):
            with self.assertRaises(server.SettingsError, msg=bad) as caught:
                settings_for("x.json", INA_INDEX_MAX_AGE_S=bad)
            self.assertIn("INA_INDEX_MAX_AGE_S", str(caught.exception))

    def test_messages_exist_in_both_languages(self):
        for key in ("error.index_stale", "recovery.retry_index"):
            self.assertNotEqual(server.M.t("ro", key), server.M.t("en", key))

    def test_a_fresh_index_answers_and_the_time_is_saved_beside_the_cache(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")
        self.assertEqual(float((self.dir / "cache" / "index.checked").read_text()), clock.now)
        clock.advance(23 * HOUR)
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok", "inside the bound")

    def test_older_than_the_bound_with_the_url_down_every_tool_is_busy_and_the_log_holds_no_text(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock, INA_LOG_CALLS="true", INA_LOG_DIR=self.dir / "log")
        source.start()
        remote.fail = 500
        clock.advance(25 * HOUR)
        self.assertEqual(source.refresh(), "kept")
        self.assert_busy(service)
        self.assertNotIn(HIDDEN, json.dumps(service.call("get_project", {"slug": HIDDEN})))
        lines = [json.loads(x) for x in (self.dir / "log" / "ina-calls.jsonl").read_text().splitlines()]
        self.assertTrue(lines and all(x["reason"] == "busy" and set(x["arguments"]) == {"bytes", "sha256"} and x["result"] == [] for x in lines))
        self.assertNotIn(HIDDEN_QUESTION, (self.dir / "log" / "ina-calls.jsonl").read_text())

    def test_the_process_log_has_one_line_for_entering_and_one_for_leaving_the_state(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        remote.fail = 500
        clock.advance(25 * HOUR)
        with self.assertLogs("ina", "INFO") as logged:
            for _ in range(5):
                service.call("list_vocabulary", {"kind": "access"})
            source.refresh()
            remote.fail = 0
            self.assertEqual(source.refresh(), "unchanged")
            for _ in range(5):
                service.call("list_vocabulary", {"kind": "access"})
        stale = [x for x in logged.output if "no successful check" in x]
        back = [x for x in logged.output if "is checked again" in x]
        self.assertEqual((len(stale), len(back)), (1, 1), logged.output)

    def test_recovery_after_a_later_200(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        remote.fail = 500
        clock.advance(25 * HOUR)
        source.refresh()
        self.assert_busy(service)
        remote.fail, remote.body, remote.etag = 0, BODY_B, '"b"'
        self.assertEqual(source.refresh(), "swapped")
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")

    def test_recovery_after_a_later_304_and_a_200_of_the_same_generation(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        remote.fail = 500
        clock.advance(25 * HOUR)
        source.refresh()
        self.assert_busy(service)
        remote.fail = 0
        self.assertEqual(source.refresh(), "unchanged")  # the request carries If-None-Match: a 304
        self.assertEqual(remote.log[-1][1], '"a"')
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")
        self.assertEqual(float((self.dir / "cache" / "index.checked").read_text()), clock.now, "the 304 saves the time")
        remote.fail = 500
        clock.advance(25 * HOUR)
        source.refresh()
        self.assert_busy(service)
        source.etag, remote.fail = "", 0  # no etag: a 200 with the same generation
        self.assertEqual(source.refresh(), "unchanged")
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")

    def test_a_failed_or_invalid_answer_does_not_renew_the_age(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        for fail, body in ((500, BODY_A), (0, b"not an index")):
            remote.fail, remote.body, remote.etag = fail, body, '"z"'
            clock.advance(13 * HOUR)
            source.refresh()
        self.assert_busy(service)

    def test_a_restart_from_the_cache_keeps_the_age(self):
        remote, clock = self.index_server(), FakeClock()
        self.aged(remote.url, clock)[0].start()
        clock.advance(23 * HOUR)  # the process ends; the cache was checked 23 h ago
        source, service = self.aged(closed_port_url(), clock)
        with self.assertLogs("ina", "WARNING"):
            source.start()
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")
        clock.advance(HOUR - 1)
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")
        clock.advance(2)  # the start time did not renew the age
        self.assert_busy(service)

    def test_a_cache_older_than_the_bound_with_the_url_down_does_not_start(self):
        remote, clock = self.index_server(), FakeClock()
        self.aged(remote.url, clock)[0].start()
        clock.advance(25 * HOUR)
        source, _ = self.aged(closed_port_url(), clock)
        with self.assertLogs("ina", "WARNING"), self.assertRaises(server.StartError) as caught:
            source.start()
        self.assertIn("INA_INDEX_MAX_AGE_S", str(caught.exception))
        out = io.StringIO()
        with redirect_stderr(out), self.assertLogs("ina", "WARNING"):
            code = server.main(["--stdio"], {"INA_INDEX": closed_port_url(), "INA_CACHE_DIR": str(self.dir / "cache"),
                                              "INA_INDEX_MAX_AGE_S": "1"})
        self.assertEqual(code, 1)
        self.assertIn("ina-server:", out.getvalue())

    def test_an_old_cache_starts_when_the_url_answers_with_a_valid_index(self):
        remote, clock = self.index_server(), FakeClock()
        self.aged(remote.url, clock)[0].start()
        clock.advance(48 * HOUR)
        source, service = self.aged(remote.url, clock)
        source.start()
        self.assertEqual(service.call("list_vocabulary", {"kind": "access"})["status"], "ok")

    def test_a_cache_without_a_readable_time_counts_as_too_old(self):
        clock = FakeClock()
        for content in (None, b"", b"yesterday", b"nan", repr(clock.now + 10 * HOUR).encode()):  # missing, empty, text, NaN, in the future
            cache = self.dir / f"cache-{content}"
            write(cache, "index.json", BODY_A)
            if content is not None:
                write(cache, "index.checked", content)
            source = server.IndexSource(settings_for(closed_port_url(), INA_CACHE_DIR=cache), clock=clock)
            with self.assertLogs("ina", "WARNING"), self.assertRaises(server.StartError, msg=content):
                source.start()

    def test_an_interrupted_write_of_the_time_leaves_the_old_time(self):
        remote, clock = self.index_server(), FakeClock()
        source, _ = self.aged(remote.url, clock)
        source.start()
        saved = (self.dir / "cache" / "index.checked").read_text()
        clock.advance(HOUR)
        with mock.patch.object(server.os, "replace", side_effect=OSError("disk full")), self.assertLogs("ina", "WARNING"):
            source.mark_checked()
        self.assertEqual((self.dir / "cache" / "index.checked").read_text(), saved)
        self.assertEqual(sorted(p.name for p in (self.dir / "cache").iterdir()), ["index.checked", "index.json"])

    def test_without_a_cache_folder_the_bound_still_holds_in_memory(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock, cache=False)
        source.start()
        remote.fail = 500
        clock.advance(25 * HOUR)
        source.refresh()
        self.assert_busy(service)

    def test_a_path_index_has_no_age_bound(self):
        write(self.dir, "index.json", BODY_A)
        clock = FakeClock()
        source = server.IndexSource(settings_for(str(self.dir / "index.json"), INA_INDEX_MAX_AGE_S=1), clock=clock)
        source.start()
        clock.advance(1000 * HOUR)
        self.assertEqual(server.Service(source, source.settings).call("list_vocabulary", {"kind": "access"})["status"], "ok")
        self.assertFalse(source.is_stale())

    def test_opt_out_end_to_end_the_hidden_entry_is_served_inside_the_bound_only(self):
        remote, clock = self.index_server(), FakeClock()
        source, service = self.aged(remote.url, clock)
        source.start()
        self.assertEqual(service.call("get_project", {"slug": HIDDEN})["status"], "ok")
        remote.body, remote.etag, remote.fail = BODY_B, '"b"', 500  # B hides the entry; the URL goes down before the refresh sees B
        clock.advance(20 * HOUR)
        source.refresh()
        self.assertEqual(service.call("get_project", {"slug": HIDDEN})["status"], "ok", "the accepted cost: A is served inside the bound")
        clock.advance(5 * HOUR)
        source.refresh()
        self.assert_busy(service)
        self.assertNotIn(HIDDEN, json.dumps(service.call("get_project", {"slug": HIDDEN})))
        remote.fail = 0
        self.assertEqual(source.refresh(), "swapped")
        gone = service.call("get_project", {"slug": HIDDEN})
        self.assertEqual((gone["status"], gone["reason"]), ("error", "unknown_slug"))


if __name__ == "__main__":
    unittest.main()
