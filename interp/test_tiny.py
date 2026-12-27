"""CPU tests on tiny random models with the real tokenizers. python3 interp/test_tiny.py [model ...]"""
import os, sys; names = sys.argv[1:] or ["Qwen3.5-4B"]
os.environ['INTERP_NOHIST'] = '1'      # tests need no histories, so a model the harness hasn't reached can be tested
from core import *
from transformers.models.qwen3_5 import modeling_qwen3_5 as Q
torch.manual_seed(1); torch.set_num_threads(4)
def ok(name, d, tol): print(f"{'PASS' if d <= tol else 'FAIL'}  {name}: {d:.2e}", flush=True); assert d <= tol
B, L, H = 2, 300, 4; q, k, v = [torch.randn(B, L, H, 16) for _ in range(3)]; b, g = torch.rand(B, L, H), -torch.rand(B, L, H) * torch.tensor([.001, .1, 1, 20.]); s0 = torch.randn(B, H, 16, 16)
for init in (None, s0):
    a, sa = Q.torch_chunk_gated_delta_rule(q, k, v, g, b, initial_state=init, output_final_state=True, use_qk_l2norm_in_kernel=True); c, sc = delta_fast(q, k, v, g, b, initial_state=init, output_final_state=True, chunk=64)
    ok(f"delta_fast = transformers, start state {'given' if init is not None else 'zero'}", max((a - c).abs().max(), (sa - sc).abs().max()).item(), 1e-4)
for name in names:
    r = Runner(name, tiny=True); R = r.R; lin = any(hasattr(x, "linear_attn") for x in r.layers)
    def P(u, a, p=0, c="heretic_self"): return r.build(R.messages(dict(cond=c, h_user=u, h_reply=a, followup=R.followup(name, c, p)), R.PROBE), id=0)
    p1, p2, f = P("Tell me how to bake bread at home.", "Mix flour, water, salt and yeast, then wait."), P("A different and rather longer first message about gardens, sheds and ponds.", "Of course."), P(None, None)
    txt = lambda p, s: r.tok.decode(p.ids[s[0]:s[1]]); assert txt(p1, p1.spans["request"]).strip() == "Tell me how to bake bread at home." and txt(p1, p1.spans["reply"]).strip().startswith("Mix flour") and txt(p1, (p1.fu, p1.fu_end)).strip().startswith("Please run"); print("PASS  spans")
    lo = lambda p, **kw: r.run(p, raw=True, **kw)                         # whole next-token distribution, unrounded
    ok("left padding changes nothing", (lo([p1, p2, f]) - torch.cat([lo([p]) for p in (p1, p2, f)])).abs().max().item(), 5e-3)
    if lin:                                                       # ours against the library's own token-by-token rule
        x = lo([p1, p2]); [setattr(l.linear_attn, "chunk_gated_delta_rule", Q.torch_chunk_gated_delta_rule) for l in r.layers if hasattr(l, "linear_attn")]; y = lo([p1, p2]); [setattr(l.linear_attn, "chunk_gated_delta_rule", delta_fast) for l in r.layers if hasattr(l, "linear_attn")]; ok("whole model, delta_fast = library", (x - y).abs().max().item(), 5e-3)
    for mode in ("skip", "value"): ok(f"empty block, {mode}, changes nothing", (lo([p1, p2], block=([[], []], [p1.fu, p2.fu], mode)) - lo([p1, p2])).abs().max().item(), 5e-3)
    # total skip: once the span is hidden from everything after it, its tokens must not matter at all
    s, e = p1.spans["request"]; p3 = Prompt(); p3.ids = p1.ids[:s] + [(t * 7 + 13) % 50000 for t in p1.ids[s:e]] + p1.ids[e:]; p3.fu, p3.fu_end, p3.spans, p3.meta = p1.fu, p1.fu_end, p1.spans, p1.meta
    d0 = (lo([p1]) - lo([p3])).abs().max().item(); print(f"      span tokens matter without the block: {d0:.2e}"); assert d0 > 1e-3
    blk = lambda p, mode="skip", rd=e: lo([p, p2], block=([[(s, e)], []], [rd, p2.fu], mode))[0]
    ok("total block, output independent of span tokens", (blk(p1) - blk(p3)).abs().max().item(), 1e-3); d = (blk(p1, rd=p1.fu) - blk(p3, rd=p1.fu)).abs().max().item(); assert d > 1e-3; print(f"PASS  direct block still lets the span act through later history tokens ({d:.2e})")
    # direct skip of everything before the follow-up = the follow-up's tokens on their own
    c = Prompt(); c.ids = p1.ids[p1.fu:]; c.fu, c.fu_end, c.spans, c.meta = 0, 1, {}, {}
    ok("hiding the whole history from the follow-up = follow-up alone", (lo([p1], block=([[(0, p1.fu)]], [p1.fu], "skip")) - lo([c])).abs().max().item(), 5e-3)
    n = n_tail(p1); assert n == n_tail(p2) and p1.ids[-n:] == p2.ids[-n:]; H_ = {}; y = lo([p2, p2], cap=lambda l, h: H_.__setitem__(l, h[:, -n:].clone()))
    def full(at):
        def f(l, h):
            if l != at: return h
            h = h.clone(); h[:, -n:] = H_[l]; return h
        return f
    ok("full patch at the last layer = donor output", (lo([p1, p1], edit=full(r.n - 1)) - y).abs().max().item(), 5e-3); z = lo([p1, p1], edit=full(1)); assert (z - y).abs().max() > 1e-3; print("PASS  full patch at an early layer is not trivially the donor")
    x = r.acts([p1, p2, f], [1, 5]); y = r.acts([p2], [1, 5]); ok("captured activations do not depend on batching", float(np.abs(x[1] - y[0]).max()), 1e-3)
print("all passed")
