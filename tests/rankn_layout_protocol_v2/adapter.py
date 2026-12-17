"""Reversible protocol/population/alias-sequence adaptation of the original chain gate."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_strided_chained_autograd_native_v1"
NATIVE_SHA = "eb466730c42ff4f3f3132885a598c26b98aa96b6d05478c8874acc9e5de4f3c3"
REPLAY_SHA = "607aad8cc9d7a81868825b40e2d3336f532627d54f3056d3dc93c441eca7949f"
POPULATION = "967ed0f5c71cee4e9610d30fac977fcf0cda8357316652a867db28baec6f73e9"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(path.read_bytes() == raw, "entire layout adapter dependency unchanged during load")
    return result


def verify_inputs():
    lock = json.loads((HERE / "inputs-lock.json").read_bytes())
    for name, expected in lock["original_sources"].items():
        raw = (ROOT / name).read_bytes()
        need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"],
             "complete fixed original layout producer: " + name)
    return lock


def definitions(source):
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def once(source, before, after):
    need(before != after and source.count(before) == 1, "one exact complete function adaptation site")
    return source.replace(before, after, 1)


def derive(filename, expected, edits, injected, permitted):
    verify_inputs()
    path = ORIGINAL / filename
    raw = path.read_bytes()
    need(sha(raw) == expected, "entire fixed original chained gate: " + filename)
    source, inverses = raw.decode(), []
    for before, after in edits:
        count = source.count(before)
        need(before != after and count > 0 and after not in source, "exact counted complete adapter edit")
        source = source.replace(before, after)
        inverses.append((before, after, count))
    restored = source
    for before, after, count in reversed(inverses):
        need(restored.count(after) == count, "exact complete adapter inverse cardinality")
        restored = restored.replace(after, before)
    need(restored.encode() == raw, "entire original chained module byte inverse")
    previous, current = definitions(raw.decode()), definitions(source)
    changed = {name for name in previous if previous[name] != current.get(name)}
    need(set(previous) == set(current) and changed == set(permitted), "only declared complete definitions changed")
    proof = dict(original=str(path.relative_to(ROOT)), original_sha256=expected,
        adapted_sha256=sha(source.encode()), complete_original_inverse=True,
        changed_definitions=sorted(changed), original_files_modified=False,
        unchanged_complete_definitions={name: sha(body.encode()) for name, body in previous.items() if name not in changed})
    result = types.ModuleType("layout60021_" + filename.replace(".", "_"))
    result.__file__ = str(path)
    result.__dict__.update(injected)
    result.__dict__.update(_self=result, ADAPTER_DERIVATION=proof)
    exec(compile(source, str(path) + ":layout60021", "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(path.read_bytes() == raw, "complete original chained module unchanged after adaptation")
    verify_inputs()
    result.DERIVATION = proof
    return result


def native_module():
    binding = load(HERE / "binding.py", "layout60021_build_binding")
    reference = load(HERE / "reference.py", "layout60021_actual_reference")
    version = load(ROOT / "tests/rankn_strided_autograd_fix_v1/version.py", "layout60021_original_alias_sequence")
    raw = (ORIGINAL / "native.py").read_text()
    old = definitions(raw)
    checked = once(old["checked_state"],
        '    value = run.memory(label + ":owner").state(leaf, views, seed, owned, public)',
        '    memory = run.memory(label + ":owner")\n'
        '    value = memory.state(leaf, views, seed, owned, public)\n'
        '    alias = getattr(run, "layout_alias", None)\n'
        '    value["alias"] = None if alias is None else memory.snapshot(alias, leaf, require_public=alias in public)')
    checked = once(checked,
        '    s.need(not differences, (recipe["id"], "complete actual Torch state differential", differences))',
        '    s.need((value["alias"] is None) == (expected["alias"] is None), "exact original detached-alias population")\n'
        '    if alias is not None:\n'
        '        for key in (*observer.VALUES, "torch_dtype", "shares_storage"):\n'
        '            if value["alias"][key] != expected["alias"][key]:\n'
        '                differences.append(dict(path=label + ".alias." + key, native=value["alias"][key], torch=expected["alias"][key]))\n'
        '        for key in observer.FLAGS:\n'
        '            if value["alias"]["identity"][key] != expected["alias"]["identity"][key]:\n'
        '                differences.append(dict(path=label + ".alias.identity." + key, native=value["alias"]["identity"][key], torch=expected["alias"]["identity"][key]))\n'
        '        s.need(value["alias"]["identity"]["storage_impl"] == value["leaf"]["identity"]["storage_impl"]\n'
        '               and value["alias"]["native_identity"]["version_handle"] == value["leaf"]["native_identity"]["version_handle"]\n'
        '               and value["alias"]["identity"]["tensor_impl"] != value["leaf"]["identity"]["tensor_impl"],\n'
        '               "detached Tensor has distinct descriptor and exact shared Storage/Version")\n'
        '    s.need(not differences, (recipe["id"], "complete actual Torch state differential", differences))')
    continuity = old["continuity"] + '\n    if previous["alias"] is not None and current["alias"] is not None:\n' \
        '        def alias_state(value):\n' \
        '            return dict(leaf=value["alias"], view=None, leaf_gradient=None, seed=None)\n' \
        '        direct.identity_continuity(alias_state(previous), alias_state(current),\n' \
        '                                   alias_state(expected_previous), alias_state(expected_current), label + ":alias")'
    execute = old["execute"]
    execute = once(execute,
        '    leaf = run.call([s.create(row["leaf"]), (202, 1, 1, s.wire.reference(1))], label + ":leaf")[0]["value"]',
        '    run.layout_alias = None\n'
        '    leaf = run.call([s.create(row["leaf"])], label + ":plain-leaf")[0]["value"]\n'
        '    if row["mutation"] is not None:\n'
        '        run.layout_alias = run.call([_layout_version.alias_command(_self, leaf, row["leaf"])], label + ":detach-before-requires")[0]["value"]\n'
        '    run.call([(202, 1, 1, leaf)], label + ":enable-leaf")')
    execute = once(execute, '    owned, views = [leaf, *seeds], []',
        '    aliases = [] if run.layout_alias is None else [run.layout_alias]\n'
        '    owned, views = [leaf, *aliases, *seeds], []')
    execute = once(execute,
        '    previous, previous_actual = constructions[-1]["after"], outcome["after_construct"]\n    backward = []',
        '    previous, previous_actual = constructions[-1]["after"], outcome["after_construct"]\n'
        '    mutation = None\n'
        '    s.need((outcome["mutation"] is None) == (row["mutation"] is None), "exact fixed shared-Version mutation population")\n'
        '    if row["mutation"] is not None:\n'
        '        actual_mutation = outcome["mutation"]\n'
        '        before = checked_state(run, row, actual_mutation["before"], leaf, views, None, owned, owned, label + ":before-mutation")\n'
        '        op = (204, 1, 2, run.layout_alias, 2, row["mutation"]["value"], 0, 0)\n'
        '        run.call([op, BAD_HEADER], label + ":mutation-prefix-rollback", status=7)\n'
        '        run.call([op], label + ":alias-fill9")\n'
        '        after = checked_state(run, row, actual_mutation["after"], leaf, views, None, owned, owned, label + ":after-mutation")\n'
        '        s.need(actual_mutation["status"] == "success", "literal original detached-alias mutation success")\n'
        '        continuity(before, after, actual_mutation["before"], actual_mutation["after"], label + ":mutation-identities")\n'
        '        mutation = dict(before=before, after=after, native_status=0)\n'
        '        previous, previous_actual = after, actual_mutation["after"]\n'
        '    backward = []')
    execute = once(execute,
        '              *[(147, 1, 5, seed) for seed in seeds]], label + ":release-all")',
        '              *[(147, 1, 5, alias) for alias in aliases], *[(147, 1, 5, seed) for seed in seeds]], label + ":release-all")')
    execute = once(execute, 'enumerate([leaf, *views]):', 'enumerate([leaf, *views, *aliases]):')
    execute = once(execute, '                constructions=constructions, backward=backward, final=final,',
        '                constructions=constructions, mutation=mutation, backward=backward, final=final,')
    execute = once(execute,
        '                complete_prefix_rollbacks=len(views) + 5, stale_refusals=len(views) + 5,',
        '                mutation_calls=len(aliases), complete_prefix_rollbacks=len(views) + 5 + len(aliases),\n'
        '                stale_refusals=len(views) + 5 + len(aliases),')
    lifetime = once(old["lifetime"], '    label = "lifetime:" + row["id"]',
        '    label = "lifetime:" + row["id"]\n'
        '    s.need(row["mutation"] is None, "retained-private-ancestor control uses its exact unmutated actual first VJP")\n'
        '    run.layout_alias = None')
    bind = 'def bind(binary, build_report, source_sha256, native_sha256):\n' \
           '    verify_layout_inputs()\n' \
           '    return _layout_binding.bind(binary, build_report, source_sha256, native_sha256)'
    producers = once(old["producer_paths"], '    return sorted(paths)',
        '    paths.update(_layout_binding.source_paths())\n'
        '    paths.update(ROOT / name for name in verify_layout_inputs()["original_sources"])\n'
        '    return sorted(paths)')
    edits = [(old[name], value) for name, value in (("bind", bind), ("checked_state", checked),
             ("continuity", continuity), ("execute", execute), ("lifetime", lifetime), ("producer_paths", producers))]
    edits += [
        ('cases = load(HERE.parent / "rankn_strided_chained_autograd_v1/cases.py", "chain60016_fixed_cases",\n'
         '             "9ca265839600b0743a2e9a84a85da5d50fa951b86d65368eb112e6839f10c4f2")',
         'cases = load(HERE.parent / "rankn_strided_chained_layout_v1/cases.py", "layout60021_fixed_cases",\n'
         '             "452969397b819f0831ddd9c0077e1c2a631f58353506facd99ad3f9b4ffa32b6")'),
        ('reader = load(HERE.parent / "rankn_strided_chained_autograd_v1/reference_rows.py", "chain60016_actual_reader")',
         'reader = _layout_reference'),
        ('POPULATION = "6c91b6643fadc12adbddef41cf4d6b24b890d66f177bfa82b3e721dab603d729"', 'POPULATION = "' + POPULATION + '"'),
        ('SOURCE = "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7"', 'SOURCE = _layout_binding.SOURCE'),
        ('OPCODE = 60016', 'OPCODE = 60021'),
        ('"rank05-identity-v0",\n    "deep8-rank64-transpose-v1",',
         '"rank05-transpose-v0",\n    "deep8-rank64-positive-overlap-v0",'),
        ('1032', '1692'),
        ('CHAINED_STRIDED_AUTOGRAD', 'CHAINED_LAYOUT'),
        ('heptatorch.rankn-strided-chained-autograd.', 'heptatorch.rankn-layout-protocol.'),
        ('prefix_rollbacks=0, stale_refusals=0, actual_mismatches=0)',
         'prefix_rollbacks=0, stale_refusals=0, alias_mutations=0, actual_mismatches=0)'),
        ('                                    ("stale_refusals", "stale_refusals")):',
         '                                    ("stale_refusals", "stale_refusals"), ("alias_mutations", "mutation_calls")):'),
        ('observer_derivation=observer.DERIVATION, lifetime_controls=controls, sessions=sessions,',
         'observer_derivation=observer.DERIVATION, adapter_derivation=ADAPTER_DERIVATION, lifetime_controls=controls, sessions=sessions,'),
        ('contiguous_intermediates_only=True', 'contiguous_intermediates_only=False'),
    ]
    return derive("native.py", NATIVE_SHA, edits,
        dict(_layout_binding=binding, _layout_reference=reference, _layout_version=version,
             verify_layout_inputs=verify_inputs),
        ("bind", "checked_state", "continuity", "execute", "lifetime", "producer_paths", "main"))


def replay_module():
    native = native_module()
    edits = [
        ('spec = importlib.util.spec_from_file_location("chain60016_native_predicates", HERE / "native.py")\n'
         'native = importlib.util.module_from_spec(spec)\n'
         'spec.loader.exec_module(native)', 'native = _layout_native'),
        ('1032', '1692'),
        ('CHAINED_STRIDED_AUTOGRAD', 'CHAINED_LAYOUT'),
        ('heptatorch.rankn-strided-chained-autograd.', 'heptatorch.rankn-layout-protocol.'),
        ('prefix_rollbacks=sum(len(recipes[i]["views"]) + 5 for i in selected),',
         'prefix_rollbacks=sum(len(recipes[i]["views"]) + 5 + int(recipes[i]["mutation"] is not None) for i in selected),'),
        ('stale_refusals=sum(len(recipes[i]["views"]) + 5 for i in selected), actual_mismatches=0)',
         'stale_refusals=sum(len(recipes[i]["views"]) + 5 + int(recipes[i]["mutation"] is not None) for i in selected),\n'
         '        alias_mutations=sum(recipes[i]["mutation"] is not None for i in selected), actual_mismatches=0)'),
        ('and report["observer_derivation"] == native.observer.DERIVATION,',
         'and report["observer_derivation"] == native.observer.DERIVATION\n'
         '           and report["adapter_derivation"] == native.DERIVATION,'),
    ]
    return derive("replay.py", REPLAY_SHA, edits, dict(_layout_native=native), ("main",))
