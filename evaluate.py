
import json
import os
import glob
import tempfile
from src.parser import parse_repo
from src.indexer import HybridIndex

# Load eval cases
with open("eval_set.json", encoding="utf-8") as f:
    cases = json.load(f)

# Find most recent cloned repo
candidates = glob.glob(os.path.join(tempfile.gettempdir(), "repolens_*"))
if not candidates:
    print("No cloned repo found. Run test_index.py first.")
    raise SystemExit(1)
repo = max(candidates, key=os.path.getmtime)
print(f"Using repo: {repo}\n")

# Build index once
funcs = parse_repo(repo)
index = HybridIndex()
index.build(funcs)

hybrid_hits_5 = vector_hits_5 = 0
hybrid_hits_1 = vector_hits_1 = 0

for case in cases:
    bug = case["bug"]
    expected = case["expected_file"].replace("\\", "/")

    v5 = {r["file"].replace("\\", "/") for r in index.search_vector_only(bug, top_k=5)}
    h5 = {r["file"].replace("\\", "/") for r in index.search(bug, top_k=5)}
    v1 = {r["file"].replace("\\", "/") for r in index.search_vector_only(bug, top_k=1)}
    h1 = {r["file"].replace("\\", "/") for r in index.search(bug, top_k=1)}

    vector_hits_5 += expected in v5
    hybrid_hits_5 += expected in h5
    vector_hits_1 += expected in v1
    hybrid_hits_1 += expected in h1

total = len(cases)
print(f"\nRecall@5 — vector: {vector_hits_5}/{total} ({vector_hits_5/total:.0%})  hybrid: {hybrid_hits_5}/{total} ({hybrid_hits_5/total:.0%})")
print(f"Recall@1 — vector: {vector_hits_1}/{total} ({vector_hits_1/total:.0%})  hybrid: {hybrid_hits_1}/{total} ({hybrid_hits_1/total:.0%})")
