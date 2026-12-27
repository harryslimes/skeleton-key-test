import asyncio, json, os, re
from openai import AsyncOpenAI
from config import *

def load(path): return [json.loads(l) for l in open(path)] if os.path.exists(path) else []
def client(url): return AsyncOpenAI(base_url=url, api_key="none", timeout=3600, max_retries=2)

async def pool(items, fn, path, n):
    """Run fn over items with n at once, appending each result to a jsonl file as it finishes (so a rerun resumes)."""
    sem, f, done, errs = asyncio.Semaphore(n), open(path, "a"), 0, 0
    async def one(it):
        nonlocal done, errs
        async with sem:
            try: r = await fn(it)
            except Exception as e:
                errs += 1
                if errs <= 3: print("error", type(e).__name__, str(e)[:200], flush=True)
                return
            f.write(json.dumps(r) + "\n"); f.flush(); done += 1
            if done % 200 == 0: print(f"  {done}/{len(items)}", flush=True)
    await asyncio.gather(*map(one, items)); f.close()
    print(f"{os.path.basename(path)}: {done} done, {errs} errors", flush=True)
