#!/usr/bin/env python3
"""Replay only finite original setup and private-process predicates from whole retained files.

This program cannot launch the original executables or read any live process memory.
The full original child/outer/join reports and maximum-output stream remain unadmitted.
"""
import argparse
import ast
import base64
import copy
import hashlib
import itertools
import json
import math
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import time
import traceback
import types
import zlib

ADMITTED_DISCOVERY_REPORTS = None
ADMITTED_RAW_CLOSURE_REPORT = None
MANIFEST_PIN = json.loads(r'''{"path":"continuation/private_allocation_artifact_readback_v1/finite-owner-replay-v1/original-function-bodies.json","blob_sha":"3c3c1c5858765df9b07441fd74be1f481ddb0630","bytes":69698,"sha256":"66cebe3cfe3daf573e57b7ce967e09dcf2f973302781de8fc6efcae72abb5b49"}''')
FIXED = json.loads(r'''{"driver":{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/run_allocation.py","blob_sha":"cdbe14ee5892e83954bc663c22c8db701cbeb3aa","bytes":31530,"sha256":"2b115c9ce93fb67a12a7b9d51f80624dcbcc369c6aa264c6c9c0f1189f52b9ca"},"gate":{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/gate_allocation.py","blob_sha":"21e34673d7c56523e8c8584b2bfd761d7dc50898","bytes":19230,"sha256":"9bd3a64ffd63e509f8d15ced5ee0e01132afd31b97f505363a6bf79056482197"},"private_build_program":{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/build_private_probe.py","blob_sha":"fda8aa9e11623368010d3c94aad40f4f39a36217","bytes":24450,"sha256":"7bead800f7d3758c37df2ab81d56af7da85b5d66779b4749a8a9553e3c8ebb00"},"private_admission":{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/admit_private_probe.py","blob_sha":"9ff99fa530b2293190a5b5f802dcf100cee1e0eb","bytes":13481,"sha256":"81ac9c9af7950839bb1be2b273484b3bdd843bc6481298110479a0a0cd120158"},"allocation_input":{"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/allocation-input.json","blob_sha":"abafcb98cf10643e8412c886a85990d51e7d6e90","bytes":6543,"sha256":"963c567bcfd95facd288eca40b36fdd4258f0d754da207927aba99de3079f06c"},"fixture":{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/fixture-input.json","blob_sha":"0d0e625000d3f7f1d1e5d5c881a6b05782caba9a","bytes":15422,"sha256":"c560fb546cd21988ba8c2d863ae036ee867dfeee006ae56911898e304f15a82b"},"fixture_run":{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/run.py","blob_sha":"250378247834a87912017a57c82c6a71eaa71127","bytes":23759,"sha256":"64e9a1bc4571efe3389517a13ede97fbe2a893244894ecc4f6f30e371e8eb777"},"native_run":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/run.py","blob_sha":"da1b592235d3389bb39886530365674717c8e044","bytes":19680,"sha256":"3bf3a0493dad89d421a4a9fa66c20c25359e19a29df450a2681931108947ec9f"},"observer":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/observer.py","blob_sha":"2fa6da932ecff4e0134782bf75b88d13f0554129","bytes":4624,"sha256":"fd7153991c0453d455c222c7bf6d8fb2c517dfe2e06afa4d162d5cc66b2af76b"},"memory_observer":{"blob_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","bytes":6156,"path":"tests/rankn_tensor/observer.py","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"owner_client":{"blob_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","bytes":9780,"path":"tests/differentiable_view_native_review/owner_client.py","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"wire":{"blob_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","bytes":4215,"path":"tests/differentiable_view_native_review/protocol.py","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"common":{"path":"tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py","blob_sha":"dff5f44377b2885f8fa7ec3256d3b9281aa877c7","bytes":5155,"sha256":"3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605"},"original_supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"tests/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"original_outer_gate":{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/gate.py","blob_sha":"b774492f5e0fec3180d449a8fe815bb7290c8b3b","bytes":18597,"sha256":"c58a7eaf7952aff59f2d94e3459372ffdff75f8875636c01a1c0bfa203fdf1ec"},"discovery_checker":{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/check_source.py","blob_sha":"4e44028a481c8de3548bdf7d474b787830cabc23","bytes":37372,"sha256":"90d27055447deea3a853d423e6937e63713f2ddcb8f9c44d301dad9b1c98f26a"},"discovery_input":{"path":"continuation/private_allocation_artifact_readback_v1/finite-evidence-discovery-v1/input.json","blob_sha":"a6b43ca27efe2c31dbb0e6adec18a0ab5b24e252","bytes":29719,"sha256":"49a7d305121da9939a9e43ab6ce49ac92c84c3cbad2fabd5dcbb91cb78a83889"},"original_reader":{"path":"continuation/private_allocation_artifact_readback_v1/read_original_allocation.py","blob_sha":"745b0e55c29beaf93d78789b65ca5af34c939682","bytes":35862,"sha256":"12f141c0805c5df3508399cfc286767c54e163b5371c683c98311a53614e41a5"},"original_build":{"path":"continuation/f64_nested_sub_v1/native-qualification-v1/build.py","blob_sha":"dc440028090c899e1b8e338d1459c9f7df4f8a25","bytes":18393,"sha256":"e5ff0f8517c72fc2f230e6b1ca47b8da8a75ecd244ecce38db03e69a5ab6a50c"}}''')
ORIGINAL_SCOPE = "unified4005-scalar-native/51230088484-1"
ORIGINAL_ROOT = "/home/runner/work/HeptaTorch/HeptaTorch"
MARKER = "HEPTATORCH_ALLOCATION_FINITE_REPLAY_V1 "
PART = 24576
MAX_OWNER = 16777216
MAX_MEMBER = 16777216
MAX_SELECTED = 67108864
MAX_TRANSFERRED = 134217728
HIGH_AS = 536870912

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "no duplicate original JSON key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def same(left, right):
    return encode(left) == encode(right)

def safe_relative(root, relative):
    need(type(relative) is str and relative and "\\" not in relative, "relative original member path")
    path = PurePosixPath(relative)
    need(not path.is_absolute() and path.as_posix() == relative
         and all(part not in (".", "..") for part in path.parts), "normalized original path")
    actual = root
    for part in path.parts:
        actual = actual / part
        need(not actual.is_symlink(), "no symlink in original file path")
    need(actual.absolute() == actual, "absolute bound root")
    return actual

def regular(path, expected=None, bound=MAX_MEMBER):
    path = path.absolute()
    need(path.resolve(strict=True) == path, "canonical retained whole file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= bound, "regular single-link file within fixed bound")
    with path.open("rb") as stream:
        raw = stream.read(bound + 1)
        need(stream.read(1) == b"", "whole retained file EOF")
    after = path.lstat()
    fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    need(tuple(getattr(before,k) for k in fields) == tuple(getattr(after,k) for k in fields)
         and len(raw) == before.st_size <= bound, "complete stable physical read")
    pin = identity(raw)
    if expected is not None:
        need(pin == {key:expected[key] for key in ("blob_sha","bytes","sha256")},
             "complete retained three identities")
    return raw, pin

def save(path, raw):
    need(type(raw) is bytes, "complete output bytes")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole output write")
    actual, pin = regular(path, bound=max(len(raw),1))
    need(actual == raw, "whole output readback")
    return dict(path=str(path), **pin)

def emit(path):
    raw, pin = regular(path, bound=MAX_SELECTED)
    if len(raw) > 1048576:
        print(MARKER + json.dumps(dict(kind="index-only", name=path.name,
            identity=pin, whole_report_retained=True, partial_JSON_emitted=False), sort_keys=True), flush=True)
        return
    count = (len(raw)+PART-1)//PART
    print(MARKER + json.dumps(dict(kind="begin", name=path.name, identity=pin, part_count=count), sort_keys=True), flush=True)
    for ordinal in range(count):
        body = raw[ordinal*PART:(ordinal+1)*PART]
        print(MARKER + json.dumps(dict(kind="part", name=path.name, ordinal=ordinal,
            offset=ordinal*PART, identity=identity(body), base64=base64.b64encode(body).decode("ascii")),
            sort_keys=True), flush=True)
    print(MARKER + json.dumps(dict(kind="end", name=path.name, identity=pin, part_count=count), sort_keys=True), flush=True)

def original_modules(root):
    bodies, complete = {}, []
    for role, pin in FIXED.items():
        raw, observed = regular(safe_relative(root,pin["path"]), pin, 1048576)
        if pin["path"].endswith(".py"):
            compile(raw, str(root/pin["path"]), "exec", dont_inherit=True, optimize=0)
        bodies[role] = raw
        complete.append(dict(role=role, source=pin, complete_three_identities=observed))
    manifest_raw, unused = regular(safe_relative(root,MANIFEST_PIN["path"]), MANIFEST_PIN, 1048576)
    manifest = decode(manifest_raw)
    need(same(manifest["fixed_source_files"], FIXED) and manifest["no_original_code_edits"] is True,
         "entire fixed original function manifest")
    receipts = []
    common = types.ModuleType("finite_replay_original_common")
    common.__file__ = str(root/FIXED["common"]["path"])
    need(manifest["modules"]["common"]["complete_original_source"].encode() == bodies["common"],
         "whole unchanged common")
    exec(compile(bodies["common"],common.__file__,"exec",dont_inherit=True,optimize=0),common.__dict__)
    shared = dict(C=common, hashlib=hashlib, struct=struct, math=math, itertools=itertools,
                  Path=Path, time=time, traceback=traceback, json=json, sys=sys)
    def selected(role, extra=None):
        spec = manifest["modules"][role]
        need(same(spec["pin"],FIXED[role]), "whole original module identity")
        module = types.ModuleType("finite_replay_original_"+role)
        module.__file__ = str(root/FIXED[role]["path"])
        module.__dict__.update(shared)
        if extra:
            module.__dict__.update(extra)
        text = bodies[role].decode("utf-8")
        if spec.get("whole_module"):
            need(spec["complete_original_source"] == text, "whole original pure module")
            node = ast.parse(text,filename=module.__file__)
            source_receipt = dict(role=role,whole_original_module=FIXED[role])
        else:
            tree = ast.parse(text,filename=module.__file__)
            by_name = {}
            for item in tree.body:
                if isinstance(item,(ast.FunctionDef,ast.ClassDef)):
                    by_name[item.name] = item
                elif isinstance(item,ast.Assign) and len(item.targets)==1 and isinstance(item.targets[0],ast.Name):
                    by_name[item.targets[0].id] = item
            selected_nodes, bound = [], []
            for item in spec["constants"] + spec["definitions"]:
                original = by_name[item["name"]]
                segment = (ast.get_source_segment(text,original)+"\n").encode("utf-8")
                need(segment == item["source"].encode("utf-8") and identity(segment) == item["identity"],
                     "exact entire original constant/function/class body")
                selected_nodes.append(original)
                bound.append(dict(name=item["name"],identity=item["identity"]))
            selected_nodes.sort(key=lambda value:value.lineno)
            node = ast.Module(body=selected_nodes,type_ignores=[])
            source_receipt = dict(role=role,whole_original_source=FIXED[role],complete_selected_bodies=bound)
        exec(compile(node,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
        receipts.append(source_receipt)
        return module
    memory = selected("memory_observer")
    observer = selected("observer",dict(base=memory))
    wire = selected("wire")
    native = selected("native_run")
    fixture = selected("fixture_run")
    driver = selected("driver")
    outer = selected("original_outer_gate")
    reader = types.ModuleType("finite_replay_fixed_original_reader")
    reader.__file__ = str(root/FIXED["original_reader"]["path"])
    exec(compile(bodies["original_reader"],reader.__file__,"exec",dont_inherit=True,optimize=0),reader.__dict__)
    discovery = types.ModuleType("finite_replay_fixed_discovery_checker")
    discovery.__file__ = str(root/FIXED["discovery_checker"]["path"])
    exec(compile(bodies["discovery_checker"],discovery.__file__,"exec",dont_inherit=True,optimize=0),discovery.__dict__)
    original_input = common.decode(bodies["allocation_input"])
    fixture_input = common.decode(bodies["fixture"])
    need(same(original_input["program"],FIXED["driver"])
         and same(original_input["main_fixture"],FIXED["fixture"])
         and fixture.plan() == fixture_input["case_plan"] and len(fixture.plan()) == 27,
         "whole original driver/fixture binding and original27 plan")
    need(driver.BASE == memory.BASE == 139264 and driver.MAX_OWNER == MAX_OWNER
         and driver.HIGH_AS == HIGH_AS and driver.PAGE == 4096
         and driver.MAX_PROCESSES == 48 and driver.PROCESS_SECONDS == 120
         and driver.TOTAL_SECONDS == 600 and driver.MAX_FILLERS == 48,
         "unchanged complete original finite limits")
    return types.SimpleNamespace(C=common,D=driver,F=fixture,R=native,O=observer,W=wire,
        outer=outer,reader=reader,discovery=discovery,bodies=bodies,
        original_input=original_input,fixture_input=fixture_input,
        source_receipts=receipts,complete_sources=complete)

def original_tuple(config):
    keys = ("repository","original_run","original_job","original_head","original_workflow",
            "original_artifact","original_artifact_name","original_artifact_bytes",
            "original_artifact_declared_digest")
    return {key:config[key] for key in keys}

def whole_report(root, pin):
    need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"},
         "one fixed whole report pin")
    raw, observed = regular(safe_relative(root,pin["path"]),pin,MAX_SELECTED+1048576)
    return raw, decode(raw), observed

def admitted_discovery(root, config, modules):
    need(ADMITTED_DISCOVERY_REPORTS is not None and ADMITTED_RAW_CLOSURE_REPORT is not None,
         "HELD: no fixed actual complete discovery/raw-closure admission")
    need(same(config["admitted_discovery_reports"],ADMITTED_DISCOVERY_REPORTS)
         and same(config["admitted_raw_closure_report"],ADMITTED_RAW_CLOSURE_REPORT),
         "caller cannot override actual admitted whole reports")
    need(set(ADMITTED_DISCOVERY_REPORTS) == {"source","reader","readback"},
         "closed source/reader/readback actual report bindings")
    reports = {}
    for role,pin in ADMITTED_DISCOVERY_REPORTS.items():
        raw,value,observed = whole_report(root,pin)
        reports[role] = dict(raw=raw,value=value,pin=observed)
    source = reports["source"]["value"]
    need(source["status"] == "PASS_PRIVATE_ALLOCATION_FINITE_DISCOVERY_SOURCE_ONLY"
         and source["actual_CPython"] is True and source["actual_HTTP"] is False
         and source["actual_native"] is False and source["actual_Torch"] is False
         and source["original_qualification_granted"] is False
         and source["original_full_admission_remains_blocked"] is True
         and source["whole_forward_inverse"] is True and source["all_source_inputs_unchanged"] is True
         and source["exact_target_controls"] == len(source["controls"]) == 18
         and source["exact_selector_controls"] == len(source["complete_selector_controls"]) == 17
         and source["original_range_controls"] == len(source["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]["checks"]) == 12,
         "complete actual preceding47 SOURCE controls")
    need([row["status"] for row in source["controls"]] == ["PASS"]+["PASS_REFUSAL"]*17
         and [row["status"] for row in source["complete_selector_controls"]] == ["PASS"]+["PASS_REFUSAL"]*16,
         "all original target/selector controls actually passed")
    original_ranges=source["complete_original_range_Zip32_Zip64_CRC_and_failed_fetch_controls"]
    need(original_ranges["status"] == "PASS" and original_ranges["actual_CPython"] is True
         and original_ranges["actual_HTTP"] is False
         and [(r["case"],r["status"]) for r in original_ranges["checks"]] == [
             ("zip32","PASS"),("zip64","PASS"),
             *[("invalid-range-%d"%i,"REJECTED") for i in range(6)],
             ("network-budget-before-fetch","REJECTED"),
             ("oversized-between-complete-diagnostics","PASS"),
             ("bad-crc-reserves-selected-budget-before-next-member","PASS"),
             ("failed-fetch-reservations-and-request-slots","PASS")],
         "all12 original Range/ZIP/CRC cases retained in full")
    recovery = root / "recovery"
    replayed = modules.discovery.verify_discovery(recovery,config["discovery_input"],modules.reader)
    readback = reports["readback"]["value"]
    need(readback["status"] == "PASS_COMPLETE_SMALL_ORIGINAL_MEMBERS_DISCOVERED_FULL_ADMISSION_BLOCKED"
         and readback["actual_native"] is False and readback["actual_Torch"] is False
         and readback["original_qualification_granted"] is False
         and same(replayed,readback["complete_discovery_verification"])
         and replayed["complete_original_reader_report"] == reports["reader"]["pin"],
         "whole independently repeated discovery physical verification")
    need(ADMITTED_DISCOVERY_REPORTS["reader"]["path"] == "recovery/diagnostic-report.json"
         and ADMITTED_DISCOVERY_REPORTS["source"]["path"] == "source-controls/source-report.json"
         and ADMITTED_DISCOVERY_REPORTS["readback"]["path"] == "discovery-check/discovery-report.json",
         "exact three original discovery output paths")
    return reports, replayed

def small_member(recovery, reader_report, role):
    matches=[row for row in reader_report["members"] if row["role"]==role]
    need(len(matches)==1 and matches[0]["status"]=="COMPLETE_ORIGINAL_MEMBER",
         "one complete original small member "+role)
    row=matches[0]
    pin=row["retained"]
    raw,observed=regular(safe_relative(recovery,pin["path"]),pin)
    need(len(raw)==row["original_bytes"] and (zlib.crc32(raw)&0xffffffff)==row["zip_crc32"],
         "same complete original small member CRC")
    return raw,row

def required_raw_members(recovery, reader_report):
    planned = {}
    sessions, private = {}, {}
    def add(side,kind,path,expected,reference):
        need(type(expected) is dict and set(expected) in ({"bytes","sha256"},{"bytes","sha256","blob_sha"}),
             "closed original CAS identity fields")
        need(type(expected["bytes"]) is int and 0 <= expected["bytes"] <= MAX_MEMBER
             and type(expected["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",expected["sha256"]),
             "complete original raw CAS identity within member bound")
        if "blob_sha" in expected:
            need(type(expected["blob_sha"]) is str and re.fullmatch(r"[0-9a-f]{40}",expected["blob_sha"]),
                 "complete original Git blob identity")
        prefix="owner-cas/" if kind=="setup-owner" else "raw-cas/"
        need(path == prefix+expected["sha256"]+".bin", "exact same-side original CAS name")
        relative=("setup/" if kind=="setup-owner" else "")+path
        suffix=ORIGINAL_SCOPE+"/allocation-"+side+"/application/"+relative
        role=side+"-"+kind+"-"+expected["sha256"]
        row=dict(role=role,side=side,kind=kind,application_relative_path=relative,
                 suffix=suffix,json=False,expected_identity=expected,references=[reference])
        if suffix in planned:
            old=planned[suffix]
            need(same(old["expected_identity"],expected) and old["role"]==role,
                 "same original path has exactly one complete identity")
            old["references"].append(reference)
        else:
            planned[suffix]=row
    for side in ("a","b"):
        session_raw,unused=small_member(recovery,reader_report,side+"-setup-session")
        session=decode(session_raw)
        need(type(session["whole_owner_snapshots"]) is list and session["whole_owner_snapshots"],
             "entire original setup Owner snapshot sequence")
        for ordinal,snapshot in enumerate(session["whole_owner_snapshots"]):
            need(type(snapshot["label"]) is str and snapshot["label"]
                 and type(snapshot["frame"]) is int and 0<=snapshot["frame"]<=session["frames"]
                 and type(snapshot["pid"]) is int and snapshot["pid"]==session["pid"]
                 and type(snapshot["pointer"]) is int and 0<=snapshot["pointer"]<1<<64
                 and type(snapshot["length"]) is int and snapshot["length"]==snapshot["identity"]["bytes"]
                 and type(snapshot["live"]) is int and snapshot["live"]==1,
                 "complete original four-field Owner and saved frame identity")
            add(side,"setup-owner",snapshot["path"],snapshot["identity"],
                dict(source_role=side+"-setup-session",snapshot_ordinal=ordinal,label=snapshot["label"]))
        need(sum(x["label"]=="allocation-input/frozen" for x in session["whole_owner_snapshots"])==1
             and sum(x["label"]=="allocation-high-session/complete-before-grad-publication"
                     for x in session["whole_owner_snapshots"])==1,
             "independent genuine frozen and successful setup Owner snapshots")
        sessions[side]=(session_raw,session)
        rows=[]
        for ordinal in range(1,49):
            role=side+"-private-%02d"%ordinal
            saved=next(row for row in reader_report["members"] if row["role"]==role)
            if not saved["present"]:
                continue
            raw,unused=small_member(recovery,reader_report,role)
            row=decode(raw)
            need(type(row["ordinal"]) is int and row["ordinal"]==ordinal,"saved private ordinal")
            for key in ("input","request","owner_before","stdout_raw","stderr_raw"):
                ref=row[key]
                need(type(ref) is dict and set(ref)=={"path","identity"},"complete original raw reference")
                add(side,"private-raw",ref["path"],ref["identity"],
                    dict(source_role=role,field=key,process_ordinal=ordinal))
            if "owner_after" in row:
                ref=row["owner_after"]
                need(type(ref) is dict and set(ref)=={"path","identity"},"complete returned Owner reference")
                add(side,"private-raw",ref["path"],ref["identity"],
                    dict(source_role=role,field="owner_after",process_ordinal=ordinal))
            rows.append(row)
        need(8<=len(rows)<=48 and [row["ordinal"] for row in rows]==list(range(1,len(rows)+1)),
             "every actual original private receipt consumed without gaps")
        private[side]=rows
    result=[planned[key] for key in sorted(planned)]
    need(len({row["role"] for row in result})==len(result),"unique raw member roles")
    return result,sessions,private

def check_range_ledger(report, initial, limits, total):
    attempts=report["complete_HTTP_range_attempts"]
    first=initial["complete_HTTP_range_attempts"]
    need(type(attempts) is list and len(attempts)<=limits["max_requests"]
         and same(attempts[:len(first)],first),"one cumulative RangeFile attempt ledger")
    requested=reserved=confirmed=0
    ranges=[]
    for row in attempts:
        need(type(row["start"]) is int and type(row["end_exclusive"]) is int
             and 0<=row["start"]<row["end_exclusive"]<=total,
             "complete original bounded HTTP interval")
        size=row["end_exclusive"]-row["start"]
        need(row["requested_range_bytes"]==size
             and row["reserved_response_read_bytes"]==size+1<=limits["max_single_range_bytes"]
             and row["status"]=="CONFIRMED_COMPLETE_RANGE"
             and row["complete_identity"]["bytes"]==size,
             "all successful complete intervals retain original overread reservation")
        requested+=size
        reserved+=size+1
        confirmed+=size
        ranges.append(dict(start=row["start"],end_exclusive=row["end_exclusive"],
                           identity=row["complete_identity"]))
    need(report["HTTP_attempt_count"]==len(attempts)
         and report["requested_HTTP_range_bytes"]==requested
         and report["reserved_HTTP_response_read_bytes"]==reserved<=limits["max_transferred_bytes"]
         and report["actual_archive_bytes_transferred"]==confirmed
         and same(report["complete_HTTP_range_receipts"],ranges)
         and report["HTTP_budget_includes_failed_attempts"] is True,
         "all selected stages share unchanged complete request/transfer accounting")
    return dict(requests=len(attempts),requested_bytes=requested,
                reserved_bytes=reserved,confirmed_bytes=confirmed)

class RawStore:
    def __init__(self,root,config,discovery_report,planned):
        need(ADMITTED_RAW_CLOSURE_REPORT is not None,"HELD complete raw closure")
        raw,report,self.report_identity=whole_report(root,ADMITTED_RAW_CLOSURE_REPORT)
        limits=config["discovery_input"]["limits"]
        prior=discovery_report["attempted_selected_bytes"]
        need(report["schema"]=="heptatorch.private-allocation-finite-raw-cas-readback.v1"
             and report["status"]=="PASS_COMPLETE_REQUIRED_ORIGINAL_RAW_CAS_MEMBERS_ONLY"
             and report["error"] is None and report["actual_native"] is False
             and report["actual_Torch"] is False and report["original_qualification_granted"] is False
             and report["original_archive_complete_digest_verified"] is False
             and report["range_file_instances"]==1
             and report["selected_member_invocations"]==2
             and same(report["original_limits"],limits)
             and same(report["original_target"],original_tuple(config["discovery_input"]))
             and report["original_discovery_reader_report"]==
                 {k:ADMITTED_DISCOVERY_REPORTS["reader"][k] for k in ("blob_sha","bytes","sha256")}
             and same(report["complete_required_member_plan"],planned),
             "fixed actual raw closure derived only from complete original small records")
        remaining=limits["max_selected_bytes"]-prior
        need(remaining>=0
             and same(report["second_selected_limits"],dict(limits,max_selected_bytes=remaining)),
             "second original selection receives only the remaining selected budget")
        selected=report["selected"]
        need(type(selected["members"]) is list and len(selected["members"])==len(planned)
             and selected["archive_members"]==discovery_report["archive_members"]<=limits["max_archive_members"],
             "all required raw members in the same complete original archive")
        member_dir=root/"members"
        index_raw,unused=regular(member_dir/"selection-index.json",selected["original_member_index"],1048576)
        index=decode(index_raw)
        need(len(index["complete_requested_metadata"])==len(planned)
             and index["archive_members"]==selected["archive_members"],
             "complete second-stage original member index")
        self.root,self.members,self.used=root,{},set()
        self.records=[]
        attempted=complete=0
        for plan,row,metadata in zip(planned,selected["members"],index["complete_requested_metadata"]):
            need(row["role"]==metadata["role"]==plan["role"]
                 and row["requested_suffix"]==metadata["requested_suffix"]==plan["suffix"]
                 and same({key:row[key] for key in metadata},metadata)
                 and row["status"]=="COMPLETE_ORIGINAL_MEMBER" and row["present"] is True
                 and row["complete_member_read"] is True and row["attempted_member_read"] is True
                 and row["attempted_selected_bytes_before"]==attempted
                 and row["attempted_member_bytes"]==row["original_bytes"]
                 and row["is_directory"] is False and row["encrypted"] is False
                 and row["compression_method"] in (0,8)
                 and 0<=row["original_bytes"]<=limits["max_member_bytes"]
                 and 0<=row["compressed_bytes"]<=limits["max_member_bytes"],
                 "every second-stage original member is complete and charged")
            attempted+=row["original_bytes"]
            need(row["attempted_selected_bytes_after"]==attempted<=remaining,
                 "shared remaining selected budget never resets")
            basename=plan["role"]+".bin"
            need(row["retained"]["path"]==basename,"closed original raw member basename")
            path=member_dir/basename
            body,pin=regular(path,row["retained"])
            need(len(body)==row["original_bytes"]
                 and (zlib.crc32(body)&0xffffffff)==row["zip_crc32"]
                 and all(pin[k]==v for k,v in plan["expected_identity"].items()),
                 "whole original raw CAS three identities and CRC")
            key=(plan["side"],plan["application_relative_path"])
            need(key not in self.members,"no alias across original member paths")
            self.members[key]=dict(raw=body,pin=pin,path=path,plan=plan)
            self.records.append(dict(plan=plan,retained=row["retained"],
                                     archive_path=row["archive_path"],zip_crc32=row["zip_crc32"]))
            complete+=len(body)
        need(attempted==complete==selected["attempted_selected_bytes"]==selected["complete_selected_bytes"]
             and report["attempted_selected_bytes_total"]==prior+attempted<=limits["max_selected_bytes"]
             and report["complete_selected_bytes_total"]==discovery_report["complete_selected_bytes"]+complete,
             "all whole original selected bytes accounted globally")
        self.range_ledger=check_range_ledger(report,discovery_report,limits,
                                           config["discovery_input"]["original_artifact_bytes"])
        self.selected_total=prior+attempted
        self.report=report

    def read(self,side,path,expected):
        key=(side,path)
        need(key in self.members,"required original same-side CAS member present")
        item=self.members[key]
        need(type(expected) is dict and all(item["pin"][k]==v for k,v in expected.items()),
             "entire original reference identity")
        self.used.add(key)
        return item["raw"]

    def finish(self):
        need(self.used==set(self.members),"all and only the complete original raw closure was consumed")
        for item in self.members.values():
            body,unused=regular(item["path"],item["pin"])
            need(body==item["raw"],"all original raw files unchanged after finite replay")
        return dict(complete_members=self.records,complete_member_count=len(self.records),
                    cumulative_selected_bytes=self.selected_total,cumulative_ranges=self.range_ledger,
                    admitted_raw_closure_report=self.report_identity,all_members_consumed=True,
                    all_complete_raw_inputs_unchanged=True)

def framed(raw,magic,minimum,maximum):
    need(type(raw) is bytes and type(magic) is bytes and len(magic)==8,"whole original framed stream")
    rows=[]
    at=0
    while at<len(raw):
        need(at+16<=len(raw),"complete original frame header")
        found,size=struct.unpack_from("<8sQ",raw,at)
        need(found==magic and minimum<=size<=maximum and at+16+size<=len(raw),
             "whole original bounded frame")
        rows.append(raw[at+16:at+16+size])
        at+=16+size
    need(at==len(raw),"complete framed stream EOF")
    return rows

class RecordedSession:
    """Only consumes saved bytes. No executable, fd, syscall or process handle exists."""
    def __init__(self,side,output,session,transport_raw,request_raw,response_raw,raw_store,image_sha256):
        self.side,self.output,self.original,self.raw_store=side,output,session,raw_store
        self.transport_raw,self.transport=transport_raw,decode(transport_raw)
        self.request_raw,self.response_raw=request_raw,response_raw
        self.requests_saved=framed(request_raw,b"HTOWNR01",32,1048576)
        self.responses_saved=framed(response_raw,b"HTOWNS01",32,1048576)
        self.pid,self.frames,self.exit_code=session["pid"],0,None
        need(type(self.pid) is int and self.pid>0
             and type(session["frames"]) is int
             and session["frames"]==len(self.requests_saved)==len(self.responses_saved)
             and self.transport["pid"]==self.pid and self.transport["frames"]==session["frames"]
             and self.transport["executable_sha256"]==image_sha256
             and type(self.transport["exit_code"]) is int and self.transport["exit_code"]==0
             and self.transport["responses_before_stdin_eof"] is True,
             "complete saved original setup transport identity and terminal")
        need(type(session["exit_code"]) is int and session["exit_code"]==0
             and session["original_owner_finish_returned"] is True
             and session["stdout_EOF"] is True and session["stderr_EOF"] is True
             and session["clean_stderr"] is True
             and session["lifetime"]==dict(live_tensor_slots=0,live_descriptors=[]),
             "unchanged whole original setup lifetime and EOF conditions")
        self.owner_at=0
        self.expected_label=None
        self.rows=[]
        self.new_requests,self.new_responses=bytearray(),bytearray()
        self.requests=self.responses=None
        self.binary_sha256=image_sha256
        self.finished=False

    def owner(self):
        need(self.expected_label is not None and self.owner_at<len(self.original["whole_owner_snapshots"]),
             "one saved whole Owner for each original observation")
        snapshot=self.original["whole_owner_snapshots"][self.owner_at]
        need(snapshot["label"]==self.expected_label and snapshot["frame"]==self.frames
             and snapshot["pid"]==self.pid,"exact original Owner label/frame/pid")
        raw=self.raw_store.read(self.side,"setup/"+snapshot["path"],snapshot["identity"])
        need(len(raw)==snapshot["length"]<=MAX_OWNER
             and ((snapshot["pointer"]==0)==(snapshot["length"]==0))
             and snapshot["live"]==1,"entire original Owner pointer/length/live/bytes")
        self.owner_at+=1
        self.expected_label=None
        return dict(pointer=snapshot["pointer"],length=snapshot["length"],live=snapshot["live"],bytes=raw)

    def exchange(self,request):
        need(not self.finished and self.frames<len(self.requests_saved)
             and type(request) is bytes and request==self.requests_saved[self.frames],
             "every complete request from unmodified original code matches saved bytes")
        response=self.responses_saved[self.frames]
        self.new_requests.extend(b"HTOWNR01"+struct.pack("<Q",len(request))+request)
        self.new_responses.extend(b"HTOWNS01"+struct.pack("<Q",len(response))+response)
        self.frames+=1
        row=dict(frame=self.frames,pid=self.pid,response_bytes=len(response),stdin_open=True)
        need(same(row,self.transport["rows"][self.frames-1]),"exact original receive row")
        self.rows.append(row)
        return response

    def finish(self):
        need(not self.finished and self.frames==len(self.requests_saved)
             and self.owner_at==len(self.original["whole_owner_snapshots"])
             and self.expected_label is None,"all original requests/responses/Owner snapshots consumed")
        need(bytes(self.new_requests)==self.request_raw and bytes(self.new_responses)==self.response_raw,
             "entire original framed streams reproduced with no extra or omitted bytes")
        self.exit_code=self.transport["exit_code"]
        generated=dict(pid=self.pid,frames=self.frames,executable_sha256=self.binary_sha256,
                       rows=self.rows,exit_code=self.exit_code,responses_before_stdin_eof=True)
        generated_raw=(json.dumps(generated,indent=2)+"\n").encode("utf-8")
        need(generated_raw==self.transport_raw,"entire original transport JSON bytes reproduced")
        save(self.output/"requests.frames.bin",bytes(self.new_requests))
        save(self.output/"responses.frames.bin",bytes(self.new_responses))
        save(self.output/"transport.json",generated_raw)
        self.finished=True

class RecordedProbe:
    """Replays the exact saved private response; never obtains a new response."""
    def __init__(self,side,rows,store,wire,budget,probe_identity):
        self.side,self.original,self.store,self.wire,self.budget=side,rows,store,wire,budget
        self.probe_identity=probe_identity
        self.position=0
        self.rows=[]
        self.complete_private_raw_readbacks=[]

    def run(self,state,command,limit,label):
        ordinal=self.budget.next_process()
        need(self.position<len(self.original),"complete next original private process exists")
        row=self.original[self.position]
        before=encode(row)
        need(type(limit) is int and 4096<=limit<=HIGH_AS and limit%4096==0
             and type(state) is bytes and 0<len(state)<=MAX_OWNER
             and len(command)==4 and command[0] in (57,98),
             "unchanged original private process domain")
        need(row["ordinal"]==ordinal and row["label"]==label and row["limit_bytes"]==limit
             and row["capacity"]==64 and row["entropy_bytes"]==0
             and row["argv"]==[ORIGINAL_ROOT+"/build/"+ORIGINAL_SCOPE+"/private-capacity-build/entry-probe"]
             and same(row["complete_tool"],self.probe_identity)
             and same(row["complete_tool_fact"],row["complete_tool_fact_after"])
             and row["complete_tool_fact"]["identity"]==
                 {key:self.probe_identity[key] for key in ("bytes","sha256")}
             and row["complete_tool_fact"]["physical"]["size"]==self.probe_identity["bytes"]
             and stat.S_ISREG(row["complete_tool_fact"]["physical"]["mode"]),
             "exact original label/limit/probe identity and unchanged complete tool facts")
        need(type(row["deadline_seconds"]) in (int,float) and math.isfinite(row["deadline_seconds"])
             and 0<row["deadline_seconds"]<=120
             and type(row["elapsed_seconds"]) in (int,float) and math.isfinite(row["elapsed_seconds"])
             and 0<=row["elapsed_seconds"]<=600,
             "original finite process deadline and actual elapsed record")
        for key in ("started","stdout_EOF","stderr_EOF","limit_applied_before_exec",
                    "timed_out","forced_cleanup","protocol_valid"):
            need(type(row[key]) is bool,"original private process boolean "+key)
        request=self.wire.packet([command])
        need(len(request)==96,"unchanged complete one-command request size")
        def read(field):
            ref=row[field]
            return self.store.read(self.side,ref["path"],ref["identity"])
        request_raw,input_raw,owner_before=read("request"),read("input"),read("owner_before")
        stdout,stderr=read("stdout_raw"),read("stderr_raw")
        need(request_raw==request and owner_before==state
             and input_raw==struct.pack("<4Q",len(state),96,64,0)+state+request
             and len(input_raw)<=33554432,
             "complete original private input packet and whole frozen Owner")
        need(row["stdout"]=={k:identity(stdout)[k] for k in ("bytes","sha256")}
             and row["stderr"]=={k:identity(stderr)[k] for k in ("bytes","sha256")},
             "whole original stdout and stderr identities")
        returned_owner=None
        if row["protocol_valid"]:
            need(type(row["exit_code"]) is int and row["exit_code"]==0 and stderr==b""
                 and len(stdout)>=24,"original clean native envelope before protocol parse")
            returned,size,capacity=struct.unpack_from("<3Q",stdout)
            need(capacity==64 and returned<=64 and size<=MAX_OWNER
                 and len(stdout)==88+size,"complete original private protocol and Owner extent")
            status,records=self.wire.parse(stdout[24:24+returned])
            returned_owner=stdout[88:]
            need(type(row["returned_bytes"]) is int and row["returned_bytes"]==returned
                 and type(row["actual_status"]) is int and row["actual_status"]==status
                 and same(row["complete_records"],[
                     dict(opcode=r["opcode"],value=r["value"],payload_hex=r["payload"].hex()) for r in records])
                 and read("owner_after")==returned_owner,
                 "saved protocol fields agree with entire original stdout bytes")
        else:
            need("owner_after" not in row and "returned_bytes" not in row
                 and "actual_status" not in row and "complete_records" not in row,
                 "nonqualifying original process has no invented parsed response")
        need(encode(row)==before,"entire original private row unchanged by replay")
        self.complete_private_raw_readbacks.append(dict(ordinal=ordinal,label=label,
            input=identity(input_raw),request=identity(request_raw),
            owner_before=identity(owner_before),stdout=identity(stdout),stderr=identity(stderr),
            returned_owner=None if returned_owner is None else identity(returned_owner),
            original_process_receipt=identity(before)))
        self.rows.append(row)
        self.position+=1
        self.budget.remaining()
        return row,returned_owner

    def finish(self):
        need(self.position==len(self.original)==len(self.rows)==self.budget.processes
             and 8<=self.position<=48,"all original private rows consumed by unchanged finite search")
        return self.complete_private_raw_readbacks

def original_outer_receipt(recovery,reader_report,side,modules):
    raw,member=small_member(recovery,reader_report,side+"-outer-process")
    receipt=decode(raw)
    root=ORIGINAL_ROOT
    scope=root+"/build/"+ORIGINAL_SCOPE
    argv=["/usr/bin/python3.12","-I","-S","-B",root+"/"+FIXED["driver"]["path"],
          "--input-sha256",FIXED["allocation_input"]["sha256"],
          "--build",scope+"/nested-build","--side",side,
          "--output",scope+"/allocation-"+side+"/application",
          "--private-probe-build",scope+"/private-capacity-build"]
    modules.outer.require_success(receipt,argv,600)
    stderr,unused=small_member(recovery,reader_report,side+"-outer-stderr")
    need(stderr==b"" and receipt["stderr_bytes"]==0
         and receipt["stderr_sha256"]==hashlib.sha256(stderr).hexdigest()
         and type(receipt["elapsed_seconds"]) in (int,float)
         and math.isfinite(receipt["elapsed_seconds"]) and 0<=receipt["elapsed_seconds"]<=600,
         "whole original stderr and actual original child600s bound")
    return dict(complete_original_receipt=receipt,complete_original_receipt_identity=identity(raw),
                complete_original_stderr=identity(stderr),
                original_whole_stdout_read=False,
                original_stdout_stays_unread_large_member=dict(bytes=receipt["stdout_bytes"],
                                                               sha256=receipt["stdout_sha256"]))

def replay_side(side,output,recovery,reader_report,session_pair,private_rows,store,modules,build):
    output.mkdir(parents=True,exist_ok=False)
    session_raw,session=session_pair
    transport_raw,unused=small_member(recovery,reader_report,side+"-setup-transport")
    request_raw,unused=small_member(recovery,reader_report,side+"-setup-requests")
    response_raw,unused=small_member(recovery,reader_report,side+"-setup-responses")
    outer=original_outer_receipt(recovery,reader_report,side,modules)
    image=build["project_relink"]["original_project_image"]
    probe=build["project_relink"]["private_probe"]
    need(type(image) is dict and set(image)=={"bytes","sha256"},
         "original project image uses the unchanged common.identity two-field record")
    need(type(probe) is dict and set(probe)=={"blob_sha","bytes","sha256"}
         and re.fullmatch(r"[0-9a-f]{40}",probe["blob_sha"]),
         "private relink records the unchanged builder.identity three-field record")
    for pin in (image,probe):
        need(type(pin["bytes"]) is int and pin["bytes"]>0
             and re.fullmatch(r"[0-9a-f]{64}",pin["sha256"]),
             "complete recorded original image byte identity")
    binary=Path(ORIGINAL_ROOT+"/build/"+ORIGINAL_SCOPE+"/nested-build/cold/"+side+"/heptatorch")
    constructed=[]
    class RecordOnlyRun(modules.R.Run):
        def __init__(self,actual_binary,actual_output,wire,observer,address_limit):
            need(actual_binary==binary and actual_output==output/"setup"
                 and wire is modules.W and observer is modules.O and address_limit==HIGH_AS
                 and not constructed,"one exact original Run constructor routed only to saved records")
            self.output,self.wire,self.O=actual_output,wire,observer
            self.output.mkdir(parents=True,exist_ok=False)
            self.session=RecordedSession(side,self.output/"transport",session,transport_raw,
                                         request_raw,response_raw,store,image["sha256"])
            self.events,self.owners,self.owned=[],[],{}
            self.closed=False
            constructed.append(self)
        def owner(self,label):
            need(self.session.expected_label is None,"one original Owner request at a time")
            self.session.expected_label=label
            return super().owner(label)
        def failure(self):
            save(self.output/"read-only-replay-failure.json",encode(dict(
                error=traceback.format_exc(),recorded_original_pid=self.session.pid,
                consumed_frames=self.session.frames,consumed_owner_snapshots=self.session.owner_at,
                actual_native_executed=False,process_cleanup_attempted=False)))
    facade=types.SimpleNamespace(Run=RecordOnlyRun)
    budget=modules.D.Budget()
    evidence=modules.D.RawEvidence(output)
    scratch={}
    frozen,successful,backward,empty=modules.D.setup_owner(
        binary,output,modules.W,modules.O,facade,modules.F,evidence,budget,scratch)
    need(len(constructed)==1 and constructed[0].closed is True
         and constructed[0].session.finished is True,"whole original setup/lifetime replay returned")
    need(set(scratch)=={"actual_native_started","active_pid","setup","setup_session"}
         and scratch["actual_native_started"] is True and scratch["active_pid"]==session["pid"],
         "unchanged original setup body markers refer only to recorded PID in this adapter")
    reproduced,unused=regular(output/"setup"/"session.json")
    need(reproduced==session_raw and modules.C.encode(scratch["setup_session"])==session_raw,
         "entire original saved session bytes reproduced, including all Owner fields and events")
    frozen_snapshot=next(row for row in session["whole_owner_snapshots"] if row["label"]=="allocation-input/frozen")
    successful_snapshot=next(row for row in session["whole_owner_snapshots"]
                             if row["label"]=="allocation-high-session/complete-before-grad-publication")
    need(frozen==store.read(side,"setup/"+frozen_snapshot["path"],frozen_snapshot["identity"])
         and successful==store.read(side,"setup/"+successful_snapshot["path"],successful_snapshot["identity"]),
         "expected Owner is the independent genuine setup result, never private high57 output")
    record_probe=RecordedProbe(side,private_rows,store,modules.W,budget,probe)
    original_rows_before=encode(private_rows)
    search=modules.D.find_window(record_probe,frozen,successful,backward,empty)
    raw_readbacks=record_probe.finish()
    need(encode(private_rows)==original_rows_before,"all complete original private rows remain unchanged")
    low=search["selected"]["limit_bytes"]
    need(type(low) is int and 4096<=low<HIGH_AS and low%4096==0
         and len(search["complete_repeated_triples"])==2,"original same-low page window and two triples")
    confirmed=[]
    for ordinal,triple in enumerate(search["complete_repeated_triples"]):
        need(triple["ordinal"]==ordinal,"original confirming triple ordinal")
        for role in ("high57","low98","low57"):
            ref=triple[role]
            row=private_rows[ref["ordinal"]-1]
            need(modules.D.clean_native_result(row),"original clean process predicate for every confirming row")
            confirmed.append(dict(triple=ordinal,role=role,observation=ref,
                                  whole_original_process=row,
                                  complete_raw_readback=raw_readbacks[ref["ordinal"]-1]))
    need(len(confirmed)==6 and len({row["whole_original_process"]["ordinal"] for row in confirmed})==6,
         "six distinct actual original confirming private records")
    budget.remaining()
    return dict(side=side,
        source_replayed_setup=scratch["setup"],
        entire_original_session_identity=identity(session_raw),
        entire_reproduced_session_identity=identity(reproduced),
        original_setup_markers=dict(original_body_actual_native_started_literal=True,
            recorded_original_pid=session["pid"],
            literal_is_not_a_new_native_execution_claim=True),
        entire_original_setup_session=scratch["setup_session"],
        original_search_replayed=search,
        complete_original_private_processes=private_rows,
        complete_private_raw_readbacks=raw_readbacks,
        complete_confirming_records=confirmed,
        original_outer_process=outer,
        recorded_original_image=image,recorded_original_private_probe=probe,
        complete_original_ELF_or_build_admission_replayed=False,
        complete_frozen_Owner=identity(frozen),complete_independent_successful_Owner=identity(successful),
        actual_new_native_executed=False,actual_new_Torch=False,
        original_full_child_report_reconstructed=False,
        original_full_gate_called=False,original_qualification_granted=False)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--source-only",action="store_true")
    parser.add_argument("--discovery-root",type=Path)
    parser.add_argument("--raw-closure-root",type=Path)
    args=parser.parse_args()
    need(__debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "exact isolated CPython3.12 with assertions")
    root=args.repository.resolve(strict=True)
    output=args.output.absolute()
    need(output.resolve()==output and not output.exists()
         and output!=root and root not in output.parents,"fresh separate replay output")
    output.mkdir(parents=True)
    report=dict(schema="heptatorch.private-allocation-finite-owner-replay.v1",
        status="FAIL_ORIGINAL_FINITE_REPLAY_UNCLOSED",actual_CPython=True,
        actual_native_executed=False,actual_Torch=False,actual_HTTP=False,
        complete_original_gate_replayed=False,complete_original_private_admission_replayed=False,
        complete_original_two_cold_join_replayed=False,original_qualification_granted=False,
        whole_original_archive_digest_verified=False,
        original_large_reports_and_maximum_output_remain_unread=True,
        original_maximum_output_bytes=16777304,original_member_bound=16777216,
        original_full_admission_remains_blocked=True,
        complete_source_inputs=[],replayed_sides=[],error=None,retention_errors=[])
    primary=None
    modules=None
    raw_store=None
    try:
        input_path=args.input.resolve(strict=True)
        need(input_path.absolute()==args.input.absolute() and root in input_path.parents,
             "fixed repository input file")
        input_raw,input_pin=regular(input_path,bound=1048576)
        need(re.fullmatch(r"[0-9a-f]{64}",args.input_sha256)
             and input_pin["sha256"]==args.input_sha256,"whole fixed replay input")
        config=decode(input_raw)
        need(config["schema"]=="heptatorch.private-allocation-finite-owner-replay-input.v1"
             and config["status"]=="HELD_UNTIL_COMPLETE_ACTUAL_SMALL_AND_RAW_MEMBER_ADMISSION"
             and same(config["function_manifest"],MANIFEST_PIN)
             and same(config["fixed_source_files"],FIXED)
             and config["original_qualification_granted"] is False,
             "closed HELD finite replay input")
        self_raw,self_pin=regular(Path(__file__).resolve(strict=True),config["program"],1048576)
        need(Path(__file__).resolve(strict=True)==safe_relative(root,config["program"]["path"]),
             "exact executing finite replay source")
        compile(self_raw,str(Path(__file__).resolve()),"exec",dont_inherit=True,optimize=0)
        modules=original_modules(root)
        report["complete_source_inputs"]=modules.complete_sources
        report["complete_original_body_admission"]=modules.source_receipts
        report["program"]=self_pin
        report["fixed_input"]=input_pin
        need(same(config["discovery_input"],decode(modules.bodies["discovery_input"]))
             and same(config["native_limits"],modules.original_input["limits"]),
             "entire unchanged original recovery and native bounds")
        modules.discovery.validate_discovery_config(config["discovery_input"])
        modules.reader.admit_original(config["discovery_input"])
        need(not hasattr(modules.W,"Session") and not hasattr(modules.D,"Probe")
             and not hasattr(modules.D,"original_limits") and not hasattr(modules.D,"main"),
             "no original process-launching entry point loaded")
        if args.source_only:
            need(args.discovery_root is None and args.raw_closure_root is None
                 and ADMITTED_DISCOVERY_REPORTS is None and ADMITTED_RAW_CLOSURE_REPORT is None
                 and config["admitted_discovery_reports"] is None
                 and config["admitted_raw_closure_report"] is None,
                 "SOURCE-only HELD construction has no original artifact data or admission")
            try:
                admitted_discovery(output,config,modules)
            except ValueError as error:
                need(str(error)=="HELD: no fixed actual complete discovery/raw-closure admission",
                     "actual production entry refuses before reading any unbound report")
            else:
                raise AssertionError("HELD production entry accepted")
            report.update(status="PASS_ORIGINAL_FINITE_REPLAY_SOURCE_ONLY_HELD",
                actual_finite_setup_or_triple_replay=False,actual_held_entry_refusal=True,
                whole_original_definition_count=23,whole_original_constant_count=16,
                whole_original_module_count=2,
                compiled_fixed_python_count=sum(p["path"].endswith(".py") for p in FIXED.values())+1)
        else:
            need(args.discovery_root is not None and args.raw_closure_root is not None,
                 "both complete fixed original discovery and raw closure directories required")
            discovery_root=args.discovery_root.resolve(strict=True)
            closure_root=args.raw_closure_root.resolve(strict=True)
            reports,replayed_discovery=admitted_discovery(discovery_root,config,modules)
            reader_report=reports["reader"]["value"]
            recovery=discovery_root/"recovery"
            planned,sessions,private=required_raw_members(recovery,reader_report)
            report["complete_derived_original_raw_member_plan"]=planned
            save(output/"complete-required-original-raw-members.json",encode(planned))
            raw_store=RawStore(closure_root,config,reader_report,planned)
            build_raw,build_member=small_member(recovery,reader_report,"private-capacity-build")
            build=decode(build_raw)
            need(build["schema"]=="heptatorch.f64.nested-sub.private-output.actual-build.v1"
                 and build["status"]=="PASS_NEW_SOURCE_PRIVATE_CAPACITY_AND_PROJECT_RELINK"
                 and build["error"] is None and build["actual_Torch"] is False
                 and build["actual_allocation3_qualified"] is False
                 and build["maximum_complete_output_bytes"]==16777304
                 and build["project_relink"]["actual_relocations"]==31789
                 and build["project_relink"]["project_entry_executed"] is False
                 and build["project_relink"]["actual_allocation3_qualified"] is False,
                 "whole original small build record supplies historical image identities only")
            report["original_small_build_report"]=dict(identity=identity(build_raw),
                original_member=build_member["archive_path"],
                complete_original_build_and_capacity_admission_replayed=False)
            report["complete_preceding_discovery_verification"]=replayed_discovery
            for side in ("a","b"):
                value=replay_side(side,output/side,recovery,reader_report,sessions[side],private[side],
                                  raw_store,modules,build)
                report["replayed_sides"].append(value)
                save(output/(side+"-complete-finite-replay.json"),encode(value))
            report["complete_original_raw_closure"]=raw_store.finish()
            need([row["side"] for row in report["replayed_sides"]]==["a","b"]
                 and all(len(row["complete_confirming_records"])==6 for row in report["replayed_sides"]),
                 "both complete original finite setup and six-record triple replays")
            report.update(status="PASS_READ_ONLY_ORIGINAL_FINITE_SETUP_AND_ALLOCATION_TRIPLES_ONLY",
                          actual_finite_setup_or_triple_replay=True,
                          complete_replayed_original_sides=2,
                          complete_replayed_original_confirming_records=12,
                          no_original_child_or_outer_report_fabricated=True)
    except BaseException as error:
        primary=error
        report["error"]=traceback.format_exc()
    finally:
        try:
            if modules is not None:
                for role,pin in FIXED.items():
                    body,unused=regular(safe_relative(root,pin["path"]),pin,1048576)
                    need(body==modules.bodies[role],"complete source unchanged after replay")
                report["all_complete_source_inputs_unchanged"]=True
            if raw_store is not None:
                for item in raw_store.members.values():
                    body,unused=regular(item["path"],item["pin"])
                    need(body==item["raw"],"complete raw input unchanged after replay or failure")
                report["all_bound_original_raw_files_unchanged"]=True
        except BaseException as error:
            report["retention_errors"].append(traceback.format_exc())
            if primary is None:
                primary=error
            report["status"]="FAIL_ORIGINAL_FINITE_REPLAY_UNCLOSED"
        report["primary_present"]=primary is not None
        raw=encode(report)
        save(output/"finite-replay-report.json",raw)
        emit(output/"finite-replay-report.json")
    if primary is not None:
        raise primary

if __name__=="__main__":
    main()
