#!/usr/bin/env python3
"""Preserve the full prior profile gate; prove exact unit paths and parse reuse."""
import argparse,ast,contextlib,copy,hashlib,io,json,re,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=HERE.parent/"original35_common3700_profile_v2"
V1=HERE.parent/"original35_common3700_profile_v1"
OLD_LOCK="4a81e1aa71d52746bd6dbaabb81de41958be074abd11f889c4aadc20836c47c2"
MANIFEST={"bytes":6316,"sha256":"98dacd2545dfac2894c24f3f1128af1de1e9e4e96e326062cf59d1c008dd0d6f"}
PARSER={"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"}
def need(ok,message):
    if not ok:raise ValueError("physical partition profile: "+message)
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
def unit_paths(manifest,builds,paired):
    need(type(manifest) is dict and len(manifest["units"])==32 and len(builds)==2,
         "complete original unit and paired populations")
    result=[]
    for entry,left,right in zip(manifest["units"],builds[0]["units"],builds[1]["units"],strict=True):
        name=entry["name"]
        need(name==left["name"]==right["name"] and
             entry["sha256"]==left["source_sha256"]==right["source_sha256"] and
             entry["path"]=="units/"+name+".hepta","every complete original unit name/path/hash")
        path=paired/"partition"/entry["path"]
        bound=[b["inputs"].get(str(path)) for b in builds]
        need(bound[0] is not None and bound[0]==bound[1] and
             bound[0]["sha256"]==entry["sha256"] and type(bound[0]["bytes"]) is int and
             bound[0]["bytes"]>0,"both real receipts contain the same complete physical source")
        result.append(dict(name=name,path=str(path),**bound[0]))
    need(len({r["path"] for r in result})==32,"all distinct actual physical unit paths")
    return result
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--expected-lock-sha256",required=True)
    ap.add_argument("--recorded-builds",required=True,type=Path)
    ap.add_argument("--recorded-partition",type=Path)
    ap.add_argument("--recorded-manifest",type=Path)
    ap.add_argument("--output",required=True,type=Path)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unchanged isolated Python contract")
    need(a.output.is_absolute() and not a.output.exists(),"new independent source output")
    lockraw=read(HERE/"source-lock.json")
    need(pin(lockraw)["sha256"]==a.expected_lock_sha256,"complete successor lock")
    lock=json.loads(lockraw)
    names={"profile.py","source_check.py","whole-file-inverses.json","README.md",
           "basis-unit-parser.py","basis-rng03.hepta","basis-owners.hepta"}
    need(lock["schema"]=="heptatorch.original35.current3700.physical-units-profile-lock.v1" and
         set(lock["files"])==names and {p.name for p in HERE.iterdir()}==names|{"source-lock.json"},
         "all eight complete successor sources")
    files={}
    for name,want in lock["files"].items():
        raw=read(HERE/name);need(pin(raw)==want,"entire successor source "+name)
        if name.endswith(".py"):ast.parse(raw,filename=name)
        files[name]=raw
    inverse=json.loads(files["whole-file-inverses.json"])
    need(len(inverse["files"])==1,"single whole profile source inverse")
    row=inverse["files"][0];before=read(ROOT/row["basis"]);after=files[row["target"]]
    need(pin(before)=={k:row["before"][k] for k in ("bytes","sha256")} and
         pin(after)=={k:row["after"][k] for k in ("bytes","sha256")},"entire exact predecessor and successor")
    value=before.decode()
    for edit in row["edits"]:
        need(value.count(edit["before"])==edit["count"],"whole forward occurrence")
        value=value.replace(edit["before"],edit["after"])
    need(value.encode()==after and len(row["edits"])==3,"three explicit whole source edits")
    for edit in reversed(row["edits"]):
        need(value.count(edit["after"])==edit["count"],"whole inverse occurrence")
        value=value.replace(edit["after"],edit["before"])
    need(value.encode()==before,"entire previous profile recovered")
    policy=json.loads(read(V1/"policy.json"))
    manifest_path=a.recorded_manifest or a.recorded_builds/"partition/manifest.json"
    manifest_raw=read(manifest_path);need(pin(manifest_raw)==MANIFEST,"whole actual physical partition manifest")
    manifest=json.loads(manifest_raw);buildraws=[read(a.recorded_builds/n/"build.json") for n in ("native-first","native-second")]
    for raw,want in zip(buildraws,policy["builds"],strict=True):need(pin(raw)==want,"complete original actual build receipt")
    builds=[json.loads(raw) for raw in buildraws]
    paths=unit_paths(manifest,builds,Path(policy["paired"]))
    need(pin(files["basis-unit-parser.py"])==PARSER,"whole original deterministic unit parser")
    parser=module(HERE/"basis-unit-parser.py",files["basis-unit-parser.py"])
    support=[]
    for name,file in (("rng03","basis-rng03.hepta"),("owners","basis-owners.hepta")):
        raw=files[file];need(pin(raw)["sha256"]==parser.SUPPORT[name],"entire pinned support source")
        support.append((name,raw))
    mixed=(b"hia-asm.v1 hepta.hia.program.v8 parser_equivalence_fixture\nexports(f)\n"
           b"fn imported(v:u64) -> (u64) effects() external()\n"
           b"fn local(v:u64) -> (u64) effects() entry(b0)\nblock b0(v:u64)\n  ret(v)\nend\n"
           b"fn f(v:u64) -> (u64) effects() entry(b0)\nblock b0(v:u64)\n"
           b'  a:u64 = call(v) {"function":"imported"}\n'
           b'  b:u64 = call(a) {"function":"local"}\n  ret(b)\nend\n')
    fixtures=support+[("mixed_import_and_local",mixed)]
    def function(raw):
        return next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name=="admit_pair")
    oldfn=function(before);newfn=function(after)
    oldneed=next(n for n in ast.walk(oldfn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                 and n.func.id=="need" and len(n.args)==2 and isinstance(n.args[1],ast.Constant)
                 and n.args[1].value=="all original greedy units independently reproduced")
    oldexpr=oldneed.args[0].comparators[0]
    start=next(i for i,n in enumerate(newfn.body) if isinstance(n,ast.Assign) and
               any(isinstance(t,ast.Name) and t.id=="original_source_units" for t in n.targets))
    newer=ast.Module(body=[newfn.body[start],newfn.body[start+1]],type_ignores=[])
    counts={"old":0,"new":0};mode="old"
    def parsed(raw,unit=False):
        counts[mode]+=1
        return parser.parse_source(raw,unit=unit)
    wrapper=types.SimpleNamespace(build=types.SimpleNamespace(parse_source=parsed,CALL=parser.CALL))
    environment={"partitioner":wrapper,"original_planned":fixtures,"sha":lambda raw:pin(raw)["sha256"]}
    expected=eval(compile(ast.Expression(oldexpr),"<entire-old-expression>","eval"),environment)
    mode="new";exec(compile(ast.fix_missing_locations(newer),"<entire-new-block>","exec"),environment)
    observed=environment["original_source_units"]
    need(expected==observed and encode(expected)==encode(observed),"all eight original metrics remain byte identical")
    need(counts["new"]==len(fixtures) and counts["old"]==sum(4+len(parser.CALL.findall(raw)) for _,raw in fixtures),
         "new source parses each immutable unit once with every original call counted")
    need(observed[-1]["external_calls"]==1 and len(parser.CALL.findall(mixed))==2,
         "imported and local calls retain distinct original counting")
    controls=[]
    for label,change in [
        ("old_flat_unit_path",lambda m,b:m["units"][0].update(path="rng03.hepta")),
        ("unrelated_unit_path",lambda m,b:m["units"][0].update(path="units/owners.hepta")),
        ("missing_original_unit",lambda m,b:m["units"].pop()),
        ("changed_unit_digest",lambda m,b:m["units"][0].update(sha256="0"*64)),
        ("missing_receipt_source",lambda m,b:b[0]["inputs"].pop(paths[0]["path"])),
        ("different_second_receipt",lambda m,b:b[1]["inputs"][paths[0]["path"]].update(bytes=1)),
    ]:
        damaged_m=copy.deepcopy(manifest);damaged_b=copy.deepcopy(builds);change(damaged_m,damaged_b)
        try:unit_paths(damaged_m,damaged_b,Path(policy["paired"]))
        except (ValueError,KeyError) as error:controls.append(dict(name=label,status="REJECTED",message=str(error)))
        else:raise ValueError("damaged physical source map accepted: "+label)
    oldchecker=read(OLD/"source_check.py")
    need(pin(oldchecker)==dict(bytes=8516,sha256="fb986a3b6f8b171cc9c4c676a87f1007ba18391f24bce2c24300d0b7a75077c2"),"whole previous source gate")
    old=module(OLD/"source_check.py",oldchecker);argv=sys.argv[:];stdout=io.StringIO()
    try:
        sys.argv=[str(OLD/"source_check.py"),"--expected-lock-sha256",OLD_LOCK,
                  "--recorded-builds",str(a.recorded_builds),"--output",str(a.output/"original-v2")]
        if a.recorded_partition:sys.argv+=["--recorded-partition",str(a.recorded_partition)]
        with contextlib.redirect_stdout(stdout):old.main()
    finally:sys.argv=argv
    priorraw=read(a.output/"original-v2/report.json");prior=json.loads(priorraw)
    need(prior["status"]=="PASS_COMPLETE_ORIGINAL28_AND_CANONICAL_JSON_PROFILE_SOURCE_ONLY" and
         len(prior["all_eight_whole_report_refusals"])==8 and
         prior["complete_original_profile_source_report"]["source_files"]==28 and
         len(prior["complete_original_profile_source_report"]["complete_source_corruption_and_profile_controls"])==12,
         "full previous original28 plus JSON source and all twenty controls actually returned")
    for name,raw in files.items():need(read(HERE/name)==raw,"all full successor sources unchanged")
    need(read(HERE/"source-lock.json")==lockraw and read(manifest_path)==manifest_raw,"complete lock and actual manifest unchanged")
    for n,raw in zip(("native-first","native-second"),buildraws,strict=True):
        need(read(a.recorded_builds/n/"build.json")==raw,"whole original build receipts unchanged")
    report=dict(schema="heptatorch.original35.current3700.physical-units-source-check.v1",
      status="PASS_COMPLETE_ORIGINAL_PROFILE_AND_PHYSICAL_UNIT_SOURCE_ONLY",
      complete_previous_source_report=prior,complete_previous_report=pin(priorraw),
      complete_previous_stdout=stdout.getvalue(),complete_original_profile_inverse=inverse,
      actual_manifest=MANIFEST,actual_32_source_paths_in_both_real_receipts=paths,
      all_six_physical_path_refusals=controls,complete_original_parser=PARSER,
      complete_original_parse_expression_counts=counts,all_eight_unit_metrics_equal=True,
      source_parser_reuse_equivalence=observed,source_parser_reuse_fixture_count=len(fixtures),
      sources={n:pin(r) for n,r in files.items()},source_lock=pin(lockraw),
      complete_previous_profile_read_path_failure_preserved=True,
      actual_full_profile_admission_performed=False,all_original_resource_and_capacity_limits_preserved=True,
      original35_numerically_qualified=False,original_fourteen_field_qualification=False,
      same_image_F64_prerequisite_still_required=True,native_Torch_or_Owner_capture_executed=False)
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ("status","all_eight_unit_metrics_equal","original35_numerically_qualified")},sort_keys=True))
if __name__=="__main__":main()
