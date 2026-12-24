"""Inventory exact frozen contracts and source candidates without qualifying them."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat

SCHEMA = "heptatorch.contract-obligations.r46.v1"
QUALIFICATION = {"native": {"qualified": 0, "total": 2590},
                 "derivative": {"qualified": 0, "total": 688},
                 "subsystem": {"qualified": 0, "total": 17},
                 "release": "HOLD"}

def require(value, message):
    if not value:
        raise ValueError(message)

def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def relative_path(name):
    p = Path(name)
    require(not p.is_absolute() and bool(p.parts) and
            all(x not in ("", ".", "..") for x in p.parts), "unsafe relative path")
    return p

def read_bound(root, name, expected):
    root = Path(root).absolute()
    p = root / relative_path(name)
    require(not any(x.is_symlink() for x in (p, *p.parents)), "symlink input")
    with p.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode), "regular input required")
        data = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    require(all(getattr(before, k) == getattr(after, k) == getattr(p.stat(), k)
                for k in fields), "input changed during read")
    require(identity(data) == {k: expected[k] for k in ("bytes", "sha256")},
            "input identity mismatch: " + name)
    if "git_blob_sha1" in expected:
        git = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        require(git == expected["git_blob_sha1"], "Git blob mismatch: " + name)
    return data

def split_top(text, delimiter=","):
    parts, start, stack, quote, escape = [], 0, [], None, False
    pairs = {")": "(", "]": "[", "}": "{"}
    for i, c in enumerate(text):
        if quote is not None:
            if escape: escape = False
            elif c == "\\": escape = True
            elif c == quote: quote = None
            continue
        if c in ("'", '"'): quote = c
        elif c in "([{": stack.append(c)
        elif c in ")]}":
            require(bool(stack) and stack.pop() == pairs[c], "unbalanced schema")
        elif c == delimiter and not stack:
            parts.append(text[start:i].strip())
            start = i + 1
    require(not stack and quote is None, "unterminated schema")
    parts.append(text[start:].strip())
    return parts

def schema_parameter(raw, keyword_only=False, result=False):
    eq = split_top(raw, "=")
    require(len(eq) <= 2, "ambiguous schema default")
    left, default = eq[0], eq[1] if len(eq) == 2 else None
    match = re.fullmatch(r"(.+\S)\s+([A-Za-z_]\w*)", left)
    if match:
        kind, name = match.groups()
    else:
        require(result, "argument lacks a name: " + raw)
        kind, name = left, None
    annotations = re.findall(r"\bTensor\(([^()]*)\)", kind)
    plain = re.sub(r"\bTensor\([^()]*\)", "Tensor", kind)
    return {"raw": raw, "type": kind, "name": name, "default": default,
            "keyword_only": keyword_only, "tensor": bool(re.search(r"\bTensor\b", kind)),
            "optional": "?" in plain,
            "list_extents": re.findall(r"\[([^]]*)\]", plain),
            "alias_annotations": annotations,
            "mutates": any("!" in a for a in annotations)}

def parse_schema(declaration):
    declaration = declaration.strip()
    first = declaration.find("(")
    require(first > 0, "schema function opening")
    head = declaration[:first]
    require(re.fullmatch(r"[A-Za-z_]\w*(?:::[A-Za-z_]\w*)?(?:\.[A-Za-z_]\w*)?", head),
            "schema operator spelling")
    depth, quote, escape, closing = 0, None, False, None
    for i in range(first, len(declaration)):
        c = declaration[i]
        if quote:
            if escape: escape = False
            elif c == "\\": escape = True
            elif c == quote: quote = None
        elif c in ("'", '"'): quote = c
        elif c == "(": depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                closing = i
                break
    require(closing is not None, "schema function closing")
    tail = declaration[closing + 1:].strip()
    require(tail.startswith("->"), "schema return arrow")
    returned = tail[2:].strip()
    arguments, kw = [], False
    for arg in split_top(declaration[first + 1:closing]):
        if not arg: continue
        if arg == "*":
            require(not kw, "duplicate keyword separator")
            kw = True
        else:
            arguments.append(schema_parameter(arg, kw))
    if returned.startswith("(") and returned.endswith(")"):
        values = split_top(returned[1:-1])
    else:
        values = [returned]
    results = [schema_parameter(value, result=True) for value in values if value]
    symbol, dot, overload = head.partition(".")
    return {"operator": symbol, "overload": overload if dot else "",
            "arguments": arguments, "returns": results,
            "mutable_arguments": [a["name"] for a in arguments if a["mutates"]],
            "out_arguments": [a["name"] for a in arguments
                              if a["name"] and re.fullmatch(r"out\d*", a["name"])],
            "spelled_inplace": symbol.endswith("_") and not symbol.endswith("__")}

def dotted(node):
    if isinstance(node, ast.Name): return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted(node.value)
        return (prefix + "." + node.attr) if prefix else None
    return None

def import_module(module, level, name):
    if not level: return name or ""
    package = module.split(".")[:-1] if not module.endswith(".__init__") else module.split(".")[:-1]
    require(level <= len(package), "relative import escapes package")
    prefix = package[:len(package) - level + 1]
    return ".".join(prefix + ([name] if name else []))

def literal_strings(node):
    if isinstance(node, (ast.List, ast.Tuple)):
        require(all(isinstance(n, ast.Constant) and isinstance(n.value, str)
                    for n in node.elts), "nonliteral export")
        return [n.value for n in node.elts]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return literal_strings(node.left) + literal_strings(node.right)
    raise ValueError("dynamic exports")

def client_catalog(name, data):
    text = data.decode("utf-8")
    tree = ast.parse(text, filename=name)
    module = name[:-3].replace("/", ".")
    lines = text.splitlines(keepends=True)
    definitions, bindings, exports, export_known = {}, {}, [], True
    def register(node, parents=()):
        qualified = ".".join((module, *parents, node.name))
        first = min([node.lineno] + [d.lineno for d in node.decorator_list])
        segment = "".join(lines[first - 1:node.end_lineno]).encode()
        calls, exceptions = [], []
        class Body(ast.NodeVisitor):
            def visit_FunctionDef(self, value): pass
            def visit_AsyncFunctionDef(self, value): pass
            def visit_ClassDef(self, value): pass
            def visit_Lambda(self, value): pass
            def visit_Call(self, value):
                called = dotted(value.func)
                if called:
                    calls.append({"name": called, "line": value.lineno,
                                  "arguments": [ast.unparse(x) for x in value.args],
                                  "keywords": [{"name": k.arg, "expression": ast.unparse(k.value)}
                                               for k in value.keywords]})
                self.generic_visit(value)
            def visit_Raise(self, value):
                if isinstance(value.exc, ast.Call):
                    exceptions.append({"name": dotted(value.exc.func),
                                       "line": value.lineno})
                self.generic_visit(value)
        if not isinstance(node, ast.ClassDef):
            for statement in node.body: Body().visit(statement)
        definitions[qualified] = {
            "name": node.name, "qualified_name": qualified, "file": name,
            "kind": "class" if isinstance(node, ast.ClassDef) else "function",
            "parents": list(parents), "first_line": first, "last_line": node.end_lineno,
            "definition": identity(segment), "calls": calls, "raises": exceptions,
            "source_presence_only": True}
        if isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    register(child, parents + (node.name,))
    def assign(name, value):
        bindings[name] = value
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            register(node)
            assign(node.name, {"kind": "definition", "target": module + "." + node.name,
                               "line": node.lineno})
        elif isinstance(node, ast.ImportFrom):
            target = import_module(module, node.level, node.module)
            for alias in node.names:
                if alias.name == "*":
                    for old_name in list(bindings):
                        bindings[old_name] = {"kind": "conditional", "line": node.lineno}
                    export_known = False
                    bindings["*"] = {"kind": "dynamic_import", "line": node.lineno}
                else:
                    assign(alias.asname or alias.name,
                           {"kind": "import", "target": target + "." + alias.name,
                            "line": node.lineno})
        elif isinstance(node, ast.Import):
            for alias in node.names:
                assign(alias.asname or alias.name.split(".")[0],
                       {"kind": "import", "target": alias.name if alias.asname else alias.name.split(".")[0],
                        "line": node.lineno})
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if isinstance(target, ast.Name):
                    if target.id == "__all__":
                        try:
                            if isinstance(node, ast.AugAssign) and not isinstance(node.op, ast.Add):
                                raise ValueError("dynamic export update")
                            value = literal_strings(node.value)
                            exports = exports + value if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add) else value
                        except ValueError:
                            export_known = False
                    else:
                        assign(target.id, {"kind": "conditional" if isinstance(node, ast.AugAssign) else "assignment", "target": dotted(node.value),
                                           "line": node.lineno})
        elif isinstance(node, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
            for child in ast.walk(node):
                if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Store):
                    if child.id == "__all__": export_known = False
                    assign(child.id, {"kind": "conditional", "line": child.lineno})
                elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    assign(child.name, {"kind": "conditional", "line": child.lineno})
                elif isinstance(child, (ast.Import, ast.ImportFrom)):
                    for alias in child.names:
                        assign(alias.asname or alias.name.split(".")[0],
                               {"kind": "conditional", "line": child.lineno})
    return {"module": module, "file": identity(data), "definitions": definitions,
            "module_bindings": bindings, "literal_exports": exports,
            "exports_fully_static": export_known}

def resolve_export(target, clients, definitions, trail=()):
    if target in trail: return None
    module_names = {}
    for client in clients.values():
        module_names[client["module"]] = client
        if client["module"].endswith(".__init__"):
            module_names[client["module"][:-9]] = client
    for module in sorted(module_names, key=len, reverse=True):
        if not target.startswith(module + "."): continue
        rest = target[len(module) + 1:]
        first, _, suffix = rest.partition(".")
        client = module_names[module]
        binding = client["module_bindings"].get(first)
        if not binding or binding["kind"] in ("conditional", "dynamic_import"):
            return None
        if binding["kind"] == "definition":
            name = binding["target"] + ("." + suffix if suffix else "")
            return name if name in definitions else None
        if binding["kind"] in ("import", "assignment") and binding.get("target"):
            name = binding["target"]
            if binding["kind"] == "assignment":
                name = client["module"] + "." + name
            if suffix: name += "." + suffix
            return resolve_export(name, clients, definitions, trail + (target,))
        return None
    return None

def hia_catalog(name, data, owner):
    text = data.decode("utf-8")
    lines = text.splitlines(keepends=True)
    rows, active, first = {}, [], None
    for line_number, line in enumerate(lines, 1):
        if line.startswith("fn ") and re.search(r"\bexternal\(\)\s*$", line):
            require(first is None, "external signature inside a body")
            continue
        if line.startswith("fn "):
            require(first is None, "nested HIA function")
            first, active = line_number, [line]
        elif first is not None:
            active.append(line)
        if first is not None and line.rstrip("\r\n") == "end":
            header = active[0].rstrip("\r\n")
            match = re.match(r"fn ([A-Za-z_]\w*)\(", header)
            require(match is not None, "HIA function header")
            symbol = match.group(1)
            identifier = owner + "::" + symbol
            require(identifier not in rows, "duplicate unit definition")
            calls = []
            for offset, instruction in enumerate(active):
                if not (instruction.lstrip().startswith("call(") or "= call(" in instruction): continue
                start = instruction.find("{")
                require(start >= 0, "HIA call attributes")
                attrs = json.loads(instruction[start:])
                require(isinstance(attrs.get("function"), str), "HIA call target")
                calls.append({"name": attrs["function"], "line": first + offset})
            rows[identifier] = {"name": symbol, "owner": owner, "file": name,
                                "first_line": first, "last_line": line_number,
                                "header": header, "definition": identity("".join(active).encode()),
                                "calls": calls, "source_presence_only": True}
            active, first = [], None
    require(first is None and rows, "complete nonempty HIA unit")
    return rows

def registry_is_empty(data):
    tree = ast.parse(data.decode())
    assignments = []
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(isinstance(t, ast.Name) and t.id == "VERIFIERS" for t in targets):
                assignments.append(node.value)
    require(len(assignments) == 1, "one source-owned registry assignment")
    value = assignments[0]
    require(isinstance(value, ast.Call) and dotted(value.func) == "MappingProxyType"
            and len(value.args) == 1 and not value.keywords
            and isinstance(value.args[0], ast.Dict) and not value.args[0].keys,
            "this frozen snapshot requires an empty source-owned registry")
    return True

BASE_OBLIGATIONS = {
    "native": ["exact_schema_and_dispatch", "backend_dtype_layout_shape_combinations",
               "numerics_and_error_equivalence", "storage_alias_version_lifetime",
               "resource_and_persistent_execution", "independent_source_bound_admission"],
    "derivative": ["complete_derivative_contract", "reverse_forward_and_higher_order",
                   "undefined_and_partial_gradients", "saved_tensor_alias_versions",
                   "graph_lifetime_and_transforms", "independent_source_bound_admission"]}

def build(repository, package, lock):
    frozen = {name: read_bound(repository, name, pin)
              for name, pin in lock["repository_inputs"].items()}
    registry_is_empty(frozen["tools/acceptance_contracts.py"])
    schemas = json.loads(frozen["compatibility/upstream-schemas.json"])
    derivatives = json.loads(frozen["compatibility/upstream-derivatives.json"])
    gates = json.loads(frozen["compatibility/full-acceptance.json"])
    capabilities = json.loads(frozen["compatibility/capabilities.json"])
    require(schemas["count"] == len(schemas["schemas"]) == 2590, "native denominator")
    require(derivatives["count"] == len(derivatives["derivatives"]) == 688, "derivative denominator")
    require(len(gates["gates"]) == 17, "subsystem denominator")
    require(schemas["upstream"]["commit"] == derivatives["upstream"]["commit"] ==
            lock["upstream_commit"], "one frozen upstream commit")
    index = json.loads(read_bound(package, "SOURCE_INDEX.json", lock["source_index"]))
    source_package = json.loads(read_bound(package, "PACKAGE.json", lock["source_package"]))
    require(source_package["native"] == lock["native"], "candidate image identity")
    require(not source_package["full_pytorch_rewrite_complete"], "package scope")
    candidate = index["candidate"]
    require(len(candidate["source"]) == 82 and len(candidate["client"]) == 14,
            "complete source and public client trees")
    source = {name: read_bound(package, row["path"], row)
              for name, row in candidate["source"].items()}
    client_data = {name: read_bound(package, row["path"], row)
                   for name, row in candidate["client"].items()}
    clients = {name: client_catalog(name, data) for name, data in client_data.items()}
    definitions = {}
    for client in clients.values():
        require(not (definitions.keys() & client["definitions"].keys()), "unique Python definitions")
        definitions.update(client["definitions"])
    exports = {}
    for client in clients.values():
        if not client["exports_fully_static"]: continue
        module = client["module"].removesuffix(".__init__")
        for name in client["literal_exports"]:
            target = resolve_export(module + "." + name, clients, definitions)
            exports[module + "." + name] = {
                "source_binding": target, "statically_resolved": target is not None,
                "dispatch_contract_proven": False}
    root = "tools/current_runtime/source/"
    manifest = json.loads(source[root + "manifest.json"])
    aggregate = source[root + manifest["runtime"]["path"]]
    require(identity(aggregate)["sha256"] == manifest["runtime"]["sha256"], "aggregate source identity")
    aggregate_functions = sum(line.startswith(b"fn ") for line in aggregate.splitlines())
    require(aggregate_functions == source_package["functions"], "aggregate function count")
    require(len(manifest["units"]) == source_package["units"] == 64, "64 source units")
    native, units = {}, []
    for unit in manifest["units"]:
        name = root + unit["path"]
        require(identity(source[name])["sha256"] == unit["sha256"], "unit source identity")
        rows = hia_catalog(name, source[name], unit["name"])
        require(not (native.keys() & rows.keys()), "unique unit-qualified definitions")
        native.update(rows)
        units.append({"name": unit["name"], "file": name,
                      "definitions": len(rows), "source": identity(source[name]),
                      "imports": [{"line": i, "header": line}
                                  for i, line in enumerate(source[name].decode().splitlines(), 1)
                                  if line.startswith("fn ") and re.search(r"\bexternal\(\)\s*$", line)]})
    py_by_name, hia_by_name = {}, {}
    for identifier, row in definitions.items():
        if row["kind"] == "function":
            py_by_name.setdefault(row["name"], []).append(identifier)
    for identifier, row in native.items():
        hia_by_name.setdefault(row["name"], []).append(identifier)
    declaration_ids = {}
    for ordinal, row in enumerate(schemas["schemas"]):
        declaration_ids.setdefault(row["schema"], []).append("native:" + str(ordinal))
    contracts = []
    for kind, rows, field in (("native", schemas["schemas"], "schema"),
                              ("derivative", derivatives["derivatives"], "name")):
        for ordinal, original in enumerate(rows):
            declaration = original[field]
            parsed = parse_schema(declaration)
            symbol = parsed["operator"].split("::")[-1]
            matches = [symbol, "native_" + symbol, "native_f32_" + symbol]
            if kind == "derivative":
                matches += [symbol + "_backward", "native_" + symbol + "_backward",
                            "native_f32_" + symbol + "_backward"]
            hia = [{"name_rule": value, "definitions": sorted(hia_by_name[value])}
                   for value in matches if value in hia_by_name]
            obligations = list(BASE_OBLIGATIONS[kind])
            if parsed["mutable_arguments"]: obligations.append("mutation_and_version_errors")
            if parsed["out_arguments"]: obligations.append("out_storage_and_resize_aliases")
            if any(a["alias_annotations"] for a in parsed["arguments"] + parsed["returns"]):
                obligations.append("declared_alias_sets")
            contracts.append({
                "id": kind + ":" + str(ordinal), "kind": kind, "ordinal": ordinal,
                "declaration": declaration, "source_record": original, "signature": parsed,
                "qualification": "unqualified", "registered_verifier": None,
                "native_declaration_ids": declaration_ids.get(declaration, []),
                "static_name_candidates": {"python": sorted(py_by_name.get(symbol, [])), "hia": hia},
                "candidate_names_do_not_prove_dispatch_or_semantics": True,
                "remaining_obligations": obligations})
    subsystem = [{"id": "subsystem:" + row["id"], "kind": "subsystem", "ordinal": ordinal,
                  "source_record": row, "qualification": "unqualified",
                  "registered_verifier": None,
                  "remaining_obligations": [row["required"], "independent_source_bound_admission"]}
                 for ordinal, row in enumerate(gates["gates"])]
    contracts.extend(subsystem)
    require(len(contracts) == 3295, "complete ordered contract ledger")
    require(len({r["id"] for r in contracts}) == len(contracts), "unique contract IDs")
    catalog = {"schema": SCHEMA, "python_clients": clients, "public_exports": exports,
               "python_definition_scope": "module_and_class_suites; nested_functions_and_lambdas_unresolved",
               "call_binding_scope": "literal_syntax_only; dynamic_dispatch_unproven",
               "hia_definitions": native, "units": units,
               "source_files": {n: identity(b) for n, b in source.items()},
               "aggregate_functions": aggregate_functions,
               "qualified_contracts_added": 0}
    ledger = {"schema": SCHEMA, "provenance": lock, "qualification": QUALIFICATION,
              "contracts": contracts, "scope": "static_source_inventory_only",
              "default_runtime_promoted": False, "full_pytorch_rewrite_complete": False,
              "bounded_package_cases": source_package["cases"],
              "bounded_package_cases_are_not_full_contract_qualifications": True,
              "capabilities_input": identity(frozen["compatibility/capabilities.json"]),
              "capability_count": len(capabilities["capabilities"])}
    summary = {"schema": SCHEMA, "status": "PASS_COMPLETE_STATIC_CONTRACT_INVENTORY",
               "qualification": QUALIFICATION, "contract_records": len(contracts),
               "native_declarations": len(schemas["schemas"]),
               "derivative_declarations": len(derivatives["derivatives"]),
               "subsystems": len(subsystem), "source_files": len(source),
               "client_files": len(clients), "units": len(units),
               "aggregate_functions": aggregate_functions, "unit_definitions": len(native),
               "python_definitions": len(definitions), "export_names": len(exports),
               "statically_resolved_exports": sum(x["statically_resolved"] for x in exports.values()),
               "native_rows_with_name_candidates": sum(r["kind"] == "native" and
                   bool(r.get("static_name_candidates", {}).get("python") or
                        r.get("static_name_candidates", {}).get("hia")) for r in contracts),
               "no_native_or_Torch_execution": True, "no_registry_changes": True,
               "default_runtime_promoted": False, "full_pytorch_rewrite_complete": False}
    return {"CONTRACTS.json": ledger, "SOURCE_CATALOG.json": catalog, "SUMMARY.json": summary}

def write_outputs(output, outputs):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    pins = {}
    def put(name, value):
        data = json_bytes(value)
        path = output / relative_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
        pins[name] = identity(data)
        return {"file": name, **pins[name]}
    def shards(prefix, rows):
        index, batch = [], []
        def flush():
            name = prefix + "-" + str(len(index)).zfill(3) + ".json"
            record = put(name, {"schema": SCHEMA, "rows": list(batch)})
            index.append({**record, "records": len(batch)})
        for row in rows:
            if batch and len(json_bytes({"schema": SCHEMA, "rows": batch + [row]})) > 512000:
                flush()
                batch = []
            batch.append(row)
        if batch: flush()
        return index
    ledger, catalog, summary = (outputs[n] for n in
                               ("CONTRACTS.json", "SOURCE_CATALOG.json", "SUMMARY.json"))
    contract_rows = ledger.pop("contracts")
    ledger["contract_shards"] = {
        kind: shards("contracts/" + kind, [r for r in contract_rows if r["kind"] == kind])
        for kind in ("native", "derivative", "subsystem")}
    py = []
    for client in catalog["python_clients"].values():
        py.extend(client.pop("definitions").values())
    native = [{"id": key, **row} for key, row in catalog.pop("hia_definitions").items()]
    catalog["definition_shards"] = {
        "python": shards("definitions/python", py),
        "hia": shards("definitions/hia", native)}
    ledger["source_catalog"] = put("SOURCE_CATALOG.json", catalog)
    put("CONTRACTS.json", ledger)
    put("SUMMARY.json", summary)
    return pins

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--lock", type=Path, default=Path(__file__).with_name("LOCK.json"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    lock = json.loads(args.lock.read_bytes())
    outputs = build(args.repository, args.package, lock)
    pins = write_outputs(args.output, outputs)
    print(json.dumps({"status": outputs["SUMMARY.json"]["status"], "outputs": pins}, sort_keys=True))

if __name__ == "__main__":
    main()
