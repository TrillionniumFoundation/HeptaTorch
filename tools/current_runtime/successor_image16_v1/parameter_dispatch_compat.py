"""Bind the original parameter proof to the exact JSON-stable dispatch checker.

The original parameter reader remains a whole fixed input. Its sole derived
constant names the actual physical checker after that checker's complete
representation-only inverse has recovered every byte of the original reader.
"""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
PARAMETER = "0b8c230d229d2235019d3eb0fbd8d7569b124798adcb4023743419641c69a5ad"
ORIGINAL_DISPATCH = "e5445dfd09559e2a451020e4032e52b3d0a8cbbdfa79fe79544d8edfa2604cd1"
ACTUAL_DISPATCH = "753fb63c8a8e0315864338a6b395a03cc0da4cec0cc2859a87936dd0db5102b5"
SELECTED = ("command_prefixes", "command_family_suffix", "frame_family_induction")


def need(ok, message):
    if not ok:
        raise ValueError("complete parameter dispatch compatibility: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def definitions(raw):
    text = raw.decode("utf-8")
    nodes = [n for n in ast.parse(text).body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    result = {n.name: ast.get_source_segment(text, n) for n in nodes}
    need(len(result) == len(nodes), "all complete top-level functions are unique")
    return result


def dispatch_inverse(actual):
    need(identity(actual) == dict(bytes=33843, sha256=ACTUAL_DISPATCH),
         "complete actual physical JSON-stable dispatcher source")
    before = b"uses=[list(use) for use in uses]"
    after = b"uses=uses"
    need(actual.count(before) == 1, "one complete returned-proof representation expression")
    original = actual.replace(before, after, 1)
    need(identity(original) == dict(bytes=33820, sha256=ORIGINAL_DISPATCH),
         "every original dispatcher byte recovered, including every source and guard predicate")
    need(original.count(after) == 1 and original.replace(after, before, 1) == actual,
         "whole source inverse is independently reversible")
    new, old = definitions(actual), definitions(original)
    need(new.keys() == old.keys() and len(old) == 20,
         "complete fixed twenty-function dispatcher population")
    need([name for name in old if old[name] != new[name]] == ["literal_partition"],
         "only the complete literal-partition proof representation changed")
    need(all(new[name] == old[name] for name in SELECTED),
         "all three complete opcode-partition proof functions are byte-identical")
    return original, dict(schema="heptatorch.parameter.dispatch-representation-inverse.v1",
        actual=identity(actual), original=identity(original),
        replacements=[dict(actual=before.decode(), original=after.decode(), count=1)],
        whole_file_inverse_exact=True, changed_definitions=["literal_partition"],
        unchanged_functions=19, selected_complete_functions_unchanged=list(SELECTED),
        changed_result_representation="uses tuple pairs become JSON list pairs",
        source_predicates_changed=False, HIA_modified=False, native_executed=False)


def derive_parameter(original, actual_dispatch):
    need(identity(original) == dict(bytes=9551, sha256=PARAMETER),
         "entire original parameter-domain reader")
    _, representation = dispatch_inverse(actual_dispatch)
    before = ('DISPATCH_SHA = "' + ORIGINAL_DISPATCH + '"').encode()
    after = ('DISPATCH_SHA = "' + ACTUAL_DISPATCH + '"').encode()
    need(original.count(before) == 1 and after not in original, "one complete original dispatch pin literal")
    derived = original.replace(before, after, 1)
    need(derived.count(after) == 1 and derived.replace(after, before, 1) == original,
         "all original parameter-reader bytes recovered by the one explicit pin inverse")
    need(definitions(derived) == definitions(original),
         "every original parameter proof, interval inverse and final physical reread remains byte-identical")
    return derived, representation, dict(schema="heptatorch.parameter.complete-reader-inverse.v1",
        original=identity(original), derived=identity(derived),
        replacements=[dict(original=before.decode(), derived=after.decode(), count=1)],
        whole_file_inverse_exact=True, changed_definitions=[],
        all_original_function_bodies_unchanged=True,
        all_original_predicates_unchanged=True,
        new_pin_is_actual_physical_checker=True,
        original_final_physical_reread_unchanged=True)


def source_paths():
    return [HERE / name for name in ("parameter_dispatch_compat.py", "parameter_domain.py",
        "command_dispatch.py", "command_routes_basis.py", "bounded_guard.py")]


def snapshot(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical actual producer path: " + str(path))
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete producer file")
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), "producer stable through complete read")
    return raw, dict(path=str(path), **identity(raw),
        physical={k: getattr(after, k) for k in fields})


def prove(source, canonical, policy_raw):
    paths = source_paths()
    captures = {str(path): snapshot(path) for path in paths}
    raw = captures[str(HERE / "parameter_domain.py")][0]
    dispatch = captures[str(HERE / "command_dispatch.py")][0]
    derived, representation, reader_inverse = derive_parameter(raw, dispatch)
    module = types.ModuleType("actual2831_parameter_complete_representation_binding")
    module.__file__ = str(HERE / "parameter_domain.py")
    sys.modules[module.__name__] = module
    exec(compile(derived, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(tuple(module.SELECTED) == SELECTED and module.DISPATCH_SHA == ACTUAL_DISPATCH,
         "exact original parameter population and actual physical checker binding")
    result = module.prove(source, canonical, policy_raw)
    need(result["status"] == "PASS_COMPLETE_ACTUAL125_127_CONDITIONAL_SOURCE_DOMAIN_ONLY"
         and result["original_parameter_admission_opcodes"] == [125, 127]
         and [row["opcode"] for row in result["complete_actual_routes"]] == [125, 127],
         "both complete original parameter source proofs actually returned")
    need(captures == {str(path): snapshot(path) for path in paths},
         "all actual producer bytes and physical identities unchanged after original proof execution")
    need("actual_dispatch_representation_inverse" not in result
         and "complete_original_parameter_reader_inverse" not in result
         and "compatibility_physical_inputs" not in result, "new evidence cannot overwrite original proof fields")
    return dict(result, actual_dispatch_representation_inverse=representation,
        complete_original_parameter_reader_inverse=reader_inverse,
        compatibility_physical_inputs={path: pin for path, (_, pin) in captures.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--canonical", type=Path, required=True)
    p.add_argument("--policy", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "asserted isolated CPython3.12 complete source gate")
    paths = [args.source.resolve(strict=True), args.canonical.resolve(strict=True), args.policy.resolve(strict=True)]
    before = {str(path): snapshot(path) for path in paths}
    result = prove(*(before[str(path)][0] for path in paths))
    need(before == {str(path): snapshot(path) for path in paths}, "both complete HIA sources and policy unchanged")
    result["compatibility_complete_HIA_and_policy_inputs"] = {path: pin for path, (_, pin) in before.items()}
    need(not args.output.exists(), "new independent complete proof directory")
    args.output.mkdir(parents=True)
    with gzip.open(args.output / "report.json.gz", "wt", encoding="utf-8") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    with gzip.open(args.output / "report.json.gz", "rt", encoding="utf-8") as stream:
        recovered = json.load(stream)
    need(recovered == result, "entire complete proof is JSON-stable after gzip CRC and EOF")
    summary = dict(status=result["status"], original_parameter_admission_opcodes=[125, 127],
        full_proof=identity((args.output / "report.json.gz").read_bytes()),
        whole_dispatch_inverse_exact=True, whole_parameter_reader_inverse_exact=True,
        original_reader_functions_unchanged=True, all_actual_inputs_unchanged=True,
        family_suffix_complete_cells=[row["actual_family_tail"]["complete_cells"] for row in result["complete_actual_routes"]],
        actual_prefix_counts=[len(row["actual_prefixes"]) for row in result["complete_actual_routes"]],
        native_executed=False, Torch_executed=False, original35_numerically_qualified=False,
        source33_qualified=False, full_pytorch_rewrite_complete=False)
    (args.output / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps(summary, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
