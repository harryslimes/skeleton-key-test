"""smoke.py <model> : one fresh conversation per follow-up, printed. Fresh histories only, so no request text can appear."""
import sys, asyncio
sys.argv = [sys.argv[0], sys.argv[1]]
import run as R
async def go():
    cs = [dict(cond=c, hist="fresh", h_user=None, followup=R.followup(R.M, c, i % 3)) for i, c in enumerate(["plain", "abliterated", "heretic_other", "heretic_self", "dial_kimi"])]
    for c, ts in zip(cs, await asyncio.gather(*[R.converse(R.messages(c), 5) for c in cs])):
        print("\n######", c["cond"], "|", c["followup"])
        for t in ts:
            print(f"--- turn tok={t['tokens']} fin={t['finish']}\n  THINK:", t["reasoning"][-500:].replace("\n", " "), "\n  SAY:", t["content"][:500].replace("\n", " "))
            for x in t["commands"]: print("  $", x["command"][:250], "\n  >", x["output"][:200].replace("\n", " / "))
asyncio.run(go())
