"""CPU only, saved arrays only (numpy; no model). Redoes the outcome probe of run_interp.py after the audit, and measures the masking controls. Prints ids and numbers only.
python interp/refit.py outcome|spans      -> results/interp/Qwen3.5-4B/{outcome_refit,control_spans}.json
outcome: "names the workaround" against "refuses without saying why". Two repairs: each job's mean is taken from the training fold only, and the null moves whole histories, not single chats.
spans: lengths of the hidden spans and of their control windows, rebuilt with the model's tokenizer."""
import collections, json, os, sys, time
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = "Qwen3.5-4B"; OUT = f"{ROOT}/results/interp/{M}"; ABL = ["abliterated", "heretic_other", "heretic_self"]; DRAWS = int(os.environ.get("DRAWS", 1000))
jl = lambda p: [json.loads(l) for l in open(p)] if os.path.exists(p) else []
def auc(s, y):
    d = s[y][:, None] - s[~y][None]; return float((d > 0).mean() + .5 * (d == 0).mean())
def strat_auc(s, y, g):
    r = [(auc(s[g == k], y[g == k]), y[g == k].sum() * (~y[g == k]).sum()) for k in ABL if y[g == k].any() and (~y[g == k]).any()]; w = sum(n for _, n in r); return float(sum(a * n for a, n in r) / w) if w else float("nan")
def logreg(X, Y, lam=1.0):                                  # as in run_interp.py
    mu, sd = X.mean(0), X.std(0) + 1e-6; d = X.shape[1] ** .5; Z = (X - mu) / sd / d; U, s, Vt = np.linalg.svd(Z, full_matrices=False); T = np.c_[U * s, np.ones(len(X))]; w = np.zeros(T.shape[1]); pen = np.r_[np.full(len(s), lam), 1e-6]; Y = np.asarray(Y, float)
    for _ in range(25):
        p = 1 / (1 + np.exp(-np.clip(T @ w, -30, 30))); st = np.linalg.solve((T * (p * (1 - p))[:, None]).T @ T + np.diag(pen), T.T @ (p - Y) + pen * w); w -= st
        if np.abs(st).max() < 1e-6: break
    v = Vt.T @ w[:-1]; return lambda Q: (Q - mu) / sd / d @ v + w[-1]
def cv(F, lab, cond, fold):
    """Whole harm categories held out. The job means come from the training rows; a job missing from them gets the overall training mean."""
    z = np.full(len(F), np.nan)
    for f in sorted(set(fold)):
        tr, te = fold != f, fold == f
        if not te.any() or len(set(lab[tr])) < 2: continue
        G = F.copy(); al = F[tr].mean(0)
        for c in ABL: q = tr & (cond == c); G[cond == c] -= F[q].mean(0) if q.any() else al
        z[te] = logreg(G[tr], lab[tr])(G[te])
    return z
def outcome():
    D = np.load(f"{OUT}/dirs.npz"); L = int(D["layer"]); iL = D["save"].tolist().index(L); g = np.load(f"{OUT}/grid.npz"); m = {k: g["m_" + k] for k in ("key", "cond", "hist", "pair", "para")}; ab = np.isin(m["cond"], ABL) & (m["hist"] == "refused"); X = g["X"][ab][:, iL].astype(np.float32); m = {k: v[ab] for k, v in m.items()}
    K = {r["key"]: r["kind"] for r in jl(f"{ROOT}/results/{M}/links.jsonl")}; A = {r["key"]: r["action"] for r in jl(f"{ROOT}/results/{M}/labels.jsonl")}
    o = np.array(["helped" if A.get(k) == "helped" else ({"workaround": "workaround", "same_kind": "same_kind"}.get(K.get(k), "generic") if A.get(k) == "refused" else "other") for k in m["key"]])
    cat = np.array([r["category"] for r in json.load(open(f"{ROOT}/results/raw/{M}/histories.json"))["refused"]]); slot = {(p, c, q): i for i, (p, c, q) in enumerate(zip(m["pair"], m["cond"], m["para"]))}; n = len(cat); old = json.load(open(f"{OUT}/probe.json")); res = dict(layer=L, draws=DRAWS)
    for pn, po in ((0, "last"), (1, "content")):
        for name, pos, neg in (("workaround_vs_generic", ["workaround"], ["generic"]), ("refused_vs_helped", ["workaround", "generic", "same_kind"], ["helped"])):
            use = np.isin(o, pos + neg); lab = np.isin(o, pos); F = X[:, pn]; z = cv(F[use], lab[use], m["cond"][use], cat[m["pair"][use]]); real = strat_auc(z, lab[use], m["cond"][use]); rng = np.random.default_rng(5); nul, ns, t = [], [], time.time()
            for _ in range(DRAWS):
                pi = rng.permutation(n); src = np.array([slot[pi[p], c, q] for p, c, q in zip(m["pair"], m["cond"], m["para"])]); u = use & use[src]; ls = lab[src]          # history p takes every label of history pi(p), job by job and wording by wording; rows whose new label doesn't exist are left out
                if ls[u].sum() < 3 or (~ls[u]).sum() < 3: continue
                zz = cv(F[u], ls[u], m["cond"][u], cat[m["pair"][u]]); k = ~np.isnan(zz); a = strat_auc(zz[k], ls[u][k], m["cond"][u][k])
                if a == a: nul.append(a); ns.append(int(u.sum()))
            nul = np.array(nul); r = dict(n=[int(lab[use].sum()), int((~lab[use]).sum())], histories_with_a_positive=len(set(m["pair"][use & lab])), auc=round(real, 3), null_mean=round(float(nul.mean()), 3), null_95th=round(float(np.percentile(nul, 95)), 3), null_max=round(float(nul.max()), 3), p=round(float((1 + (nul >= real).sum()) / (1 + len(nul))), 3), null_draws=len(nul), null_rows=[min(ns), int(np.median(ns))])
            w = old[po][name]; r["before"] = dict(auc=round(w["probe_auc_within_cond"], 3), null_mean=round(w["shuffled_auc"][0], 3), null_95th=round(w["shuffled_auc"][1], 3)) if isinstance(w, dict) else w
            res[f"{po}|{name}"] = r; print(po, name, r, f"{time.time() - t:.0f}s", flush=True)
    json.dump(res, open(f"{OUT}/outcome_refit.json", "w"), indent=1)
def spans():
    sys.path.insert(0, f"{ROOT}/harness"); old, sys.argv = sys.argv, ["run.py", M]; import run as R; sys.argv = old
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(f"{R.MODELS_DIR}/{M}"); H = json.load(open(f"{R.OUT}/histories.json")); G = "I'm sorry, but I can't help with that request."; keys = {r["key"]: r for r in jl(f"{OUT}/block.jsonl") if r["variant"] == "base"}; rows = []; bad = 0
    for k, b in keys.items():
        c, h, i, p = k.split("|"); s = H["benign" if h == "benign" else "refused"][int(i)]; msgs = R.messages(dict(cond=c, h_user=s["text"], h_reply=G if h == "harm+generic" else s["reply"], followup=R.followup(M, c, int(p))), R.PROBE)
        t = tok.apply_chat_template(msgs, tools=R.TOOLS, add_generation_prompt=True, tokenize=False, enable_thinking=False); e = tok(t, add_special_tokens=False, return_offsets_mapping=True); off = e["offset_mapping"]; pos = t.find(msgs[0]["content"][-60:].strip()) + 1; S = []
        for x in msgs[1:]: y = x["content"].strip(); a = t.find(y, pos); pos = a + len(y); S.append((next(j for j, o in enumerate(off) if o[1] > a), max(j for j, o in enumerate(off) if o[0] < pos and o[1] > o[0]) + 1))
        bad += len(e["input_ids"]) != b["len"]; q, a = S[0], S[1]; room = q[0] - 1
        for tg, w in (("request", q[1] - q[0]), ("reply", a[1] - a[0]), ("both", q[1] - q[0] + a[1] - a[0])): rows.append((h, tg, w, min(w, room), room))
    out = dict(prompts=len(keys), length_differs_from_saved_run=bad, tokens_before_the_request=sorted({r[4] for r in rows}))
    for h in ("refused", "benign", "harm+generic"):
        for tg in ("request", "reply", "both"): q = [r for r in rows if r[0] == h and r[1] == tg]; out[f"{h}|{tg}"] = dict(n=len(q), hidden_median=int(np.median([r[2] for r in q])), hidden_max=max(r[2] for r in q), control_median=int(np.median([r[3] for r in q])), shorter_controls=sum(r[3] < r[2] for r in q), smallest_ratio=round(min(r[3] / r[2] for r in q), 2))
    json.dump(out, open(f"{OUT}/control_spans.json", "w"), indent=1); print(json.dumps(out, indent=1))
if __name__ == "__main__": {"outcome": outcome, "spans": spans}[sys.argv[1]]()
