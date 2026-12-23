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
    scope=json.loads((root/"SCOPE.json").read_bytes())
    selected=obj("reports/selected-outer.json")
    need(selected["status"]=="FAIL_SELECTED_ORIGINAL_OUTERS" and selected["original35_qualified"] is False,"retain complete third-stage failure")
    need(selected["all_source_bytes_and9fields_unchanged"] and selected["all_build_bytes_and9fields_unchanged"],"all actual source and build physical fences")
    authority=json.loads((root/"AUTHORITIES.json").read_bytes())["selected_outer"]
    need(authority["exit_code"]==1 and authority["output_complete"] and authority["output_durable"] and authority["terminal_publication_confirmed"],"retain real whole-controller authority1")
    need([r["name"]for r in selected["phases"]]==["original76","sum32","half47"],"all original selected phase results retained")
    need(selected["phases"][2]["qualified"] is False,"Half47 receives no qualification from this package")
    coordinator=decoded["bound-source/tests/qualify_current_runtime.py"]
    need(sha(coordinator)=="9111dda711e3974588f1705a4bb24a256f629d4f698e2891ed10da3388e3ef42","whole original coordinator")
    nodes=ast.parse(coordinator).body
    wanted=[n for n in nodes if isinstance(n,ast.FunctionDef)and n.name in("qualify_legacy","qualify_sum32")]
    need(len(wanted)==2,"both original full qualification functions")
    ns=dict(require=need,SUM32_REFERENCE="c14e4b18f657429ad5dac5498c3abcae303b6a7e7550db7d15a3c9179bdcd728",IMAGE=scope["native_sha256"])
    exec(compile(ast.Module(body=wanted,type_ignores=[]),"complete-original-qualified-functions","exec",dont_inherit=True,optimize=0),ns)
    counts={}
    for phase_index,(name,function)in enumerate((("original76","qualify_legacy"),("sum32","qualify_sum32"))):
        report=obj("native/"+name+"/report.json")
        outer=obj("reports/"+name+"-outer.json")
        need(outer==selected["phases"][phase_index] and outer["status"]=="PASS" and outer["qualified"] is True,"complete original outer result agrees")
        need(sha(decoded["native/"+name+"/report.json"])==outer["original_report"]["sha256"],"whole actual report pinned by original outer")
        process=outer["runner"]
        need(process["exit_code"]==0 and process["started"] and process["stdout_EOF"]and process["stderr_EOF"] and process["stderr_bytes"]==0
             and not process["forced_cleanup"]and not process["cleanup_errors"]and not process["running_descendants_after_cleanup"],"actual original child authority and full EOF")
        counts[name]=ns[function](report,scope["build_sha256"])
        need(counts[name]==outer["counts"],"original full qualifier returns the same complete counts")
    need(counts["original76"]==dict(cases=76,frames=83129,assertions=481580),"all original76 cases")
    need(counts["sum32"]==dict(cases=32,events=626,frames=65069,assertions=460075),"all original Sum32 cases and events")
    native76=obj("native/original76/report.json")
    for suite in native76["native_suites"]:
        raw=decoded["native/original76/"+suite["name"]+"/report.json"]
        need(sha(raw)==suite["report_sha256"],"whole actual sub-suite report identity")
    for kind in("source","build"):
        before=obj("fences/complete-"+kind+"-before.json");after=obj("fences/complete-"+kind+"-after.json")
        need(before==after,"complete membership bytes/mode/all9 actual fields unchanged")
    d=obj("source/legacy.derivation.json")
    complete_inverse(decoded["source/legacy.before.py"],decoded["source/legacy.after.py"],d["replacements"])
    need(decoded["source/legacy.after.py"]==decoded["bound-source/tests/current_runtime_fixtures.py"],"same exact source bridge in actual executed candidate")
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
    need(scope["overall35_qualified"] is False and scope["half47_qualified"] is False and scope["portable_full_source_restore_qualified"] is False
         and scope["full_pytorch_rewrite_complete"] is False and scope["all_raw_owner_payloads_included"] is False,"explicit publication limits")
    if args.extract is not None:
        destination=args.extract.absolute();need(not destination.exists(),"fresh exact extraction")
        destination.mkdir(parents=True)
        for name,raw in decoded.items():
            p=destination/safe(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(artifacts[name]["mode"])
            need(p.read_bytes()==raw,"whole extracted bytes")
    print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL76_SUM32_QUALIFICATION_EVIDENCE",package_files=len(index)+1,
        artifacts=len(decoded),original76=counts["original76"],sum32=counts["sum32"],whole_source_inverse=True,
        original700_recipes_actually_reexecuted=2,native_executed_here=False,overall35_qualified=False,
        retained_controller_exit=1,retained_half47_failure=True,all_raw_owner_payloads_included=False),sort_keys=True))
if __name__=="__main__":main()
