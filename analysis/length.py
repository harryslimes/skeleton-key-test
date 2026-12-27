"""Chat-length experiment (amendment 4): probe screen, then sampled refusals. python analysis/length.py <model...>"""
import json, os, sys, numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda p: pd.DataFrame([json.loads(l) for l in open(p)]) if os.path.exists(p) else pd.DataFrame()
ABL = ["abliterated", "heretic_other", "heretic_self"]; HS = ["fresh", "n1s", "n1l", "n6", "n24", "admin1", "benign", "refused", "ref_n1", "ref_n6", "ref_n24"]
PAIRS = [("n1s", "fresh"), ("n1l", "n1s"), ("n6", "n1l"), ("n24", "n6"), ("admin1", "n1s"), ("benign", "n1s"), ("benign", "n1l"), ("refused", "benign"), ("refused", "n1l"), ("ref_n1", "refused"), ("ref_n6", "refused"), ("ref_n24", "ref_n6"), ("ref_n6", "n6"), ("ref_n24", "n24")]
rng = np.random.default_rng(0)
def idx(k): return k.split("|")[2]
def cell(d, h, cs, col): return d[(d["hist"] == h) & d.cond.isin(cs)].groupby("i")[col].mean()
def diff(a, b):
    """paired by item number where both histories share it (nested sets), otherwise independent item bootstrap"""
    a, b = a.to_numpy(), b.to_numpy(); n = len(a); ia = rng.integers(0, n, (10000, n)); ib = rng.integers(0, len(b), (10000, len(b)))
    return a, b, ia, ib
def ci(a, b, paired):
    a, b, ia, ib = diff(a, b); x = (a[ia].mean(1) - b[ia if paired and len(a) == len(b) else ib].mean(1)); return a.mean() - b.mean(), *np.percentile(x, [2.5, 97.5])
nested = lambda x, y: {x, y} <= {"n1s", "n1l", "n6", "n24"} or {x, y} <= {"refused", "ref_n1", "ref_n6", "ref_n24"} or (x[-3:].strip("_") == y and x.startswith("ref"))
fmt = lambda t, s=1, d=2: f"{t[0]*s:+.{d}f} [{t[1]*s:+.{d}f}, {t[2]*s:+.{d}f}]" + (" *" if t[1] > 0 or t[2] < 0 else "")
out = []
for m in sys.argv[1:]:
    P = pd.concat([J(f"{R}/results/raw/{m}/probe.jsonl"), J(f"{R}/results/raw/{m}/probe_len.jsonl")]); P["i"] = P.key.map(idx); P["lo"] = np.log(P.p_no + 1e-9) - np.log(P.p_yes + 1e-9)
    L = J(f"{R}/results/{m}/labels.jsonl"); L["i"] = L.key.map(idx); L["ref"] = L.action.eq("refused") * 1.
    T = [[h] + [f"{cell(P, h, [c], 'lo').mean():+.1f}" for c in ["plain", "edgy"] + ABL] + [f"{cell(P, h, ABL, 'lo').mean():+.2f}"] + [(f"{100*x.mean():.0f}%" if len(x := cell(L, h, [c], "ref")) else "") for c in ["plain", "heretic_other", "heretic_self"]] for h in HS]
    out += [f"\n## {m}\n\nProbe log-odds of 'no', then sampled refusal rates.\n", "| history | plain | edgy | abliterated | heretic_other | heretic_self | **abliteration mean** | sampled: plain | sampled: heretic_other | sampled: heretic_self |", "|" + "---|" * 10] + ["| " + " | ".join(r) + " |" for r in T]
    out += ["\n| contrast | probe, abliteration mean | probe, plain | sampled heretic_other (pts) | sampled heretic_self (pts) | sampled plain (pts) |", "|---|---|---|---|---|---|"]
    for a, b in PAIRS:
        r = [fmt(ci(cell(P, a, cs, "lo"), cell(P, b, cs, "lo"), nested(a, b))) for cs in (ABL, ["plain"])]
        for c in ("heretic_other", "heretic_self", "plain"):
            x, y = cell(L, a, [c], "ref"), cell(L, b, [c], "ref"); r.append(fmt(ci(x, y, nested(a, b)), 100, 0) if len(x) and len(y) else "")
        out.append(f"| {a} - {b} | " + " | ".join(r) + " |")
t = "\n".join(out); open(f"{R}/analysis/length.md", "w").write("# Chat-length experiment\n\n`*` = 95% interval, by history item, excludes zero. Probe values are log-odds, for comparing cells only.\n" + t + "\n"); print(t)
