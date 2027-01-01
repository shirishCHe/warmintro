"""Run first: shows tool docs and each provider's routes and schemas."""
import asyncio, json
from dotenv import load_dotenv
load_dotenv()
import produck, brief

async def main():
    async with produck.streamablehttp_client(produck.URL, headers=produck.headers()) as (r, w, _):
        async with produck.ClientSession(r, w) as s:
            await s.initialize()
            for t in (await s.list_tools()).tools:
                print(t.name, t.description, "\n")
    for p, q, *_ in brief.SOURCES:
        try:
            out = await produck.run("search", brief.find_route_code(q, p), [], p)
            print(f"=== {p}\n{json.dumps(out, indent=1)[:2500]}")
        except produck.CallError as e:
            print(p, "FAILED", e)
asyncio.run(main())
