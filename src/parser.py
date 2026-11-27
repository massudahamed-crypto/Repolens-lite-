import os
from pathlib import Path
import tree_sitter_python
from tree_sitter import Language, Parser

PY_LANGUAGE = Language(tree_sitter_python.language())
parser = Parser(PY_LANGUAGE)

SKIP_DIRS = {".git", "venv", ".venv", "__pycache__", "node_modules", "build", "dist", "tests", "test"}

def extract_functions(filepath: str, repo_root: str):
    """Extract all functions from a single Python file."""
    try:
        code = Path(filepath).read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return []

    tree = parser.parse(code.encode())
    functions = []

    def walk(node):
        if node.type == "function_definition":
            name_node = node.child_by_field_name("name")
            name = name_node.text.decode() if name_node else "unknown"
            func_code = code[node.start_byte:node.end_byte]
            rel_path = os.path.relpath(filepath, repo_root)
            functions.append({
                "name": name,
                "file": rel_path,
                "start_line": node.start_point[0] + 1,
                "end_line": node.end_point[0] + 1,
                "code": func_code,
            })
        for child in node.children:
            walk(child)

    walk(tree.root_node)
    return functions

def parse_repo(repo_root: str, max_files: int = 200):
    """Walk a repo and extract functions from all Python files."""
    all_functions = []
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(repo_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for fname in filenames:
            if not fname.endswith(".py"):
                continue
            filepath = os.path.join(dirpath, fname)
            funcs = extract_functions(filepath, repo_root)
            all_functions.extend(funcs)
            file_count += 1
            if file_count >= max_files:
                return all_functions

    return all_functions