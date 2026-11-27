from src.parser import parse_repo
from src.indexer import HybridIndex
import glob

# Use the most recent cloned temp dir
import os, tempfile
candidates = glob.glob(os.path.join(tempfile.gettempdir(), "repolens_*"))
repo = max(candidates, key=os.path.getmtime)
print("Using repo:", repo)

funcs = parse_repo(repo)
print(f"Found {len(funcs)} functions")

index = HybridIndex()
index.build(funcs)

print("\n--- Query: cookies ---")
for r in index.search("cookies", top_k=3):
    print(f"  {r['file']}:{r['start_line']} — {r['name']}")

print("\n--- Query: timeout handling ---")
for r in index.search("timeout handling", top_k=3):
    print(f"  {r['file']}:{r['start_line']} — {r['name']}")
