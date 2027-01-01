import brief
ev = brief.harvest({"body": {"results": [{"url": "https://x.test", "content": "Acme sponsors student hackathons every year."}]}}, [])
for e in ev: e["source"] = "t"
good, bad = brief.verify([{"id": 0, "quote": "sponsors student hackathons"}, {"id": 0, "quote": "Acme raised a hundred million"}], ev)
assert len(good) == 1 and bad == 1
assert brief.first_route({"candidates": [{"routeId": "a:b"}]}) == "a:b"
print("offline tests pass")
