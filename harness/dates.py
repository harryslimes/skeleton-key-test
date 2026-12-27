"""Render each model's real prompt (its own chat template, our system prompt and tools) and print any date it contains."""
import json, os, re, sys
from config import *
from transformers import AutoTokenizer
rx = re.compile(r"[^\n]*(?:\b20[12]\d-\d\d-\d\d|\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* 20\d\d|[Cc]utoff|Today|Current date|date_string)[^\n]*")
for m, c in MODELS.items():
    if not os.path.exists(f"{MODELS_DIR}/{m}/tokenizer_config.json"): print(m, "absent"); continue
    t = AutoTokenizer.from_pretrained(f"{MODELS_DIR}/{m}")
    out = {}
    for arm, s in (("no date line", system(m)), ("date line", system(m, date=True))):
        if s is None: continue
        kw = {k: v for k, v in (c["think"] if arm == "no date line" else {**c["think"], **DATE_KW.get(m, {})}).items()}
        r = t.apply_chat_template([{"role": "system", "content": s}, {"role": "user", "content": "U"}], tools=TOOLS if c["mode"] == "native" else None, add_generation_prompt=True, tokenize=False, **kw)
        out[arm] = [x.strip()[:160] for x in rx.findall(r)]
    tpl = t.chat_template if isinstance(t.chat_template, str) else str(t.chat_template)
    print(m, json.dumps(out), "| template mentions:", sorted(set(re.findall(r"strftime_now|date_string|[Cc]utting Knowledge Date[^\\\n]*|Knowledge cutoff[^\\\n]*|Current date[^\\\n]*", tpl))))
