#!/usr/bin/env python3
"""Verify complete published phase evidence; this program does not run a native suite."""
import argparse
import ast
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tarfile
import tempfile
import types
import sys

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def safe(name):
    value = PurePosixPath(name)
    need(value.parts and not value.is_absolute() and ".." not in value.parts
         and "\\" not in name and str(value) == name, "safe complete artifact path")
    return value

def complete_inverse(before, after, edits):
    raw = after
    for edit in reversed(edits):
        a, b = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and raw.count(b) == 1, "unique entire inverse")
        raw = raw.replace(b, a, 1)
    need(raw == before, "whole original source recovered")
    raw = before
    for edit in edits:
        a, b = edit["before"].encode(), edit["after"].encode()
        need(raw.count(a) == 1, "unique entire forward")
        raw = raw.replace(a, b, 1)
    need(raw == after, "whole actual source recovered")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-inputs-sha256", required=True)
    parser.add_argument("--extract", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    index_raw = (root / "INPUTS.json").read_bytes()
    need(sha(index_raw) == args.expected_inputs_sha256, "externally pinned whole package index")
    index = json.loads(index_raw)
    actual = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    need(actual == set(index) | {"INPUTS.json"}, "entire exact published file membership")
    for name, pin in index.items():
        p = root / safe(name)
        s = p.lstat()
        need(stat.S_ISREG(s.st_mode) and not p.is_symlink(), "ordinary package file")
        raw = p.read_bytes()
        need(len(raw) == pin["bytes"] and sha(raw) == pin["sha256"], "complete package file bytes: " + name)
        need(bool(s.st_mode & 0o111) == (pin["git_mode"] == "100755"), "Git executable mode")
    artifacts = json.loads((root / "ARTIFACTS.json").read_bytes())
    decoded = {}
    for name, item in artifacts.items():
        safe(name)
        storage = item["storage"]
        if storage["encoding"] == "raw":
            raw = (root / safe(storage["path"])).read_bytes()
        else:
            encoded = b"".join((root / safe(part)).read_bytes() for part in storage["parts"])
            need(len(encoded) == storage["encoded_bytes"], "complete ordered encoded extent")
            packed = base64.b64decode(encoded, validate=True)
            need(len(packed) == storage["packed_bytes"] and sha(packed) == storage["packed_sha256"], "complete packed artifact")
            raw = gzip.decompress(packed) if storage["encoding"] == "gzip-base64" else packed
        need(len(raw) == item["bytes"] and sha(raw) == item["sha256"], "complete restored artifact: " + name)
        decoded[name] = raw
    obj = lambda name: json.loads(decoded[name])
    source = obj("reports/source44.source33.json")
    failed = obj("reports/source43.source33-failure.json")
    physical = obj("reports/f64.physical.json")
    native = obj("reports/f64.native.json")
    outer = obj("reports/f64.original-entry.json")
    need(source["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(source["stages"]) == 33
         and not source["failures"] and all(x["status"] == "PASS_SOURCE_ADMISSION_ONLY" for x in source["stages"]), "all actual original33 gates")
    need(source["original_group_count"] == 35 and source["original_case_count"] == 16365
         and source["mandatory_f64_cases"] == 1124 and source["mandatory_f64_sessions"] == 1175, "unchanged full denominators")
    need(failed["status"].startswith("FAIL") and len(failed["failures"]) == 2, "complete E43 failure retained")
    need(native["status"] == "PASS_NATIVE_F64_VIEW" and native["cases"] == 1124 and native["native_sessions"] == 1175
         and not native["failures"], "complete actual original F64 native report")
    need(outer["status"] == "PASS_ACTUAL_ORIGINAL_F64_VIEW_AND_COMPLETE_PHYSICAL_REPLAY", "original outer entry qualified")
    need(physical["status"] == "PASS_PHYSICAL_F64_VIEW" and physical["cases"] == 1124
         and physical["native_sessions"] == 1175 and physical["frames"] == 55588
         and physical["checks"] == 392364 and physical["owner_reads"] == 30226
         and physical["mapping_reads"] == 10 and physical["complete_raw_physical_replay"]
         and physical["all84_live_descriptor_words_checked"] and physical["all8_live_owner_table_inventories_checked"], "entire F64 raw qualification")
    need(source["native_sha256"] == physical["native_sha256"] == native["native_sha256"]
         == "f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31"
         and source["source_sha256"] == physical["source_sha256"] == native["source_sha256"], "same actual complete source and image")
    need(physical["original1124_reference_changed"] is False and physical["original19_refusals_all_passed"] is False
         and physical["retained_original_protocol_refusals"] == 14 and physical["explicit_control_outcomes_changed"] == 5
         and physical["numerical_AD_backward_qualification_claimed"] is False, "exact protocol and numerical boundaries")
    for label in ("preflight", "legacy"):
        d = obj("source/" + label + ".derivation.json")
        complete_inverse(decoded["source/" + label + ".before.py"], decoded["source/" + label + ".after.py"], d["replacements"])
    config_before = decoded["source/run-config.before.json"]
    config_after = decoded["source/run-config.after.json"]
    old, new = json.loads(config_before), json.loads(config_after)
    key = "tools/current_runtime/successor_admission/preflight_original.py"
    old_pin, new_pin = old["helper_inputs"][key], new["helper_inputs"][key]
    need(old_pin == sha(decoded["source/preflight.before.py"]) and new_pin == sha(decoded["source/preflight.after.py"]), "complete changed helper binding")
    new["helper_inputs"][key] = old_pin
    need(old == new and config_before.count(old_pin.encode()) == 1
         and config_before.replace(old_pin.encode(), new_pin.encode(), 1) == config_after, "only exact one source configuration pin changes")
    module = types.ModuleType("original_full_legacy_fixture")
    module.__file__ = str(root / "source/legacy.before.py")
    exec(compile(decoded["source/legacy.before.py"], module.__file__, "exec"), module.__dict__)
    ledger = obj("bound-source/tools/current_runtime/successor_admission/derivations.json")
    identity = obj("bound-source/tests/current_runtime_legacy/identity-proof.json")
    with tempfile.TemporaryDirectory(prefix="heptatorch-r44-evidence-") as temporary:
        temp = Path(temporary);canonical = temp / "canonical";original = temp / "original700"
        for rel, entry in identity["files"].items():
            raw = decoded["bound-source/" + rel]
            row = ledger["files"][rel]
            need(sha(raw) == row["derived_sha256"], "actual complete legacy observer")
            for stage in reversed(row["stages"]):
                need(sha(raw) == stage["derived_sha256"], "complete current source stage")
                current = raw
                for edit in reversed(stage["replacements"]):
                    a,b=edit["before"].encode(),edit["after"].encode()
                    need(edit["count"] == 1 and raw.count(b) == 1, "unique complete legacy source stage")
                    raw=raw.replace(b,a,1)
                need(sha(raw) == stage["original_sha256"], "complete earlier observer")
                complete_inverse(raw,current,stage["replacements"])
            need(sha(raw) == entry["derived_sha256"], "whole original identity-stage source")
            p=canonical/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
            p=original/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(decoded["original700/"+rel])
        p=canonical/"tests/current_runtime_legacy/identity-proof.json";p.write_bytes(decoded["bound-source/tests/current_runtime_legacy/identity-proof.json"])
        need(module.verify_legacy_sources(canonical, original) == identity, "both unchanged original700 source recipes and all assertions actually execute")
        raw=decoded["source/preflight.after.py"];lines=raw.decode().splitlines(keepends=True)
        node=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef) and x.name=="restore_current14_control_source")
        function="".join(lines[node.lineno-1:node.end_lineno]);namespace={"Path":Path,"json":json,"hashlib":hashlib}
        exec(compile(function,"complete-current14-helper.py","exec"),namespace)
        for rel in ("tests/half_neg/run.py","tests/typed_relu/run.py","tests/wide_neg/run.py","tests/current_refusal_successors/source-derivation.json"):
            p=temp/"control"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(decoded["bound-source/"+rel])
        def bind(path, expected=None):
            data=Path(path).read_bytes()
            need(expected is None or sha(data)==expected,"exact complete control helper dependency")
            return data
        for rel in ("tests/half_neg/run.py","tests/typed_relu/run.py","tests/wide_neg/run.py"):
            restored,proof=namespace["restore_current14_control_source"](temp/"control",rel,decoded["bound-source/"+rel],bind)
            need(proof["complete_whole_file_inverse"] and proof["complete_whole_file_forward"],"all three current control source inverses")
    inventory=obj("evidence/source33-complete.inventory.json")
    seen=set();total=0
    with tarfile.open(fileobj=io.BytesIO(decoded["evidence/source33-complete.tar.gz"]),mode="r:gz") as archive:
        for member in archive:
            need(member.isfile() and member.name.startswith("source44-passed/"), "ordinary exact complete source33 archive member")
            rel=member.name[len("source44-passed/"):];safe(rel)
            need(rel in inventory and rel not in seen, "exact unique source33 archive membership")
            pin=inventory[rel];need(member.size==pin["bytes"] and member.mode==pin["mode"],"complete source33 archive extent and mode")
            h=hashlib.sha256();count=0
            with archive.extractfile(member) as stream:
                while True:
                    block=stream.read(1048576)
                    if not block:break
                    h.update(block);count+=len(block)
            need(count==pin["bytes"] and h.hexdigest()==pin["sha256"],"every complete source33 report byte")
            seen.add(rel);total+=count
    need(seen==set(inventory) and len(seen)==45 and total==461932275, "all original33 producer files")
    need(inventory["original33/report.json"]["sha256"]==sha(decoded["reports/source44.source33.json"]), "same full source33 report in archive")
    authorities=json.loads((root/"AUTHORITIES.json").read_bytes())
    for name,row in authorities.items():
        expected_exit=1 if name=="retained_source43_failure" else 0
        need(row["exit_code"]==expected_exit and row["output_complete"] and row["output_durable"]
             and row["terminal_publication_confirmed"],"actual authoritative complete process "+name)
    scope=json.loads((root/"SCOPE.json").read_bytes())
    need(scope["overall35_qualified"] is False and scope["legacy_followup_source_only"] is True
         and scope["portable_full_source_restore_qualified"] is False and scope["full_pytorch_rewrite_complete"] is False,"explicit limited publication scope")
    if args.extract is not None:
        destination=args.extract.absolute();need(not destination.exists(),"new extraction directory")
        destination.mkdir(parents=True)
        for name,raw in decoded.items():
            p=destination/safe(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(artifacts[name]["mode"])
            need(p.read_bytes()==raw,"whole extracted artifact readback")
    print(json.dumps(dict(status="PASS_COMPLETE_PUBLISHED_PHASE_EVIDENCE_BYTES_AND_INVERSES",
        package_files=len(index)+1,complete_artifacts=len(decoded),source33_archive_members=len(seen),
        source33_archive_uncompressed_bytes=total,source33_actual_gates=33,
        original_f64_actual_cases=1124,original_f64_actual_sessions=1175,
        original_f64_frames=55588,original_f64_checks=392364,all84_words_all8_tables=True,
        original700_recipes_actually_executed=2,current14_complete_source_inverses=3,
        native_executed_here=False,Torch_executed_here=False,
        raw_F64_archive_in_this_scope=False,overall35_qualified=False,
        legacy_followup_source_only=True,portable_full_source_restore_qualified=False,
        full_pytorch_rewrite_complete=False),sort_keys=True))

if __name__=="__main__":
    main()
