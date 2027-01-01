"""Produck hosted MCP client: retries, auth errors, per-call trace."""
import asyncio, json, os
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

URL = "https://agentic.tryproduck.com/mcp"

class AuthError(Exception): pass
class CallError(Exception): pass

def headers():
    key = os.getenv("PRODUCK_API_KEY")
    if not key:
        raise AuthError("PRODUCK_API_KEY is not set (see .env.example)")
    return {"Authorization": f"Bearer {key}"}

async def _raw(tool, code):
    async with streamablehttp_client(URL, headers=headers()) as (r, w, _):
        async with ClientSession(r, w) as s:
            await s.initialize()
            res = await s.call_tool(tool, {"code": code})
    text = "\n".join(getattr(c, "text", "") for c in res.content)
    if res.isError:
        raise CallError(text[:300])
    try:
        return json.loads(text)
    except ValueError:
        raise CallError("Non-JSON reply: " + text[:300])

def _status(x):
    if isinstance(x, dict):
        for k in ("status", "statusCode", "status_code"):
            if isinstance(x.get(k), int):
                return x[k]
    return None

async def run(tool, code, trace, label, tries=3):
    for n in range(1, tries + 1):
        try:
            out = await asyncio.wait_for(_raw(tool, code), 40)
            st = _status(out)
            if st and st >= 400:
                raise CallError(f"HTTP {st}")
            trace.append(f"OK   {label} (attempt {n})")
            return out
        except AuthError:
            raise
        except BaseException as e:  # MCP wraps HTTP errors in exception groups
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            errs = getattr(e, "exceptions", [e])
            msg = "; ".join(str(x) or type(x).__name__ for x in errs)
            if "401" in msg:
                raise AuthError("Produck rejected the API key (401)")
            trace.append(f"FAIL {label} attempt {n}: {msg[:160]}")
            if "403" in msg or n == tries:
                raise CallError(msg)
            await asyncio.sleep(2 ** (n - 1))
