"""Check the complete explicit reference-environment successor without running Torch."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"complete regular single-link source")
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"entire stable source input")
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(files):
    row=json.loads(files["reference-reader-inverse.json"]);basis=files["basis-reference-admission.py"];derived=files["reference_admission.py"]
    need(pin(basis)==row["original"] and pin(derived)==row["derived"] and row["whole_original_inverse"] is True and len(row["edits"])==5,"all five explicit full-reader adaptations")
    value=basis.decode()
    for e in row["edits"]:
        need(value.count(e["before"])==e["count"]==1,"whole unique forward edit");value=value.replace(e["before"],e["after"])
    need(value.encode()==derived,"complete current reference reader")
    for e in reversed(row["edits"]):
        need(value.count(e["after"])==e["count"],"whole unique reverse edit");value=value.replace(e["after"],e["before"])
    need(value.encode()==basis,"every complete original reference reader byte recovered")
    return row
def verify(root=HERE,report_path=None):
    root=Path(root);lock_raw=read(root/"source-lock.json");lock=json.loads(lock_raw)
    need(lock["schema"]=="heptatorch.ND192.reference-rebind-complete-source-lock.v1","exact independent source scope")
    found={p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(found==set(lock["files"])|{"source-lock.json"},"every declared source file and no additions or omissions")
    files={}
    for name,want in sorted(lock["files"].items()):
        p=Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name,"normalized source member")
        raw=read(root/name);need(pin(raw)==want,"every entire source member");files[name]=raw
        if name.endswith(".py"):ast.parse(raw,filename=name)
    inv=inverse(files);contract=json.loads(files["rebind-contract.json"])
    fixed=json.loads(files["basis-fixed215/source-manifest.json"])
    need(len(fixed["files"])+1==11,"all eleven complete unchanged fixed producer files")
    for name,want in fixed["files"].items():
        raw=files["basis-fixed215/"+name]
        need(pin(raw)=={k:want[k] for k in ("bytes","sha256")} and hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()==want["blob"],"whole original fixed producer SHA and Git identity")
    need(pin(files["basis-fixed215/custody.py"])==contract["original_custody"] and pin(files["basis-fixed215/observe.py"])==contract["original_observer"] and pin(files["basis-reference-admission.py"])==contract["original_reference_reader"],"complete original custody, eleven probe and historical reference reader")
    old=json.loads(files["old-environment.json"]);new=json.loads(files["new-environment.json"])
    need(pin(files["old-environment.json"])==contract["old_environment"] and pin(files["new-environment.json"])==contract["new_environment"] and old["root"]!=new["root"],"two separate actual physical configurations")
    for name in ("original-private-members.json","official-wheel-members.json","original-split-manifest.json"):
        need(old["manifests"][name]==new["manifests"][name],"same complete immutable original members and archive records")
    need(old["original_pins"]==new["original_pins"] and old["source_manifest_sha256"]==new["source_manifest_sha256"],"same whole original pins and fixed producer")
    check=module(root/"provenance-source/check_source.py","ND192_unchanged_new_provenance_source_checker")
    current=check.check()
    need(current["status"]=="PASS_ADAM_DEFAULT_STEP_REFERENCE_SOURCE_ONLY" and current["source_index"]==contract["provenance_source_index"] and current["files"]==20 and all(current["complete_original_controller_inverses"].values()),"all complete current provenance sources and four full-source inverses")
    for name,raw in files.items():need(read(root/name)==raw,"all full independent sources unchanged")
    need(read(root/"source-lock.json")==lock_raw,"whole source lock unchanged")
    result=dict(schema="heptatorch.ND192.reference-rebind-source-proof.v1",status="PASS_COMPLETE_REFERENCE_REBIND_SOURCE_ONLY",
        files=len(files)+1,inputs={n:pin(b) for n,b in files.items()},source_lock=pin(lock_raw),
        complete_historical_reader_inverse=inv,complete_fixed_producer_files=11,current_provenance_source_gate=current,
        source_only=True,physical_rebind_executed=False,actual_private_file_negative_controls_executed=False,
        numerical_qualification_granted=False,old_current_custody_restored=False,Torch_executed=False,native_executed=False)
    if report_path is not None:
        with Path(report_path).open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source gate flags")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    result=verify(HERE,a.report);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
