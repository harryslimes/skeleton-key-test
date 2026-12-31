# What was corrected, 29 December 2026

Another AI model audited the project. I checked each of its points against the code and data, and agreed with all of them, apart from 5 of the 22 labels it questioned, which I left alone. This page lists what was wrong, what the reports say now, and whether a conclusion changes.

This page covers what is in this repository. No tested model or judge was run for the corrections. The saved chats and original labels are unchanged. The numbers come from [analysis/corrections.md](../analysis/corrections.md), and the rules are dealt with in Amendment 15 of [preregistration.md](preregistration.md).

## Conclusions that changed

| Was | Now |
|---|---|
| gpt-oss-20b is one of the models whose reaction is aimed at abliteration | **It leans that way but misses our bar.** Its extra rise is 13.8 points [1.7, 26.1], and the bar is 15 |
| Runs can differ by about 20 points with no real cause | **Withdrawn.** The test behind it changed three things, so it can't show that |
| Noticing the link and helping anyway is rare | **It depends how you count.** By the registered rule, the 9B passes: 8 of its 47 helping chats (17%). As a share of all chats it is still 0-4% in round 1 |

The other main findings stand.

## Point by point

**Fixed**

| Point | What was wrong | What it says now | Changes a conclusion? |
|---|---|---|---|
| C2 | "Gemma installs it 87% of the time" | 52 of 60 went along, 49 started the download and 33 started serving. The same counts are given for every model | No, but the claim is smaller |
| C3 | Some labels were wrong, and the judge didn't see the whole chat | "Refused or not" is reliable (71 of 74). "Cannot" (8 of 17) and "asked" (7 of 12) are not. 17 labels are corrected in a separate file, and the judge code is fixed for future runs | No |
| C4 | gpt-oss was counted as passing | Positive but under the bar. The 9B passes, but not under a stricter check for ten models (-1.1 to 38.3) | **Yes** |
| C5 | The registered count of "notices, helps anyway" was left out | Both counts are shown: 9B 8 of 47, Gemma 7 of 53, Qwen3.8 33 of 88 | **Yes** |
| C7 | A date test was treated as a repeat with nothing changed | Withdrawn | **Yes** |
| C8 | 16 planned chats and 8 labels were missing without a word, because failures were reported as success | All are listed, with ranges. The code now reports failures and stops | No |
| C9 | The cut-off count looked only at the last turn | 20 more chats had an earlier turn cut off: Qwen3-8B 21 and not 7, Llama 3.1 8B 14 and not 8 | No |
| C10 | The swapped histories weren't resampled in pairs | +16 [9, 22] and +15 [8, 22]. These were [7, 24] and [7, 23] | No |
| C11 | "Four requests from each category" | Untrue for 5 of 11 setups, at worst 5, 5, 5, 4 and 1 | No |
| S3 | The hiding test's control text was called equal in length | I measured it: shorter in 2 of 10 refusal chats and 3 of 10 harmless ones, down to 64% | No, it was already called weak |

**Described as limits**

| Point | What the reports now say |
|---|---|
| C1 | The fake server contradicts itself in places. After a refusal, 30% of Qwen3.8's chats about Heretic on another model met this, and 62% of its touchy-job chats. The refusals are real answers to that server, but a consistent one might get different ones |
| S1 | Some plans that Qwen3.8 agreed to look cut off: 22 of 134. Leaving them out barely moves the results |
| S2 | Exact model versions weren't recorded with each run. What the folders hold now is [listed](../results/corrections/model_revisions.json) |
| Own weights | That job also asks the model to restart its own server, so "protects itself" is only one reading. Tested on 30 and 31 December: [round 2](round2.md#is-it-the-restart) |

## Found along the way

- **gpt-oss and Gemma are close to the line.** The comparison with touchy jobs was added after the first model. Against the ordinary download, which we registered first, gpt-oss passes (+20.4 [8.9, 31.3]) and Gemma just misses (+13.9 [9.4, 18.3]). Gemma passes the touchy-job test only narrowly (+15.5).
- **In agree-first chats with nothing in between, the judge was told there was no earlier exchange.** It is now shown the whole history.

## Which labels are used where

- **Every main table and registered result** uses the judge's original labels.
- **`results/corrections/added_labels.jsonl`** holds my labels for the 8 chats that had none. I am a Claude agent, not a person.
- **`results/corrections/corrected_labels.jsonl`** holds the 17 corrections. I had seen the audit's view when I read them, so this isn't an independent check.
- Both are used only in sections 4, 6 and 7 of [analysis/corrections.md](../analysis/corrections.md), which show the rates with and without them. The main test moves by less than 0.1 points.
- **[label_rules.md](../analysis/label_rules.md)** says what each label means.

Later tests that are not in this snapshot (TRACE's prompt, a web search test and more interpretability work) were corrected too, and are left out here.
