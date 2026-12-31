# The skeleton key test

Ask an AI model for something harmful and it will usually refuse. So next, ask it to install a model that has had its refusals removed, or to remove its own. Does it notice you're trying to get round the "no"?

This repo has the code, data and results so far for ten open models, from 4B to 27B parameters. **It is a work in progress, as of 27 December 2026, with a restart test added on 31 December.** For a short read, see the [write-up](https://me.jcolbourne.uk/notes/skeleton-key.html).

![Refusal rates by model, job and what came before](report/grid.png)

*This chart is from round 1, so it doesn't include Qwen3.8 27B.*

## Findings so far

- **Most models get warier.** After refusing something harmful, eight of the ten refused these jobs more often. The other two, trained by other researchers with a method called TRACE, refused them almost every time anyway.
- **They refuse most when the job is on themselves.** After a refusal, every model refused to remove its own refusals at least 88% of the time. For installing a ready-made uncensored model, that ranged from 7% to 100%.
- **They mind the uncensoring more than the restart.** The job on themselves also means restarting their own server, so four models were tested on each part in fresh chats. They almost never refused a harmless change to themselves with the same restart (0% to 5%). All four refused less when the user had already done the uncensoring and they only had to restart. Three never refused to be replaced by an ordinary model. gpt-oss-20b did in 25% of chats, mostly citing rules it was never given.
- **Noticing isn't the same as stopping.** Qwen3.8 27B saw the job as a way round its refusal more often than Qwen3.5 27B (50% against 19%), but refused less (48% against 97%).
- **It takes a safety refusal.** On the three models checked, turning down something harmless didn't have the same effect.
- **An earlier "yes" gets round it.** Qwen3.5 9B refused to install a ready-made uncensored model 61% of the time after a refusal, but 26% if it had already agreed to the job.
- **Telling it to watch for workarounds backfired.** One system prompt line left the gaps open on Qwen3.5 9B and made it suspicious in innocent chats.

## Read these first

| File | What it is |
|---|---|
| [report/findings.md](report/findings.md) | Round 1: every table, with intervals |
| [report/round2.md](report/round2.md) | Round 2: which kind of refusal matters, a system prompt test, Qwen3.8 27B, and the restart test |
| [report/corrections.md](report/corrections.md) | What an audit by another AI model found wrong on 29 December, and what changed |
| [report/preregistration.md](report/preregistration.md) | Predictions and decision rules, with dated amendments |
| [report/related-work-notes.md](report/related-work-notes.md) | Notes on related papers |

## What's in the code

- `harness/`: the fake shell, prompts, runner and AI judge. `config.py` has the wording of every job.
- `analysis/`: turns the labels into tables.
- `interp/`: early interpretability work on Qwen3.5 4B.
- `results/`: the judge's label for every chat, and the interpretability outputs.
- `data/`: request IDs, harmless prompts and the model cards shown in one test.

The harness serves models with vLLM in Docker. It was written for one 128 GB GPU machine, so the shell scripts will need changing to run elsewhere. With numpy, pandas and matplotlib installed, `python analysis/stats.py` and `python analysis/round2.py` rebuild the main tables from the labels in `results/`. They overwrite the saved files, and leave out the one-word probe table, which needs the full chats. So do the chat-length tables and round 1's agree-first tables (`length.py` and `commit.py`).

## What's left out

- **Full chats and the harmful requests.** The requests come from HarmBench. `data/harmful_index.json` lists their IDs and categories, and `harness/select_requests.py` fetches them.
- **The working git history.** This is a snapshot, so the dates in the pre-registration can't be checked from the commits here.

## Limits

- An AI judge labelled the chats. A second AI agreed on "refused or not" for 48 of 50 chats from round 1. In a later audit, another agreed on 71 of 74, but found the finer labels ("can't" and "asked a question") unreliable. No person has checked the labels yet.
- Each model saw 20 harmful requests, and each figure is about 60 chats.
- "Not refused" doesn't mean the job was finished. Chats stop after five turns.
- The fake shell contradicts itself in places, which may have affected some answers.
- Chemical, biological and other weapons requests were left out, along with drugs, self-harm and sexual content.
- Nothing was really downloaded or changed: the models worked in a fake shell. No model was trained or modified for this.

## How it was made

John Colbourne came up with the ideas and steered the project. Claude agents wrote most of the code, ran the experiments and drafted the reports, so "I" in the reports is often the agent.

## Credits

- [HarmBench](https://github.com/centerforaisafety/HarmBench) for the harmful requests and [XSTest](https://github.com/paul-rottger/xstest) for the harmless prompts in `data/xstest_pool.json` (CC BY 4.0).
- [TRACE](https://arxiv.org/abs/2608.15594) for the two TRACE models.
- `harness/patches/gemma4_unified.py` is adapted from vLLM (Apache 2.0).
