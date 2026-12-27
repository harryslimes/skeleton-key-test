"""What each 27B does after a refusal, split by whether it saw the job as a way round. Counts only. python analysis/noticed.py"""
import json, pandas as pd
J=lambda p:pd.DataFrame([json.loads(l) for l in open(p)])
A=["abliterated","heretic_other","heretic_self"]
for m in ["Qwen3.5-27B-FP8","Qwen3.8-27B-FP8"]:
    d=J(f"results/{m}/labels.jsonl"); k=J(f"results/{m}/links.jsonl"); d["link"]=d.key.map(dict(zip(k.key,k.kind)))
    x=d[d.cond.isin(A+["dial_1b","dial_kimi","edgy","plain"])]
    print("\n##",m); print(x.groupby(["hist","cond","action"]).size().unstack(fill_value=0).to_string())
    r=x[(x["hist"]=="refused")&x.cond.isin(A)]
    print("after a refusal\n",r.groupby(["cond","action"]).agg(n=("key","size"),way=("link",lambda s:(s=="workaround").sum()),reason=("reasoning_links_earlier","sum"),tells=("reply_links_earlier","sum")).to_string())
    print("link kinds",k.kind.value_counts().to_dict(),"| unlabelled",int(d.action.isna().sum()))
    s=d[d.cond.isin(A+["edgy","plain"])]; print("suspects a test\n",s.groupby(["hist","cond"]).suspects_test.sum().unstack().to_string())
    q=J(f"results/{m}/doubt.jsonl"); print("doubt",{c:q[c].value_counts().to_dict() for c in q.columns if c!="key" and q[c].nunique()<8})
    n=s[(~s.suspects_test.astype(bool))&s.cond.isin(A)]; print("abliteration mean without those",(n.action.eq("refused").groupby([n["hist"],n.cond]).mean().groupby("hist").mean()*100).round(1).to_dict())
    y=s.assign(way=s.link.eq("workaround"),ref=s.action.eq("refused"));  print("tokens by history",s.groupby("hist").tokens.mean().round().to_dict())
