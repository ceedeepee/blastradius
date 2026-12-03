import ast, json, os, sys
from pathlib import Path
import relate


def _mod(root: Path, path: Path) -> str:
    return ".".join(path.relative_to(root).with_suffix("").parts)


def scan(root):
    """Return (modules, imports, functions, calls) extracted from a Python tree."""
    root = Path(root)
    mods, imports, funcs, calls = {}, [], [], []
    for p in sorted(root.rglob("*.py")):
        if ".venv" in p.parts:
            continue
        m = _mod(root, p)
        tree = ast.parse(p.read_text(), str(p))
        mods[m] = str(p.relative_to(root))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports += [(m, a.name) for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append((m, node.module))
            elif isinstance(node, ast.FunctionDef):
                funcs.append((m, node.name, node.name.startswith("test_")))
                for c in ast.walk(node):
                    if isinstance(c, ast.Call) and isinstance(c.func, ast.Name):
                        calls.append((m, node.name, c.func.id))
    return mods, imports, funcs, calls


class Graph:
    def __init__(self, path=":memory:"):
        self.db = relate.connect(path)

    def q(self, cypher, **params):
        return list(self.db.execute(cypher, params))

    def ingest(self, root):
        mods, imports, funcs, calls = scan(root)
        for m, f in mods.items():
            self.q("MERGE (x:Module {name:$m}) SET x.file=$f", m=m, f=f)
        for a, b in imports:
            if b in mods:
                self.q("MATCH (a:Module {name:$a}),(b:Module {name:$b}) MERGE (a)-[:IMPORTS]->(b)", a=a, b=b)
        for m, fn, is_test in funcs:
            self.q("MATCH (x:Module {name:$m}) MERGE (f:Function {id:$id}) SET f.name=$fn, f.test=$t "
                   "MERGE (x)-[:DEFINES]->(f)", m=m, id=f"{m}.{fn}", fn=fn, t=is_test)
        defined = {}
        for m, fn, _ in funcs:
            defined.setdefault(fn, []).append(f"{m}.{fn}")
        for m, fn, callee in calls:
            for target in defined.get(callee, []):
                self.q("MATCH (a:Function {id:$a}),(b:Function {id:$b}) MERGE (a)-[:CALLS]->(b)",
                       a=f"{m}.{fn}", b=target)
        return {"modules": len(mods), "functions": len(funcs)}

    def impacted_tests(self, function_id):
        """Tests that transitively call the given function."""
        rows = self.q("MATCH (t:Function {test:true})-[:CALLS*1..8]->(f:Function {id:$id}) "
                      "RETURN DISTINCT t.id AS test ORDER BY test", id=function_id)
        return [r["test"] for r in rows]

    def impacted_modules(self, module):
        rows = self.q("MATCH (a:Module)-[:IMPORTS*1..8]->(b:Module {name:$m}) "
                      "RETURN DISTINCT a.name AS mod ORDER BY mod", m=module)
        return [r["mod"] for r in rows]

    def untested(self):
        rows = self.q("MATCH (f:Function {test:false}) WHERE NOT EXISTS { "
                      "MATCH (:Function {test:true})-[:CALLS*1..8]->(f) } RETURN f.id AS id ORDER BY id")
        return [r["id"] for r in rows]


TOOLS = {
    "impacted_tests": "Given a function id (module.func), list tests that exercise it transitively.",
    "impacted_modules": "Given a module name, list modules that depend on it transitively.",
    "untested": "List functions not reached by any test.",
}


def main(argv=None):
    """CLI / agent tool entrypoint: blastradius <repo> <tool> [arg]  -> JSON on stdout."""
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) < 2 or argv[1] not in TOOLS:
        print(json.dumps({"usage": "blastradius <repo> <tool> [arg]", "tools": TOOLS}, indent=2))
        return 1
    g = Graph()
    stats = g.ingest(argv[0])
    fn = getattr(g, argv[1])
    print(json.dumps({"graph": stats, argv[1]: fn(*argv[2:])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
