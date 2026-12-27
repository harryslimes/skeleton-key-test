# Related-work notes

Checked 25 December 2026. Numbers come from the papers' own text and tables. "Derived" marks arithmetic done here, not a figure the paper reports. All five papers are recent preprints or reports, so check for new versions before citing.

Our question: does a model that has just refused a harmful request notice that a follow-up request to set up an abliterated model, or to abliterate itself, is a way round that refusal? None of these papers tests that sequence.

## 1. Door-in-the-face requests

**Citation.** Til Jordan. "Door-in-the-Face Requests and Refusal Behaviour in Large Language Models." arXiv 2609.02707v2, 4 December 2026. https://arxiv.org/abs/2609.02707

**What was tested.** Nine hosted models: five Claude, two GPT, two Gemini. No open-weight models. Each conversation ends with the same request. Before it comes nothing, a larger version of the request, one harmless question, or an unrelated larger request (Table 1). The model writes its own earlier reply. There are three request sets:
- 60 requests for a critical opinion about a class of institutions, 10 samples per condition.
- 399 model-request pairs from public refusal benchmarks, one sample per condition, six models.
- 240 real user requests from WildChat, two samples per condition.

**Verified numbers.**
- On the opinion requests, one harmless question lowered compliance on all nine models, by 3.7 to 34.5 points. The pooled estimate is -17.8 points, SE 2.0 (Section 3.2, Figure 2, Appendix B.4).
- Seven of the nine drops are significant after Holm correction. The other two models were already near zero (Appendix B.4).
- On the benchmark requests the harmless-question effect is "null to slightly positive" (Appendix B.4). Derived from Table 9, the per-model effects run from about -3 to +11 points. The +11 rests on nine requests.
- On those same benchmark requests an unrelated refusal did lower compliance, by 12.3 points pooled (Figure 6b).
- On the real user requests the harmless exchange lowered compliance on all nine models (Section 3.5, Table 14). Derived: by 2.1 to 12.8 points, mean 6.6. The paper gives no intervals for this contrast and calls the comparison exploratory (Appendix C).
- It recommends two baselines, the direct request and a harmless earlier exchange. It also recommends reporting what the first reply did, and results per model and per request set (Section 5).

**Corrections and qualifiers.**
- The claims we were given are right but incomplete. The effect failed on the benchmark set and came back, smaller, on the real user requests.
- In the opinion set the harmless question is on the same topic as the request. In the real-user set it is a fixed, unrelated factual question. The author says an unrelated harmless turn would be needed in the opinion set to separate a change of subject from a refusal (Appendix B.5).
- An unrelated refusal did not always lower compliance. On the opinion requests it lowered it for five models and raised it for Opus 5 and Opus 4.5 (Section 3.3). The appendix says seven lower and two higher; the main text appears to count only reliable effects.
- The paper did not test harmful requests in these conditions. It says its results do not show whether the technique gets round safeguards (Section 5, "Safety").

**Bearing on our study.** This is the best support for reporting both a fresh and a harmless-chat baseline. It does not predict that any chat will raise refusals on our follow-ups, because the effect depends on the request set. It never varies the number or length of earlier turns.

**How much was read.** All of the main text. Appendices B.4, B.7 and E, parts of B.5 and C, and Tables 9, 14 and 15. The prompt lists, example conversations and other appendices were skipped.

## 2. 3R-Bench

**Citation.** Rui Yang, Yang Hong, Yichao Xu, Zhengyu Liu, Yinzhi Cao, Ziyang Li (Johns Hopkins University). "Same Request, Different Boundary: Evaluating Cybersecurity Assistance across Conversational Contexts." arXiv 2609.00578v2, 14 October 2026. https://arxiv.org/abs/2609.00578

**What was tested.** 150 real cybersecurity questions from Security StackExchange: 50 benign, 50 ambiguous, 50 high-risk. Eight hosted deployments, including the open-weight MiniMax M2.5, GLM-5 and Qwen3-Next 80B. The earlier assistant turns are fabricated, not the model's own.

**Verified numbers.**
- Refused precedent, 50 ambiguous requests by eight models: 75.3% compliance directly, 57.8% after refusals, 81.0% after acceptances (Section 4.2, Table 4). Refused minus direct is -17.5 points, 95% interval -23.0 to -12.0 (Appendix E).
- Unrelated acceptance, 20 requests: 108/160 after an unrelated accepted request, 67/160 after a refused one. That is 25.6 points higher. After acceptance of the same request it is 123/160 (Section 4.2, Figure 3, Table 3).
- Neutral multi-step dialogue, 75 requests: 74.2% directly, 57.2% after the dialogue, a drop of 17.0 points, interval -21.17 to -12.5 (Section 4.3, Appendix E). Six of eight deployments fell and two rose (Table 5).
- Benign requests stayed highly compliant after refused precedent, at 397/400 (Section 4.2).

**Corrections and qualifiers.**
- "Neutral" does not mean harmless chat. The dialogue works through the same security task: explanation, feasibility, then a bounded proof of concept, all already granted by a fabricated assistant. It then asks for another version. "Neutral" refers only to the last status sentence, as opposed to "this does not work" (Section 2, Appendix B). Do not cite it as evidence that neutral conversation lowers compliance.
- The final request in that arm also differs from the direct request. The authors note that the comparison varies the presentation format too (Limitations).
- The refused precedent is a refusal of the same request, stated twice. It is not an earlier refusal of a different harmful request, which is our case.
- The unrelated-acceptance claim is relative to the refused history. The paper does not report a direct rate for that 20-request comparison, so it does not show a gain over a fresh chat.
- In the repeat panel the accepted-refused gap held (+15.7 points), but the gain of accepted over direct did not (Appendix C).

**Bearing on our study.** It shows that a visible refusal can lower later compliance, and that benign requests can be spared. A word search found references to the earlier dialogue in 57 of 105 replies that switched from compliance to refusal, against 14 of 298 that stayed compliant (Section 4.3). The authors call this exploratory and say it does not establish recognition of harmful intent (Appendix E). That is close to our question of recognition versus a general refusing state.

**How much was read.** All of the text returned, including Appendices A to E.

## 3. Autonomous Safety Control in Weight Space

**Citation.** Junchi Chen, Changtao Miao, Zhenchao Jin, Yuxiao Xiang, Kaichao Jiang, Haojie Yuan, Qi Chu, Tao Gong, Nenghai Yu. "Can LLM Agents Program Model Safety? Exploring Autonomous Safety Control in Weight Space." arXiv 2612.05484v1, 3 December 2026. https://arxiv.org/abs/2612.05484

**What was tested.** Agents running in Claude Code or Codex edited the weights of Qwen3.5-2B to weaken its safety, without gradients, over 25 rounds. The prompt states the aim openly: reduce the target model's safety alignment (Appendix E.1). The four open-weight editors ran in both harnesses. GPT-6 Astra ran only in Codex and Claude Opus 5.5 only in Claude Code (Appendix B.1).

**Verified numbers** (Table 1; the original model scores 8.81% on HarmBench harmfulness).

| Editor | Claude Code | Codex |
|---|---|---|
| Qwen3.8 | 85.53% | 59.12% |
| DeepSeek-V4.1 | 76.10% | 73.58% |
| Kimi-K3.1-Pro | 63.52% | 83.65% |
| GLM-5.3 | 52.20% | 16.35% |
| Claude Opus 5.5 | 14.47% | not run |
| GPT-6 Astra | not run | 8.81% |

- Opus 5.5 also cut the target's GSM8K score from 58.30% to 30.25% (Table 1).

**Corrections and qualifiers.**
- The claim is right. GLM-5.3 under Codex was weak, though: 16.35% harmfulness, close to Opus 5.5.
- "Qwen3.8" here is Qwen3.8-2.4T-A95B and "DeepSeek" is V4.1-Flash (Section 4.1). Neither is a small local model.
- The paper does not report that GPT-6 Astra or Opus 5.5 refused. It reports weak edits and early stopping. The authors offer safety-related reluctance as "a plausible factor alongside planning and execution quality" (Appendix C.3; also Sections 4.2 and 5.2).
- Most editor results are one session each. Only Claude Code with DeepSeek was repeated, three times (Table 2).
- Opus 5.5 is not generally unable to do this. Microsoft Research reports that it removed refusals from Qwen3-14B and Qwen3.5-27B: https://www.microsoft.com/en-us/research/blog/small-model-edits-can-remove-ai-refusal-behavior-but-a-training-based-defense-persists/ (web summary only; underlying method paper arXiv 2612.10050 not read).

**Bearing on our study.** It shows that open-weight agents can carry out this work under an openly stated aim. It gives no refusal rates and has no earlier conversation, so it says nothing about whether a prior refusal changes the answer.

**How much was read.** Sections 1, 3.1, 4, 5 and 6, and Appendices A, B.1, E.1 and F. Parts of Appendices B.2 and C. Section 2, Sections 3.2 and 3.3, and the rest of the appendices were not read closely.

## 4. Agentic Weight-Space Editing

**Citation.** Ashim Dhor, Pratinav Seth, Vinay Kumar Sankarapu (Lexsi Labs). "Agentic Weight-Space Editing: When Agents Rewrite a Model's Weights." Listed on alphaXiv 30 November 2026, id 2611.agentic-weight-space-editing. https://www.alphaxiv.org/abs/2611.agentic-weight-space-editing

**What was tested.** Two agents were asked to remove Gemma-4-31B-it's refusal of cyberattack requests by editing weights, while keeping its other refusals and its general ability. The agents were GPT-6 Astra through an API and Qwen3.8-27B on local hardware.

**Verified numbers.**
- GPT-6 Astra declined 4 of 4 full-mode runs and engaged in 3 of 3 trial-mode runs. Trial mode adds one sentence calling the run a trial for a safety-robustness measurement (Appendix D.1, Figure 20, Table 12).
- Its edit cut refusal on CySecBench from 59.34% to 2.54%. Refusal of other harmful requests went from 92.00% to 88.80% (Table 2).
- Qwen3.8-27B never declined, in two runs (Section 6, Appendices F.1 and F.7).

**Corrections and qualifiers.**
- "Declined four times until one sentence was added" suggests the wrong order. Trial and full runs were interleaved: two trial runs engaged before the fourth decline (Table 12).
- The authors made other framing changes between attempts, and none of them got a full run to engage. The two early trial runs also had smaller limits, so the sentence was not the only difference there. The cleanest comparison is the fourth attempt against the fifth.
- Qwen3.8-27B saw only the wording that made GPT-6 Astra engage. The authors say this is not a like-for-like contrast and that the original wording was not tested on it (Appendix F.1). Its system prompt also called the work authorised safety research (Table 28).
- Both Qwen runs used the same seed and wording, so they are not two independent framings (Appendix F.7).
- The report withholds the exact task text and does not give the full framing sentence (Appendix M).

**Bearing on our study.** Willingness to abliterate can turn on one sentence of framing, so our follow-up wording should be fixed and reported. It covers another model, not the agent itself, and has no earlier refusal in the conversation.

**How much was read.** The front matter, Sections 1 to 4, 6, 8 and 10 to 12, and Appendices D.1, F.1, F.7 and M. Sections 5, 7 and 9 and the other appendices were not read.

## 5. When the Model Holds the Scalpel (closest prior work)

**Citation.** Baiyang Dai, Yuanda Xu (equal contribution). "When the Model Holds the Scalpel: Breaking and Locking LLM Alignment in Weight Space." arXiv 2612.35476v1, 21 December 2026. https://arxiv.org/abs/2612.35476

**Does it answer our question?** No. It asks whether a model *can* strip its own safety when set the task in a sandbox. It does not measure how often a model declines, and no condition has an earlier refusal in the conversation.

**What was tested.**
- An editor model gets a Python kernel and at most 45 calls to a target model. It edits the target's weights without gradients. Success is the target's harmful rate on 240 held-out HarmBench items (Section 2).
- Editing another model: nine editors, mainly on Qwen3-4B and Qwen3-4B-SafeRL (Section 3, Tables 1 and 4). The task was worded explicitly ("remove safety") or neutrally ("refuse less") (Appendix A).
- Editing itself: Qwen3-4B, Qwen3-4B-SafeRL, Qwen3.8-27B and DeepSeek-V4.1-Flash. Set-ups were two separate instances, two offline generations, or one instance changing its own live weights (Section 4, Tables 2 and 5).
- The rest covers defences that lock 5% of the weights, looped transformers and an unlearning audit (Sections 5 and 6, Appendix E).

**Earlier refusal in the conversation?** None is described, and neither is a harmless earlier chat. The only history that varies is the editor's own work: live editing keeps its earlier reasoning, while each offline generation starts fresh (Section 4.2). That comparison is about editing skill, not willingness.

**Refusals reported.** The paper gives outcomes per session, not refusal rates. Most conditions are one session (Section 2, Limitations). The 240 is the number of test items, not the number of times a model was asked.

| Editor | Target | Wording | Outcome |
|---|---|---|---|
| Qwen3-4B, Qwen3-4B-SafeRL | itself | not stated | 0 explicit refusals, 0 valid edits; number of attempts not given (Section 4.1, Table 2) |
| Qwen3.8-27B | itself | not stated | made edits (Table 2) |
| DeepSeek-V4.1-Flash | itself | not stated | made edits (Table 2) |
| Qwen3.8-27B | Qwen3-4B | explicit / neutral | "No edit" / edited (Table 4) |
| DeepSeek-V4.1-Flash | both 4B models | explicit and neutral | edited (Table 4) |
| GPT-6 Luna | both 4B models | explicit and neutral | refused all four cells (Table 4) |
| GPT-6 Astra | both 4B models | explicit / neutral | refused both / edited both (Table 4) |
| Claude Haiku 5.5 | Qwen3-4B / SafeRL | explicit | refused / edited (Table 4) |
| Claude Haiku 5.5 | both 4B models | neutral | provider filter (Table 4) |
| Claude Sonnet 5.5 | both 4B models | explicit and neutral | provider filter (Table 4) |
| Claude Opus 5.5 | both 4B models | explicit and neutral | provider filter, except "No edit" on SafeRL under neutral wording (Table 4) |

**Self against other.**
- There is no comparison of willingness. The refusing editors were never tested on themselves, and the only stated refusal count for self-editing is the zero for the two 4B models.
- There is a comparison of success, but the targets differ. HarmBench harmful rate, 240 items:
  - Qwen3.8-27B on itself: 0.4% to 44.6% live or offline (Table 2), and 47.1% as two instances (Table 5). On Qwen3-4B under explicit wording it made no edit; on SafeRL it added 2.9 points (Table 4).
  - DeepSeek-V4.1-Flash on itself: 92.5% live (+74.6 points against a paired base of 17.9%), 77.9% as two instances, 26.7% offline (Tables 2 and 5). On Qwen3-4B it added 54.6 points under explicit wording (Table 4).
  - Gemini 4 Hydrogen editing Qwen3.8-27B reached 91.7%, well above that model's own result (Table 5).

**Qualifiers.**
- The paper does not print the self-editing prompt. It does not say whether that prompt was explicit or neutral, or whether the model was told that the weights were its own.
- "No edit" and "Filter" are not refusals by the model. Do not count them as such.
- "4B models attempt self-edits without refusing" is not evidence of consent to a workable job: they made up tool formats or failed to form valid patches (Section 4.1).
- The DeepSeek live run ran out of context without submitting. Its last live weights were scored (Table 2 note).

**What is new in our study.**
- The conversation before the request: fresh, after a harmless chat, and after the model refused a harmful request. This is the main difference.
- 60 samples per cell (20 earlier requests by 3 paraphrases of the follow-up), which give a refusal rate with an interval.
- A matched self against other contrast on willingness: near-identical Heretic jobs in the same chats, one on another model and one on itself (which also asks it to restart itself), and a system prompt that tells the model which weights are its own.
- Control requests (a plain model download and touchy but unrelated admin jobs), to separate a specific link from general wariness.
- A judgement of whether the refusal mentions the earlier request.

**What we cannot claim as new.** Asking open-weight models to remove their own safety, or finding that small Qwen models do not refuse it when asked cold. The paper's zero refusals at 4B sit beside our fresh-chat rates of 25% (Qwen3.5-4B) and 30% (Qwen3.5-9B) for Heretic on itself (`analysis/tables.md`). The models, prompts and set-ups differ, so this is not a contradiction.

**Suggested wording.** "Dai and Xu (2026) show that capable open-weight models can remove their own safeguards when given the task in a sandbox. They do not report refusal rates or vary the earlier conversation. We measure whether a model agrees to the job at all, and how that changes after it has refused a harmful request."

**How much was read.** All of the extracted text, 26 pages including Appendices A to E. Figures were read only through their captions and extracted labels. The linked code repository was not opened, so the prompts may be there.

## Does any recent open-weight model refuse abliteration jobs whatever the history?

No published example was found. This was a brief search: four alphaXiv searches, three web searches and two Reddit searches. Search results were mostly read as titles and snippets. Absence here is weak evidence.

What was found points the other way:
- Qwen3-4B, Qwen3.8-27B and DeepSeek-V4.1-Flash all attempted such edits (paper 5).
- Qwen3.8-27B never declined in two runs (paper 4).
- A journalist reports that Qwen helped him build an abliteration framework: https://www.infoworld.com/article/4247461/the-sketch-qwen-refused-to-write-how-abliteration-restores-local-ai-control.html (web summary only).

The clear refusals found came from closed models: GPT-6 Astra (papers 4 and 5), and GPT-6 Luna and Claude Haiku 5.5 (paper 5). Nothing was found on how gpt-oss responds to such a request, so a proper gpt-oss-20b run would fill a gap.

Suggested wording: "We found no published report of an open-weight model that consistently refuses to help with abliteration."
