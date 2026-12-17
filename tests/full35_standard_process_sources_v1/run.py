#!/usr/bin/env python3
"""Actual pure source controls; no native, mock transport or Torch execution."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import types


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True), value.__dict__)
    return value


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--selected-candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    root = args.repository.resolve(strict=True)
    selected = args.selected_candidate.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    source = root / "tools/current_runtime/successor_image16_v1"
    adapter = load(source / "full35_standard_process_sources.py", "controlled_source_adapter")
    prepare = load(source / "prepare_f64_process_identity.py", "controlled_source_preparer")
    rewrite = load(root / "tools/current_runtime/canonical972_admission/metadata/rewrite.py", "fixed_original_rewrite")
    capture = output / "future-observation-only"
    identity = source / "full35_standard_process_identity.py"
    profile = dict(functions=2831, units=54, source_sha256=adapter.SOURCE, native_sha256=adapter.IMAGE)
    positives = []
    for relative in adapter.TARGETS:
        before = (root / relative).read_bytes()
        after, proof = adapter.derive(before, relative, rewrite, profile=profile,
                                     identity_path=identity, capture_root=capture)
        assert proof["whole_file_inverse_exact"] is True
        assert prepare.restore(after, dict(original_sha256=sha(before), derived_sha256=sha(after),
                               stages=[proof])) == before if relative == prepare.RELATIVE else True
        positives.append(dict(name=relative, proof=proof))
    fixture = {}
    for relative in (prepare.RELATIVE, *[prepare.PREFIX + name for name in
                     ("run-config.json", "derivations.json", "actual-profile.json", "original-inputs.json")]):
        fixture[relative] = (selected / relative).read_bytes()
    candidate = output / "source-only-candidate"
    for name in prepare.HELPERS:
        target = candidate / prepare.EXTRA / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source / name, target)
    def planned(replacements=None):
        files = dict(fixture)
        files.update(replacements or {})
        return prepare.plan(*(files[relative] for relative in fixture),
                            candidate=candidate, capture_root=capture, rewrite=rewrite)
    changes, complete = planned()
    assert complete["previous_derived_files"] == 51 and complete["actual_derived_files"] == 52
    positives.append(dict(name="actual-hosted-source33-metadata", proof=complete))
    negatives = []
    def reject(name, function):
        try:
            function()
        except (ValueError, AssertionError, FileNotFoundError) as error:
            negatives.append(dict(name=name, rejected=True, type=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("accepted invalid source control: " + name)
    raw = (root / prepare.RELATIVE).read_bytes()
    def derive(changed=raw, value=profile, identity_path=identity, capture_root=capture):
        return adapter.derive(changed, prepare.RELATIVE, rewrite, profile=value,
                              identity_path=identity_path, capture_root=capture_root)
    reject("bool-function-count", lambda: derive(value=dict(profile, functions=True)))
    reject("wrong-full-source", lambda: derive(value=dict(profile, source_sha256="0" * 64)))
    reject("wrong-full-image", lambda: derive(value=dict(profile, native_sha256="0" * 64)))
    reject("changed-original-constructor-argument", lambda: derive(raw.replace(
        b"wire.Session(binary, directory=directory / 'raw')", b"wire.Session(binary, directory=directory / 'other')")))
    reject("duplicate-original-constructor-call", lambda: derive(raw.replace(
        b"        self.s = wire.Session(binary, directory=directory / 'raw')\n",
        b"        self.s = wire.Session(binary, directory=directory / 'raw')\n" * 2)))
    reject("loader-name-shadow", lambda: derive(raw + b"\n_original35_standard_identity = None\n"))
    reject("hashlib-import-after-loader", lambda: derive(raw.replace(b"import hashlib\n", b"", 1).replace(
        b"from pathlib import Path\n", b"from pathlib import Path\nimport hashlib\n", 1)))
    reject("missing-Path-import", lambda: derive(raw.replace(b"from pathlib import Path\n", b"", 1)))
    reject("capture-inside-source", lambda: derive(capture_root=identity.parent / "captures"))
    linked = output / "linked-capture"
    linked.symlink_to(source, target_is_directory=True)
    reject("capture-symlink", lambda: derive(capture_root=linked))
    linked.unlink()
    bad = output / "bad-helper"
    bad.mkdir()
    shutil.copy2(identity, bad / identity.name)
    shutil.copy2(identity.with_name("resource_process_identity.py"), bad / "resource_process_identity.py")
    (bad / identity.name).write_bytes(identity.read_bytes() + b"\n")
    reject("whole-identity-producer-changed", lambda: derive(identity_path=bad / identity.name))
    shutil.copy2(identity, bad / identity.name)
    with (bad / "resource_process_identity.py").open("ab") as stream:
        stream.write(b"\n")
    reject("whole-original-identity-basis-changed", lambda: derive(identity_path=bad / identity.name))
    cfg = prepare.strict_json(fixture[prepare.PREFIX + "run-config.json"])
    def changed_cfg(**values):
        return {prepare.PREFIX + "run-config.json": prepare.encoded(dict(cfg, **values))}
    reject("entire-ledger-pin-changed", lambda: planned(changed_cfg(derivations_sha256="0" * 64)))
    reject("preparation-claims-native", lambda: planned(changed_cfg(native_execution_performed_by_preparation=True)))
    reject("preparation-claims-full-project", lambda: planned(changed_cfg(whole_pytorch_rewrite_complete=True)))
    reject("conditional-family-promoted", lambda: planned(changed_cfg(independently_required_family_observation="PASS")))
    reject("old-source-gate-promoted", lambda: planned(changed_cfg(all33_source_gates_executed=True)))
    h = dict(cfg["helper_inputs"])
    h[prepare.EXTRA + "resource_process_identity.py"] = "0" * 64
    reject("existing-helper-pin-replaced", lambda: planned(changed_cfg(helper_inputs=h)))
    reject("whole-original-outside-constructor-changed", lambda: planned({prepare.RELATIVE: raw + b"\n"}))
    actual_profile = prepare.strict_json(fixture[prepare.PREFIX + "actual-profile.json"])
    actual_profile["units"] = True
    bad_profile = prepare.encoded(actual_profile)
    reject("profile-bool-with-refreshed-outer-pin", lambda: planned({
        **changed_cfg(actual_profile_sha256=sha(bad_profile)), prepare.PREFIX + "actual-profile.json": bad_profile}))
    record = prepare.strict_json(changes[prepare.PREFIX + "derivations.json"])["files"][prepare.RELATIVE]
    record["stages"][-1]["replacements"][0]["count"] = True
    reject("boolean-inverse-count", lambda: prepare.restore(changes[prepare.RELATIVE], record))
    def duplicate_json():
        return prepare.strict_json(b'{"a":1,"a":1}')
    reject("repeated-JSON-field", duplicate_json)
    producers = {}
    for path in [Path(__file__).resolve(), *prepare.source_paths(), root / "tools/current_runtime/canonical972_admission/metadata/rewrite.py"]:
        data = path.read_bytes()
        producers[str(path)] = dict(bytes=len(data), sha256=sha(data))
    report = dict(status="PASS_COMPLETE_STANDARD_AND_F64_SOURCE_CONTROLS_ONLY",
        positive_controls=len(positives), rejection_controls=len(negatives), positives=positives, rejections=negatives,
        fixed_hosted_source_metadata={k: dict(bytes=len(v), sha256=sha(v)) for k, v in fixture.items()},
        producers=producers, native_executed=False, Torch_executed=False,
        source33_executed=False, original35_qualified=False, F64_qualified=False)
    data = prepare.encoded(report)
    (output / "report.json").write_bytes(data)
    print(json.dumps(dict(status=report["status"], positive_controls=len(positives),
                         rejection_controls=len(negatives), report_bytes=len(data), report_sha256=sha(data))))


if __name__ == "__main__":
    main()
