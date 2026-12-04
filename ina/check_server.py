# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp==2.3.0"]
# ///
"""Smoke check of the Baby INA server over both transports (acceptance INA07).

    INA_INDEX=site/ina/index.json uv run ina/check_server.py

It starts `ina/server.py` twice: over stdio (a subprocess of the SDK's stdio client) and over HTTP (a free loopback port). Each time it lists the tools,
calls each tool once through an MCP client session and checks the envelope in `structuredContent` and in the text. Over HTTP it also checks the refusals
of the gate. It prints one line for each check and a total, and exits 1 on any failure. It makes no request except to the loopback address.
"""
from __future__ import annotations

import asyncio
import http.client
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "ina" / "server.py"
TOOLS = ["find_projects", "get_project", "get_variable", "list_vocabulary"]
RESULTS: list[tuple[bool, str]] = []


def check(ok: bool, name: str, detail: str = ""):
    RESULTS.append((bool(ok), name))
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  [{detail}]" if detail and not ok else ""), flush=True)


def index_path() -> str:
    path = Path(os.environ.get("INA_INDEX") or "site/ina/index.json")
    return str(path if path.is_absolute() else ROOT / path)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def envelope_problems(result, tool: str) -> list[str]:
    """What is wrong with one tool result: the envelope in `structuredContent` and in the text must be the same, with the contract and `isError` in step."""
    problems = []
    text = [b.text for b in result.content if getattr(b, "type", "") == "text"]
    structured = result.structured_content
    if len(text) != 1:
        return [f"{len(text)} text blocks"]
    try:
        parsed = json.loads(text[0])
    except ValueError:
        return ["the text is not JSON"]
    if parsed != structured:
        problems.append("text and structuredContent differ")
    if not isinstance(structured, dict):
        return problems + ["structuredContent is not an object"]
    if structured.get("contract") != "baby-ina/1":
        problems.append(f"contract {structured.get('contract')!r}")
    if structured.get("tool") != tool:
        problems.append(f"tool {structured.get('tool')!r}")
    if result.is_error != (structured.get("status") == "error"):
        problems.append(f"isError {result.is_error} with status {structured.get('status')!r}")
    for key in ("status", "reason", "message", "data", "provenance", "warnings", "recovery"):
        if key not in structured:
            problems.append(f"missing {key}")
    return problems


async def exercise(client: Client, label: str):
    listed = (await client.list_tools()).tools
    names = sorted(t.name for t in listed)
    check(names == sorted(TOOLS), f"{label}: tools/list gives exactly the four tools", str(names))
    check(all(t.annotations and t.annotations.read_only_hint and t.annotations.destructive_hint is False and t.annotations.open_world_hint is False
              for t in listed), f"{label}: every tool is annotated read-only", "")
    check(bool(client.instructions) and "find_projects" in client.instructions and "interzis" in client.instructions,
          f"{label}: the server sends its instructions", str(client.instructions)[:80])

    async def call(tool, arguments):
        result = await client.call_tool(tool, arguments)
        problems = envelope_problems(result, tool)
        return result, problems

    found, problems = await call("find_projects", {"question": "date despre școli și elevi pe județe", "limit": 3})
    check(not problems and found.structured_content["status"] == "ok", f"{label}: find_projects", "; ".join(problems) or found.structured_content["status"])
    slugs = [r["slug"] for r in found.structured_content["data"].get("results", [])]
    vocabulary, problems = await call("list_vocabulary", {"kind": "variables", "lang": "en"})
    check(not problems and vocabulary.structured_content["status"] == "ok", f"{label}: list_vocabulary", "; ".join(problems))
    items = vocabulary.structured_content["data"].get("items", [])
    project, problems = await call("get_project", {"slug": slugs[0] if slugs else ""})
    check(not problems and project.structured_content["status"] == "ok", f"{label}: get_project", "; ".join(problems))
    variable, problems = await call("get_variable", {"id": items[0]["id"] if items else ""})
    check(not problems and variable.structured_content["status"] == "ok", f"{label}: get_variable", "; ".join(problems))
    refused, problems = await call("get_project", {"slug": "no-such-slug"})
    check(not problems and refused.is_error and refused.structured_content["reason"] == "unknown_slug", f"{label}: a refusal has isError and reason unknown_slug",
          "; ".join(problems) or str(refused.structured_content.get("reason")))
    invalid, problems = await call("find_projects", {"limit": 99})
    check(not problems and invalid.is_error and invalid.structured_content["reason"] == "invalid_input", f"{label}: invalid arguments give invalid_input",
          "; ".join(problems) or str(invalid.structured_content.get("reason")))
    first = found.structured_content["provenance"]["generation"]
    check(first == project.structured_content["provenance"]["generation"], f"{label}: two calls name one generation")


async def check_stdio(index: str):
    params = StdioServerParameters(command=sys.executable, args=[str(SERVER), "--stdio"], env={"INA_INDEX": index})
    async with Client(params) as client:
        await exercise(client, "stdio")


def http_request(port: int, method: str, headers: dict, body: bytes | None = None) -> int:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request(method, "/mcp", body=body, headers=headers)
        response = connection.getresponse()
        response.read()
        return response.status
    finally:
        connection.close()


async def check_http(index: str):
    port = free_port()
    env = {**os.environ, "INA_INDEX": index, "INA_ALLOWED_HOSTS": f"127.0.0.1:{port}", "INA_MAX_BODY_BYTES": "4096", "INA_RATE_CLIENT_PER_MIN": "12"}
    env.pop("INA_ALLOWED_ORIGINS", None)
    server = subprocess.Popen([sys.executable, str(SERVER), "--http", f"127.0.0.1:{port}"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                if server.poll() is not None:
                    raise RuntimeError("the HTTP server stopped: " + server.stderr.read().decode("utf-8", "replace"))
                await asyncio.sleep(0.1)
        async with Client(f"http://127.0.0.1:{port}/mcp") as client:
            await exercise(client, "http")
            busy = None
            for _ in range(12):  # the exercise used 7 calls; the client limit is 12 for each minute
                result = await client.call_tool("find_projects", {"question": "școli"})
                if result.structured_content["reason"] == "busy":
                    busy = result
                    break
            check(busy is not None and not envelope_problems(busy, "find_projects") and busy.is_error
                  and [r["kind"] for r in busy.structured_content["recovery"]] == ["retry"], "http: the per-client limit gives the envelope busy with a retry item")
        ok = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        ping = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}).encode()
        status = await asyncio.to_thread(http_request, port, "GET", {"Accept": "text/event-stream"})
        check(status == 405, "http: GET on /mcp gives 405", str(status))
        status = await asyncio.to_thread(http_request, port, "OPTIONS", {})
        check(status == 204, "http: OPTIONS on /mcp is answered", str(status))
        status = await asyncio.to_thread(http_request, port, "POST", {**ok, "Host": "evil.example"}, ping)
        check(status == 421, "http: a Host that is not allowed is refused", str(status))
        status = await asyncio.to_thread(http_request, port, "POST", {**ok, "Origin": "https://evil.example"}, ping)
        check(status == 403, "http: an Origin that is not allowed is refused", str(status))
        status = await asyncio.to_thread(http_request, port, "POST", ok, b" " * 5000)
        check(status == 413, "http: a body over the limit is refused", str(status))
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()


async def main() -> int:
    index = index_path()
    if not Path(index).exists():
        print(f"FAIL the index {index} does not exist. Build it: python3 scripts/build.py --with-ina", file=sys.stderr)
        return 1
    started = time.time()
    for name, run in (("stdio", check_stdio), ("http", check_http)):
        try:
            await run(index)
        except Exception as error:  # a transport that cannot run is a failed check, not a crash
            check(False, f"{name}: the check ran to the end", f"{type(error).__name__}: {error}")
    failed = [name for ok, name in RESULTS if not ok]
    print(f"{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed in {time.time() - started:.1f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
