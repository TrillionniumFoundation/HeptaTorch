#!/usr/bin/env python3
"""Derive a distinct default-parent CI profile; retain every original131 gate."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ORIGINAL = "tests/triangle_write_views_original_generator131_v1"
PACKAGE = "triangle_write_views_generator131_default_ci_v1"
TARGET = "tests/" + PACKAGE
HELPER = "triangle_write_views_generator131_ci_v1"
PINS = {
    "image.py": ("tests/triangle_write_views_original35_v1/image.py", "6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d"),
    "binding.py": (ORIGINAL + "/binding.py", "5abbdace310251b87def7703fc7e3bf74765dab7728b96539d7bd11bcb66a835"),
    "source.py": (ORIGINAL + "/source.py", "744f062c5d0e319546dc41479bf06c09eb5b5087f692d0c462dff9fe92882964"),
    "coordinator.py": (ORIGINAL + "/coordinator.py", "14cd9feae305dba25ebc1f59cc44aed7eaa9aa4f7b41d99cec69de98e258f75b"),
    "saved_domain.py": (ORIGINAL + "/saved_domain.py", "963ddaf94cb66da378bc9cf0b124ab3f163b40f5e209942566a0595e825e1de0"),
    "run.py": (ORIGINAL + "/run.py", "c50282e6bad7ab2e0fa996b96252c111306512f15dbf3fa458dfac4a0d493c89"),
    "read.py": (ORIGINAL + "/read.py", "e9b0166355f116ed311f72357f60bb801fddd785e3415258b6623462fd07e3ab"),
    "worker.py": (ORIGINAL + "/worker.py", "bba71dbb25eaec25ca59279b4633f2554bb374d3ef40a26667a50895ee2e6743"),
    "owners.py": (ORIGINAL + "/owners.py", "88f69967a59faacf87e97d5b1430b3e698c3b14af7345e41c267d6c64d7744f4"),
    "offsets.py": (ORIGINAL + "/offsets.py", "cab3b83142e371fd59ab32a72612f48387660cc6315bc4c97a70fcb5234cf6f0"),
    "original_owner_scope.py": (ORIGINAL + "/original_owner_scope.py", "0b3ebc02c724d14ba4cb1876e050617c5d16b030111e4eb544a71bb0afa7048d"),
}


def need(ok, rule):
    if not ok:
        raise ValueError(rule)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definitions(raw):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


class Edit:
    def __init__(self, raw):
        self.original = raw
        self.text = raw.decode("utf-8")
        self.rows = []

    def one(self, before, after, count=1, reason="explicit CI admission"):
        need(before and before != after and self.text.count(before) == count and after not in self.text,
             "one complete counted CI substitution: " + reason)
        self.text = self.text.replace(before, after)
        self.rows.append(dict(before=before, after=after, count=count, reason=reason))

    def done(self, allowed):
        body = self.text.encode("utf-8")
        inverse = self.text
        for row in reversed(self.rows):
            need(inverse.count(row["after"]) == row["count"], "whole inverse cardinality")
            inverse = inverse.replace(row["after"], row["before"])
        need(inverse.encode("utf-8") == self.original, "entire frozen source recovered byte for byte")
        before, after = definitions(self.original), definitions(body)
        changed = {n for n in before if before[n] != after[n]}
        need(before.keys() == after.keys() and changed == set(allowed), "only declared complete definitions differ")
        return body, dict(original_bytes=len(self.original), original_sha256=sha(self.original),
            derived_bytes=len(body), derived_sha256=sha(body), edits=self.rows,
            complete_original_source_inverse=True, changed_function_ASTs=sorted(changed))


def derive(repository):
    repository = Path(repository).resolve(strict=True)
    old = {}
    for name, (relative, expected) in PINS.items():
        path = repository / relative
        need(path.is_file() and not path.is_symlink(), "ordinary complete original source")
        old[name] = path.read_bytes()
        need(sha(old[name]) == expected, "fixed whole original source: " + relative)
    files, proofs = {}, {}
    e = Edit(old["image.py"])
    e.one('''"""Exact2350 admission derived from the frozen2322 profile, for a provided2330 parent.

This local mode checks both complete cold2350 builds. It does not claim that the
historical parent chain was reconstructed in this run. The default-parent CI
mode requires a separate admission and an actual independent qualification.
"""''', '''"""Exact2350 CI admission with the complete freshly reconstructed2330 parent.

Both2350 cold builds and every original parent input/report are read in full.
This is source/build admission only; the complete actual131 gate must run again.
"""''', reason="explicit default-parent profile scope")
    e.one('MODE = "provided_exact_2330"', 'MODE = "reconstructed_and_cold_built_2330"')
    e.one('KIND = "provided-exact-2330-paired2350-v1"', 'KIND = "default-reconstructed-2330-paired2350-v1"')
    e.one('CONFIG_SCHEMA = "heptatorch.write-views2350.original35-admission-config.v1"',
          'CONFIG_SCHEMA = "heptatorch.generator2350.default-parent.admission-config.v1"')
    e.one('COUNTS = dict(native_products=266, native_processes=86, coordinator_processes=4)',
          'COUNTS = dict(native_products=266, native_processes=86, coordinator_processes=5)')
    e.one('proof["parent_result"] is None', 'isinstance(proof["parent_result"], dict)')
    anchor = '    paired_path = Path(paired_path).resolve(strict=True)\n'
    addition = '''    parent = proof["parent_result"]
    base.need(parent["status"] == "PASS_COMPLETE_TRIANGLE_WRITE_BUILD_RECORD_RECHECK"
        and parent["source_sha256"] == PARENT
        and parent["native_sha256"] == "8f54252be26c5c4319d6943fb72fac4ad38b39ad8eec8b3a6ec30bd2df3a006a",
        "complete actual default2330 ancestor reader")
    for path, pin in parent["inputs"].items():
        base.need(proof["inputs"].get(path) == pin, "whole parent input included in the outer census")
        checked(bind, path, pin)
    for path, pin in parent["reports"].items():
        base.need(proof["reports"].get(path) == pin and proof["inputs"].get(path) == pin,
                  "every complete parent report included in both outer censuses")
'''
    e.one(anchor, addition + anchor, reason="full original parent input and report join")
    e.one('stages = ["compose", "partition", "native-first", "native-second"]',
          'stages = ["parent2330", "compose", "partition", "native-first", "native-second"]')
    e.one('historical_parent_cold_builds_reexecuted=False, default_parent_mode_qualified=False',
          'historical_parent_cold_builds_reexecuted=True, default_parent_mode_qualified=True')
    e.one('historical_file_count_reused=False, default_parent_chain_qualified=False)',
          'historical_file_count_reused=False, default_parent_chain_qualified=True)')
    e.one('provided-parent2350', 'default-parent2350', 2, "truthful parent-mode diagnostics")
    files["image.py"], proofs["image.py"] = e.done({"derive", "validate", "admit_build"})

    e = Edit(old["binding.py"])
    e.one('READER = "' + PINS["image.py"][1] + '"', 'READER = "' + sha(files["image.py"]) + '"')
    e.one('PACKAGE = "' + ORIGINAL + '"', 'PACKAGE = "' + TARGET + '"')
    e.one('coordinator_processes=4)', 'coordinator_processes=5)')
    e.one('contract["parent_mode"] == "provided_exact_2330"',
          'contract["parent_mode"] == "reconstructed_and_cold_built_2330"')
    e.one('historical_parent_cold_builds_reexecuted=False)', 'historical_parent_cold_builds_reexecuted=True)')
    files["binding.py"], proofs["binding.py"] = e.done({"bind_current"})

    e = Edit(old["source.py"])
    e.one('BINDING = "' + PINS["binding.py"][1] + '"', 'BINDING = "' + sha(files["binding.py"]) + '"')
    e.one('triangle_write_views_original_generator131_v1', PACKAGE, 2, "new explicit CI qualifier imports")
    e.one('entire actual provided-parent2350 paired image and42 actual units',
          'entire freshly reconstructed-parent2350 paired image and42 actual units')
    files["source.py"], proofs["source.py"] = e.done({"derive_files"})

    e = Edit(old["coordinator.py"])
    e.one('triangle_write_views_original_generator131_v1', PACKAGE, 2, "explicit derived qualifier import")
    context = 'repo/"' + TARGET + '/private-context.json"'
    private_edits = [
        dict(before='    manifest_before=identity(manifest)\n',
             after='    manifest_before=identity(manifest)\n    from ' + HELPER + ' import private\n'
                   '    private_plan=private.check(' + context + ',prefix,manifest)\n', count=1,
             reason="bind the whole freshly admitted private interpreter population"),
        dict(before='result["installation_files"]==17482',
             after='result["installation_files"]==private_plan["installation_files"]', count=1,
             reason="exact fresh whole installation census, with the original byte and mode reader"),
        dict(before='all12567 fixed wheel members and17482 installed files',
             after='all12567 fixed wheel members and every freshly admitted private file', count=1,
             reason="truthful private-environment population label"),
        dict(before='wheel_members=12567,installation_files=17482,',
             after='wheel_members=12567,installation_files=private_plan["installation_files"],', count=1,
             reason="record the actual completely read fresh private population"),
    ]
    anchor = ']\n\ndef need(value, message):'
    e.one(anchor, ']\n\nEDITS += ' + repr(private_edits) + '\n\ndef need(value, message):',
          reason="four additional counted private-profile substitutions before the original complete inverse")
    e.one('actual_torch_private_interpreter_checks_modified=False,',
          'actual_torch_private_interpreter_checks_modified=True,\n'
          '        private_environment_cardinality_only_parameterized=True,\n'
          '        original_complete_private_byte_mode_and_import_checks_preserved=True,',
          reason="explicitly report the private population profile change")
    anchor = '    private = whole_report["private_custody"]\n'
    e.one(anchor, anchor + '    from ' + HELPER + ' import private as private_admission\n'
          '    private_plan = private_admission.check(repo / "' + TARGET + '/private-context.json")\n'
          '    need(private["prefix"] == private_plan["prefix"], "same completely bound private prefix")\n',
          reason="independent reader uses the same immutable fresh environment contract")
    e.one('and private["installation_files"] == 17482', 'and private["installation_files"] == private_plan["installation_files"]')
    e.one('before_private["installation_files"] == 17482', 'before_private["installation_files"] == private_plan["installation_files"]')
    files["coordinator.py"], proofs["coordinator.py"] = e.done({"derive_run", "read_existing"})

    e = Edit(old["saved_domain.py"])
    e.one('COORDINATOR = "' + PINS["coordinator.py"][1] + '"',
          'COORDINATOR = "' + sha(files["coordinator.py"]) + '"')
    e.one(ORIGINAL, TARGET, 1, "same whole original Saved scanner on the explicit CI source stage")
    files["saved_domain.py"], proofs["saved_domain.py"] = e.done({"main"})
    for name in ("run.py", "read.py", "worker.py", "owners.py", "offsets.py", "original_owner_scope.py"):
        files[name], proofs[name] = Edit(old[name]).done(set())
    for name, (relative, expected) in PINS.items():
        need((repository / relative).read_bytes() == old[name], "entire frozen source remains unchanged")
    proof = dict(schema="heptatorch.generator2350.default-ci.complete-source-inverses.v1",
        status="PASS_COMPLETE_ORIGINAL131_DEFAULT_CI_SOURCE_INVERSES_ONLY", original_inputs=PINS,
        files=proofs, original_case_groups=dict(oracle24=24, native11=11, entry59=59, dispatch=37),
        original_4035_persistent_frames_preserved=True, original_pure_loop_preserved=True,
        original_worker_owner_and_correct_Saved_scanner_bytes_unchanged=True,
        fresh_parent_mode="reconstructed_and_cold_built_2330", actual_native_or_Torch_executed=False,
        private_population_bound_to_fresh_complete_custody=True, independent_CI_qualified=False)
    return files, proof


def write(repository, destination):
    destination = Path(destination)
    need(not destination.exists(), "fresh generated CI package")
    files, proof = derive(repository)
    destination.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path = destination / name
        path.write_bytes(raw)
        path.chmod(0o644)
        need(path.read_bytes() == raw, "complete generated source bytes")
    (destination / "complete-source-inverses.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    return proof


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--repository", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    proof = write(args.repository, args.output)
    print(json.dumps(dict(status=proof["status"], files=len(proof["files"])), sort_keys=True))


if __name__ == "__main__":
    main()
