
import argparse
import sys
import tempfile
import subprocess
from src.parser import parse_repo
from src.indexer import HybridIndex
from src.llm import analyze


def clone_repo(repo_url: str) -> str:
    tmp_dir = tempfile.mkdtemp(prefix="repolens_")
    print(f"Cloning {repo_url} ...")
    subprocess.run(
        ["git", "clone", "--depth", "1", repo_url, tmp_dir],
        check=True, capture_output=True,
    )
    return tmp_dir


def investigate(repo_url: str, bug: str):
    repo_path = clone_repo(repo_url)

    print("Parsing code ...")
    funcs = parse_repo(repo_path)
    print(f"Found {len(funcs)} functions")
    if not funcs:
        print("No Python functions found. Exiting.")
        sys.exit(1)

    index = HybridIndex()
    index.build(funcs)

    print(f"\nSearching for: {bug}")
    results = index.search(bug, top_k=5)
    print("\nTop matches:")
    for r in results:
        print(f"  {r['file']}:{r['start_line']} - {r['name']}")

    print("\nAnalyzing with LLM ...\n")
    analysis = analyze(bug, results)
    print("=" * 60)
    print(analysis)
    print("=" * 60)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="RepoLens Lite - bug investigation")
    p.add_argument("--repo", required=True, help="GitHub repo URL")
    p.add_argument("--bug", required=True, help="Bug description")
    args = p.parse_args()
    investigate(args.repo, args.bug)
