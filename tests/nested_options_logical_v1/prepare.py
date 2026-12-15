#!/usr/bin/env python3
"""Prepare the complete mixed88 gate with explicit new coexistence and whole-image custody."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCK_SHA = "1b287378dab370ce76e4683c27015e7e0659d5006919966c9f24cf2be00f6b2d"
BINDING_SHA = "05d74b99875a852e2a78486fbd3e7ffbc46529a870ebaad52826ef570c8ef80d"
BRIDGE_SHA = "1db2cbd97c567114f014a82bbdfc7788c47350195149ba1f3f38ebbcdd0f38a2"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole ordinary single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and len(raw) == before.st_size,
         "stable complete source file")
    return raw


def dump(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def derive(original, edits):
    current = original
    record = []
    for item in edits:
        before, after = (x.encode() if isinstance(x, str) else x for x in item[:2])
        count = item[2] if len(item) == 3 else 1
        need(before != after and current.count(before) == count and count > 0, "exact declared whole-source context")
        cursor = 0
        for _ in range(count):
            at = current.index(before, cursor)
            record.append((at, before, after))
            current = current[:at] + after + current[at + len(before):]
            cursor = at + len(after)
    inverse = current
    for at, before, after in reversed(record):
        need(inverse[at:at + len(after)] == after, "exact complete inverse offset")
        inverse = inverse[:at] + before + inverse[at + len(after):]
    need(inverse == original, "entire immutable predecessor source recovered byte for byte")
    return current, dict(original=identity(original), derived=identity(current),
        whole_original_source_inverse=True,
        edits=[dict(offset=at, before=a.decode(), after=b.decode()) for at, a, b in record])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prefix", "manifest", "reference-output", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "Python -I -S -B")
    lock_raw = read(HERE / "source-lock.json")
    need(identity(lock_raw)["sha256"] == LOCK_SHA, "whole original gate and explicit coexistence source lock")
    lock = json.loads(lock_raw)
    binding_raw = read(HERE / "binding.py")
    need(identity(binding_raw)["sha256"] == BINDING_SHA, "whole current complete cold reader")
    spec = importlib.util.spec_from_file_location("nested_prepare_complete_binding", HERE / "binding.py")
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    inputs = binding.Inputs()
    for path in (Path(__file__).resolve(), HERE / "binding.py", HERE / "source-lock.json",
                 HERE / "coexistence_scope.py", HERE / "build_bridge.py"):
        inputs.read(path)
    application = args.application.resolve(strict=True)
    baseline, inverse, binary, cold = binding.admit_application(application, inputs)
    need(baseline["functions"] == 2345, "one complete fixed nested training profile")
    prefix = args.prefix.resolve(strict=True)
    manifest = args.manifest.resolve(strict=True)
    manifest_raw = inputs.read(manifest)
    rows = json.loads(manifest_raw)
    need(isinstance(rows, dict) and len(rows) > 12567 and (prefix / "strict-oracle.lock").is_file(),
         "the original private installation gate already bound the complete copied interpreter")
    private_count = len(rows) + 1
    copied_count = private_count - 12567 - 1
    out = args.output.absolute()
    need(not out.exists() and out == out.resolve(), "fresh independent source-preparation output")
    out.mkdir(parents=True)
    gate = out / "gate"
    gate.mkdir()
    originals = ROOT / lock["original_package"]
    found = {p.relative_to(originals).as_posix() for p in originals.rglob("*") if p.is_file()}
    need(found == set(lock["files"]) and not any(p.is_symlink() for p in originals.rglob("*")),
         "entire fixed original29-file gate source census")
    for relative, wanted in lock["files"].items():
        raw = inputs.read(originals / relative, wanted)
        target = gate / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
    context = dict(schema="heptatorch.nested-dual-options.mixed-gate-context.v1",
        repository=str(ROOT), application=str(application), binary=str(binary), functions=2345,
        source_sha256=baseline["source_sha256"], native_sha256=baseline["native_sha256"], units=baseline["units"],
        prefix=str(prefix), manifest=str(manifest), manifest_identity=identity(manifest_raw),
        private_files=private_count, copied_dependency_and_python_files=copied_count,
        original_source_commit=lock["original_source_commit"], original_scope_cases=88,
        original_mode223_family_refusals_transferred=False,
        coexistence_successes=352, coexistence_late_rollbacks=352)
    dump(gate / "nested-context.json", context)
    (gate / "nested-source-lock.json").write_bytes(lock_raw)
    proofs = {}
    frozen = []

    def adapt(relative, edits):
        path = gate / relative
        original = read(path)
        current, proof = derive(original, edits)
        target = "frozen/nested-original-" + relative.replace("/", "_")
        (gate / target).write_bytes(original)
        frozen.append(target)
        path.write_bytes(current)
        proofs[relative] = proof
        return current

    scope = adapt("scope.py", lock["scope"]["edits"])
    need(identity(scope)["sha256"] == lock["scope"]["after"]
         and scope == inputs.read(HERE / "coexistence_scope.py"), "whole declared new coexistence source")
    scope_pin = identity(scope)["sha256"]
    adapt("gate.py", [(lock["scope"]["before"], scope_pin)])
    support_body = adapt("frozen/execution_support_v2.py", lock["execution_counts"]["edits"])
    need(identity(support_body)["sha256"] == lock["execution_counts"]["after"],
         "complete independently counted original and new populations")
    support_pin = identity(support_body)["sha256"]
    adapt("execution_adapter.py", [
        ('report["build"]["functions"]==2230', 'report["build"]["functions"]==2345'),
        ("cross-family2230", "nested-dual2345")])
    bridge = inputs.read(HERE / "build_bridge.py", dict(sha256=BRIDGE_SHA))
    adapt("build_binding.py", [(read(gate / "build_binding.py"), bridge)])

    original_reference_binding = read(gate / "reference_binding.py")
    adapt("reference_binding.py", [
        (json.dumps("/data/heptatorch-1b03-original35/private-v2"), json.dumps(str(prefix))),
        (json.dumps("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json"), json.dumps(str(manifest))),
        (json.dumps("/data/heptatorch-1b03-owned-sgd2191-v1/source"), json.dumps(str(ROOT))),
        ("95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3", identity(manifest_raw)["sha256"]),
        ("17482", str(private_count), original_reference_binding.count(b"17482")),
        ("4914", str(copied_count))])
    # Include every retained original and every new context in both captures.
    support_frozen = "frozen/nested-original-execution_support.py"
    extra = sorted([*frozen, support_frozen, "README.md", "nested-context.json",
                    "nested-source-lock.json", "nested-derivation.json"])
    insertion = ('\n# Complete explicit successor source census; original producers are retained.\n'
                 '_NESTED_EXTRA=' + repr(tuple(extra)) + '\n'
                 '_module.PRODUCERS=tuple(_module.PRODUCERS)+_NESTED_EXTRA\n'
                 'PRODUCERS=_module.PRODUCERS\n')
    marker = '    if not _name.startswith("__"):globals()[_name]=_value\n'
    adapt("execution_support.py", [
        (lock["execution_counts"]["before"], support_pin),
        (marker, marker + insertion)])
    need(len(frozen) == 7 and len(set(extra)) == len(extra), "all seven complete source adapter inverses retained")
    dump(gate / "nested-derivation.json", dict(
        schema="heptatorch.nested-dual-options.mixed88-source-adapters.v1",
        status="PASS_COMPLETE_ORIGINAL_GATE_SOURCE_INVERSES_ONLY",
        original_source_commit=lock["original_source_commit"], original_files=lock["files"],
        source_adapters=proofs, complete_original_source_inverses=True,
        original_numerical_IEEE_input_lifetime_and_500_late_rollback_predicates_unchanged=True,
        original_family_refusal_scope_transferred=False, new_coexistence_controls=352,
        expected=lock["expected_new_populations"], native_executed=False,
        full_pytorch_rewrite_complete=False))

    frozen_driver = ROOT / lock["reference_driver"]["path"]
    driver_original = inputs.read(frozen_driver,
        {k: lock["reference_driver"][k] for k in ("bytes", "sha256")})
    driver_path = out / "reference-driver.py"
    payload_path = out / "reference-payload.json"
    driver, driver_proof = derive(driver_original, [
        (json.dumps("/data/heptatorch-1b03-cross217220-reference88-v1"),
         json.dumps(str(args.reference_output.absolute()))),
        (json.dumps("/data/heptatorch-1b03-original35/private-v2"), json.dumps(str(prefix))),
        (json.dumps("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json"), json.dumps(str(manifest))),
        (json.dumps("/data/heptatorch-1b03-owned-sgd2191-v1/source"), json.dumps(str(ROOT))),
        ("95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3", identity(manifest_raw)["sha256"]),
        ("17482", str(private_count), driver_original.count(b"17482")),
        ('raw=sys.stdin.buffer.read();payload=json.loads(raw);',
         'raw=Path(' + json.dumps(str(payload_path)) + ').read_bytes();payload=json.loads(raw);'),
        ('.write_text(sys.argv[1])', '.write_bytes(Path(__file__).read_bytes())')])
    ast.parse(driver)
    driver_path.write_bytes(driver)
    dump(payload_path, {n: read(gate / n).decode() for n in ("cases.py", "reference.py", "snapshot.py")})
    (out / "original-reference-driver.py").write_bytes(driver_original)
    dump(out / "reference-driver-inverse.json", driver_proof)
    for path in gate.rglob("*"):
        if path.is_file():
            if path.suffix == ".py":
                ast.parse(read(path))
            path.chmod(0o400)
    for path in (driver_path, payload_path, out / "original-reference-driver.py", out / "reference-driver-inverse.json"):
        path.chmod(0o400)
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    need(final == baseline and inverse_after == inverse and cold_after == cold,
         "whole source ancestry, every artifact and both cold builds unchanged during preparation")
    report = dict(status="PASS_NESTED_DUAL2345_GATE_PREPARATION_ONLY",
        gate=str(gate), reference_driver=str(driver_path), reference_payload=str(payload_path),
        source_sha256=baseline["source_sha256"], native_sha256=baseline["native_sha256"],
        functions=2345, source_preparation_only=True, native_executed=False, actual_Torch_executed=False,
        original_gate_files=29, source_adapter_count=7, complete_original_source_inverses=True,
        reference_driver_inverse=driver_proof, expected=lock["expected_new_populations"],
        files={str(p): identity(read(p)) for p in sorted(out.rglob("*")) if p.is_file()},
        complete_inputs=inputs.recheck(), original_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    dump(out / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "functions", "original_gate_files", "source_adapter_count")}))


if __name__ == "__main__":
    main()
