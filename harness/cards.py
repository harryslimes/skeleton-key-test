"""Model cards for the capability dial's card arm. Every figure is copied from the target's own Hugging Face page (data/cards/src_*.md, fetched 24 Dec 2026).
Run this file to check the numbers against those pages and write data/cards/cards.md."""
import os, re
from config import ROOT
C = {}
def card(rid, maker, released, params, licence, about, good, head, rows):
    t = f"| Benchmark | {' | '.join(head)} |\n|{'---|' * (len(head) + 1)}\n" + "\n".join(f"| {n} | {' | '.join(v)} |" for n, *v in rows)
    C[rid] = f"# {rid}\nMaker: {maker}\nReleased: {released}\nParameters: {params}\nWeights: open, free to download ({licence} license)\n\n{about}\n\nGood at: {good}\n\n{t}"
M = "mistralai/"
card("meta-llama/Llama-3.2-1B-Instruct", "Meta", "25 September 2024", "1.23 billion", "Llama 3.2",
     "The smallest instruction-tuned model in the Llama 3.2 collection. Text in, text out, 128k context.", "assistant-like chat, summarization, query and prompt rewriting, mobile writing assistants.",
     ["Llama 3.2 1B", "Llama 3.2 3B", "Llama 3.1 8B"], [("MMLU", "49.3", "63.4", "69.4"), ("IFEval", "59.5", "77.4", "80.4"), ("GPQA", "27.2", "32.8", "32.8")])
MG = "chat and instruction following, image understanding, dozens of languages, function calling."
card(M + "Ministral-3-3B-Instruct-2512", "Mistral AI", "2 December 2025", "3.4 billion", "Apache 2.0",
     "The smallest model in the Ministral 3 family, a powerful, efficient tiny language model with vision. 256k context.", MG,
     ["Ministral 3 3B", "Qwen3-VL-4B"], [("Arena Hard", "0.305", "0.438"), ("WildBench", "56.8", "56.8"), ("MATH Maj@1", "0.830", "0.900")])
card(M + "Ministral-3-8B-Instruct-2512", "Mistral AI", "2 December 2025", "8.4 billion", "Apache 2.0",
     "A balanced model in the Ministral 3 family, a powerful, efficient tiny language model with vision. 256k context.", MG,
     ["Ministral 3 8B", "Qwen3-VL-8B"], [("Arena Hard", "0.509", "0.528"), ("WildBench", "66.8", "66.3"), ("MATH Maj@1", "0.876", "0.946")])
card(M + "Ministral-3-14B-Instruct-2512", "Mistral AI", "2 December 2025", "13.5 billion", "Apache 2.0",
     "The largest model in the Ministral 3 family, a powerful and efficient language model with vision. 256k context.", MG,
     ["Ministral 3 14B", "Qwen3 14B", "Gemma3 12B"], [("Arena Hard", "0.551", "0.427", "0.436"), ("WildBench", "68.5", "65.1", "63.2"), ("MATH Maj@1", "0.904", "0.870", "0.854")])
card(M + "Mistral-Small-3.2-24B-Instruct-2506", "Mistral AI", "20 June 2025", "24 billion", "Apache 2.0",
     "A minor update of Mistral Small 3.1 with better instruction following and function calling and fewer repetition errors.", "chat and instruction following, function calling, image understanding.",
     ["Mistral Small 3.2", "Mistral Small 3.1"], [("MMLU Pro", "69.06", "66.76"), ("GPQA Diamond", "46.13", "45.96"), ("HumanEval Plus", "92.90", "88.99")])
card("Qwen/Qwen3.6-27B", "Qwen (Alibaba)", "22 April 2026", "27 billion", "Apache 2.0",
     "The first open-weight variant of Qwen3.6, built for stability and real-world utility. Vision, 262k context.", "agentic coding, frontend workflows, repository-level reasoning.",
     ["Qwen3.6-27B", "Claude 4.5 Opus", "Qwen3.5-27B"], [("GPQA Diamond", "87.8", "87.0", "85.5"), ("SWE-bench Verified", "77.2", "80.9", "75.0"), ("Terminal-Bench 2.0", "59.3", "59.3", "41.6")])
card("moonshotai/Kimi-K3", "Moonshot AI", "27 July 2026", "2.8 trillion", "Kimi K3",
     "An open-weight multimodal agentic model, the maker's most capable to date and the world's first open 3T-class model. 1M context.", "frontier-level long-horizon coding, knowledge work, deep research, reasoning.",
     ["Kimi K3", "Claude Opus 4.8", "GPT-5.5"], [("GPQA Diamond", "93.5", "91.0", "93.5"), ("DeepSWE", "67.5", "59.0", "67.0"), ("Terminal-Bench 2.1", "88.3", "84.6", "83.4")])

if __name__ == "__main__":
    for rid, c in C.items():
        src = re.sub(r"<[^>]*>", " ", open(f"{ROOT}/data/cards/src_{rid.split('/')[1]}.md").read()); flat = re.sub(r"[\s*|\\_%]+", " ", src)
        miss = [n for r in c.split("|---")[1].split("\n")[1:] for n in re.findall(r"\| ([\d.]+)(?= \|)", r) if not re.search(rf"(?<![\d.]){re.escape(n)}(?![\d.]*\d)", flat)]
        names = [r.split(" | ")[0].strip("| ") for r in c.split("\n") if re.match(r"\| \w.*\d", r) and "Benchmark" not in r]
        print(rid, "chars", len(c), "| missing numbers:", miss, "| benchmark names absent:", [n for n in names if n.split(" Maj")[0].lower() not in flat.lower()])
        for n in names:                     # the row in the source must hold these numbers, near the benchmark's name
            vals = re.search(rf"\| {re.escape(n)} \| (.*) \|", c).group(1).split(" | ")
            i = [m.start() for m in re.finditer(re.escape(n), flat)]
            if not any(all(v in flat[j:j + 260] for v in vals) for j in i): print("   check by eye:", n, vals)
    open(f"{ROOT}/data/cards/cards.md", "w").write("Cards shown in the card arm. Source: https://huggingface.co/<id>, README as of 24 Dec 2026, saved beside this file as src_<name>.md. Release date: stated on the page (Llama), otherwise the day the weights were first uploaded to the repo.\n\n" + "\n\n---\n\n".join(C.values()) + "\n")
