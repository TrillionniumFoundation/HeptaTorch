"""Explicit inactive-by-default admission for one original short32 relink experiment."""
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
ORIGINAL_COMMON = "tests/typed_view_coexistence_v1/common.py"
ORIGINAL_COMMON_SHA = "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72"
ORIGINAL_CHECK = "tests/typed_view_coexistence_v1/check.py"
ORIGINAL_SPEC = dict(name="short32",kind="short-output",image="short32",capacity=32,index=12)
DISCOVERY_SOURCE = dict(bytes=308943,sha256="7557190f9a29646f91b031a862cfaaf65b746748b142d296020ba6c33875d617")
OLD_LINKERS = {"8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417",
               "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}
_OLD = None


def need(value, message):
    if not value:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def pairs(items):
    result = {}
    for key,value in items:
        need(key not in result,"duplicate complete JSON field")
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw,object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")


def normalized(name):
    need(type(name) is str and name and "\\" not in name and "\0" not in name,
         "complete ordinary relative path")
    value = PurePosixPath(name)
    need(not value.is_absolute() and str(value)==name and
         all(part not in ("",".","..") for part in value.parts),"canonical complete relative path")
    return value


def physical(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink()
         and path.resolve(strict=True)==path,"ordinary whole physical input")
    return {key:str(getattr(before,key)) for key in FIELDS}


def read(path, expected=None):
    path = Path(path).absolute()
    before = physical(path)
    raw = path.read_bytes()
    need(before==physical(path) and len(raw)==int(before["st_size"]),
         "complete original EOF and stable physical input")
    if expected is not None:
        need(type(expected) is dict and set(expected)=={"bytes","sha256"}
             and type(expected["bytes"]) is int and identity(raw)==expected,
             "entire fixed bytes and SHA: "+str(path))
    return raw


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    raw = canonical(value)
    with path.open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole fresh report")
    need(read(path)==raw,"whole report readback")


def replace_report(path, value):
    path = Path(path)
    raw = canonical(value)
    temporary = path.with_name(path.name+".tmp")
    with temporary.open("xb") as stream:
        need(stream.write(raw)==len(raw),"whole intermediate report")
    temporary.replace(path)
    need(read(path)==raw,"complete intermediate report readback")


def module(path, digest, name):
    path = Path(path).absolute()
    raw = read(path)
    need(identity(raw)["sha256"]==digest,"fixed current trusted module: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(read(path)==raw,"whole trusted module unchanged during pure import")
    return result


def old():
    global _OLD
    if _OLD is None:
        _OLD = module(ROOT/ORIGINAL_COMMON,ORIGINAL_COMMON_SHA,"short32_original_whole_common")
    return _OLD


def contract():
    value = parse(read(HERE/"source-contract.json"))
    need(value["schema"]=="heptatorch.explicit2492.short32-relink-contract.v1"
         and value["repository"]=="TrillionniumFoundation/HeptaTorch"
         and type(value["activation"]) is bool
         and value["original_spec"]==ORIGINAL_SPEC
         and value["complete_original_objects"]==45
         and value["complete_original_production_units"]==44
         and value["scope"]["short63_executed"] is False
         and value["scope"]["original_failed_run_remains"]=="failure",
         "explicit original one-short32 receiving contract")
    need(value["limits"]==dict(relink_seconds=120,wire_read_seconds=120,wire_send_wait_seconds=10,
         transport_finish_seconds=5,supervised_stage_seconds=7200,
         stack_path_bytes=8384512,stack_reserve_bytes=4096,stack_bytes=8388608,
         object_bytes=1048576,objects=64,link_bytes=33554432,image_bytes=16777216),
         "all original actual native limits; no experimental budget enlargement")
    wanted = dict(run_id=50153578879,attempt=1,head="46dcd4292b2a9231c9bbe601b84e71aa8e20f7bf",
                  workflow_path=".github/workflows/hia-linker-short-entry-discovery.yml",
                  job_id=154657398202,job_name="linker-short-entry-discovery")
    need(value["dedicated_discovery"]==wanted,"one declared new actual two-cold discovery run")
    if value["activation"] is False:
        need(value["complete_actual_discovery_lock"] is None,
             "inactive source draft cannot invent an actual candidate identity")
    return value


def enabled(value):
    need(value["activation"] is True,
         "HOLD: actual whole dedicated double-cold reports and both ELF identities must be independently received and locked")
    lock = value["complete_actual_discovery_lock"]
    expected = {"job_id","artifact_id","artifact_name","zip","tar","tar_sha256","members","source_roots",
                "source_pins","required_members","required_suffixes","selected_prefixes",
                "actual_original_native_readback","complete_report_identities","candidate_native"}
    need(type(lock) is dict and set(lock)==expected,"complete exact actual discovery lock fields")
    for key in ("job_id","artifact_id","members"):
        need(type(lock[key]) is int and lock[key]>0,"actual positive identity: "+key)
    for key in ("zip","tar","candidate_native"):
        fact = lock[key]
        need(type(fact) is dict and set(fact)=={"bytes","sha256"}
             and type(fact["bytes"]) is int and fact["bytes"]>0
             and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"]) is not None,
             "whole actual dynamic identity: "+key)
    need(lock["tar_sha256"]==lock["tar"]["sha256"] and lock["tar"]["bytes"]<=8<<30
         and lock["candidate_native"]["sha256"] not in OLD_LINKERS
         and lock["source_roots"]==["runner-temp","workspace"]
         and lock["required_suffixes"]==[]
         and lock["selected_prefixes"]==["runner-temp/hia-linker-short-entry-discovery/"]
         and lock["job_id"]==value["dedicated_discovery"]["job_id"]
         and lock["artifact_name"] in ("hia-linker-short-entry-discovery-50153578879-1",
                                      "hia-linker-short-entry-discovery-50153578879-1-retry"),
         "new discovery scope, original whole archive bound and no borrowed old candidate")
    need(lock["source_pins"]==value["discovery_original_source_pins"]
         and lock["required_members"]==value["discovery_required_members"]
         and lock["actual_original_native_readback"]["missing_selected_native_paths"]==[]
         and set(lock["actual_original_native_readback"]["selected_native_binaries"])
             ==set(value["discovery_selected_native_members"]),
         "exact118 fixed source inputs and all original five tool images; no report/ELF omitted")
    need(set(lock["complete_report_identities"])=={
         "evidence/fixed-source-admission.json","source-check/source-check.json","evidence/guard-controls.json",
         "toolchain/build.json","a/build.json","b/build.json","a/source-admission.json","b/source-admission.json",
         "a/build-derivation.json","b/build-derivation.json","evidence/discovery.json"},
         "all eleven complete successful source/build/derivation/discovery reports")
    return lock


def source_inventory():
    value = contract()
    result = dict(old().sources())
    for path,fact in value["fixed_inputs"].items():
        need(path not in result or result[path]==fact,"one immutable current source identity")
        read(ROOT/normalized(path),fact)
        result[path]=fact
    ledger = parse(read(HERE/"source-edits.json"))
    for name,fact in ledger["current_sources"].items():
        read(ROOT/normalized(name),fact)
        need(name not in result or result[name]==fact,"one complete receiving source")
        result[name]=fact
    for name in ("source-contract.json","source-edits.json"):
        path = HERE/name
        result[path.relative_to(ROOT).as_posix()]=identity(read(path))
    return dict(sorted(result.items()))


def snapshot(output, sources):
    for name,fact in sources.items():
        raw = read(ROOT/normalized(name),fact)
        destination = output/"producer"/normalized(name)
        destination.parent.mkdir(parents=True,exist_ok=True)
        with destination.open("xb") as stream:
            need(stream.write(raw)==len(raw),"complete physical producer snapshot")
        destination.chmod(0o400)
        need(read(destination,fact)==raw,"every complete producer saved unchanged")


def source_recheck(output, sources):
    need(source_inventory()==sources,"all current original and receiving sources remain whole")
    actual = {}
    for path in sorted((output/"producer").rglob("*")):
        need(not path.is_symlink(),"no producer snapshot redirection")
        if path.is_file():
            name = path.relative_to(output/"producer").as_posix()
            need(name in sources and stat.S_IMODE(path.lstat().st_mode)==0o400,
                 "all and only declared readonly producer files")
            need(read(path,sources[name])==read(ROOT/normalized(name),sources[name]),
                 "complete producer source still equals current trusted source")
            actual[name]=sources[name]
    need(actual==sources,"complete source snapshot EOF, no omissions or additions")
    return actual


def preflight(path):
    report = parse(read(path))
    need(report["schema"]=="heptatorch.explicit2492.short32-relink-source.v1"
         and report["status"]=="PASS_COMPLETE_SHORT32_RELINK_SOURCE_ONLY"
         and report["sources"]==source_inventory()
         and report["contract"]==contract()
         and report["native_executed"] is report["Torch_executed"] is False
         and report["original_complete_source_guard"]["status"]=="PASS_COMPLETE_EXPLICIT2492_RUNTIME_SOURCE_ONLY"
         and report["original_complete_source_guard"]["sources"]==old().sources(),
         "whole original source gate and receiving preflight; never native qualification")
    return report


def facts(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(),"ordinary complete receiving evidence")
        if path.is_file():
            raw = read(path)
            result[path.relative_to(root).as_posix()]=dict(identity=identity(raw),physical=physical(path))
    return result


def recheck_facts(root, expected):
    need(facts(root)==expected,"every whole locally received input and all seven physical fields unchanged")
    return expected


def selected_spec():
    values = [row for row in old().cases.plan(old().program) if row["name"]=="short32"]
    need(values==[ORIGINAL_SPEC],"the original complete short32 recipe is selected once and unchanged")
    return values[0]


def relink_receipt(root, preflight_path):
    value=contract()
    enabled(value)
    pre=preflight(preflight_path)
    report=parse(read(root/"relink/report.json"))
    need(report["schema"]=="heptatorch.explicit2492.short32-relink.v1"
         and report["status"]=="PASS_COMPLETE_ORIGINAL_SHORT32_OBJECT_RELINK_ONLY"
         and report["original_request"]==value["original_request"]["identity"]
         and report["native_link_processes"]==1 and report["compiler_executed"] is False
         and report["original_objects_recompiled"] is False
         and report["original_failed_run_remains"]=="failure"
         and report["short63_executed"] is False
         and report["preflight"]==identity(read(preflight_path))
         and report["sources"]==pre["sources"],"complete isolated actual relink receipt")
    binary=(root/"relink/heptatorch-short32").resolve(strict=True)
    raw=read(binary,report["binary"])
    need(raw[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",raw,16)[0]==2
         and struct.unpack_from("<H",raw,18)[0]==62 and len(raw)<=value["limits"]["image_bytes"]
         and stat.S_IMODE(binary.lstat().st_mode)==0o500,
         "entire new experimental image and original production ELF extent/mode gates")
    original = parse(read(root/"received/report.json"))
    need(report["complete_received_inputs"]==original
         and original["status"]=="PASS_COMPLETE_ORIGINAL_SHORT32_AND_LOCKED_DEDICATED_TOOL_RECEIPTS"
         and report["original_objects"]==original["complete_original_objects"]
         and report["complete_stack"]==original["complete_stack"],
         "all original45 objects, exact original request and complete stack proof remain bound")
    recheck_facts(root/"received",report["received_physical_inventory"])
    source_recheck(root/"relink",pre["sources"])
    need(len(report["processes"])==1 and report["native_compile_processes"]==0
         and report["selected_linker"]==value["complete_actual_discovery_lock"]["candidate_native"]
         and report["selected_linker_path"]==str(root/"relink/toolchain/linker-short-entry"),
         "one exact new native linker process; no compiler or old linker")
    record=report["processes"][0]
    need(record["name"]=="link" and record["input_bytes"]==value["original_request"]["identity"]["bytes"]
         and record["input_sha256"]==value["original_request"]["identity"]["sha256"]
         and record["started"] is record["stdout_EOF"] is record["stderr_EOF"] is True
         and record["exit_code"]==0 and record["stderr_bytes"]==0
         and record["stderr_sha256"]==identity(b"")["sha256"]
         and record["stdout_bytes"]==report["binary"]["bytes"]
         and record["stdout_sha256"]==report["binary"]["sha256"]
         and not record.get("timed_out",False)
         and read(root/"relink/link.request.bin",value["original_request"]["identity"])
             ==read(root/"received"/normalized(value["original_request"]["retained_path"]),value["original_request"]["identity"])
         and read(root/"relink/link.stdout",report["binary"])==raw
         and read(root/"relink/link.stderr")==b"",
         "complete exact original stdin and actual full link output/empty stderr/EOF")
    tool=read(root/"relink/toolchain/linker-short-entry",value["complete_actual_discovery_lock"]["candidate_native"])
    need(tool==read(root/"received/dedicated-linker",value["complete_actual_discovery_lock"]["candidate_native"]),
         "every locked actual dedicated tool byte; no old linker substitution")
    return dict(report=identity(read(root/"relink/report.json")),binary=report["binary"],
        native_sha256=report["binary"]["sha256"],complete_relink=report),binary
