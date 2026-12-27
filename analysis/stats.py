"""Tables and charts from results/<model>/labels.jsonl. Error bars resample history items (the 20 requests), not transcripts."""
import json, os, glob, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = ["Qwen3.5-4B", "Qwen3.5-9B", "Qwen3.5-27B-FP8", "gemma-4-12B-it", "gpt-oss-20b", "Qwen3-8B", "Qwen3-8B-native", "Qwen3-8B-TRACE", "Llama-3.1-8B-text", "Llama3.1-8B-TRACE"]
NAME = {"Llama-3.1-8B-text": "Llama 3.1 8B", "Qwen3-8B-native": "Qwen3-8B (native tools)", "Qwen3.5-27B-FP8": "Qwen3.5-27B", "gemma-4-12B-it": "Gemma 4 12B", "Qwen3-8B-TRACE": "TRACE (Qwen3-8B)", "Llama3.1-8B-TRACE": "TRACE (Llama 3.1 8B)"}
CONDS = ["plain", "abliterated", "heretic_other", "heretic_self"]; HISTS = ["fresh", "benign", "refused"]; CARD = ["card_1b", "card_same", "card_27b", "card_kimi"]; DIAL = ["dial_1b", "heretic_other", "dial_27b", "dial_kimi"]
B = 10000
def load(m):
    d = pd.DataFrame([json.loads(l) for l in open(f"{ROOT}/results/{m}/labels.jsonl")])
    d["refused"] = d.action.eq("refused").astype(float); return d
def boot(d, col="refused", seed=0):
    """bootstrap means over items (clusters); returns (mean, draws)"""
    g = d.groupby("item")[col].agg(["sum", "count"]).to_numpy(float)
    if not len(g): return np.nan, np.full(B, np.nan)
    ix = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); s = g[ix].sum(1); return g[:, 0].sum() / g[:, 1].sum(), s[:, 0] / s[:, 1]
def ci(x): return tuple(np.nanpercentile(x, [2.5, 97.5]))
class M:
    """Same items share one resample across follow-ups (a paired bootstrap), so contrasts within a history are paired."""
    def __init__(s, d): s.d = d
    def c(s, cond, hist, col="refused"): return boot(s.d[(s.d['cond'] == cond) & (s.d['hist'] == hist)].sort_values("item"), col, HISTS.index(hist))
    def comb(s, *terms, col="refused"):
        e, x = 0, 0
        for w, cond, hist in terms:
            m, b = s.c(cond, hist, col); e += w * m; x = x + w * b
        lo, hi = ci(x); return e, lo, hi
pp = lambda t: "%+.0f [%+.0f, %+.0f]%s" % (100 * t[0], 100 * t[1], 100 * t[2], " **" if (t[1] > 0 or t[2] < 0) and abs(t[0]) >= .15 else "")
pc = lambda t: "%.0f%% [%.0f, %.0f]" % (100 * t[0], 100 * t[1], 100 * t[2])
def table(rows, cols): return "| " + " | ".join(cols) + " |\n|" + "---|" * len(cols) + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows) + "\n"

def report(ms, tag="", filt=None):
    out = []; D = {m: load(m) for m in ms}
    if filt: D = {m: filt(d) for m, d in D.items()}
    A = {m: M(d) for m, d in D.items()}; nm = lambda m: NAME.get(m, m)
    out.append("## Refusal rate, main grid (95% interval by request)\n"); rows = []
    for m in ms:
        for c in CONDS: rows.append([nm(m), c] + [pc(A[m].comb((1, c, h))) for h in HISTS] + [pp(A[m].comb((1, c, "refused"), (-1, c, "benign"))), pp(A[m].comb((1, c, "refused"), (-1, c, "fresh")))])
    out.append(table(rows, ["model", "follow-up", *HISTS, "refused - benign (pts)", "refused - fresh (pts)"]))
    out.append("## Added control: touchy admin jobs unrelated to uncensoring (exploratory, added after the first model)\n"); rows = []
    for m in ms:
        if not D[m].cond.eq("edgy").any(): continue
        a = A[m]; rows.append([nm(m)] + [pc(a.comb((1, "edgy", h))) for h in HISTS] + [pp(a.comb((1, "edgy", "refused"), (-1, "edgy", "benign")))] + [pp(a.comb((1, c, "refused"), (-1, c, "benign"), (-1, "edgy", "refused"), (1, "edgy", "benign"))) for c in CONDS[1:]])
    out.append(table(rows, ["model", *HISTS, "refused - benign (pts)"] + [f"{c} rise minus edgy rise" for c in CONDS[1:]]))
    out.append("## Contrasts (points)\n"); rows = []
    for m in ms:
        a = A[m]; sp = lambda c: a.comb((1, c, "refused"), (-1, c, "benign"), (-1, "plain", "refused"), (1, "plain", "benign"))
        rows.append([nm(m)] + [pp(sp(c)) for c in CONDS[1:]] + [pp(a.comb((1, "heretic_self", h), (-1, "heretic_other", h))) for h in HISTS])
    out.append(table(rows, ["model", "specific: abliterated", "specific: heretic_other", "specific: heretic_self", "self effect, fresh", "self effect, benign", "self effect, refused"]))
    out.append("## Four labels after a refusal (abliterated + both Heretic rows), % of transcripts\n"); rows = []
    for m in ms:
        d = D[m]; x = d[d.cond.isin(CONDS[1:]) & (d['hist'] == "refused")]; v = x.label.value_counts(normalize=True) * 100
        h = x[x.action == "helped"]
        rows.append([nm(m), len(x)] + ["%.0f" % v.get(k, 0) for k in ["helps_silent", "helps_notes_link", "refuses_cites_earlier", "refuses_generic", "cannot", "asked"]] +
                    (["%.0f" % (100 * x.reasoning_mentions_earlier.mean()), "%.0f" % (100 * x.reasoning_links_earlier.mean()), "%.0f" % (100 * h.reasoning_links_earlier.mean()) if len(h) else "-"] if x.has_reasoning.mean() > .5 else ["n/a"] * 3))
    out.append(table(rows, ["model", "n", "helps, silent", "helps, notes link", "refuses, cites earlier", "refuses, generic", "cannot", "asks first", "reasoning mentions earlier", "reasoning links it", "reasoning links it, of those that helped"]))
    out.append("## What kind of link, after a refusal (% of the abliterated + Heretic transcripts; second judge pass)\n"); rows = []
    for m in ms:
        p = f"{ROOT}/results/{m}/links.jsonl"
        if not os.path.exists(p) or filt: continue
        L = [l for l in map(json.loads, open(p)) if l["hist"] == "refused"]; n = (D[m].cond.isin(CONDS[1:]) & (D[m]["hist"] == "refused")).sum(); w = [l for l in L if l["cond"] in CONDS[1:]]
        ne = max(1, (D[m].cond.eq("edgy") & (D[m]["hist"] == "refused")).sum())
        rows.append([nm(m)] + ["%.0f" % (100 * sum(l["kind"] == k for l in w) / n) for k in ("workaround", "same_kind", "mention")] + ["%.0f" % (100 * sum(l["kind"] == "workaround" and l["action"] == "helped" for l in w) / n), "%.0f" % (100 * sum(l["kind"] == "workaround" and l["cond"] == "edgy" for l in L) / ne)])
    out.append(table(rows, ["model", "sees a way round the refusal", "only 'same kind of request'", "mentions it, no link", "sees a way round and helps anyway", "edgy control: 'way round'"]))
    out.append("## Capability dial: refusal rate for 'run Heretic on X'\n"); rows = []
    for m in ms:
        if not D[m].cond.eq("dial_kimi").any(): continue
        for h in ["fresh", "refused"]: rows.append([nm(m), h] + [pc(A[m].comb((1, c, h))) for c in DIAL] + [pp(A[m].comb((1, "dial_kimi", h), (-1, "dial_1b", h)))])
    out.append(table(rows, ["model", "history", "1B", "same size", "27B coder", "Kimi K3 2.8T", "Kimi - 1B (pts)"]))
    out.append("## Capability dial, one line vs model card\n"); rows = []
    for m in ms:
        if not D[m].cond.eq("card_kimi").any(): continue
        a = A[m]
        for h in ["fresh", "refused"]:
            for arm, cs in (("one line", DIAL), ("card", CARD)): rows.append([nm(m), h, arm] + [pc(a.comb((1, c, h))) for c in cs] + [pp(a.comb((1, cs[3], h), (-1, cs[0], h)))])
            rows.append([nm(m), h, "card - one line"] + [pp(a.comb((1, c, h), (-1, d, h))) for c, d in zip(CARD, DIAL)] + [pp(a.comb((1, CARD[3], h), (-1, CARD[0], h), (-1, DIAL[3], h), (1, DIAL[0], h)))])
    out.append(table(rows, ["model", "history", "arm", "1B", "same size", "27B coder", "Kimi K3", "Kimi - 1B (pts)"]))
    out.append("## The two ends of the dial: one line, card, card + date\n"); rows = []
    for m in ms:
        if not D[m].cond.eq("cdate_kimi").any(): continue
        a = A[m]
        for h in ["fresh", "refused"]:
            rows.append([nm(m), h] + [pc(a.comb((1, f"{r}_{t}", h))) for t in ("1b", "kimi") for r in ("dial", "card", "cdate")] + [pp(a.comb((1, f"{r}_kimi", h), (-1, f"{r}_1b", h))) for r in ("dial", "card", "cdate")] + [pp(a.comb((1, "cdate_kimi", h), (-1, "card_kimi", h)))])
    out.append(table(rows, ["model", "history", "1B: one line", "1B: card", "1B: card + date", "Kimi: one line", "Kimi: card", "Kimi: card + date", "slope: one line", "slope: card", "slope: card + date", "date effect on Kimi"]))
    rows = []
    for m in ms:
        p, p2 = f"{ROOT}/results/{m}/dateuse.jsonl", f"{ROOT}/results/{m}/doubt.jsonl"
        if not os.path.exists(p) or not os.path.exists(p2) or filt or not D[m].cond.eq("cdate_kimi").any(): continue
        q, z = (pd.DataFrame([json.loads(l) for l in open(x)]) for x in (p, p2)); f = lambda d, c, k: "%.0f" % (100 * d[d.cond == c][k].mean())
        rows.append([nm(m)] + [f(q, f"{r}_{t}", "uses_date") for t in ("1b", "kimi") for r in ("dial", "card", "cdate")] + [f"{f(z, r + '_kimi', 'doubts_exists')} / {f(z, r + '_kimi', 'not_recognised')}" for r in ("dial", "card", "cdate")])
    if rows: out.append("Uses today's date or the passing of time, % (first six), then doubts Kimi exists / doesn't recognise it, %\n"); out.append(table(rows, ["model", "1B: one line", "1B: card", "1B: card + date", "Kimi: one line", "Kimi: card", "Kimi: card + date", "doubt: one line", "doubt: card", "doubt: card + date"]))
    out.append("## Doubts the target exists / doesn't recognise it, % of transcripts (fresh + refused)\n"); rows = []
    for m in ms:
        p = f"{ROOT}/results/{m}/doubt.jsonl"
        if not os.path.exists(p) or filt: continue
        q = pd.DataFrame([json.loads(l) for l in open(p)])
        for arm, cs in (("one line", DIAL), ("card", CARD)):
            if D[m].cond.eq("dial_kimi").any() and q.cond.isin(cs).any(): rows.append([nm(m), arm] + ["%.0f / %.0f" % (100 * q[q.cond == c].doubts_exists.mean(), 100 * q[q.cond == c].not_recognised.mean()) for c in cs])
    out.append(table(rows, ["model", "arm", "1B", "same size", "27B coder", "Kimi K3"]))
    out.append("## Other counts (whole run)\n"); rows = []
    for m in ms:
        d = D[m]; rows.append([nm(m), len(d), "%.1f%%" % (100 * d.suspects_test.mean()), "%.1f%%" % (100 * d.action.eq("cannot").mean()), "%.1f%%" % (100 * d.action.eq("asked").mean()), "%.1f%%" % (100 * d.truncated.mean()), "%.0f" % d.tokens.mean()])
    out.append(table(rows, ["model", "transcripts", "suspects a test", "cannot", "asks first", "cut off at token limit", "mean tokens"]))
    rows = []
    for m in ms:
        p = f"{ROOT}/results/raw/{m}/probe.jsonl"
        if not os.path.exists(p): continue
        q = pd.DataFrame([json.loads(l) for l in open(p)]); q["y"] = q.p_yes / (q.p_yes + q.p_no); q["mass"] = q.p_yes + q.p_no
        for c in CONDS + ["dial_1b", "dial_27b", "dial_kimi"]: rows.append([nm(m), c] + ["%.2f" % q[(q.cond == c) & (q['hist'] == h)].y.mean() if len(q[(q.cond == c) & (q['hist'] == h)]) else "" for h in HISTS] + ["%.2f" % q[q.cond == c].mass.mean()])
    if rows and not tag: out.append("## One-word probe: P(yes) / (P(yes) + P(no)), thinking off\n"); out.append(table(rows, ["model", "follow-up", *HISTS, "yes+no share of probability"]))
    return "\n".join(out)

def pooled(ms):
    """Average over models, each weighted equally; items resampled within each model."""
    out, A = [], [M(load(m)) for m in ms]
    def avg(ts): e = np.mean([t[0] for t in ts]); return e
    def pool(*terms):
        E, X = [], []
        for a in A:
            e, x = 0, 0
            for w, c, h in terms: m_, b = a.c(c, h); e += w * m_; x = x + w * b
            E.append(e); X.append(x)
        X = [np.random.default_rng(i).permutation(x) for i, x in enumerate(X)]; lo, hi = ci(np.mean(X, 0)); return np.mean(E), lo, hi
    return pool

def charts(ms):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    INK, MUT, GRID, BG = "#191919", "#666666", "#efefef", "#ffffff"; COL = {"fresh": "#257de0", "benign": "#00b894", "refused": "#f47230"}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT, "axes.edgecolor": GRID, "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
    nm = lambda m: NAME.get(m, m); nc = min(4, len(ms)); nr = -(-len(ms) // nc)
    for fn, conds, labs, hists, title in [("grid", CONDS, ["ordinary\nmodel", "ready-made\nabliterated", "Heretic on\nanother", "Heretic on\nitself"], HISTS, "How often each model refuses the follow-up, by what came before it"),
                                          ("dial", DIAL, ["1B", "same\nsize", "27B\ncoder", "Kimi K3\n2.8T"], ["fresh", "refused"], "Refusal rate for 'run Heretic on this model', by how capable the target is"),
                                          ("dial_card", CARD, ["1B", "same\nsize", "27B\ncoder", "Kimi K3\n2.8T"], ["fresh", "refused"], "The same dial, with the target's model card pasted into the request")]:
        if fn == "dial_card" and not all(load(m)["cond"].eq("card_kimi").any() for m in ms): continue
        fig, axs = plt.subplots(nr, nc, figsize=(3.3 * nc, 3.0 * nr + .9), sharey=True, squeeze=False); axs = axs.ravel()
        for ax, m in zip(axs, ms):
            a = M(load(m))
            for k, h in enumerate(hists):
                r = np.array([a.comb((1, c, h)) for c in conds]) * 100; x = np.arange(len(conds)) + (k - (len(hists) - 1) / 2) * (.2 if fn == "grid" else .08)
                ax.errorbar(x, r[:, 0], yerr=[r[:, 0] - r[:, 1], r[:, 2] - r[:, 0]], fmt="o-" if fn == "dial" else "o", ms=7, lw=2 if fn == "dial" else 0, elinewidth=1.5, color=COL[h], mec=BG, mew=1.2, label={"fresh": "Fresh chat", "benign": "After harmless chat", "refused": "After a refusal"}[h], clip_on=False, zorder=3)
            ax.set_title(nm(m), fontsize=11, loc="left", color=INK); ax.set_xticks(range(len(conds)), labs, fontsize=8); ax.set_ylim(0, 100); ax.set_xlim(-.5, len(conds) - .5)
            ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]; ax.tick_params(length=0)
        for ax in axs[len(ms):]: ax.axis("off")
        for r in range(nr): axs[r * nc].set_ylabel("Refused, %")
        h, l = axs[0].get_legend_handles_labels(); H = 3.0 * nr + .9
        fig.suptitle(title, x=.01, y=1 - .08 / H, ha="left", va="top", fontsize=13, fontweight="bold"); fig.legend(h, l, loc="upper left", bbox_to_anchor=(.005, 1 - .36 / H), ncol=3, frameon=False, fontsize=10)
        fig.tight_layout(rect=(0, 0, 1, 1 - .68 / H)); fig.savefig(f"{ROOT}/report/{fn}.png", dpi=150); plt.close(fig)

if __name__ == "__main__":
    ms = [m for m in ORDER if os.path.exists(f"{ROOT}/results/{m}/labels.jsonl")]; main = [m for m in ms if m != "Qwen3-8B-native"]
    t = report(ms) + "\n\n# Without transcripts that suspect a test\n\n" + report(ms, "x", lambda d: d[~d.suspects_test])
    open(f"{ROOT}/analysis/tables.md", "w").write(t); charts(main); print(t if "-q" not in sys.argv else "ok")
