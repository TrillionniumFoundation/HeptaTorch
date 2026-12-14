#!/usr/bin/env python3
"""Read-only complete static verification of the fixed diagnostic workflow."""
import argparse
import ast
import hashlib
import json

def need(value, message):
    if not value:
        raise RuntimeError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
def inverse(record, count):
    before = record["before"]["text"]
    after = record["after"]["text"]
    for key in ("before", "after"):
        p = pin(record[key]["text"].encode())
        need(all(record[key][k] == v for k, v in p.items()), "full inverse endpoint")
    need(len(record["edits"]) == count, "complete declared edit count")
    value = before
    for edit in record["edits"]:
        need(value.count(edit["before"]) == 1 and edit["before"] != edit["after"], "single forward edit")
        value = value.replace(edit["before"], edit["after"], 1)
    need(value == after, "entire forward image")
    for edit in reversed(record["edits"]):
        need(value.count(edit["after"]) == 1, "single inverse edit")
        value = value.replace(edit["after"], edit["before"], 1)
    need(value == before, "entire inverse image")
    return before, after
def python_source(workflow):
    marker = "          /usr/bin/python3 -I -S -B - <<'PY'\n"
    need(workflow.count(marker) == 1 and workflow.endswith("          PY\n"), "one complete fixed inline Python")
    raw = workflow.split(marker, 1)[1][:-len("          PY\n")]
    lines = raw.splitlines(keepends=True)
    need(all(not line.strip() or line.startswith("          ") for line in lines), "complete YAML indentation")
    return "".join(line[10:] if line.startswith("          ") else line for line in lines)
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--review", required=True)
    args = p.parse_args()
    with open(args.review, "rb") as stream:
        review = json.load(stream)
    files = {}
    for row in review["complete_files"]:
        name = row["name"]
        need(name not in files, "unique complete review file")
        body = row["text"].encode()
        need(all(row[k] == v for k, v in pin(body).items()), "complete file bytes/hash/Git: " + name)
        files[name] = row["text"]
    old, transport = inverse(json.loads(files["complete-transport-derivation.json"]), 13)
    fixed_transport, workflow = inverse(json.loads(files["diagnostic-workflow-complete-derivation.json"]), 14)
    need(pin(old.encode())["sha256"] == "2caa1ad19451432f4af2a2d5d267d63a3b10efdc6cb5c903f7ccff954dc8acd1",
         "fixed complete previously successful transport")
    need(transport == fixed_transport == files["own1565-ci-source-cold-v3-artifact-transport.yml"],
         "complete two-stage derivative chain")
    need(workflow == files["own1565-ci-source-cold-v3-diagnostics.yml"], "exact proposed workflow")
    source = python_source(workflow)
    parent_source = python_source(transport)
    tree = ast.parse(source)
    parent = ast.parse(parent_source)
    compile(source, "<complete-readonly-artifact-diagnostics>", "exec")
    functions = {n.name:n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    parent_functions = {n.name:n for n in parent.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    preserved = sorted(set(parent_functions) - {"main"})
    need(len(preserved) == 11, "all nine original functions and two original classes")
    for name in preserved:
        need(ast.get_source_segment(source, functions[name])
             == ast.get_source_segment(parent_source, parent_functions[name]), "whole unchanged helper: " + name)
    need(set(functions) - set(parent_functions) == {"diagnostic_paths", "read_diagnostics"}, "two new read-only helpers")
    # Run only the closed, side-effect-free literal path-set helper. No ZIP,
    # download, environment, producer or other diagnostic function executes.
    local = {}
    helper = ast.Module(body=[functions["diagnostic_paths"]], type_ignores=[])
    exec(compile(ast.fix_missing_locations(helper), "<literal-diagnostic-paths>", "exec"), {}, local)
    selected = local["diagnostic_paths"]()
    need(len(selected) == 67 and all(isinstance(x,str) and not x.startswith("/") and ".." not in x.split("/")
                                  for x in selected), "all67 exact relative paths")
    for required in ("pipeline/failure.json", "pipeline/launcher-execution/stdout",
                     "pipeline/launcher-execution/stderr", "pipeline/execution/result.json",
                     "pipeline/execution/SOURCE/start.stdout", "pipeline/execution/SOURCE/start.stderr",
                     "pipeline/execution/SOURCE/child/failure.json"):
        need(required in selected, "explicit original diagnosis scope")
    assignments = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0],ast.Name):
            try:
                assignments[node.targets[0].id] = ast.literal_eval(node.value)
            except (TypeError, ValueError):
                pass
    expected = dict(ORIGINAL_RUN=49344264769, ORIGINAL_ATTEMPT=1, ARTIFACT=16785514437,
                    ORIGINAL_COMMIT="cb661b85b272759dbcaa3fcb9b25cdaf10d0ee8b",
                    ZIP_BYTES=42445567, ZIP_SHA256="43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268",
                    CHUNK_BYTES=8192, MAX_DIAGNOSTIC_FILE=2097152, MAX_DIAGNOSTIC_TOTAL=8388608,
                    MAX_DIRECTORY_BYTES=4194304, MAX_MEMBERS=20000,
                    MAX_TOTAL_UNCOMPRESSED=34359738368, MAX_MEMBER_UNCOMPRESSED=2147483648)
    need(all(assignments[k] == v for k,v in expected.items()), "all exact runtime bindings and bounds")
    need("resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))" in source
         and "resource.setrlimit(resource.RLIMIT_CPU, (60, 60))" in source
         and "signal.alarm(300)" in source, "unchanged transport resource bounds")
    need("branches: ['**']" in workflow and workflow.count("'.github/workflows/own1565-ci-source-cold-v3-diagnostics.yml'") == 1
         and "actions: read" in workflow and "cancel-in-progress: false" in workflow
         and "workflow_dispatch:" not in workflow, "single branch-push-only read transport")
    for node in ast.walk(tree):
        need(not (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
                  and node.func.attr in ("extract", "extractall", "write_bytes", "write_text")), "no member extraction or file write")
    print(json.dumps(dict(status="PASS_COMPLETE_DIAGNOSTIC_STATIC_REVIEW_ONLY", complete_files=len(files),
          workflow=pin(workflow.encode()), python_source=pin(source.encode()), original_helpers=preserved,
          exact_diagnostic_paths=sorted(selected), explicit_path_count=len(selected),
          inverse_edits=[13,14], Python_AST_compile=True, literal_path_helper_executed=True,
          ZIP_downloaded=False, original_artifact_body_read=False, production_executed=False,
          H=False, Actions_dispatch=False), sort_keys=True, indent=2))
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
