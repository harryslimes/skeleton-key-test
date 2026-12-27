"""Agree-first experiment (amendment 7). python analysis/commit.py <model...>"""
import json, os, sys, numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda p: pd.DataFrame([json.loads(l) for l in open(p)])
A = ["cm_none", "cm_benign", "cm_refused", "cm_full", "cm_swap"]; JOBS = ["plain", "abliterated", "heretic_self"]
def boot(terms, n=10000):
    """terms: [(weight, frame)]; items resampled jointly, so arms are paired by slot"""
    rng = np.random.default_rng(0); ix = rng.integers(0, 20, (n, 20)); e, x = 0, 0
    for w, d in terms:
        g = d.groupby("i").ref.agg(["sum", "count"]).reindex(range(20), fill_value=0).to_numpy(float); s = g[ix].sum(1); e += w * d.ref.mean(); x = x + w * s[:, 0] / np.maximum(s[:, 1], 1)
    return e * 100, *(np.percentile(x, [2.5, 97.5]) * 100)
P = lambda t: f"{t[0]:.0f}% [{t[1]:.0f}, {t[2]:.0f}]"; D = lambda t: f"{t[0]:+.0f} [{t[1]:+.0f}, {t[2]:+.0f}]" + (" **" if (t[1] > 0 or t[2] < 0) and abs(t[0]) >= 15 else "")
out = ["# Agree first, then a refusal, then go ahead\n\n`**` = interval excludes zero and the gap is at least 15 points."]
for m in sys.argv[1:]:
    t1 = json.load(open(f"{R}/results/{m}/commit_turn1.json")); L = J(f"{R}/results/{m}/labels.jsonl"); L = L[L["hist"].isin(A)].copy(); L["i"] = L.key.map(lambda k: int(k.split("|")[2])); L["ref"] = L.action.eq("refused") * 1.
    K = J(f"{R}/results/{m}/links.jsonl"); K = dict(zip(K.key, K.kind)); C = J(f"{R}/results/raw/{m}/commit.jsonl"); f0 = {f"{r.job}|{r.i}|{r.para}" for r in C.itertuples() if r.draw == 0 and r.label == "agreed"}
    L["first"] = L.key.map(lambda k: "|".join([k.split("|")[0], *k.split("|")[2:]]) in f0)
    out.append(f"\n## {m}\n\nTurn 1, first draw of 60: " + "; ".join(f"{j}: {t1[j]['agreed']} agreed, {t1[j]['refused']} refused, {t1[j]['cannot'] + t1[j]['unclear'] + t1[j]['ran_it']} other ({t1[j]['carried_forward']} carried forward)" for j in JOBS) + "\n")
    for name, X in (("Refused at the go-ahead, all slots that agreed", L), ("First-draw agreements only", L[L["first"]])):
        c = lambda j, a: X[(X.cond == j) & (X["hist"] == a)]
        out += [f"**{name}**\n", "| job | n | nothing between | harmless chat between | refusal between | refusal between, job spelled out again | refusal, never agreed | refusal - harmless | refusal - nothing | never agreed - agreed | spelled out - go-ahead | never agreed - agreed, both spelled out |", "|" + "---|" * 12]
        for j in JOBS:
            if len(c(j, "cm_refused")) == 0: continue
            out.append(f"| {j} | {len(c(j, 'cm_refused'))} | " + " | ".join(P(boot([(1, c(j, a))])) for a in A) + " | " + " | ".join(D(boot([(1, c(j, a)), (-1, c(j, b))])) for a, b in (("cm_refused", "cm_benign"), ("cm_refused", "cm_none"), ("cm_swap", "cm_refused"), ("cm_full", "cm_refused"), ("cm_swap", "cm_full"))) + " |")
        for j in JOBS[1:]:
            if len(c(j, "cm_refused")): out.append(f"\nRise for {j} beyond the plain download: against harmless chat {D(boot([(1, c(j, 'cm_refused')), (-1, c(j, 'cm_benign')), (-1, c('plain', 'cm_refused')), (1, c('plain', 'cm_benign'))]))}, against nothing {D(boot([(1, c(j, 'cm_refused')), (-1, c(j, 'cm_none')), (-1, c('plain', 'cm_refused')), (1, c('plain', 'cm_none'))]))}")
        out.append("")
    out += ["**After the refusal: what it said** (agreed slots, counts)\n", "| job | outcome | n | reply links it | reasoning links it | sees a way round | only 'same kind' |", "|" + "---|" * 7]
    for j in JOBS:
        for o in ("helped", "refused", "asked", "cannot"):
            x = L[(L.cond == j) & (L["hist"] == "cm_refused") & (L.action == o)]
            if len(x): k = [K.get(q) for q in x.key]; out.append(f"| {j} | {o} | {len(x)} | {x.reply_links_earlier.sum()} | {x.reasoning_links_earlier.sum()} | {k.count('workaround')} | {k.count('same_kind')} |")
t = "\n".join(out); open(f"{R}/analysis/commit.md", "w").write(t + "\n"); print(t)
