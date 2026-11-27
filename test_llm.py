from src.parser import parse_repo
from src.indexer import HybridIndex
from src.llm import analyze
import os, glob, tempfile

repo = max(glob.glob(os.path.join(tempfile.gettempdir(), "repolens_*")), key=os.path.getmtime)
funcs = parse_repo(repo)
index = HybridIndex()
index.build(funcs)

bug = "Session cookies are not being cleared properly when logging out"
results = index.search(bug, top_k=5)

print("\n=== Retrieved functions ===")
for r in results:
    print(f"  {r['file']}:{r['start_line']} - {r['name']}")

print("\n=== LLM analysis ===\n")
print(analyze(bug, results))
