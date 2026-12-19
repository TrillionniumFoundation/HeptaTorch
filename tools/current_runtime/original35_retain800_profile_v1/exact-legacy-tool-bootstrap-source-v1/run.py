#!/usr/bin/env python3
"""Reproduce the exact old bootstrap ELF using unchanged original finite CLI gates."""
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import traceback

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def capture(upstream, tree):
    rows = []
    for item in tree["tree"]:
        if item["type"] != "blob":
            continue
        path = upstream / item["path"]
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "full original physical source")
        raw = path.read_bytes()
        actual = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        after = path.lstat()
        need(len(raw) == item["size"] and actual == item["sha"]
             and stat.S_IMODE(before.st_mode) == (int(item["mode"], 8) & 0o777)
             and (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)
             == (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns), "whole fixed Git source: " + item["path"])
        rows.append(dict(path=item["path"], bytes=len(raw), sha256=sha(raw), git_blob=actual,
                         mode=stat.S_IMODE(before.st_mode)))
    need(len(rows) == 2580 and sum(row["bytes"] for row in rows) == 72216393, "all original source members")
    return rows

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated explicit seed coordinator")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    upstream = Path(policy["upstream"]).resolve(strict=True)
    tree_raw = Path(policy["tree_record"]).read_bytes()
    need(sha(tree_raw) == policy["tree_record_sha256"], "original complete tree record")
    tree = json.loads(tree_raw)
    before = capture(upstream, tree)
    for relative, name in (("tools/qualify_hia_selfhost.py","qualify_hia_selfhost.py"),("tools/qualify_hia_selfhost_cli.py","qualify_hia_selfhost_cli.py")):
        need((upstream / relative).read_bytes() == (package / "basis" / name).read_bytes(), "whole unchanged original bootstrap function bodies")
    output = package.parent / "actual-v1"
    output.mkdir()
    report = dict(schema="heptatorch.original35.exact-legacy-bootstrap.v1", status="RUNNING",
                  source_before=before, original_20_second_native_flat_deadline=True,
                  original_15_second_cli_deadline=True, full_upstream_cold_qualification_claimed=False,
                  full35_numerical_qualification=False)
    try:
        ld = shutil.which("ld")
        need(ld is not None, "original explicit B0 GNU ld boundary")
        linker = Path(ld).resolve(strict=True)
        linker_raw = linker.read_bytes()
        report["seed_host_linker"] = dict(path=str(linker), bytes=len(linker_raw), sha256=sha(linker_raw))
        sys.path.insert(0, str(upstream))
        from tools import qualify_hia_selfhost as Q
        from tools import qualify_hia_selfhost_cli as C
        Q.validate_contract()
        original_sources = Q.source_manifest()
        need(original_sources["docs/HIA_SELFHOST_CORE_SUPPORT.json"] == policy["contract_sha256"], "fixed original source contract")
        reference = C.independent_reference()
        (output / "original-cli-reference-before-B0.json").write_text(json.dumps(reference, indent=2, sort_keys=True) + "\n")
        source = Q.SOURCE.read_bytes()
        seed, receipt = Q.build_seed(output, source)
        report["seed_receipt"] = receipt
        stages = []
        previous = seed
        for label in ("B1", "B2", "B3"):
            previous, actual = Q.compile_stage(output, label, previous, source,
                image_format="seed-shared" if label == "B1" else "flat-x86-64",
                workspace_fill=0x5a if label == "B3" else 0)
            stages.append(actual)
        need(len({row["produced_sha256"] for row in stages}) == 1, "three original HIA self compilations identical")
        checks = {}
        observations = C.qualify(output, previous, source, checks, reference, "original")
        need(checks and all(value is True for value in checks.values()), "complete unchanged original CLI controls")
        executable = output / "original-cli-E3.elf"
        native = executable.read_bytes()
        need(sha(native) == policy["legacy_compiler_sha256"], "exact original HeptaTorch bootstrap boundary")
        need(linker.read_bytes() == linker_raw and Q.source_manifest() == original_sources, "unchanged original generator and seed linker inputs")
        after = capture(upstream, tree)
        need(after == before, "complete 2580 source population unchanged")
        report.update(status="PASS_EXACT_LEGACY_COMPILER_AND_ORIGINAL_CLI_ONLY",
                      original_source_manifest=original_sources, stages=stages,
                      original_cli_checks=checks, original_cli_observations=observations,
                      source_after=after, executable=str(executable),
                      executable_bytes=len(native), executable_sha256=sha(native))
    except BaseException:
        report.update(status="FAIL_EXACT_LEGACY_COMPILER_BOOTSTRAP", error=traceback.format_exc())
        raise
    finally:
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
        print(json.dumps({key:report.get(key) for key in ("status","executable","executable_bytes","executable_sha256","error")}), flush=True)

if __name__ == "__main__":
    main()
