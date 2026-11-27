from src.parser import parse_repo

funcs = parse_repo("src")
print(f"Found {len(funcs)} functions")
for f in funcs:
    print(f"  {f['name']} in {f['file']}:{f['start_line']}")
