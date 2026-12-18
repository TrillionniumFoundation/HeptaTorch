"""Real source-entry execution and refusal controls; no synthetic cold admission."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types


def need(ok, message):
    if not ok:
        raise ValueError("materializer source controls: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, role):
    raw = path.read_bytes()
    value = types.ModuleType(role); value.__file__ = str(path); sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "entire imported source stable")
    return value


def snapshot(path):
    a = path.lstat(); raw = path.read_bytes(); b = path.lstat()
    keys = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(path.resolve(strict=True) == path and stat.S_ISREG(a.st_mode) and a.st_nlink == 1
         and all(getattr(a, k) == getattr(b, k) for k in keys), "regular complete stable source")
    return dict(path=str(path), bytes=len(raw), sha256=sha(raw), physical={k: getattr(b, k) for k in keys})


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write_gzip(path, value):
    digest = hashlib.sha256(); length = 0
    with path.open("xb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as stream:
            for text in json.JSONEncoder(sort_keys=True, indent=2, allow_nan=False).iterencode(value):
                data = text.encode(); stream.write(data); digest.update(data); length += len(data)
            stream.write(b"\n"); digest.update(b"\n"); length += 1
    check = hashlib.sha256(); seen = 0
    with gzip.open(path, "rb") as stream:
        while data := stream.read(1024 * 1024):
            check.update(data); seen += len(data)
    need(seen == length and check.hexdigest() == digest.hexdigest(), "whole gzip content/CRC/EOF")
    return dict(path=str(path), bytes=path.stat().st_size, sha256=sha(path.read_bytes()),
                expanded_bytes=length, expanded_sha256=digest.hexdigest(), full_CRC_and_EOF=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only Python with all assertions")
    package = a.repository.resolve(strict=True) / "tools/current_runtime/f64_factory3485_original35_materializer_v1"
    derive = load(package / "derive.py", "_source_controls_deriver")
    bridge = load(package / "dispatch_bridge.py", "_source_controls_bridge")
    interface = load(package / "profile_interface.py", "_source_controls_profile_interface")
    resource_bridge = load(package / "resource_bridge.py", "_source_controls_full_resource_bridge")
    paths = [*dict.fromkeys([a.source, a.canonical, Path(__file__).resolve(), package / "derive.py",
             package / "profile_interface.py", package / "generator_bridge.py",
             *bridge.source_paths(), *resource_bridge.source_paths()])]
    need(len(paths) == len(set(paths)), "every complete source input appears once")
    before = {str(q): snapshot(q) for q in paths}
    source, canonical = a.source.read_bytes(), a.canonical.read_bytes()
    old_prepare, old_command = bridge.basis("prepare_execution.py"), bridge.basis("command_routes.py")
    prepared, pi = derive.derive_prepare_execution(old_prepare)
    need(not a.output.exists(), "new result namespace")
    a.output.mkdir(parents=True)
    (a.output / "prepare_execution.py").write_bytes(prepared)
    (a.output / "prepare-whole-inverse.json").write_bytes(encoded(pi))
    print("complete original prepare inverse PASS", flush=True)
    commands, ci = derive.derive_command_routes(old_command, source, canonical)
    certificate = ci.pop("complete_actual_source_certificate")
    certificate_file = write_gzip(a.output / "full-twelve-domain-source-proof.json.gz", certificate)
    (a.output / "command_routes.py").write_bytes(commands)
    (a.output / "command-whole-inverse.json").write_bytes(encoded(ci))
    print("actual twelve-domain root/retained bridge PASS", flush=True)
    old_defs, new_defs = derive.rewrite_module().definitions(old_prepare), derive.rewrite_module().definitions(prepared)
    need({n for n in old_defs if old_defs[n] != new_defs[n]} == {"main", "prepare"}, "two explicit entry definitions only")
    regions = [
        ('    original_raw = inputs.bind(METADATA / "original-inputs.json", ORIGINALS_SHA)\n', '    rewrite_raw = '),
        ('    derived, records, adapted_profile = preparer.plan(originals, inventory, metadata_profile, structural=True)\n', '    canonical = inputs.bind(ROOT / "tools/current_runtime/source/runtime.hepta",'),
        ('    fe_path = ROOT / "tools/current_runtime/canonical933_admission/fe_routes.py"\n', '    generated_runtime["original-inputs.json"] = original_raw\n'),
        ('    mode_contract = json.loads(inputs.bind(ROOT / "tests/current_runtime_metadata10/source.json",\n', '    helper_inputs = '),
    ]
    unchanged = []
    generator_rows = [row for row in pi["replacements"]
                      if row["label"] == "explicit real-profile Generator source call before complete inverse verification"]
    need(len(generator_rows) == 1 and generator_rows[0]["count"] == 1,
         "one complete added Generator stage in the full original materializer inverse")
    generator_row, generator_inverse_regions = generator_rows[0], 0
    for start, stop in regions:
        need(old_prepare.count(start.encode()) == prepared.count(start.encode()) == 1, "unique protected region")
        i = old_prepare.index(start.encode()); j = old_prepare.index(stop.encode(), i); raw = old_prepare[i:j]
        i = prepared.index(start.encode()); j = prepared.index(stop.encode(), i)
        selected = prepared[i:j]
        generator_before_bytes = generator_row["before"].encode()
        generator_after_bytes = generator_row["after"].encode()
        if generator_after_bytes in selected:
            need(selected.count(generator_after_bytes) == 1, "one complete Generator inverse in its original region")
            selected = selected.replace(generator_after_bytes, generator_before_bytes, 1)
            generator_inverse_regions += 1
        need(selected == raw, "entire population/constructor/FE/validation/execution region unchanged")
        unchanged.append(dict(start=start.strip(), bytes=len(raw), sha256=sha(raw)))
    need(generator_inverse_regions == 1, "exactly one full Generator stage restored before original region checks")
    stable_functions = ("source_transition", "changed_definitions", "edits", "encoded", "module", "write")
    need(all(old_defs[n] == new_defs[n] for n in stable_functions), "entire original inverse and IO helpers preserved")
    negatives = []
    def reject(label, call):
        try:
            call()
        except (ValueError, AssertionError) as exc:
            negatives.append(dict(label=label, exception=type(exc).__name__, message=str(exc)))
        else:
            raise ValueError("control accepted: " + label)
    proof = certificate["complete_twelve_domain_proof"]
    def corrupt(label, key, value):
        broken = dict(proof); broken[key] = value
        reject(label, lambda: bridge.inspect_retained_hook(source, canonical, broken))
    reject("historical source in actual role", lambda: bridge.inspect_retained_hook(canonical, canonical, proof))
    reject("truncated actual source", lambda: bridge.inspect_retained_hook(source[:-1], canonical, proof))
    reject("mutated actual root", lambda: bridge.inspect_retained_hook(source.replace(b'fn command(', b'fn commanz(', 1), canonical, proof))
    corrupt("retained population substituted for whole source", "actual_functions", 800)
    corrupt("missing publication domain", "domains", {k: v for k, v in proof["domains"].items() if k != "retained_whole_body_inverses"})
    corrupt("extra unproved domain", "domains", dict(proof["domains"], unproved={}))
    corrupt("missing complete domain count", "complete_domains", 11)
    corrupt("rank64 expansion without proof", "original_rank_interval", [0, 64])
    corrupt("opcode127 expansion without parameter proof", "original_opcode_interval", [0, 127])
    corrupt("new dtype substituted for original domain", "original_dtypes", [0, 1, 2, 3, 5, 6])
    corrupt("original live Owner premise removed", "original_live_Owner_memory_and_request_domain_conditions_remain_required", False)
    corrupt("native credit inserted into source result", "native_executed", True)
    corrupt("full35 credit inserted into source result", "full_original35_qualified", True)
    reject("original population changed", lambda: derive.derive_prepare_execution(old_prepare.replace(b'(35, 16365, 1124, 1175)', b'(35, 16364, 1124, 1175)', 1)))
    reject("whole original route source changed", lambda: derive.derive_command_routes(old_command + b'\n', source, canonical))
    original = load(package / "basis/command_routes.py", "_source_controls_original_route")
    actual, historical = original.functions(source), original.functions(canonical)
    try:
        original.resource_half_audit_path(actual, historical, None, None)
    except ValueError as exc:
        need("f64_dtype_audit" in str(exc), "the actual first old audit refusal is retained")
        audit = dict(exception=type(exc).__name__, message=str(exc))
    else:
        raise ValueError("unchanged old audit unexpectedly accepted current source")
    resource_inverse = ci["generated_resource37_adapter_inverse"]
    previous_commands = commands
    for row in reversed(resource_inverse["replacements"]):
        need(previous_commands.count(row["after"].encode()) == 1, "one whole resource-stage inverse")
        previous_commands = previous_commands.replace(row["after"].encode(), row["before"].encode(), 1)
    need(sha(previous_commands) == resource_bridge.PARENT_SHA
         and derive.function(previous_commands, "resource_half_audit_path")
             == derive.function(old_command, "resource_half_audit_path"),
         "whole original rejecting audit is recovered exactly by the independent resource inverse")
    need(ci["original_resource_half_audit_body_wholly_recoverable"] is True
         and ci["generated_full_resource_entry_execution_pending"] is True,
         "source generation does not substitute for actual full resource execution")
    empty = types.SimpleNamespace(CANONICAL=bridge.CANONICAL)
    reject("absent real profile API", lambda: interface.require_api(empty, b'not a profile', sha(b'not a profile')))
    reject("profile code identity mismatch", lambda: interface.require_api(empty, b'not a profile', '0' * 64))
    class Backend:
        def __init__(self, rows): self.rows = rows
        def materializer_metadata_replacements(self, *args): return self.rows
    recipe = b'def qualification(original, profile):\n    return original\n'
    reject("missing whole backend recipe", lambda: interface.backend_recipe_rows(Backend([]), "recipes_core.py", recipe, {}))
    reject("numeric recipe change via profile hook", lambda: interface.backend_recipe_rows(Backend([("bad", "old", "new")]), "recipes_numeric.py", recipe, {}))
    reject("partial qualification body change", lambda: interface.backend_recipe_rows(Backend([("partial", "return original", "return profile")]), "recipes_core.py", recipe, {}))
    reject("extra statement through profile recipe", lambda: interface.backend_recipe_rows(Backend([("extra", recipe.decode(), recipe.decode() + 'injected=True\n')]), "recipes_core.py", recipe, {}))
    reject("qualification argument API changed", lambda: interface.backend_recipe_rows(Backend([("arity", recipe.decode(), 'def qualification(profile):\n    return profile\n')]), "recipes_core.py", recipe, {}))
    generated_path = a.repository / "tools/current_runtime/successor_admission/command_routes.py"
    generated_path.parent.mkdir(parents=True, exist_ok=True)
    need(not generated_path.exists(), "new generated caller path")
    generated_path.write_bytes(commands)
    after = {str(q): snapshot(q) for q in paths}
    need(before == after, "all full source inputs unchanged")
    report = dict(schema="heptatorch.final3485.materializer-source-controls.v1",
        status="PASS_MATERIALIZER_SOURCE_PHASE_ONE_ONLY",
        derived_prepare=dict(bytes=len(prepared), sha256=sha(prepared)),
        derived_commands=dict(bytes=len(commands), sha256=sha(commands)),
        whole_prepare_inverse_edits=len(pi["replacements"]), whole_command_inverse_edits=len(ci["replacements"]),
        actual_twelve_domain_source_entry_executions=1, complete_domains_per_execution=12,
        preserved_complete_regions=unchanged, unchanged_original_helpers=list(stable_functions),
        rejected_controls=len(negatives), refusals=negatives,
        preserved_real_original_audit_refusal=audit, full_source_certificate=certificate_file,
        actual_generated_entry_result=None, generated_entry_replay_pending=True, hook=certificate["hook"],
        all_inputs_before=before, all_inputs_after=after,
        original206_materialized=False, original221_inputs_materialized=False,
        original33_source_gates_passed=False, actual_cold_profile_admitted=False,
        synthetic_profile_used_as_admission=False, compiler_executed=False,
        native_executed=False, Torch_executed=False, full_original35_qualified=False,
        original35_groups=35, original35_cases=16365, f64_cases=1124, f64_sessions=1175,
        remaining=["real complete cold profile and backend recipe", "full206/221 materialization and all33 gates",
                   "constructor/FE/audit/resource complete original readers", "all35 and fixed F64 executions"],
        interpreter=dict(path=sys.executable, version=sys.version))
    (a.output / "report.json").write_bytes(encoded(report))
    need((a.output / "report.json").read_bytes() == encoded(report), "complete result readback")
    print(json.dumps(dict(status=report["status"], rejected_controls=len(negatives),
                         actual_domain_runs=1, full_original35_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
