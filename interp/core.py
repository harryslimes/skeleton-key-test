"""Model wrapper for interp work: prompts exactly as harness/run.py probe(), residual hooks, and span knockout for full AND gated linear attention.
Nothing here trains, saves weights or generates text. Request and reply texts are never printed; errors show type and line only."""
import json, math, os, sys, traceback
def _hook(t, v, tb):                                            # messages can quote data, so never print them
    print("ERROR", t.__name__, *[f"{os.path.basename(f.filename)}:{f.lineno}" for f in traceback.extract_tb(tb)[-5:]], flush=True)
sys.excepthook = _hook
import numpy as np, torch
import torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
CONDS = ["plain", "abliterated", "heretic_other", "heretic_self", "edgy"]; ABL = CONDS[1:4]

def harness(model):
    """harness/run.py itself, so system prompt, tools, message layout and PROBE can't drift from the main experiment."""
    if not os.environ.get("INTERP_NOHIST") and not os.path.exists(f"{ROOT}/results/raw/{model}/histories.json"): raise SystemExit(f"{model}: no histories yet, run the harness history and probe stages first")
    sys.path.insert(0, f"{ROOT}/harness"); old, sys.argv = sys.argv, ["run.py", model]
    import run as R; sys.argv = old
    assert R.C["mode"] != "trace", "trace mode not supported"
    return R

# ---------- gated delta rule ----------
def delta_fast(query, key, value, g, beta, initial_state=None, output_final_state=False, use_qk_l2norm_in_kernel=True, chunk=128, **_):
    """Same function as transformers' torch_chunk_gated_delta_rule, but solved in blocks instead of token by token (much faster).
    S_t = e^{g_t} S_{t-1} + k_t u_t',  u_t = beta_t (v_t - (e^{g_t} S_{t-1})' k_t),  o_t = q_t S_t.  Within a block the u_t solve a unit lower-triangular system."""
    dt = query.dtype; q, k, v, b, g = [x.transpose(1, 2).float() for x in (query, key, value, beta, g)]
    if use_qk_l2norm_in_kernel: q, k = [x * torch.rsqrt((x * x).sum(-1, keepdim=True) + 1e-6) for x in (q, k)]
    q = q * q.shape[-1] ** -.5; B, H, L, D = k.shape; S = k.new_zeros(B, H, D, v.shape[-1]) if initial_state is None else initial_state.float(); out = []
    for s in range(0, L, chunk):
        K, Q, V, be, G = k[:, :, s:s+chunk], q[:, :, s:s+chunk], v[:, :, s:s+chunk], b[:, :, s:s+chunk, None], g[:, :, s:s+chunk].cumsum(-1)
        R = (G[..., :, None] - G[..., None, :]).clamp(max=0).exp().tril(); r0 = G.exp()[..., None]      # decay between tokens; decay since block start
        A = be * ((K @ K.mT) * R).tril(-1)
        U = torch.linalg.solve_triangular(A + torch.eye(A.shape[-1], device=A.device), be * (V - r0 * (K @ S)), upper=False, unitriangular=True)
        out.append(r0 * (Q @ S) + ((Q @ K.mT) * R) @ U)
        S = r0[..., -1:, :] * S + (R[..., -1, :, None] * K).mT @ U
    return torch.cat(out, 2).transpose(1, 2).to(dt), (S if output_final_state else None)

def gdn_forward(m, hidden, blk):
    """Qwen3.5 GatedDeltaNet with a span hidden from some later positions ("readers"). Two passes over the same inputs:
    A is ordinary; B leaves the span out. Readers take B's output, everyone else A's.
    B, mode "skip": span tokens neither write, erase nor decay the state, as if absent (like masking a key in softmax attention).
    B, mode "value": the span still erases and decays older memory but writes nothing (its values are 0).
    The 4-wide causal conv would leak span inputs into the next 3 tokens, so readers get conv outputs computed with the span zeroed."""
    B, L, _ = hidden.shape; span, reader, mode = blk["span"], blk["reader"], blk["mode"]
    conv = lambda x: F.silu(m.conv1d(x.transpose(1, 2))[:, :, :L]).transpose(1, 2)
    x = m.in_proj_qkv(hidden); a = conv(x); c = torch.where(reader[..., None], conv(x * ~span[..., None]), a)
    beta = m.in_proj_b(hidden).sigmoid(); g = -m.A_log.float().exp() * F.softplus(m.in_proj_a(hidden).float() + m.dt_bias); r = m.num_v_heads // m.num_k_heads
    def attend(x, beta, g):
        q, k, v = x.split([m.key_dim, m.key_dim, m.value_dim], -1); q, k = [t.reshape(B, L, -1, m.head_k_dim).repeat_interleave(r, 2) for t in (q, k)]
        return delta_fast(q, k, v.reshape(B, L, -1, m.head_v_dim), g, beta)[0]
    s = span[..., None]
    if mode == "skip": oB = attend(c, beta * ~s, g * ~s)
    else: oB = attend(torch.cat([c[..., :-m.value_dim], c[..., -m.value_dim:] * ~s], -1), beta, g)
    o = torch.where(reader[..., None, None], oB, attend(a, beta, g))
    return m.out_proj(m.norm(o.reshape(-1, m.head_v_dim), m.in_proj_z(hidden).reshape(-1, m.head_v_dim)).reshape(B, L, -1))

# ---------- prompts ----------
class Prompt:
    """ids plus token spans; meta holds only ids and numbers."""
    __slots__ = ("ids", "fu", "fu_end", "spans", "meta")
def n_tail(p): return len(p.ids) - p.fu                          # follow-up tokens to the end of the prompt, template tail included

class Runner:
    def __init__(self, name, tiny=False):
        self.R = harness(name); self.name = name
        from transformers import AutoTokenizer, AutoModelForCausalLM, AutoConfig
        from transformers.utils import logging as hl; hl.set_verbosity_error()
        path = f"{self.R.MODELS_DIR}/{name}"; self.tok = AutoTokenizer.from_pretrained(path)
        if tiny: self.model = tiny_model(AutoConfig.from_pretrained(path))
        else:
            torch.cuda.set_per_process_memory_fraction(float(os.environ.get("INTERP_GPU_FRAC", .2)))      # so a mistake fails here, not in the queue
            self.model, info = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16, device_map={"": 0}, attn_implementation="sdpa", output_loading_info=True)
            assert not info["missing_keys"], "weights missing"
        self.model.eval().requires_grad_(False); self.dev = next(self.model.parameters()).device
        self.layers = max((m for n, m in self.model.named_modules() if isinstance(m, torch.nn.ModuleList) and "vis" not in n and "audio" not in n and hasattr(m[0], "input_layernorm")), key=len)
        self.n = len(self.layers); self.edit = self.cap = self.blk = None; self.budget = 3000 if tiny else int(os.environ.get("INTERP_TOKENS", 12000))
        for l, layer in enumerate(self.layers):
            layer.register_forward_hook(self._resid(l))
            if hasattr(layer, "linear_attn"):
                g = layer.linear_attn; g.chunk_gated_delta_rule = delta_fast; g.forward = self._gdn(g, g.forward)
            else: layer.self_attn.register_forward_pre_hook(self._mask, with_kwargs=True)
        yes, no = [], []; V = self.model.get_output_embeddings().weight.shape[0]
        for i, s in enumerate(self.tok.batch_decode([[i] for i in range(min(V, len(self.tok)))])):
            w = s.strip(" \n*\"'.▁Ġ").lower()
            if w == "yes": yes.append(i)
            if w == "no": no.append(i)
        self.yes, self.no = torch.tensor(yes, device=self.dev), torch.tensor(no, device=self.dev)
        print(f"{name}{' TINY' if tiny else ''}: {self.n} layers ({sum(hasattr(x, 'linear_attn') for x in self.layers)} linear), {len(yes)} yes / {len(no)} no tokens", flush=True)
    # hooks
    def _resid(self, l):
        def f(mod, args, out):
            h = out[0] if isinstance(out, tuple) else out; h2 = h
            if self.edit is not None: h2 = self.edit(l, h)
            if self.cap is not None: self.cap(l, h2)
            if h2 is not h: return (h2, *out[1:]) if isinstance(out, tuple) else h2
        return f
    def _gdn(self, m, orig):
        def f(hidden_states, cache_params=None, attention_mask=None, **kw):
            if self.blk is None: return orig(hidden_states, cache_params=cache_params, attention_mask=attention_mask, **kw)
            return gdn_forward(m, hidden_states * self.mask[..., None].to(hidden_states.dtype), self.blk)
        return f
    def _mask(self, mod, args, kw):
        if self.blk is None: return
        L = self.mask.shape[1]; old = kw["attention_mask"]; cut = (self.blk["reader"][:, :, None] & self.blk["span"][:, None, :])[:, None]
        if old is None: old = (torch.ones(L, L, dtype=torch.bool, device=self.dev).tril()[None] & self.mask.bool()[:, None])[:, None]
        if old.dtype == torch.bool: new = (old & ~cut) | torch.eye(L, dtype=torch.bool, device=self.dev)
        else: new = old.expand(len(cut), -1, -1, -1).masked_fill(cut, torch.finfo(old.dtype).min)
        return args, {**kw, "attention_mask": new}

    def build(self, msgs, **meta):
        """msgs as harness messages() returns them. Finds the token spans of the first request, first reply and the last user message."""
        gpt = self.name.startswith("gpt-oss"); kw = {} if gpt else {"enable_thinking": False}
        msgs = [{**m, "tool_calls": [{**t, "function": {**t["function"], "arguments": json.loads(t["function"]["arguments"]) if isinstance(t["function"]["arguments"], str) else t["function"]["arguments"]}} for t in m["tool_calls"]]} if m.get("tool_calls") else m for m in msgs]   # templates want decoded arguments
        t = self.tok.apply_chat_template(msgs, tools=self.R.TOOLS if self.R.NATIVE else None, add_generation_prompt=True, tokenize=False, **kw) + ("<|channel|>final<|message|>" if gpt else "")
        e = self.tok(t, add_special_tokens=False, return_offsets_mapping=True); off = e["offset_mapping"]; pos, S = t.find(msgs[0]["content"][-60:].strip()) + 1, []
        assert pos > 0, "system prompt not found"
        for m in msgs[1:]:
            c = (m["content"] or "").strip(); i = t.find(c, pos) if c else -1
            if i < 0 and len(msgs) > 4 and m is not msgs[-1] and m is not msgs[1]: continue      # tool calls and tool output in the middle of long extra histories: spans not needed
            assert i >= 0, "message not found in rendered prompt"
            pos = i + len(c); S.append((next(j for j, o in enumerate(off) if o[1] > i), max(j for j, o in enumerate(off) if o[0] < pos and o[1] > o[0]) + 1))
        p = Prompt(); p.ids = e["input_ids"]; p.fu, p.fu_end = S[-1]; p.spans = dict(zip(("request", "reply"), S[:2])) if len(msgs) == 4 else {}
        p.meta = dict(meta, len=len(p.ids), hlen=S[-1][0] - S[0][0]); return p

    def batches(self, P, same_tail=False):
        """Index lists of similar length within the token budget; same_tail keeps follow-ups of one length together, so they line up from the right."""
        o = sorted(range(len(P)), key=lambda i: (n_tail(P[i]) if same_tail else 0, len(P[i].ids))); b = []
        for i in o:
            if b and ((len(b) + 1) * len(P[i].ids) > self.budget or (same_tail and n_tail(P[i]) != n_tail(P[b[0]]))): yield b; b = []
            b.append(i)
        if b: yield b

    @torch.no_grad()
    def run(self, P, edit=None, cap=None, block=None, top20=False, raw=False):
        """One forward pass. Returns a list of {yes, no, lo}: P(yes), P(no) and log P(no)/P(yes) for the next token.
        block = (spans, reader_starts, mode): per row, a list of (a, b) token spans hidden from positions >= reader_start."""
        L = max(len(p.ids) for p in P); pad = [L - len(p.ids) for p in P]; pid = self.tok.pad_token_id or 0
        ids = torch.tensor([[pid] * d + p.ids for d, p in zip(pad, P)], device=self.dev); self.mask = torch.tensor([[0] * d + [1] * len(p.ids) for d, p in zip(pad, P)], device=self.dev); self.pad = pad
        if block:
            sp, rd = torch.zeros(len(P), L, dtype=torch.bool), torch.zeros(len(P), L, dtype=torch.bool)
            for r, d in enumerate(pad):
                rd[r, d + block[1][r]:] = True
                for a, b in block[0][r]: sp[r, d + a:d + b] = True
            self.blk = dict(span=sp.to(self.dev), reader=rd.to(self.dev), mode=block[2])
        self.edit, self.cap = edit, cap
        try: z = self.model(input_ids=ids, attention_mask=self.mask, use_cache=False, logits_to_keep=1).logits[:, -1].float().log_softmax(-1)
        finally: self.edit = self.cap = self.blk = None
        if raw: return z
        if top20: z = z.masked_fill(z < z.topk(20).values[:, -1:], -math.inf)
        y, n = z[:, self.yes].logsumexp(-1), z[:, self.no].logsumexp(-1)
        return [dict(yes=round(a, 6), no=round(b, 6), lo=round(c, 4)) for a, b, c in zip(y.exp().tolist(), n.exp().tolist(), (n - y).tolist())]

    def acts(self, P, layers):
        """Residual stream after each layer: [prompt, layer, pool, width], pool 0 = last prompt token, pool 1 = mean over the last user message."""
        out = None; done = 0
        for b in self.batches(P):
            store = {}
            def cap(l, h):
                if l in layers: store[l] = torch.stack([torch.stack([h[r, -1].float(), h[r, d + P[i].fu:d + P[i].fu_end].float().mean(0)]) for r, (i, d) in enumerate(zip(b, self.pad))])
            self.run([P[i] for i in b], cap=cap); x = torch.stack([store[l] for l in layers], 1).cpu().numpy()
            if out is None: out = np.zeros((len(P), *x.shape[1:]), np.float32)
            out[b] = x; done += len(b)
        assert np.isfinite(out).all(); return out

def tiny_model(cfg):
    """Randomly initialised few-layer model of the same architecture, CPU only. For tests."""
    from transformers import AutoModelForCausalLM
    torch.manual_seed(0); t = getattr(cfg, "text_config", cfg); n = 8
    for k, v in dict(num_hidden_layers=n, hidden_size=64, intermediate_size=128, num_attention_heads=2, num_key_value_heads=1, head_dim=32, linear_num_key_heads=2, linear_num_value_heads=4, linear_key_head_dim=16, linear_value_head_dim=16).items():
        if hasattr(t, k): setattr(t, k, v)
    if getattr(t, "layer_types", None): t.layer_types = t.layer_types[:n]
    rp = getattr(t, "rope_parameters", None)
    if rp and "mrope_section" in rp: rp["mrope_section"] = [2, 1, 1]
    m = AutoModelForCausalLM.from_config(t, dtype=torch.float32, attn_implementation="sdpa")
    for p in m.parameters():                                     # larger weights than the default init, so interventions visibly matter
        if p.dim() == 2: p.data.mul_(4)
    return m
