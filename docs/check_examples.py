"""Compare the tables and examples in the pages with the plugin source.

The source is read as an AST. No code of the package runs.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "ovos_phal_plugin_connectivity_events"
TREE = ast.parse((PACKAGE / "__init__.py").read_text(encoding="utf-8"))
README = (ROOT / "readme.md").read_text(encoding="utf-8")
CHECKS = (ROOT / "docs" / "connectivity-check.md").read_text(encoding="utf-8")
MESSAGES = (ROOT / "docs" / "bus-messages.md").read_text(encoding="utf-8")

# keys that ovos-PHAL reads, not this plugin
LOADER_KEYS = {"enabled"}

errors = []


def compare(label, documented, source):
    print(f"{label}: {len(documented)} documented, {len(source)} in the source")
    if documented != source:
        errors.append(f"{label}\n  documented: {documented}\n  source:     {source}")


def rows(page, first_header):
    """Cells of the table whose first header cell is `first_header`."""
    found, inside = [], False
    for line in page.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not set(cells[0]) <= set("-: "):
            found.append(cells)
    return found


def ticked(cell):
    return re.findall(r"`([^`]+)`", cell)


classes = {n.name: n for n in TREE.body if isinstance(n, ast.ClassDef)}
STATES = {n.targets[0].id: n.value.value
          for n in classes["ConnectivityState"].body if isinstance(n, ast.Assign)}
methods = {n.name: n for n in classes["ConnectivityEvents"].body
           if isinstance(n, ast.FunctionDef)}
calls = [n for n in ast.walk(TREE)
         if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]


def value(node, old, new):
    """Value of an operand in a condition of update_state."""
    if isinstance(node, ast.Name) and node.id == "new_state":
        return STATES[new]
    if isinstance(node, ast.Attribute) and node.attr == "state":
        return STATES[old]
    if isinstance(node, ast.Attribute) and node.value.id == "ConnectivityState":
        return STATES[node.attr]
    raise ValueError(f"unknown operand: {ast.dump(node)}")


def holds(test, old, new):
    left = value(test.left, old, new)
    right = value(test.comparators[0], old, new)
    op = type(test.ops[0])
    return {ast.Eq: left == right, ast.Gt: left > right,
            ast.GtE: left >= right, ast.LtE: left <= right}[op]


def walk(body, old, new, sent):
    """Follow update_state for one change and collect the messages it sends."""
    for node in body:
        if isinstance(node, ast.If):
            old_now = new if "state" in sent else old
            branch = node.body if holds(node.test, old_now, new) else node.orelse
            walk(branch, old, new, sent)
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Attribute):
            sent["state"] = new
        elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) \
                and getattr(node.value.func, "attr", "") == "emit":
            reply = node.value.args[0]
            data = ast.literal_eval(reply.args[1]) if len(reply.args) > 1 else None
            sent["messages"].append((reply.args[0].value, data))


# configuration keys and defaults
defaults = {}
for node in ast.walk(TREE):
    if isinstance(node, ast.BoolOp) and isinstance(node.values[0], ast.Call) \
            and getattr(node.values[0].func, "attr", "") == "get":
        defaults[node.values[0].args[0].value] = node.values[1].value
for call in calls:
    if call.func.attr == "get" and getattr(call.func.value, "attr", "") == "config":
        defaults.setdefault(call.args[0].value, False)
table = {ticked(r[0])[0]: json.loads(ticked(r[1])[0]) for r in rows(README, "Key")}
compare("config keys", {k: v for k, v in table.items() if k not in LOADER_KEYS}, defaults)

# entry point name in the configuration example
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
entry_point = next(iter(project["entry-points"]["opm.phal"]))
example = json.loads(re.search(r"```json\n(.*?)```", README, re.S).group(1))
compare("configuration example", example, {"PHAL": {entry_point: defaults}})

# states
compare("states", {ticked(r[0])[0]: int(r[1]) for r in rows(CHECKS, "State")}, STATES)

# connection flags of each state
flags = lambda on: "connected" if on else "disconnected"
compare("network and internet of each state",
        {ticked(r[0])[0]: (r[3], r[4]) for r in rows(CHECKS, "State")},
        {s: (flags(n > STATES["NONE"]), flags(n == STATES["FULL"])) for s, n in STATES.items()})

# what handle_check can give
given = {n.value.attr for n in ast.walk(methods["handle_check"])
         if isinstance(n, ast.Assign) and isinstance(n.value, ast.Attribute)
         and getattr(n.value.value, "id", "") == "ConnectivityState"}
compare("states a check gives",
        {ticked(r[0])[0] for r in rows(CHECKS, "State") if r[2] == "yes"}, given)

# bus messages
received = {c.args[0].value for c in calls
            if c.func.attr == "on" and isinstance(c.args[0], ast.Constant)}
sent_topics = {c.args[0].value for c in calls if c.func.attr == "reply"}
if any(c.func.attr == "response" for c in calls):
    sent_topics |= {f"{topic}.response" for topic in received}
message_rows = rows(MESSAGES, "Message")
compare("received messages",
        {ticked(r[0])[0] for r in message_rows if r[1] == "received"}, received)
compare("sent messages",
        {ticked(r[0])[0] for r in message_rows if r[1] == "sent"}, sent_topics)

# messages for each change of state
expected = {}
for old in STATES:
    for new in STATES:
        if new not in given or old == new or (old != "UNKNOWN" and old not in given):
            continue
        sent = {"messages": []}
        walk(methods["update_state"].body, old, new, sent)
        data = {topic: d["state"] for topic, d in sent["messages"] if d}
        expected[(old, new)] = ([t for t, d in sent["messages"] if not d],
                                data["mycroft.internet.state"],
                                data["mycroft.network.state"])
documented = {(ticked(r[0])[0], ticked(r[1])[0]): (ticked(r[2]), r[3], r[4])
              for r in rows(MESSAGES, "From")}
compare("changes of state", documented, expected)

# the Python example uses a message that the plugin receives
python = re.search(r"```python\n(.*?)```", README, re.S).group(1)
asked = {n.args[0].value for n in ast.walk(ast.parse(python))
         if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Message"}
compare("messages in the Python example", asked, received)

# data keys of the response
response = next(c for c in calls if c.func.attr == "response")
keys = [k.value for k in response.args[0].keys]
row = next(r for r in message_rows if ticked(r[0])[0].endswith(".response"))
compare("data of the response", ticked(row[2]), keys)
compare("data keys in the Python example",
        {n.slice.value for n in ast.walk(ast.parse(python)) if isinstance(n, ast.Subscript)},
        set(keys))

print("NOT_RUN: the Python example of readme.md needs a messagebus and ovos-PHAL")
for error in errors:
    print(f"DIFFERENT {error}")
sys.exit(1 if errors else 0)
