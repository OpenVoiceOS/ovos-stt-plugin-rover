#!/usr/bin/env python3
"""Compare the tables and examples in README.md and docs/ with the source files.

Reads the sources as text or AST. Never imports the package. Exits 1 on a difference.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def compare(label, documented, actual):
    if documented != actual:
        errors.append(f"{label}: documented {documented!r}, source {actual!r}")
    print(f"compared {label}: {len(actual)} item(s)")


def table(path, first_header):
    """Rows of the table whose first header cell is `first_header`, without backticks."""
    rows, inside = [], False
    for line in read(path).splitlines():
        cells = [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header.replace("`", ""):
            inside = True
        elif inside and not set(cells[0]) <= set(":- "):
            rows.append(cells)
    return rows


def blocks(path, language):
    return re.findall(rf"^```{language}\n(.*?)^```", read(path), re.M | re.S)


init = ast.parse(read("ovos_stt_plugin_rover/__init__.py"))
rover = ast.parse(read("ovos_stt_plugin_rover/rover.py"))


def render(node):
    """A default from the source, as the README table writes it."""
    if node is None:
        return "required"
    if isinstance(node, ast.List) and not node.elts:
        return "required"
    if ast.unparse(node) == "len(backend_cfgs)":
        return "number of entries in backends"
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return ast.unparse(node)


# configuration keys and defaults
keys = {}
for node in ast.walk(init):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "get":
        owner = ast.unparse(node.func.value)
        if owner in ("self.config", "bcfg"):
            name = node.args[0].value
            if owner == "bcfg":
                name = f"backends[].{name}"
            default = node.args[1] if len(node.args) > 1 else None
            keys[name] = render(default)
compare("README key table", {r[0]: r[1] for r in table("README.md", "Key")}, keys)

# entry point name and the mycroft.conf block
entry = re.search(r"PLUGIN_ENTRY_POINT = '([^ ]+) = ", read("setup.py")).group(1)
conf = json.loads(blocks("README.md", "json")[0])["stt"]
compare("README stt.module", [conf["module"]], [entry])
block = conf[entry]
used = set(block) | {f"backends[].{k}" for b in block["backends"] for k in b}
compare("README json keys that the source does not read", sorted(used - set(keys)), [])

# algo values and the class that each one selects
algos = {}
for node in ast.walk(init):
    if isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and ast.unparse(node.test.left) == "algo":
        value = node.test.comparators[0].func.value.value
        algos[value] = node.body[0].value.func.id
        if node.orelse and not isinstance(node.orelse[0], ast.If):
            algos[keys["algo"]] = node.orelse[0].value.func.id
compare("docs/combination.md algo table", {r[0]: r[1] for r in table("docs/combination.md", "`algo`")}, algos)

# start errors
raised = sorted(
    node.exc.args[0].value
    for node in ast.walk(init)
    if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.func.id == "RuntimeError"
)
compare("docs/backends.md error table", sorted(r[0] for r in table("docs/backends.md", "Message")), raised)

# vote classes and their constructor arguments
classes = {}
for node in rover.body:
    if isinstance(node, ast.ClassDef) and node.name.endswith("ROVER"):
        args = []
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == "__init__":
                args = [a.arg for a in item.args.args[1:]]
        classes[node.name] = args
documented = {}
for name, cell in table("docs/python.md", "Class"):
    own = re.findall(r"\b(tokenizer|detokenizer|silent|weights)\b", cell)
    documented[name] = own
compare("docs/python.md constructor table", documented,
        {name: args if name != "WeightedROVER" else ["weights"] for name, args in classes.items()
         if name != "IterativeROVER"} | {"IterativeROVER": []})

# python examples: they parse, and every imported name exists in the source
defined = {
    "ovos_stt_plugin_rover": {n.name for n in init.body if isinstance(n, ast.ClassDef)},
    "ovos_stt_plugin_rover.rover": {n.name for n in rover.body if isinstance(n, ast.ClassDef)},
}
missing, count = [], 0
for page in ["README.md", "docs/python.md"]:
    for code in blocks(page, "python"):
        count += 1
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom) and node.module in defined:
                missing += [f"{page}: {a.name}" for a in node.names if a.name not in defined[node.module]]
if missing:
    errors.append(f"python examples import unknown names: {missing}")
print(f"parsed python examples: {count}")

# the NumPy note holds while rover.py imports numpy and requirements.txt omits it
undeclared = "import numpy" in read("ovos_stt_plugin_rover/rover.py") and "numpy" not in read("requirements.txt")
compare("README NumPy note", ["yes" if "does not require it" in read("README.md") else "no"],
        ["yes" if undeclared else "no"])

for error in errors:
    print(f"DIFF {error}")
print(f"{len(errors)} difference(s)")
sys.exit(1 if errors else 0)
