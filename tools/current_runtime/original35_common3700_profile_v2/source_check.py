#!/usr/bin/env python3
"""Run the unchanged original profile source gate and complete JSON-projection controls."""
import argparse,ast,contextlib,copy,hashlib,io,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=HERE.parent/"original35_common3700_profile_v1"
OLD_LOCK="c6680db846669de62c9a969b22e43d6b5e71e3af3c8b1dc00cb1c02a0ec37861"
PARTITION={"bytes":44057,"sha256":"2d414890c3c665103cfa487e519b678a75fcd7567e5c3836612dba1eccaadeec"}
def need(ok,message):
    if not ok:raise ValueError("canonical capacity profile: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete source")
    a=path.lstat();raw=path.read_bytes();b=path.lstat()
    fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644 and
         len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in fields),
         "entire stable single-link0644 source")
    return raw
def module(path,raw):
    value=types.ModuleType("explicit_source_"+Path(path).stem);value.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--expected-lock-sha256",required=True)
    ap.add_argument("--recorded-builds",required=True,type=Path)
    ap.add_argument("--recorded-partition",type=Path)
    ap.add_argument("--output",required=True,type=Path)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unchanged Python isolation")
    need(a.output.is_absolute() and not a.output.exists(),"new independent source-gate output")
    lockraw=read(HERE/"source-lock.json")
    need(pin(lockraw)["sha256"]==a.expected_lock_sha256,"explicit full newsource lock")
    lock=json.loads(lockraw);files={}
    names={"capacity_bridge.py","profile.py","whole-file-inverses.json","source_check.py","README.md"}
    need(lock["schema"]=="heptatorch.original35.current3700.canonical-json-profile-lock.v1" and
         set(lock["files"])==names and {p.name for p in HERE.iterdir()}==names|{"source-lock.json"},
         "all six closed successor source files")
    for name,want in lock["files"].items():
        raw=read(HERE/name);need(pin(raw)==want,"whole frozen new source "+name)
        if name.endswith(".py"):ast.parse(raw,filename=name)
        files[name]=raw
    inverse=json.loads(files["whole-file-inverses.json"]);inverses=[]
    need(len(inverse["files"])==2,"both full old source inverses")
    for row in inverse["files"]:
        before=read(ROOT/row["basis"]);after=files[row["target"]]
        need(pin(before)=={k:row["before"][k] for k in ("bytes","sha256")} and
             pin(after)=={k:row["after"][k] for k in ("bytes","sha256")},"entire original and successor source identity")
        value=before.decode()
        for edit in row["edits"]:
            need(value.count(edit["before"])==edit["count"],"whole forward edit occurrence")
            value=value.replace(edit["before"],edit["after"])
        need(value.encode()==after,"complete forward source")
        for edit in reversed(row["edits"]):
            need(value.count(edit["after"])==edit["count"],"whole inverse edit occurrence")
            value=value.replace(edit["after"],edit["before"])
        need(value.encode()==before,"complete old source restored")
        inverses.append(dict(target=row["target"],original=pin(before),derived=pin(after),
                             whole_forward=True,whole_inverse=True,edits=len(row["edits"])))
    policy=json.loads(read(OLD/"policy.json"))
    part_path=a.recorded_partition or Path(policy["dense"]["actual_partition_report"])
    part_raw=read(part_path);need(pin(part_raw)==PARTITION,"entire actual3700 partition report")
    actual=json.loads(part_raw)["partition_capacity"]
    projected=copy.deepcopy(actual)
    projected["boundaries"]=[tuple(row) for row in projected["boundaries"]]
    need(projected!=actual and len(projected["boundaries"])==30,"original tuple versus persisted JSON array distinction")
    C=module(HERE/"capacity_bridge.py",files["capacity_bridge.py"])
    canonical=C.canonical_report(projected)
    need(canonical==actual and encode(projected)==encode(actual)==encode(canonical),
         "every full actual report field and canonical byte retained")
    controls=[
        ("changed_source",lambda p:p["source"].update(sha256="0"*64)),
        ("changed_link_capacity",lambda p:p.update(global_patch_capacity=32769)),
        ("changed_partition_boundary",lambda p:p["boundaries"].__setitem__(0,(0,101))),
        ("changed_whole_unit",lambda p:p["source_units"][1].update(sha256="0"*64)),
        ("missing_unit",lambda p:p["source_units"].pop()),
        ("changed_original_instruction_limit",lambda p:p["original_unit_limits"].update(instructions=8193)),
        ("numeric_qualification_transfer",lambda p:p.update(numerical_qualification_granted=True)),
        ("nonstring_json_key",lambda p:p.__setitem__(0,"invalid source key")),
    ]
    refused=[]
    for label,mutate in controls:
        damaged=copy.deepcopy(projected);mutate(damaged)
        try:need(C.canonical_report(damaged)==actual,"complete persisted report differs")
        except ValueError as error:refused.append(dict(name=label,status="REJECTED",message=str(error)))
        else:raise ValueError("corrupt whole capacity report accepted: "+label)
    original=read(OLD/"source_check.py")
    need(pin(original)==dict(bytes=7586,sha256="2edb569bf5f89e76f482299be94f2fde3e9a532c984a1d8ba9fd41e235dc2270"),
         "entire original28 source checker")
    old=module(OLD/"source_check.py",original);previous_argv=sys.argv[:];out=io.StringIO()
    try:
        sys.argv=[str(OLD/"source_check.py"),"--expected-lock-sha256",OLD_LOCK,
                  "--recorded-builds",str(a.recorded_builds),"--output",str(a.output/"original-v1")]
        with contextlib.redirect_stdout(out):old.main()
    finally:sys.argv=previous_argv
    oldraw=read(a.output/"original-v1/report.json");oldreport=json.loads(oldraw)
    need(oldreport["status"]=="PASS_COMPLETE_WHOLE_PROFILE_BRIDGE_QUALIFICATION_SOURCE_ONLY" and
         oldreport["source_files"]==28 and oldreport["all_original_146_path_roles_unique"] is True and
         oldreport["unchanged_current_receipt_reader_sources"]==12 and
         len(oldreport["complete_source_corruption_and_profile_controls"])==12,
         "entire original28 and all original controls actually returned")
    for name,raw in files.items():need(read(HERE/name)==raw,"all complete successor sources unchanged")
    need(read(HERE/"source-lock.json")==lockraw and read(part_path)==part_raw,"complete new lock and physical partition unchanged")
    report=dict(schema="heptatorch.original35.current3700.canonical-json-profile-source-check.v1",
        status="PASS_COMPLETE_ORIGINAL28_AND_CANONICAL_JSON_PROFILE_SOURCE_ONLY",
        complete_original_profile_source_report=oldreport,complete_original_report=pin(oldraw),
        complete_original_source_stdout=out.getvalue(),complete_original_source_stdout_identity=pin(out.getvalue().encode()),
        complete_new_source_inverses=inverses,entire_actual_partition=PARTITION,
        complete_capacity_report=pin(encode(actual)),all_capacity_fields_preserved=True,
        tuple_sequence_projection_is_only_persisted_JSON_representation=True,
        original_report_tuple_mismatch_reproduced=True,all_eight_whole_report_refusals=refused,
        sources={name:pin(raw) for name,raw in files.items()},source_lock=pin(lockraw),
        new_sources_unchanged=True,original_partition_producer_unchanged=True,
        all_original_resource_and_capacity_limits_preserved=True,
        original35_numerically_qualified=False,original_fourteen_field_qualification=False,
        same_image_F64_prerequisite_still_required=True,native_Torch_or_Owner_capture_executed=False)
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ("status","all_capacity_fields_preserved","original35_numerically_qualified")},sort_keys=True))
if __name__=="__main__":main()
