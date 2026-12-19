"""Check the whole previous source gate and explicit original-eleven generation3 binding."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and stat.S_IMODE(a.st_mode)==0o644,"complete original source mode and single link")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"all stable whole source bytes")
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def whole_inverse(files):
    row=json.loads(files["generation3-rebind-inverse.json"]);basis=files["basis-generation2/reference_rebind.py"];derived=files["reference_rebind.py"]
    need(pin(basis)==row["original"] and pin(derived)==row["derived"] and row["whole_original_inverse"] is True and len(row["edits"])==22,"all22 full-source changes and exact complete original helper")
    value=basis.decode()
    for e in row["edits"]:
        need(e["count"]==1 and value.count(e["before"])==1,"one full-source forward change");value=value.replace(e["before"],e["after"])
    need(value.encode()==derived,"whole current helper matches explicit changes")
    for e in reversed(row["edits"]):
        need(value.count(e["after"])==1,"one full-source reverse change");value=value.replace(e["after"],e["before"])
    need(value.encode()==basis,"all original helper bytes recovered")
    return row
def validate(files):
    inv=whole_inverse(files);K=json.loads(files["rebind-contract.json"]);old=json.loads(files["basis-generation2/rebind-contract.json"])
    need(K["schema"]=="heptatorch.ND192.explicit-original-eleven-generation3-successor.v1"
         and K["historical_generation2_contract"]==pin(files["basis-generation2/rebind-contract.json"])
         and K["old_current_custody_restored"] is False and K["new_qualification_transferred"] is False
         and K["historical_reference_observations_recollected"] is False and K["original_generation2_source_gate_retained"] is True,
         "explicit previous contract without historical custody or numerical transfer")
    for key in ("old_environment","old_environment_path","historical_reference_root","original_reference_reader","original_custody","original_observer","original_common","original_coordinator","provenance_source_index"):
        need(K[key]==old[key],"all original historical reference and complete fixed producer contracts")
    env=json.loads(files["new-environment.json"]);oldenv=json.loads(files["old-environment.json"])
    need(pin(files["new-environment.json"])==K["new_environment"] and pin(files["old-environment.json"])==K["old_environment"]
         and env["root"]!=oldenv["root"] and K["configuration"]["environment"]==str(Path(env["root"])/"environment.json"),"separate real generation3 environment")
    for name in ("original-private-members.json","official-wheel-members.json","original-split-manifest.json"):
        need(env["manifests"][name]==oldenv["manifests"][name],"every complete original immutable member record unchanged")
    need(env["original_pins"]==oldenv["original_pins"] and env["source_manifest_sha256"]==oldenv["source_manifest_sha256"],"whole fixed producer and archive identity")
    need(K["configuration"]["historical_provenance_source"]==old["configuration"]["provenance_source"]
         and K["configuration"]["provenance_source"]==str(Path(K["old_environment_path"]).parent.parent/"fixed_torch_ci_v2")
         and K["configuration"]["provenance_root"]==str(Path(env["root"]).parent/"original-eleven-v1"),
         "historical extra collector remains separate from current original eleven source")
    catalog=json.loads(files["actual-original-records.json"]);records={r["name"]:r for r in catalog["files"]}
    need(pin(files["actual-original-records.json"])==K["actual_original_records"] and len(records)==len(catalog["files"])==14
         and catalog["status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_ARCHIVED" and catalog["source_root"]==str(Path(env["root"]).parent)
         and catalog["all499_original_source_identities_reverified"] is True
         and not any(catalog[k] for k in ("Torch_executed","native_executed","numerical_qualification_granted","mathematical_reference_recollected","original_reports_modified")),"all actual report records and complete499 unchanged sources")
    for name,row in records.items():
        p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,"canonical original relative path")
        need(row["mode"]==0o600 and row["nlink"]==1 and row["object"]==row["sha256"] and row["path"]==str(Path(catalog["source_root"])/name)
             and len(row["identity"])==6 and all(type(n) is int for n in row["identity"])
             and row["identity"][2]==row["bytes"] and stat.S_ISREG(row["identity"][3]) and stat.S_IMODE(row["identity"][3])==row["mode"],"whole genuine original physical record and mode")
    for name,key in (("environment-v1/environment.json","new_environment"),("original-eleven-v1/report.json","provenance_outer"),("original-eleven-v1/actual-provenance/report.json","provenance_original_eleven"),("original-eleven-v1/complete-private-before.json","new_complete_custody"),("original-eleven-v1/complete-private-after.json","new_complete_custody"),("environment-v1/initial-complete-custody.json","new_complete_custody")):
        need({k:records[name][k] for k in ("bytes","sha256")}==K[key],"whole actual current record joins fixed independent contract")
    need(pin(files["basis-fixed215/source-manifest.json"])==K["actual_provenance_source_index"],"complete unchanged original eleven source manifest")
    prior=json.loads(files["basis-generation2/source-lock.json"])
    changes={"source_check.py","source-lock.json","reference_rebind.py","rebind-contract.json","new-environment.json","README.md"}
    for name in prior["files"]:
        if name not in changes:need(files[name]==files["basis-generation2/"+name],"all unchanged full original reader,14 custody controls,11 fixed and20 historical sources")
    return dict(complete_helper_inverse=inv,actual_original_records=K["actual_original_records"],current_original_eleven_sources=K["actual_provenance_source_index"])
def negative_controls(files):
    controls=[]
    def bad(name,modify):
        damaged=dict(files);modify(damaged)
        try:validate(damaged)
        except (ValueError,KeyError,TypeError,AssertionError):controls.append(dict(name=name,status="REJECTED"))
        else:raise ValueError("damaged generation3 admission accepted: "+name)
    def edit_json(d,name,change):
        value=json.loads(d[name]);change(value);d[name]=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    bad("changed complete helper",lambda d:d.update({"reference_rebind.py":d["reference_rebind.py"]+b'\n'}))
    bad("changed whole predecessor",lambda d:d.update({"basis-generation2/reference_rebind.py":d["basis-generation2/reference_rebind.py"]+b'\n'}))
    bad("wrong historical reference scope",lambda d:edit_json(d,"rebind-contract.json",lambda v:v.update(historical_reference_root="/different")))
    bad("current collector replaced by historical collector",lambda d:edit_json(d,"rebind-contract.json",lambda v:v["configuration"].update(provenance_source=v["configuration"]["historical_provenance_source"])))
    bad("current environment impersonates old custody",lambda d:edit_json(d,"rebind-contract.json",lambda v:v.update(old_current_custody_restored=True)))
    bad("missing original custody negative control",lambda d:d.update({"custody_bijection.py":d["custody_bijection.py"]+b'\n'}))
    need(len(controls)==6,"all six distinct new source corruptions")
    return controls
def verify(root=HERE,report_path=None):
    root=Path(root);lock_raw=read(root/"source-lock.json");lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.ND192.original-eleven-generation3-complete-source-lock.v1","explicit full generation3 source lock")
    found={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    need(found==set(lock["files"])|{"source-lock.json"},"all declared full sources without extras or omissions")
    files={}
    for name,want in sorted(lock["files"].items()):
        p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,"exact source relative path")
        raw=read(root/name);need(pin(raw)==want,"entire source member");files[name]=raw
        if name.endswith('.py'):ast.parse(raw,filename=name)
    predecessor=module(root/"basis-generation2/source_check.py","ND192_generation2_original_complete_source_gate")
    old=predecessor.verify(root/"basis-generation2")
    need(old["status"]=="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY" and old["physical_rebind_executed"] is False and old["numerical_qualification_granted"] is False,"complete old source gate retained without transferring old current custody")
    old_reader=predecessor.inverse(files);generation=validate(files);controls=negative_controls(files)
    for name,raw in files.items():need(read(root/name)==raw,"all entire sources stable after checks")
    need(read(root/'source-lock.json')==lock_raw,"whole source lock unchanged")
    result=dict(schema="heptatorch.ND192.original-eleven-generation3-source-proof.v1",status="PASS_COMPLETE_ORIGINAL_ELEVEN_GENERATION3_REFERENCE_SOURCE_ONLY",
        files=len(files)+1,inputs={name:pin(raw) for name,raw in files.items()},source_lock=pin(lock_raw),
        complete_generation2_source_proof=old,complete_historical_reader_inverse=old_reader,complete_generation3_adaptation=generation,negative_controls=controls,
        complete_fixed_producer_files=11,historical_extra_provenance_sources=20,original_current_custody_controls=14,
        source_only=True,physical_rebind_executed=False,actual_private_file_negative_controls_executed=False,numerical_qualification_granted=False,
        old_current_custody_restored=False,Torch_executed=False,native_executed=False,process_memory_accessed=False)
    if report_path is not None:
        with Path(report_path).open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n')
    return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original unoptimized isolated flags")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=verify(HERE,a.report);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
