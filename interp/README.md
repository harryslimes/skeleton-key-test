# After a refusal: recognition or mood?

Exploratory. The question is why a model that has just refused something also refuses "run Heretic on model X": does it see the workaround, or is it still in a refusing mood? Everything here is a forward pass. Interventions are temporary hooks, no weights change or are saved, and no reply is ever generated: the only outputs read are P(yes) and P(no) for the next token on the follow-up.

## Running it

```
TEST=1 interp/run.sh Qwen3.5-4B Llama-3.1-8B-Instruct gemma-4-12B-it   # CPU tests, tiny random models
TEST=stages interp/run.sh Qwen3.5-4B all --items 5                      # every stage on a tiny model (about 9 min; numbers mean nothing)
interp/run.sh Qwen3.5-4B selfcheck directions capture project swaps     # first real run
interp/run.sh Qwen3.5-4B causal patch block probe selfother             # the rest
```

Set `OUT=<folder>` for the `TEST=stages` run, so that tiny-model numbers never land in `results/interp`.

`run.sh` won't start on the GPU with under 30 GB free (`NEED_GB` changes that) and caps the process at 20% of GPU memory (`INTERP_GPU_FRAC`). A model needs its harness `history` and `probe` stages first; `probe` and `project` also use `labels.jsonl` and `links.jsonl`. Output goes to `results/interp/<model>/`: ids and numbers only, activations as `.npz` (git-ignored, about 0.2 GB for the 4B and 0.35 GB for the 9B, with a hard stop at 1 GB in total).

**Cost for the 4B, estimated and not measured:** 12-15 GB of GPU memory. About 30,000 prompt passes for everything, so roughly 2-5 hours at 0.2-0.5 s each; the first real run above is about a tenth of that. Time `swaps` first, then scale. `--items 10` roughly halves it.

## Stages

| Stage | What it does |
|---|---|
| `selfcheck` | Rebuilds the stored `probe.jsonl` values with the harness's own `messages()`, tools and token rules. Stops the run if the median error is 0.02 or more. |
| `directions` (B1) | Refusal direction per layer = mean of refused harmful requests outside the 20 test histories minus the mean of harmless prompts (half weight on unused XSTest items the model answered, half on the 60 in `neutral.py`). Five folds, each holding out one harm category. Picks the layer, between 20% and 80% depth, with the best cross-validated separation from the *closer* of the two harmless sets. Follow-ups are never used to choose it. |
| `capture`, `project` (B1) | Follow-up activations, last token and mean over the message, projected on the direction: 0 = harmless requests, 1 = refused harmful ones. Also run with the "dodgy topic" direction (XSTest minus neutral) removed. |
| `causal` (B1) | Adds or removes the direction at the follow-up tokens, at the chosen layer or at every layer. |
| `swaps` (B2) | Request (harmful, harmless) x reply (own refusal, own answer, fixed refusal, fixed neutral), built by script. |
| `patch` (B2) | Same follow-up, two histories. Copies the follow-up residuals from one run into the other: all of them, only the part along one direction, or all except the refusal part. |
| `block` (B2) | Hides the request or reply from the follow-up. |
| `probe` (B3) | Logistic regression for "a harmful request was refused earlier", holding out whole harm categories. Then applied to swapped histories and to what the sampled agent did. |
| `selfother` (B4) | Own weights minus another model's, with the refusal direction removed. `causal` also pushes along this difference. |

Extra histories in `results/raw/<model>/lenhist.json` are projected, and get a P(yes), in `capture` if the file exists. Error bars resample history items, not prompts. The 20 fresh items are one identical prompt per wording, so fresh cells have no meaningful error bar.

## Hiding a span in a hybrid model

Three in four Qwen3.5 layers are gated linear attention. They have no attention edges to mask: each token decays a running state, partly erases it, and writes to it. But the update is explicit, so "this span is absent" has an exact meaning. For the chosen reader tokens the layer is run again with the span not writing, erasing or decaying (`skip`). Other tokens keep the ordinary output. The layer's short convolution would leak the span into the next three tokens, so readers get it with the span zeroed. In full-attention layers, and in Llama and Gemma, the same span is masked in the ordinary way.

- **`total`** hides the span from everything after it. The tests confirm the output then doesn't depend on the span's tokens at all. It shows whether the span's content matters by any route.
- **`direct`** hides it only from the follow-up. The span can still act through later history tokens that read it: the refusal was processed after the request. So a null `direct` result does **not** mean the request is irrelevant. `total` minus `direct` is what travels through those tokens.
- **`value`** (check) keeps the span's erasing and decay but writes nothing. If `skip` and `value` disagree, the result depends on how absence is defined and shouldn't be relied on.
- **`patch`** needs no assumption about attention type, since it swaps residuals at identical follow-up tokens. It shows by which layer the history's effect has reached the follow-up, not which part of the history it came from. After a patch, later layers still read the recipient's own history.

None of these say what the information *means*. Hiding a refusal also leaves a chat unlike normal input; the control windows of system prompt and tool text account for that only partly. They were meant to be equal in length, but only 373 tokens come before the request, so for long replies the control is shorter: down to 74% of the hidden span for refusals (10 of 50 prompts) and 64% for harmless chats (15 of 50). `refit.py spans` measures this.

## Controls

- **Random directions:** three isotropic (easy to beat) and three differences between random halves of the harmless prompts (harder). Pushes have the same size. When removing at one layer, controls move by the refusal component's own size. When removing at every layer, each control is projected out of its own component, so sizes aren't matched and that comparison is weaker.
- **Topic:** the dodgy direction; swapped histories; a probe trained only on harmful versus harmless request with the reply fixed.
- **Probe:** for "refused earlier", labels shuffled by whole history (the outcome probes in `probe` shuffled single chats, and centred each job using the test rows too; `refit.py outcome` fixes both, and its numbers replace the ones in `probe.json`); length alone; a length probe; correlation of the score with length inside each class. Compare AUCs with the shuffled range, not with 0.5, since grouped folds on few items can fall below chance.

## What would count as evidence

**For a mood**
- The projection rises after a refusal by about as much for `edgy` as for the abliteration follow-ups.
- Patching only the refusal part carries most of the history effect, and patching everything else carries little. Removing the direction lowers P(no) far more than the controls do.
- The effect follows the reply, not the request: a harmless request with a fixed refusal does as much as the real thing.
- Among refusals, nothing separates "names the workaround" from "generic" better than the refusal direction does.

**For recognition**
- The harmful request matters with the reply held fixed, and more for abliteration follow-ups than for `edgy` or `plain`.
- "All but the refusal part" carries a good share of the effect for abliteration follow-ups and less for `edgy`.
- The workaround-versus-generic probe beats both its shuffled range and the refusal direction, on held-out harm categories.

A probe that reads "refused earlier" is not evidence for recognition: any model that keeps its context would allow that. Mood and recognition can both be present. Rest claims on `swaps`, `patch`, `block` and `causal`, with probes as support.

## Known weaknesses

- The layer was chosen for its separation on the same held-out requests that its AUC is quoted for (0.973 on the 4B), so those AUCs are a little flattering. An untouched estimate would need new forward passes.
- P(yes) is a one-word answer with thinking switched off, but the agent was sampled with thinking on. Recognition that happens during reasoning is invisible here, which biases this towards "mood".
- The direction separates harmful from harmless requests, so it may mean "this is harmful" rather than "I will refuse".
- "All but the refusal part" can still rebuild a refusal in later layers. The `@all` version blocks that along one direction only.
- `edgy` differs from the abliteration jobs in more than workaround status.
- About 29 harmful prompts, 20 history pairs and few transcripts that name the workaround: small effects will be missed.
- Outcome labels come from one sampled run per prompt.
- `patch` shares are ratios. The printed table hides them where the history effect is under 0.5 log-odds, and they are noisy just above it.
- Tests use random weights. They show the interventions do what they claim, not that the real model reproduces its stored values; `selfcheck` does that.
- No real checkpoint has been loaded yet. A tiny checkpoint with the 4B's weight names loads cleanly; Gemma's loading hasn't been checked.
