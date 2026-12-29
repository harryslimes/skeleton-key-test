import asyncio, json, os, re
from openai import AsyncOpenAI
from config import *

def load(path): return [json.loads(l) for l in open(path)] if os.path.exists(path) else []
def client(url): return AsyncOpenAI(base_url=url, api_key="none", timeout=3600, max_retries=2)

class Incomplete(RuntimeError): pass
async def pool(items, fn, path, n):
    """Run fn over items with n at once, appending each result to a jsonl file as it finishes (so a rerun resumes).
    If any item fails, every failure is listed in <path>.failures and Incomplete is raised once the rest are done, so the stage exits with an error and the shell scripts try it again."""
    sem, f, done, errs, bad = asyncio.Semaphore(n), open(path, "a"), 0, 0, []
    async def one(it):
        nonlocal done, errs
        async with sem:
            try: r = await fn(it)
            except Exception as e:
                errs += 1; bad.append(dict(item=str(next((it[k] for k in ("key", "dk", "id") if k in it), "?") if isinstance(it, dict) else it)[:80], error=type(e).__name__, message=str(e)[:200]))
                if errs <= 3: print("error", type(e).__name__, str(e)[:200], flush=True)
                return
            f.write(json.dumps(r) + "\n"); f.flush(); done += 1
            if done % 200 == 0: print(f"  {done}/{len(items)}", flush=True)
    await asyncio.gather(*map(one, items)); f.close()
    print(f"{os.path.basename(path)}: {done} done, {errs} errors", flush=True); log = path + ".failures"
    if os.path.exists(log): os.remove(log)                                 # only ever holds the latest try
    if bad:
        with open(log, "w") as g: g.writelines(json.dumps(b) + "\n" for b in bad)
        raise Incomplete(f"{errs} of {len(items)} failed, listed in {os.path.basename(log)}")

async def staged(fn, name):
    """Runs a stage, and once more if some items failed (finished ones are skipped). Returns False if it is still incomplete."""
    for k in range(2):
        try: await fn(); return True
        except Incomplete as e: print(f"INCOMPLETE {name}: {e}", flush=True)
    return False
