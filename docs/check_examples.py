#!/usr/bin/env python3
"""Compare the tables and code blocks of the pages with the plugin source.

Reads the source as an AST and never imports the package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TREE = ast.parse((ROOT / "ovos_ww_plugin_vosk" / "__init__.py").read_text(encoding="utf-8"))
ENTRY_POINTS = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
    "project"]["entry-points"]["opm.wake_word"]
CLASSES = {n.name: n for n in TREE.body if isinstance(n, ast.ClassDef)}
LISTENER_KEYS = {"module", "listen", "active"}
errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def method(cls, name):
    return next(n for n in CLASSES[cls].body
                if isinstance(n, ast.FunctionDef) and n.name == name)


def constants(cls):
    return {n.targets[0].id: n.value.value for n in CLASSES[cls].body
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)}


RULES = constants("MatchRule")
WINDOW = constants("RollingWindow")


def config_gets(node, receiver):
    """{key: default expression or None} for every `<receiver>.get(key, ...)`."""
    out = {}
    for call in ast.walk(node):
        if (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
                and call.func.attr == "get" and ast.unparse(call.func.value) == receiver
                and call.args and isinstance(call.args[0], ast.Constant)):
            key = call.args[0].value
            default = call.args[1] if len(call.args) > 1 else None
            if out.get(key) is None:
                out[key] = default
    return out


def plugin_keys(cls):
    keys = {}
    for node in (method(cls, "__init__"), method(cls, "_load_model"),
                 method("RollingWindow", "_init_window")):
        keys.update(config_gets(node, "self.config"))
    return keys


def cell(expr):
    """The text that a Default cell must hold for one default expression."""
    if expr is None:
        return "none"
    text = ast.unparse(expr)
    symbolic = {"default_sample": "the entry name",
                "Configuration().get('lang')": "the global `lang`"}
    if text in symbolic:
        return symbolic[text]
    if text == "self.DEFAULT_WINDOW_SECONDS":
        return f"`{WINDOW['DEFAULT_WINDOW_SECONDS']}`"
    if text.startswith("MatchRule."):
        return f"`\"{RULES[text.split('.')[1]]}\"`"
    return f"`{json.dumps(ast.literal_eval(expr))}`"


def table(name, first_header, after=None):
    """Rows of the first table whose first header is `first_header`."""
    text = page(name)
    if after:
        text = text.split(after, 1)[1]
    rows, inside = [], False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == first_header:
            inside = True
        elif inside and line.startswith("|"):
            if not set(cells[0]) <= {"-"}:
                rows.append(cells)
        elif inside:
            break
    check(rows, f"{name}: no table with the header {first_header}")
    return rows


def compare_keys(name, rows, expected):
    documented = {r[0].strip("`"): r[1] for r in rows}
    check(set(documented) == set(expected),
          f"{name}: keys {sorted(documented)} differ from source {sorted(expected)}")
    for key, default in documented.items():
        if key in expected:
            check(default == expected[key],
                  f"{name}: default of {key} is {default}, source gives {expected[key]}")
    print(f"{name}: compared {len(documented)} keys and defaults")


# single engine
single = {k: cell(v) for k, v in plugin_keys("VoskWakeWordPlugin").items()}
compare_keys("README.md", table("README.md", "Key"), single)

# multi engine and its keywords
multi = {k: cell(v) for k, v in plugin_keys("VoskMultiWakeWordPlugin").items()}
multi["keywords"] = "`{}`"
compare_keys("docs/multiple-keywords.md",
             table("docs/multiple-keywords.md", "Key", "## Entry keys"), multi)
found = method("VoskMultiWakeWordPlugin", "found_wake_word")
keyword = config_gets(found, "kw")
# these three fall back with `or`, not with a get() default
check(set(keyword) == {"samples", "lang", "rule", "threshold", "wakeup"},
      f"source keyword keys changed: {sorted(keyword)}")
source = ast.unparse(found)
for line in ("kw.get('rule') or MatchRule.EQUALS", "kw.get('lang') or self.lang",
             "kw.get('samples') or [kw_name.replace('_', ' ').replace('-', ' ')]"):
    check(line in source, f"source no longer has: {line}")
compare_keys("docs/multiple-keywords.md",
             table("docs/multiple-keywords.md", "Key", "## Keyword keys"),
             {"samples": "the keyword name", "rule": f"`\"{RULES['EQUALS']}\"`",
              "lang": "the entry `lang`", "threshold": cell(keyword["threshold"]),
              "wakeup": cell(keyword["wakeup"])})

# time limits
check(f"from {WINDOW['MIN_CHECK_SECONDS']} to {WINDOW['MAX_SECONDS']}." in page("README.md"),
      "README.md: the range of time_between_checks differs from the source")
check(f"at most {WINDOW['MAX_SECONDS']}." in page("README.md"),
      "README.md: the maximum of window_seconds differs from the source")

# rules
documented = [r[0].strip("`") for r in table("docs/detection.md", "Rule")]
check(sorted(documented) == sorted(RULES.values()),
      f"docs/detection.md: rules {documented} differ from source {list(RULES.values())}")
print(f"docs/detection.md: compared {len(documented)} rules")

# models
lang2url = next(ast.literal_eval(n.value) for n in ast.walk(method("ModelContainer", "lang2modelurl"))
                if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "lang2url")
check("lang = lang.split('-')[0].lower()"
      in ast.unparse(method("ModelContainer", "download_language")),
      "download_language no longer strips the region")
rows = table("docs/models.md", "`lang`")
for row in rows:
    tag, model = row[0].strip("`"), row[1].strip("`")
    url = lang2url.get(tag.split("-")[0].lower())
    expected = url.split("/")[-1].removesuffix(".zip") if url else "not supported"
    check(model == expected, f"docs/models.md: {tag} is {model}, source gives {expected}")
covered = {r[0].strip("`").split("-")[0].lower() for r in rows}
missing = {k for k in lang2url if "-" not in k} - covered
check(not missing, f"docs/models.md: no row for {sorted(missing)}")
print(f"docs/models.md: compared {len(rows)} languages")

# entry points and constructors
rows = table("docs/python.md", "Class")
check(len(rows) == len(ENTRY_POINTS), "docs/python.md: entry point count differs")
for cls, entry, signature in ([c.strip("`") for c in r] for r in rows):
    check(ENTRY_POINTS.get(entry) == f"ovos_ww_plugin_vosk:{cls}",
          f"docs/python.md: {entry} does not load {cls}")
    args = method(cls, "__init__").args
    hotword = args.defaults[0].value
    check(signature == f'{cls}(hotword="{hotword}", config=None)',
          f"docs/python.md: wrong signature for {cls}")
print(f"docs/python.md: compared {len(rows)} classes")

# mycroft.conf blocks
pages = ["README.md", *sorted(f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md"))]
blocks = 0
for name in pages:
    for block in re.findall(r"^```json\n(.*?)^```", page(name), re.S | re.M):
        blocks += 1
        for word, entry in json.loads(block)["hotwords"].items():
            check(" " not in word, f"{name}: entry name {word} has a space")
            cls = ENTRY_POINTS.get(entry["module"], ":").split(":")[1]
            check(cls, f"{name}: unknown module {entry['module']}")
            if not cls:
                continue
            unknown = set(entry) - set(plugin_keys(cls)) - LISTENER_KEYS
            check(not unknown, f"{name}: {cls} does not read {sorted(unknown)}")
            for kw in entry.get("keywords", {}).values():
                check(set(kw) <= set(keyword), f"{name}: unknown keyword keys {sorted(kw)}")
print(f"compared {blocks} mycroft.conf blocks")

# Python example
example = ast.parse(re.findall(r"^```python\n(.*?)^```", page("docs/python.md"), re.S | re.M)[0])
methods = {n.name for c in ("RollingWindow", "VoskWakeWordPlugin") for n in CLASSES[c].body
           if isinstance(n, ast.FunctionDef)}
calls = 0
for node in ast.walk(example):
    if isinstance(node, ast.ImportFrom):
        for alias in node.names:
            check(node.module == "ovos_ww_plugin_vosk" and alias.name in CLASSES,
                  f"docs/python.md: cannot import {alias.name} from {node.module}")
    elif isinstance(node, ast.Call) and ast.unparse(node.func).startswith("engine."):
        calls += 1
        check(node.func.attr in methods, f"docs/python.md: no method {node.func.attr}")
    elif isinstance(node, ast.Call) and ast.unparse(node.func) == "VoskWakeWordPlugin":
        unknown = set(ast.literal_eval(node.args[1])) - set(single)
        check(not unknown, f"docs/python.md: unknown keys {sorted(unknown)}")
print(f"docs/python.md: compared {calls} method calls")

for error in errors:
    print("DIFF:", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
