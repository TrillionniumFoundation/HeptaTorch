#!/usr/bin/env python3
"""Independent, read-only six-dtype select_scatter SOURCE/cold evidence review.

Only the frozen composer, read-only partition function and artifacts43.bind reader execute.
No compiler, linker, runtime, Torch, subprocess, network, or original job is run.
"""
import argparse
import ast
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import types

ANCHORS = {
    "source-master.json": (23916, "4b1a53c84e6e7397dbb76a3d1533601e42efb8e32169097ef21d090d76142a95", "fd5584a135b433f59353d32a1664b72d96b4e76f"),
    "source-review.json": (1114348, "1b605528e41062ac8222d366097b9ef208b6827c034ea10db425b20d0b6b23a2", "3a763a14ab7dd7f9e42830e59a685fa9e3b8cba5"),
    "cold-master.json": (46673, "8c41ec28155a24b07610f72558d1a139225f811a17fd1f856f625e5ab85d388a", "15fa62929cba12db1d0fc5143ccac8ad6ae1c853"),
    "cold-review.json": (450085, "1c249e4602b4b46486fe4b1057eb8a9ff9034e5d555dea9e5802125525219cfd", "a7616113b7895bf3ac02dc60eb12c4cdab0a98a0"),
}
PARENT = dict(bytes=7420722, sha256="741f0cba373884735f6324eac63e0288c57783d8df207b858312662baf735d5b", git_blob_sha1="17a1ae4f7099c4878c27105e604e8715aa3c6bff")
CANDIDATE = dict(bytes=7420955, sha256="a3db78b30af433974d357309e38810144ea5c16c607f892eff353436f8073df0", git_blob_sha1="806a554770ce3d90a588411eabe1efc9856610fc")
ELF = dict(bytes=9043968, sha256="75cfdf30f245e32f7883f95d1b59597b16bf1345e4f3f81b319c60f75943f492", git_blob_sha1="3d97239aa99c6fb44629511d644c3efa7eebd18f")
PREFIX = "select_scatter60006_sixdtype_v2"
ORIGINAL_ROOT = Path("/tmp/heptatorch_select_scatter60006_sixdtype_v2")
READS = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())

def subset(value):
    return {k: value[k] for k in ("bytes", "sha256", "git_blob_sha1")}

def sig(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link file: "+str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        need(sig(os.fstat(fd)) == sig(before), "open identity: "+str(path))
        chunks = []
        while True:
            chunk = os.read(fd, 1 << 20)
            if not chunk:
                break
            chunks.append(chunk)
        raw = b"".join(chunks)
        need(sig(os.fstat(fd)) == sig(before), "fd stable: "+str(path))
    finally:
        os.close(fd)
    need(sig(path.lstat()) == sig(before) and len(raw) == before.st_size, "whole stable EOF: "+str(path))
    row = dict(identity=pin(raw), physical=list(sig(before)))
    if str(path) in READS:
        need(READS[str(path)] == row, "repeated whole read unchanged: "+str(path))
    else:
        READS[str(path)] = row
    return raw

def exact(path, expected):
    raw = read(path)
    need(pin(raw) == subset(expected), "whole bytes/SHA/Git: "+str(path))
    return raw

def dump(path, obj):
    raw = (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "new report whole readback")
    return pin(raw)

def normalized(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and str(p) == name and ".." not in p.parts, "normalized archive/source path")
    return p

def split_functions(raw):
    text = raw.decode("utf-8")
    matches = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", text, re.M))
    need(matches, "complete HIA functions")
    order = [m.group(1) for m in matches]
    need(len(order) == len(set(order)), "unique complete HIA functions")
    bodies = {m.group(1): text[m.start():matches[i+1].start() if i+1 < len(matches) else len(text)]
              for i, m in enumerate(matches)}
    return text[:matches[0].start()], order, bodies

def import_text(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def inverse(before, after, edits, expected_count, label):
    need(len(edits) == expected_count, label+" exact edit count")
    forward = before
    stages = []
    for i, edit in enumerate(edits):
        a, b = edit["before"], edit["after"]
        n = edit.get("count", 1)
        need(a != b and forward.count(a) == n, label+" forward occurrence "+str(i))
        start = pin(forward.encode())
        forward = forward.replace(a, b)
        stages.append(dict(index=i, label=edit.get("label"), count=n, before=start, after=pin(forward.encode())))
    need(forward == after, label+" entire forward image")
    backward = after
    for i, edit in reversed(list(enumerate(edits))):
        a, b = edit["before"], edit["after"]
        n = edit.get("count", 1)
        need(backward.count(b) == n, label+" reverse occurrence "+str(i))
        backward = backward.replace(b, a)
    need(backward == before, label+" entire original inverse")
    return dict(edits=expected_count, before=pin(before.encode()), after=pin(after.encode()), stages=stages,
                whole_forward_equal=True, whole_reverse_equal=True)

def inverse_module(row, expected_count, label):
    before, after = row["before"], row["after"]
    need(pin(before.encode()) == subset(row["before_pin"]) and pin(after.encode()) == subset(row["after_pin"]),
         label+" whole endpoint identity")
    return inverse(before, after, row["edits"], expected_count, label)

def terminal(receipt, stdout, stderr, label):
    need(receipt.get("started") is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True,
         label+" actual success and dual EOF")
    need(not any(receipt.get(k) for k in ("forced_cleanup", "timed_out", "execution_error",
                                        "cleanup_errors", "running_descendants_after_cleanup")),
         label+" no incomplete cleanup")
    for name, raw in (("stdout", stdout), ("stderr", stderr)):
        need(len(raw) == receipt[name+"_bytes"] and pin(raw)["sha256"] == receipt[name+"_sha256"],
             label+" original complete "+name)
    need(stderr == b"", label+" empty stderr")
    return dict(receipt=receipt, stdout=pin(stdout), stderr=pin(stderr))

def archive(root, path, expected, manifest, expected_files, expected_bytes, label):
    raw = exact(path, expected)
    members = manifest["members"]
    need(len(members) == expected_files and sum(x["bytes"] for x in members.values()) == expected_bytes,
         label+" entire frozen member population")
    seen = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as tf:
        for member in tf:
            normalized(member.name)
            need(member.isfile() and not member.issym() and not member.islnk()
                 and member.name in members and member.name not in seen, label+" exact regular member")
            want = members[member.name]
            need(member.size == want["bytes"] and member.mode == want["mode"], label+" member size/mode")
            stream = tf.extractfile(member)
            body = stream.read(member.size+1)
            need(len(body) == member.size and stream.read(1) == b"", label+" member full EOF")
            need(pin(body) == subset(want), label+" member full three-field identity")
            local = root/member.name
            need(read(local) == body, label+" complete archived/original bytes equal")
            need(stat.S_IMODE(local.lstat().st_mode) == want["mode"], label+" current original mode")
            seen[member.name] = dict(identity=pin(body), mode=member.mode)
    need(set(seen) == set(members), label+" no omitted or added member")
    return dict(archive=pin(raw), member_count=len(seen), member_bytes=sum(x["identity"]["bytes"] for x in seen.values()),
                complete_member_identity_map=seen, original_bytes_and_modes_equal=True,
                historical_physical_metadata_manifest=pin((json.dumps(manifest, sort_keys=True, indent=2)+"\n").encode()),
                historical_metadata_not_reassigned=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--original-root", type=Path, required=True)
    ap.add_argument("--inputs", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled read-only review")
    root = args.original_root.resolve(strict=True)
    inputs = args.inputs.resolve(strict=True)
    out = args.output.resolve()
    need(root == ORIGINAL_ROOT and not out.exists() and root not in out.parents, "independent fresh review output")
    out.mkdir(parents=True)
    docs = {}
    for name, (length, sha, git) in ANCHORS.items():
        raw = exact(inputs/name, dict(bytes=length, sha256=sha, git_blob_sha1=git))
        docs[name] = json.loads(raw)
    sm, sr, cm, cr = (docs[n] for n in ANCHORS)
    bound_embedded = {}
    for group, files in (("source", sr["files"]), ("cold", cr["all_files"])):
        for name, row in files.items():
            normalized(name)
            body = row["text"].encode("utf-8")
            need(pin(body) == subset(row), "original complete review embedded body: "+name)
            actual_name = "sealed-cold-v1/recovery-note.json" if name == "recovery-note.json" else name
            need(exact(root/actual_name, row) == body, "local exact complete embedded body: "+name)
            bound_embedded[group+"/"+name] = pin(body)
            if name.endswith(".py"):
                ast.parse(body, filename=name)
    parent = exact(root/"inputs/aggregate2387-f32.hepta", PARENT)
    candidate = exact(root/"generated-v1/aggregate.hepta", CANDIDATE)
    composer_raw = read(root/"compose.py")
    composer = import_text(composer_raw, root/"compose.py", "independent_frozen_scatter_composer")
    generated, authored, whole, report = composer.compose(parent)
    generated_bodies = {
        "aggregate.hepta": generated.encode(),
        "whole-inverse.json": (json.dumps(whole, sort_keys=True, indent=2)+"\n").encode(),
        "source-report.json": (json.dumps(report, sort_keys=True, indent=2)+"\n").encode(),
        **{"authored/"+name+".hepta": body.encode() for name, body in authored.items()},
    }
    need(len(generated_bodies) == 5 and generated_bodies["aggregate.hepta"] == candidate,
         "independent full composer regeneration exact806a")
    for name, raw in generated_bodies.items():
        need(read(root/"generated-v1"/name) == raw, "entire generated output equal: "+name)
    h0, order0, bodies0 = split_functions(parent)
    h1, order1, bodies1 = split_functions(candidate)
    changed = [n for n in order0 if bodies0[n] != bodies1[n]]
    expected_changed = ["rankn_select_scatter60006_base_admit", "rankn_select_scatter60006_tensor"]
    need(h0 == h1 and order0 == order1 and len(order1) == 2387 and changed == expected_changed,
         "exact two whole existing functions / every order and header")
    need(all(bodies0[n].splitlines()[0] == bodies1[n].splitlines()[0] for n in order0),
         "all2387 exact ABI declaration lines")
    unchanged = {n:pin(bodies1[n].encode()) for n in order1 if n not in changed}
    need(len(unchanged) == 2385 and unchanged == whole["unchanged_full_body_pins"], "all2385 complete parent bodies")
    need(whole["parent_header"] == h0 and whole["parent_order"] == order0 and whole["added_functions"] == [],
         "original complete source structure")
    restored = dict(bodies1)
    for row in whole["replacements"]:
        need(row["name"] in changed and row["before"] == bodies0[row["name"]]
             and row["after"] == bodies1[row["name"]], "entire named replacement inverse")
        restored[row["name"]] = row["before"]
    need((h1+"".join(restored[n] for n in order1)).encode() == parent, "entire parent byte inverse")
    for n in ("command", "rankn_select_scatter60006_previous_command"):
        need(bodies0[n] == bodies1[n], "complete dispatcher conserved: "+n)
    calls = lambda text: set(re.findall(r'\"function\":\"([A-Za-z_][A-Za-z0-9_]*)\"', text))
    need(calls(candidate.decode())-set(bodies1) == calls(parent.decode())-set(bodies0), "all external calls conserved")
    block_parameters = [0 if not x else len(x.split(",")) for x in re.findall(r"^block \w+\(([^\n]*)\)$", candidate.decode(), re.M)]
    need(max(block_parameters) <= 16, "entire candidate original16-parameter bound")
    dependency = json.loads(read(root/"review/dependency-audit.json"))
    need(len(dependency["complete_dependencies"]) == 24, "all24 frozen callee bodies")
    for name, row in dependency["complete_dependencies"].items():
        need(row["text"] == bodies0[name] == bodies1[name] and pin(row["text"].encode()) == subset(row),
             "complete original dependency identity: "+name)
    need(dependency["command"]["text"] == bodies0["command"] == bodies1["command"], "complete audited dispatch")
    gi = json.loads(read(root/"review/generator-whole-inverse.json"))
    inverses = {}
    for label, before_key, after_key, edits_key, count, old_path, new_path in (
        ("composer", "original_composer", "new_composer", "composer_edits", 6, "inputs/compose-f32.py", "compose.py"),
        ("source_gate", "original_source_gate", "new_source_gate", "source_gate_edits", 9, "inputs/source-gate-f32.py", "source_gate.py"),
    ):
        a, b = gi[before_key], gi[after_key]
        need(exact(root/old_path, a) == a["text"].encode() and exact(root/new_path, b) == b["text"].encode(),
             label+" original full endpoint bodies")
        inverses[label] = inverse(a["text"], b["text"], gi[edits_key], count, label)
    ci = json.loads(read(root/"cold-v1/whole-inverse.json"))
    for label, count, path in (("build", 19, "cold-v1/build.py"), ("reader", 3, "cold-v1/artifacts43.py")):
        inverses["cold_"+label] = inverse_module(ci[label], count, "cold_"+label)
        need(ci[label]["after"].encode() == read(root/path), "cold exact module endpoint")
    oi = json.loads(read(root/"cold-v1/run-whole-inverse.json"))
    inverses["cold_outer"] = inverse_module(oi, 5, "cold_outer")
    need(oi["after"].encode() == read(root/"cold-v1/run_once.py"), "outer exact source endpoint")
    source_lock = json.loads(read(root/"source-lock.json"))
    cold_lock = json.loads(read(root/"cold-v1/lock.json"))
    need(len(source_lock["files"]) == len(cold_lock["files"]) == 17, "entire17+17 frozen source locks")
    for lock in (source_lock, cold_lock):
        for name, identity in lock["files"].items():
            normalized(name)
            exact(root/name, identity)
    sa = sm["source_archive"]
    source_carrier = exact(root/"sealed-source-v1/archive-base64.txt", sa["carrier"])
    need(base64.b64decode(source_carrier, validate=True) == exact(root/"sealed-source-v1/source-complete.tar.xz", sa["archive"]),
         "complete source base64 Git carrier restores exact archive")
    source_manifest_raw = exact(root/"sealed-source-v1/source-manifest.json", sa["manifest"])
    source_manifest = json.loads(source_manifest_raw)
    source_archive = archive(root, root/"sealed-source-v1/source-complete.tar.xz", sa["archive"],
                             source_manifest, 50, 15262006, "SOURCE")
    ca = cm["archive"]
    assembled = bytearray()
    carrier_pins = []
    need(len(ca["parts"]) == len(ca["carriers"]) == 16, "complete16 cold carrier population")
    for i, row in enumerate(ca["parts"]):
        need(row["index"] == i and row["offset"] == len(assembled), "ordered contiguous cold part")
        raw = exact(root/"sealed-cold-v1/transport"/row["name"], row["text"])
        binary = base64.b64decode(raw, validate=True)
        need(pin(binary) == subset(row["raw"]) and row["end"] == len(assembled)+len(binary),
             "complete cold raw fragment")
        carrier = ca["carriers"][i]
        need(all(carrier[k] == row[k] for k in row) and carrier["actual_created"] and carrier["whole_fetch_equal"],
             "exact durable part declaration")
        assembled.extend(binary)
        carrier_pins.append(dict(index=i, text=pin(raw), raw=pin(binary), offset=row["offset"], end=row["end"]))
    need(bytes(assembled) == exact(root/"sealed-cold-v1/complete-cold.tar.xz", ca["archive"]),
         "all16 carriers restore full original cold archive")
    cold_manifest_raw = exact(root/"sealed-cold-v1/manifest.json", ca["manifest"])
    cold_manifest = json.loads(cold_manifest_raw)
    cold_archive = archive(root, root/"sealed-cold-v1/complete-cold.tar.xz", ca["archive"],
                           cold_manifest, 279, 96045792, "COLD")
    source = json.loads(read(root/"source-v1/report.json"))
    need(source["status"] == "PASS_SOURCE_ONLY" and source["candidate"] == CANDIDATE
         and source["unchanged_full_bodies"] == 2385 and source["composer_inverse"], "original SOURCE exact success")
    need(not source["native_executed"] and not source["compiler_executed"] and not source["Torch_executed"],
         "SOURCE attribution boundary")
    need(set(source["inputs"]) == set(source_lock["files"])|{"source-lock.json"} and len(source["inputs"]) == 18,
         "complete original SOURCE18 input set")
    for name, row in source["inputs"].items():
        exact(root/name, row)
    need(len(source["outputs"]) == 49 and set(source_manifest["members"]) ==
         {"source-v1/report.json"}|{"source-v1/"+n for n in source["outputs"]}, "exact50 SOURCE complete archive")
    for name, row in source["outputs"].items():
        exact(root/"source-v1"/name, row)
    partition = json.loads(read(root/"source-v1/partition/partition.json"))
    need(partition == source["partition"], "whole actual parser report")
    need([partition[k] for k in ("functions","blocks","instructions","units_planned","complete_core_bodies_matched")]
         == [2387,25302,103094,43,2387], "original Python parser actual counts")
    manifest = json.loads(read(root/"source-v1/partition/manifest.json"))
    expected_units = ["rng03", *(PREFIX+"_%02d"%i for i in range(41)), "owners"]
    need([x["name"] for x in manifest["units"]] == expected_units, "actual43 partition unit order")
    # The frozen partitioner emits external ABI declarations before full function bodies.
    # Reproduce every complete unit first; then distinguish those declarations from definitions.
    partitioner_path = root/"repository/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"
    partitioner = import_text(read(partitioner_path), partitioner_path, "original_readonly_partition_reproducer")
    tools_base = partitioner_path.parent
    regenerated_units = partitioner.partition(candidate, read(tools_base/"rng03.hepta"),
                                               read(tools_base/"owners.hepta"), PREFIX)
    need([name for name, _ in regenerated_units] == expected_units, "original whole43 unit regeneration order")
    regenerated_by_name = dict(regenerated_units)
    need(len(regenerated_by_name) == 43, "exact43 regenerated units")
    all_partition_functions = {}
    external_declarations = 0
    for row in manifest["units"]:
        raw = read(root/"source-v1/partition"/row["path"])
        need(pin(raw)["sha256"] == row["sha256"] and raw == regenerated_by_name[row["name"]],
             "full original unit bytes, including all ABI declarations")
        if row["name"].startswith(PREFIX+"_"):
            _, _, fs = split_functions(raw)
            for name, body in fs.items():
                if body.splitlines()[0].endswith(" external()"):
                    need(len(body.splitlines()) == 1 and body.endswith("\n"),
                         "exact external declaration, already checked in complete original unit")
                    external_declarations += 1
                    continue
                need(name not in all_partition_functions and name in bodies1 and body == bodies1[name],
                     "each complete HIA body in exactly one actual unit")
                all_partition_functions[name] = pin(body.encode())
    need(set(all_partition_functions) == set(bodies1), "all2387 actual complete core bodies")
    source_receipt = json.loads(read(root/"source-v1/process/runner.json"))
    need(source_receipt == source["original_process"], "whole SOURCE supervisor")
    original_source_process = terminal(source_receipt, read(root/"source-v1/process/runner.stdout"),
                                      read(root/"source-v1/process/runner.stderr"), "SOURCE partition")
    cold = json.loads(exact(root/"own-cold-v1/report.json", cm["original_report"]))
    build = json.loads(exact(root/"own-cold-v1/native/build.json", cm["native_build_report"]))
    need(cold["status"] == "PASS_OWN_SELECT_SCATTER60006_SIXDTYPE_COLD_ONLY" and cold["source"] == CANDIDATE
         and cold["native"] == ELF and cold["all_inputs_unchanged"], "whole original own-cold result")
    need(cold["actual_SOURCE"] == pin(read(root/"source-v1/report.json")) and cold["build_report"] == pin(read(root/"own-cold-v1/native/build.json")),
         "exact report graph")
    need(not any(cold[k] for k in ("result_executable_executed","torch_executed","runtime_qualified",
                                   "qualification_transferred","prior_candidate_qualification_inherited")),
         "cold is not runtime/official qualification")
    need(cold["compiler_executed"] and cold["linker_executed"] and cold["source_units"] == 43
         and cold["tool_processes"] == 44 and cold["complete_artifacts"] == 135, "cold exact43/44/135")
    need(len(cold["inputs"]) == 78 and len(build["inputs"]) == 51, "all78 source and51 portable inputs")
    for old_path, expected in cold["inputs"].items():
        relative = Path(old_path).relative_to(ORIGINAL_ROOT)
        exact(root/relative, expected)
        need(read(root/"own-cold-v1/complete-inputs"/relative) == read(root/relative), "whole frozen cold input copy")
    for old_path, expected in build["inputs"].items():
        relative = Path(old_path).relative_to(ORIGINAL_ROOT)
        got = pin(read(root/relative))
        need({k:got[k] for k in expected} == expected, "whole original portable input")
    need([build[k] for k in ("functions","blocks","instructions","units_planned","complete_core_bodies_matched")]
         == [2387,25302,103094,43,2387] and len(build["processes"]) == 44, "whole original build counts")
    need(build["limits"]["parameters"] == 16 and build["limits"]["results"] == 3
         and build["limits"]["image_bytes"] == 16777216 and build["limits"]["link_bytes"] == 33554432,
         "unchanged original tool resource limits")
    need(cold["capacity_free_bytes"] >= 512*1024**2 and build["linker_image16_derivation"]["complete_original_source_inverse"],
         "original capacity and fixed image16 derivation")
    reader = import_text(read(root/"cold-v1/artifacts43.py"), root/"cold-v1/artifacts43.py", "frozen_original_artifacts43")
    reader_proof = reader.proof(root/"repository")
    need(reader_proof == cold["artifact_reader_proof"], "whole original artifacts43 derivation proof")
    rebound = reader.bind(root/"own-cold-v1/native", 2387, PREFIX, root/"repository")
    need(rebound == cold["actual_artifact_binding"] and rebound["units"] == 43
         and len(rebound["artifacts"]) == 135, "unchanged full original135/44 reader result")
    artifact_replay_pin = dump(out/"original-artifacts43-bind.json", rebound)
    reader_path, derived_reader, _ = reader.derive(root/"repository")
    original_reader = read(reader_path)
    need(len(reader.EDITS) == 7, "exact7 original36-to43 reader adaptations")
    original_reader_inverse = inverse(original_reader.decode(), derived_reader.decode(),
        [dict(before=a.decode(),after=b.decode(),count=n) for a,b,n in reader.EDITS], 7, "original36to43_reader")
    original_cold_processes = []
    need([p["name"] for p in cold["processes"]] == ["partition","native"], "two original wrapper child identities")
    for row in cold["processes"]:
        relative = Path(row["directory"]).relative_to(ORIGINAL_ROOT)
        receipt = json.loads(read(root/relative/"runner.json"))
        need(receipt == row["receipt"], "exact original child supervisor")
        original_cold_processes.append(terminal(receipt, read(root/relative/"runner.stdout"),
                                                read(root/relative/"runner.stderr"), row["name"]))
    outer = json.loads(exact(root/"cold-supervision-v1/runner.json", cm["original_supervisor"]))
    need(outer == cold_manifest["original_supervisor"], "exact original cold program supervisor")
    original_cold_program = terminal(outer, exact(root/"cold-supervision-v1/runner.stdout", cm["original_stdout"]),
                                     exact(root/"cold-supervision-v1/runner.stderr", cm["original_stderr"]), "cold program")
    need(exact(root/"own-cold-v1/native/heptatorch", ELF).startswith(b"\x7fELF"), "entire own original ELF")
    # Recheck every complete read. No historical inode/timestamp is rewritten or synthesized.
    initial_ledger = dict(READS)
    for path, before in initial_ledger.items():
        read(path)
        need(READS[path] == before, "all original sources/artifacts stable at review end")
    read_ledger_pin = dump(out/"complete-read-ledger.json", READS)
    result = dict(
        schema="heptatorch.runtime-independent-select-scatter60006-sixdtype-source-cold-peer.v1",
        status="PASS_READ_ONLY_SOURCE_AND_ORIGINAL_COLD_REVIEW", argv=sys.argv, orig_argv=sys.orig_argv,
        input_documents={n:dict(bytes=v[0],sha256=v[1],git_blob_sha1=v[2]) for n,v in ANCHORS.items()},
        embedded_full_texts=len(bound_embedded), embedded_pins=bound_embedded,
        parent=PARENT,candidate=CANDIDATE,independent_full_regeneration=True,
        regenerated_outputs={n:pin(b) for n,b in generated_bodies.items()},
        functions=2387, unchanged_complete_bodies=2385, changed_functions=changed,
        all2387_abi_declarations_equal=True, whole_header_order_and_dispatch_equal=True,
        complete_parent_restored=True, maximum_block_parameters=max(block_parameters),
        independent43_unit_regeneration={n:pin(b) for n,b in regenerated_units},
        original_external_declarations=external_declarations,
        original24_complete_dependencies={n:subset(r) for n,r in dependency["complete_dependencies"].items()},
        whole_module_inverses=inverses, original36to43_reader_inverse=original_reader_inverse,
        source_archive=source_archive,cold_archive=cold_archive,cold_archive_carriers=carrier_pins,
        historical_source_manifest=pin(source_manifest_raw),historical_cold_manifest=pin(cold_manifest_raw),
        historical_metadata_preserved_verbatim=True, historical_inodes_not_claimed_as_restored=True,
        actual_original_source_counts=dict(functions=2387,blocks=25302,instructions=103094,units=43),
        complete_original_SOURCE_inputs=18,complete_original_SOURCE_outputs=49,
        complete_original_cold_inputs=78,complete_original_portable_inputs=51,
        original_source_process=original_source_process,original_cold_processes=original_cold_processes,
        original_cold_program=original_cold_program,original_artifact_reader_result=artifact_replay_pin,
        original44_tool_processes=build["processes"], original_ELF=ELF,original_artifacts=135,
        complete_reads=len(READS),complete_read_ledger=read_ledger_pin, all_reads_rechecked=True,
        this_review_executed_compiler=False,this_review_executed_linker=False,
        this_review_executed_runtime=False,this_review_executed_Torch=False,
        old_jobs_replayed=False,original_scope_tree_written=False,
        boundary=dict(
            original_outer_first_sdk=None,original_outer_terminal_sdk=None,
            observed_outer_session=4753,observed_first_chunk="e05257",observed_terminal_chunk="ecb491",
            original_outer_loss="Raw outer FIRST/terminal SDK were not persisted before the original runtime reset.",
            original_program_supervisor_and_both_streams="Entire original bodies independently verified; not a substitute for missing outer SDK.",
            official_Bool_02_ff="OPEN",official_NaN_raw_bits="OPEN",official_Version="OPEN",official_is_view="OPEN",
            no_official_or_numeric_qualification_granted=True))
    result_pin = dump(out/"result.json", result)
    print(json.dumps(dict(status=result["status"],result=result_pin,candidate=CANDIDATE,
                          source_members=50,cold_members=279,artifacts=135,tool_processes=44,
                          parent_unchanged_bodies=2385,read_only=True),sort_keys=True))

if __name__ == "__main__":
    main()

