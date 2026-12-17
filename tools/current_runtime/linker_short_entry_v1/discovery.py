#!/usr/bin/env python3
"""Read two complete dedicated-linker discovery builds; never execute either candidate."""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import traceback
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UPSTREAM = "f33d8da316de8fdf27b504371f1a5310997ff548"
SOURCE = dict(bytes=308943,sha256="7557190f9a29646f91b031a862cfaaf65b746748b142d296020ba6c33875d617")
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
BOOT_LINKER = "fa3065b5dc42bfe09fd29cf773c5adc5a9296c125a6a161daecf2fa885ea160b"
OLD_LINKERS = ("8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
               "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
STAGES = ("compile-bootstrap","link-bootstrap","compile-entropy","link-entropy")
TOOLCHAIN_STAGES = ("seed","capacity-source","capacity-packer","capacity-native","capacity-controls",
    "module-compiler-source","module-linker-source","modules-native","owned-native","sessions-native",
    "stack-native","entropy-native")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, len(raw) + 1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError("whole original report zlib EOF")
    restored += decoder.flush()
    if restored != raw:
        raise ValueError("whole original report roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        chunk_text_sha256=identity(encoded[offset:offset + 16384].encode("ascii"))["sha256"],
        complete_zlib_EOF_and_byte_roundtrip=True,
        encoded=encoded[offset:offset + 16384])
        for index, offset in enumerate(range(0, len(encoded), 16384))]


def unique(pairs):
    value = {}
    for key,item in pairs:
        need(key not in value,"duplicate complete JSON field")
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def physical(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and path.absolute()==path.resolve(strict=True),
         "canonical ordinary whole input: "+str(path))
    return {key:str(getattr(st,key)) for key in FIELDS}


def raw_read(path):
    path = Path(path).absolute()
    before = physical(path)
    raw = path.read_bytes()
    need(physical(path)==before and len(raw)==int(before["st_size"]),
         "complete original EOF and unchanged physical input: "+str(path))
    return raw,before


def fresh(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole exclusive evidence write")
    need(raw_read(path)[0]==raw,"whole evidence byte readback")


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")


class Inputs:
    def __init__(self, snapshots):
        self.snapshots = snapshots
        self.snapshots.mkdir(parents=True,exist_ok=False)
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        raw,before = raw_read(path)
        fact = identity(raw)
        if expected is not None:
            need(type(expected) is dict and set(expected)=={"bytes","sha256"}
                 and type(expected["bytes"]) is int and fact==expected,
                 "entire expected original byte identity: "+str(path))
        row = dict(identity=fact,physical=before,mode=stat.S_IMODE(int(before["st_mode"])),
                   snapshot="discovery-input-snapshots/"+fact["sha256"]+".bin")
        need(str(path) not in self.rows or self.rows[str(path)]==row,
             "whole repeatedly read input is unchanged")
        destination = self.snapshots/(fact["sha256"]+".bin")
        if destination.exists():
            need(raw_read(destination)[0]==raw and stat.S_IMODE(destination.lstat().st_mode)==0o400,
                 "complete identical deduplicated readonly input snapshot")
        else:
            fresh(destination,raw)
            destination.chmod(0o400)
        self.rows[str(path)] = row
        return raw

    def json(self, path):
        return parse(self.read(path))

    def finish(self):
        for name,row in list(self.rows.items()):
            raw,before = raw_read(Path(name))
            need(identity(raw)==row["identity"] and before==row["physical"],
                 "every entire original input unchanged after both-build readback")
            snapshot = self.snapshots/(row["identity"]["sha256"]+".bin")
            need(raw_read(snapshot)[0]==raw and stat.S_IMODE(snapshot.lstat().st_mode)==0o400,
                 "complete original input snapshot matches all bytes")
        expected = {row["identity"]["sha256"]+".bin" for row in self.rows.values()}
        need({path.name for path in self.snapshots.iterdir()}==expected,
             "all and only complete readonly snapshot files")
        return self.rows


def input_facts(value, inputs):
    need(type(value) is dict and value,"complete original producer input mapping")
    for name,fact in value.items():
        need(type(name) is str and name==str(Path(name).absolute())
             and type(fact) is dict and set(fact)=={"bytes","sha256","mode"}
             and type(fact["bytes"]) is int and fact["bytes"]>=0
             and type(fact["mode"]) is int and 0<=fact["mode"]<=0o7777,
             "original full input bytes/SHA/permission schema")
        raw = inputs.read(Path(name),{key:fact[key] for key in ("bytes","sha256")})
        need(stat.S_IMODE(int(inputs.rows[name]["physical"]["st_mode"]))==fact["mode"],
             "whole original producer input mode")
    return value


def toolchain(root, inputs):
    base = root/"toolchain"
    report = inputs.json(base/"build.json")
    expected_keys = {"schema","status","upstream_commit","upstream","inputs","processes","tools",
        "all_inputs_unchanged","host_seed_requires_Python_and_GNU_ld","native_application_built",
        "native_application_executed","runtime_qualified","full_upstream_cold_qualification",
        "historical_application_witness_compared","original_capacity_controls"}
    need(set(report)==expected_keys and report["schema"]=="heptatorch.rankn-toolchain-bootstrap.v1"
         and report["status"]=="PASS_NATIVE_TOOLCHAIN_BUILD_ONLY"
         and report["upstream_commit"]==UPSTREAM and report["upstream"]==str(ROOT/".toolchain/hepta")
         and report["all_inputs_unchanged"] is True and report["original_capacity_controls"]==16
         and report["host_seed_requires_Python_and_GNU_ld"] is True
         and report["historical_application_witness_compared"] is False
         and report["native_application_built"] is False and report["native_application_executed"] is False
         and report["runtime_qualified"] is False and report["full_upstream_cold_qualification"] is False,
         "entire original fixed bootstrap report remains build-only")
    input_facts(report["inputs"],inputs)
    need([row["label"] for row in report["processes"]]==list(TOOLCHAIN_STAGES),
         "all twelve original supervised bootstrap stages")
    for row in report["processes"]:
        label = row["label"]
        need(row["timeout_seconds"]==600 and row["both_stream_eof"] is True
             and row["timed_out"] is False and type(row["returncode"]) is int and row["returncode"]==0,
             "all original bootstrap deadlines, exits and both EOFs")
        need(inputs.json(base/"processes"/(label+".json"))==row,
             "whole original bootstrap process receipt")
        for stream in ("stdout","stderr"):
            raw = inputs.read(base/"processes"/(label+"."+stream+".bin"),
                dict(bytes=row[stream+"_bytes"],sha256=row[stream+"_sha256"]))
            if stream=="stderr":
                need(raw==b"","no suppressed bootstrap child stderr")
    expected_tools = {
        "compiler":(base/"hepta-stack-budget/native/stack-module-compiler",COMPILER),
        "linker":(base/"hepta-current-entropy/generator-session-linker",
                  "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
    need(set(report["tools"])==set(expected_tools),"both actual original fixed tools")
    for name,fact in report["tools"].items():
        path,digest = expected_tools[name]
        need(set(fact)=={"path","bytes","sha256","mode"}
             and fact["path"]==str(path) and fact["sha256"]==digest,
             "complete original fixed tool receipt and exact produced path")
        raw = inputs.read(Path(fact["path"]),{key:fact[key] for key in ("bytes","sha256")})
        need(raw.startswith(b"\x7fELF") and stat.S_IMODE(int(inputs.rows[fact["path"]]["physical"]["st_mode"]))==fact["mode"],
             "complete actual fixed tool bytes and mode")
    return report


def native_build(root, side, inputs, source_check):
    directory = root/side
    report = inputs.json(directory/"build.json")
    expected_keys = {"schema","status","inputs","processes","input_bytes","application_image_limit",
        "workspace_bytes","stack_bytes","application_executed","acceptance_qualified","full_pytorch_rewrite_complete",
        "complete_bootstrap_authoring_inverse","bootstrap_changed_functions","complete_entropy_source_inverse",
        "entropy_changes","entropy_source_sha256","bootstrap_source_sha256","application_startup_unchanged",
        "all_other_entropy_instructions_unchanged","bootstrap_filter_layout","native_sha256","native_bytes",
        "all_inputs_unchanged","candidate_executed","upstream_commit","native_identity_locked","native_lock",
        "build_derivation","complete_input_snapshots"}
    need(set(report)==expected_keys and report["schema"]=="heptatorch.linker-short-entry.build.v1"
         and report["status"]=="PASS_UNPINNED_SHORT_ENTRY_DISCOVERY_BUILD"
         and report["upstream_commit"]==UPSTREAM and report["native_identity_locked"] is False
         and report["native_lock"] is None,"complete exact unpinned dedicated-tool build report")
    for name,expected in (("input_bytes",32<<20),("application_image_limit",16<<20),
                          ("workspace_bytes",32<<20),("stack_bytes",8<<20)):
        need(type(report[name]) is int and report[name]==expected,"original dedicated tool resource bound")
    for name in ("all_inputs_unchanged","complete_bootstrap_authoring_inverse","complete_entropy_source_inverse",
                 "application_startup_unchanged","all_other_entropy_instructions_unchanged"):
        need(report[name] is True,"complete unchanged original bootstrap predicate: "+name)
    for name in ("application_executed","acceptance_qualified","full_pytorch_rewrite_complete","candidate_executed"):
        need(report[name] is False,"discovery cannot qualify or execute an application: "+name)
    need(report["bootstrap_changed_functions"]==["headers"],"only original bootstrap header replacement")
    input_facts(report["inputs"],inputs)
    need(set(report["complete_input_snapshots"])==set(report["inputs"]),
         "all original whole build input snapshots")
    expected_snapshot_names = set()
    for name,fact in report["inputs"].items():
        snapshot = report["complete_input_snapshots"][name]
        relative = "input-snapshots/"+fact["sha256"]+".bin"
        need(snapshot==dict(path=relative,**fact),"exact whole bytes/SHA/original mode snapshot receipt")
        raw = inputs.read(directory/relative,{key:fact[key] for key in ("bytes","sha256")})
        need(raw==inputs.read(Path(name)) and stat.S_IMODE((directory/relative).lstat().st_mode)==0o400,
             "whole readonly snapshot contents; stored0400 is distinct from original mode")
        expected_snapshot_names.add(fact["sha256"]+".bin")
    need({p.name for p in (directory/"input-snapshots").iterdir()}==expected_snapshot_names,
         "no extra or omitted original readonly snapshots")
    source = inputs.read(directory/"linker.hepta",SOURCE)
    need(source==inputs.read(root/"source-check/linker.hepta",SOURCE)
         and report["entropy_source_sha256"]==SOURCE["sha256"],"whole fixed dedicated HIA source")
    derived = inputs.read(directory/"derived-build.py",source_check["complete_derived_bootstrap"])
    need(derived==inputs.read(root/"source-check/derived-build.py",source_check["complete_derived_bootstrap"]),
         "entire actual bootstrap body equals independently admitted source derivation")
    derivation = inputs.json(directory/"build-derivation.json")
    source_admission = inputs.json(directory/"source-admission.json")
    need(derivation==source_check["complete_bootstrap_derivation"]==report["build_derivation"]
         and source_admission==source_check["complete_source_derivation"]
         and report["entropy_changes"]==source_admission["changes"],
         "whole actual source and bootstrap proof dictionaries equal preflight")
    bootstrap = inputs.read(directory/"bootstrap.hepta")
    need(identity(bootstrap)["sha256"]==report["bootstrap_source_sha256"],
         "complete actual bootstrap HIA source")
    compiler = root/"toolchain/hepta-stack-budget/native/stack-module-compiler"
    linker = root/"toolchain/hepta-stack-budget/native/stack-linker-linker"
    rows = report["processes"]
    need(type(rows) is list and [row["name"] for row in rows]==list(STAGES),
         "all four actual native compiler/linker processes in original order")
    outputs = {}
    process_keys = {"name","argv","tool_sha256","stdin_sha256","stdin_bytes","started","stdout_EOF","stderr_EOF",
        "timed_out","exit_code","elapsed_seconds","stdout_bytes","stdout_sha256","stderr_bytes","stderr_sha256"}
    for row in rows:
        name = row["name"]
        need(set(row)==process_keys and row["started"] is True and row["stdout_EOF"] is True
             and row["stderr_EOF"] is True and row["timed_out"] is False
             and type(row["exit_code"]) is int and row["exit_code"]==0
             and type(row["elapsed_seconds"]) in (int,float) and math.isfinite(row["elapsed_seconds"])
             and row["elapsed_seconds"]>=0,"whole original successful process and both EOFs")
        tool = compiler if name.startswith("compile-") else linker if name=="link-bootstrap" else directory/"link-bootstrap/tool"
        need(row["argv"]==[str(tool)],"exact actual native process tool path")
        tool_raw = inputs.read(tool)
        need(identity(tool_raw)["sha256"]==row["tool_sha256"],"entire actual executed native tool")
        if name.startswith("compile-"):
            need(row["tool_sha256"]==COMPILER,"original fixed compiler identity")
        elif name=="link-bootstrap":
            need(row["tool_sha256"]==BOOT_LINKER,"original fixed bootstrap-linker identity")
        stdin = inputs.read(directory/name/"input.bin",
            dict(bytes=row["stdin_bytes"],sha256=row["stdin_sha256"]))
        stdout = inputs.read(directory/name/"stdout.bin",
            dict(bytes=row["stdout_bytes"],sha256=row["stdout_sha256"]))
        stderr = inputs.read(directory/name/"stderr.bin",
            dict(bytes=row["stderr_bytes"],sha256=row["stderr_sha256"]))
        need(stdout.startswith(b"\x7fELF") and stderr==b"","entire actual produced ELF and empty child stderr")
        if name.startswith("compile-"):
            need(stdin==(bootstrap if name=="compile-bootstrap" else source),"complete actual compiler input bytes")
            product = directory/name/"object.o"
        else:
            obj = outputs["compile-bootstrap" if name=="link-bootstrap" else "compile-entropy"]
            expected = b"HIASTKL1"+struct.pack("<3Q",1,2,0)+b"f0"+struct.pack("<Q",len(obj))+obj
            need(stdin==expected,"whole original bootstrap-link request and complete object")
            product = directory/name/"tool"
        need(inputs.read(product)==stdout,"entire actual native output and saved product are identical")
        outputs[name] = stdout
    product_path = directory/"generator-session-linker-short-entry"
    product = inputs.read(product_path,dict(bytes=report["native_bytes"],sha256=report["native_sha256"]))
    need(product==outputs["link-entropy"] and stat.S_IMODE(product_path.lstat().st_mode)==0o700
         and report["native_sha256"] not in OLD_LINKERS,
         "new actual dedicated candidate, complete native bytes and original executable mode; no borrowed old tool identity")
    for name in ("bootstrap-authoring.txt","bootstrap-prefix.bin","bootstrap-startup-authoring.txt"):
        inputs.read(directory/name)
    return dict(report=report,source_admission=source_admission,bootstrap_derivation=derivation,
                product_path=str(product_path),product=identity(product)),product


def read_pair(args):
    root = args.root.resolve(strict=True)
    output = args.output.absolute()
    need(output.parent==root/"evidence" and not output.exists() and not output.is_symlink(),
         "fresh discovery report in this original evidence root")
    inputs = Inputs(root/"discovery-input-snapshots")
    report = dict(schema="heptatorch.linker-short-entry.double-cold-discovery.v1",
        status="FAIL_TWO_COMPLETE_SHORT_ENTRY_DISCOVERY_BUILDS",
        root=str(root),native_executed_by_reader=False,Torch_executed=False,
        application_qualified=False,full_pytorch_rewrite_complete=False,
        native_identity_locked=False,old_native_identity_borrowed=False,public_qualification="HOLD")
    try:
        inputs.read(Path(__file__))
        workflow_ledger = inputs.json(ROOT/".github/workflows/hia-linker-short-entry-discovery-edits.json")
        fixed_source = inputs.json(root/"evidence/fixed-source-admission.json")
        pins = workflow_ledger["current_literal_pins"]
        need(fixed_source["schema"]=="heptatorch.linker-short-entry.discovery-fixed-source-admission.v1"
             and fixed_source["status"]=="PASS_COMPLETE_DISCOVERY_WORKFLOW_SOURCES_AND_WHOLE_INVERSES"
             and type(fixed_source["complete_literal_pins"]) is int
             and fixed_source["complete_literal_pins"]==len(pins)
             and set(fixed_source["complete_inputs"])==set(pins)
             and fixed_source["native_executed"] is False and fixed_source["application_qualified"] is False,
             "the entire original physical fixed-source census, including all bootstrap package inputs")
        for name,fact in pins.items():
            relative = PurePosixPath(name)
            need(str(relative)==name and not relative.is_absolute() and ".." not in relative.parts,
                 "exact canonical fixed source path")
            row = fixed_source["complete_inputs"][name]
            need(set(row)=={"identity","physical","mode","snapshot"} and row["identity"]==fact
                 and set(row["physical"])==set(FIELDS)
                 and row["snapshot"]=="evidence/fixed-sources/"+name,
                 "whole initial source-admission input and exact snapshot")
            raw = inputs.read(ROOT/relative,fact)
            need(inputs.rows[str(ROOT/relative)]["physical"]==row["physical"]
                 and type(row["mode"]) is int
                 and row["mode"]==stat.S_IMODE(int(row["physical"]["st_mode"]))
                 and inputs.read(root/row["snapshot"],fact)==raw
                 and stat.S_IMODE((root/row["snapshot"]).lstat().st_mode)==0o400,
                 "every fixed source and readonly snapshot remains physically and bytewise complete")
        source_check = inputs.json(root/"source-check/source-check.json")
        need(source_check["schema"]=="heptatorch.linker-short-entry.complete-source-check.v1"
             and source_check["status"]=="PASS_COMPLETE_SHORT_ENTRY_SOURCE_DERIVATION_ONLY"
             and source_check["complete_source"]==SOURCE and source_check["all_inputs_unchanged"] is True
             and source_check["native_executed"] is False and source_check["compiler_executed"] is False
             and source_check["Torch_executed"] is False,"entire actual pure source preflight")
        contract_path = HERE/"source-contract.json"
        contract_raw = inputs.read(contract_path)
        contract = parse(contract_raw)
        expected_sources = dict(contract["fixed_inputs"])
        expected_sources[contract_path.relative_to(ROOT).as_posix()] = identity(contract_raw)
        need(set(source_check["complete_inputs"])==set(expected_sources),
             "all and only the complete declared preflight input sources")
        for name,row in source_check["complete_inputs"].items():
            need(set(row)=={"identity","physical"} and set(row["physical"])==set(FIELDS)
                 and row["identity"]==expected_sources[name],
                 "complete preflight physical source record")
            source = inputs.read(ROOT/PurePosixPath(name),row["identity"])
            need(inputs.rows[str(ROOT/PurePosixPath(name))]["physical"]==row["physical"]
                 and inputs.read(root/"source-check/sources"/PurePosixPath(name),row["identity"])==source,
                 "whole original preflight source and saved copy; all seven physical fields unchanged")
        controls = inputs.json(root/"evidence/guard-controls.json")
        need(controls["schema"]=="heptatorch.linker-short-entry.actual-node-guard-controls.v1"
             and controls["status"]=="PASS_COMPLETE_EXACT_SHORT_ENTRY_GUARD_SOURCE_CONTROLS"
             and controls["complete_source"]==SOURCE and controls["actual_request_file_count"]==0
             and controls["complete_result"]["actual_request_count"]==0
             and controls["every_input_read_before_after_equal"] is True
             and controls["native_executed"] is False and controls["actual_linker_process_executed"] is False,
             "entire actual Node source guard controls; no unreceived actual request is invented")
        controller_path = HERE/"guard-controls.js"
        expected_control_inputs = [(controller_path,expected_sources[controller_path.relative_to(ROOT).as_posix()]),
                                   (root/"source-check/linker.hepta",SOURCE)]
        need(controls["complete_controller"]==expected_control_inputs[0][1]
             and type(controls["complete_inputs"]) is list
             and len(controls["complete_inputs"])==len(expected_control_inputs),
             "the two complete actual Node inputs, with no optional request substitution")
        node_fields = {"dev":"st_dev","ino":"st_ino","mode":"st_mode","size":"st_size",
                       "mtimeNs":"st_mtime_ns","ctimeNs":"st_ctime_ns","nlink":"st_nlink"}
        for row,(path,fact) in zip(controls["complete_inputs"],expected_control_inputs):
            need(set(row)=={"path","identity","stat","mode"} and row["path"]==str(path)
                 and row["identity"]==fact and set(row["stat"])==set(node_fields)
                 and all(type(value) is str and value.isdecimal() for value in row["stat"].values()),
                 "entire original Node physical input record")
            inputs.read(path,fact)
            expected_node = {key:inputs.rows[str(path)]["physical"][field] for key,field in node_fields.items()}
            need(row["stat"]==expected_node and type(row["mode"]) is int
                 and row["mode"]==stat.S_IMODE(int(expected_node["mode"])),
                 "all seven actual Node input stat fields and whole bytes agree with the reader")
        bootstrap = toolchain(root,inputs)
        a,raw_a = native_build(root,"a",inputs,source_check)
        b,raw_b = native_build(root,"b",inputs,source_check)
        need(raw_a==raw_b and a["product"]==b["product"]
             and a["report"]["inputs"]==b["report"]["inputs"],
             "every actual byte of two independent dedicated-tool discovery builds and complete shared inputs")
        for name in ("linker.hepta","bootstrap.hepta","bootstrap-authoring.txt","bootstrap-prefix.bin",
                     "bootstrap-startup-authoring.txt","derived-build.py","source-admission.json","build-derivation.json"):
            need(inputs.read(root/"a"/name)==inputs.read(root/"b"/name),
                 "entire independently produced source/proof bytes: "+name)
        report.update(status="PASS_TWO_COMPLETE_SHORT_ENTRY_DISCOVERY_BUILDS_ONLY",
            complete_fixed_source_admission=fixed_source,
            complete_source_preflight=source_check,complete_actual_Node_guard_controls=controls,
            complete_original_toolchain=bootstrap,complete_discovery_a=a,complete_discovery_b=b,
            complete_native_candidate=a["product"],every_native_byte_equal=True,
            complete_native_discovery_processes=8,complete_native_discovery_builds=2,
            entire_native_outputs_and_all_process_streams_read=True,
            complete_readonly_input_snapshots=inputs.finish(),
            native_lock_created=False,production_linker_replaced=False,
            original_application_or_Owner_tests_executed=False)
    except BaseException:
        report["error"] = traceback.format_exc()
        report["complete_partial_read_inputs"] = inputs.rows
        fresh(output,encoded(report))
        raise
    fresh(output,encoded(report))
    print(json.dumps(dict(status=report["status"],candidate=report["complete_native_candidate"],
        two_entire_ELFs_equal=True,native_identity_locked=False,native_executed_by_reader=False,
        application_qualified=False,public_qualification="HOLD"),sort_keys=True),flush=True)


def export_reports(root):
    root = root.resolve(strict=True)
    names = ["evidence/fixed-source-admission.json","source-check/source-check.json","source-check/source-check-failure.json",
        "evidence/guard-controls.json","toolchain/build.json","a/build.json","b/build.json",
        "a/source-admission.json","b/source-admission.json","a/build-derivation.json","b/build-derivation.json",
        "evidence/discovery.json"]
    for side in ("a","b"):
        for label in STAGES:
            for member in ("input.bin","stdout.bin","stderr.bin"):
                names.append(side+"/"+label+"/"+member)
    for label in TOOLCHAIN_STAGES:
        for suffix in (".json",".stdout.bin",".stderr.bin"):
            names.append("toolchain/processes/"+label+suffix)
    need(len(names)==len(set(names)),"unique complete named report/stream export population")
    for name in names:
        path = root/PurePosixPath(name)
        if not path.exists() and not path.is_symlink():
            print(json.dumps(dict(status="MISSING_COMPLETE_DISCOVERY_EVIDENCE",original_member=name,
                earlier_failure_conclusions_changed=False),sort_keys=True),flush=True)
            continue
        raw,_ = raw_read(path)
        for record in binary_chunks(name,raw,"whole-original-dedicated-short-entry-discovery-report-or-stream"):
            print(json.dumps(record,sort_keys=True),flush=True)
    return 0


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal isolated Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase",choices=("read","export"),required=True)
    parser.add_argument("--root",type=Path,required=True)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    if args.phase=="export":
        need(args.output is None,"lossless export never rewrites an earlier original report")
        return export_reports(args.root)
    need(args.output is not None,"one fresh complete double-build result")
    read_pair(args)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
