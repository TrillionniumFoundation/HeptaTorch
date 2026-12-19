"""Execute the full original pure-source gates plus the explicit custody successor source."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(a.st_mode)==0o644,"entire ordinary0644 pure source")
    raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable source");return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inverse(old,new,row):
    need(pin(old)==row["original"] and pin(new)==row["derived"] and row["whole_original_inverse"] is True,"entire original pure-worker identity")
    value=old.decode()
    for e in row["edits"]:
        need(value.count(e["before"])==e["count"]==1,"whole unique current-reference source edit");value=value.replace(e["before"],e["after"])
    need(value.encode()==new,"whole independent pure worker")
    for e in reversed(row["edits"]):
        need(value.count(e["after"])==e["count"],"whole unique current-reference inverse");value=value.replace(e["after"],e["before"])
    need(value.encode()==old,"every byte of the complete original mathematical/replay worker recovered")
def verify(root,baseline_output):
    root=Path(root);need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source flags")
    files={}
    for p in sorted(root.rglob("*")):
        need(not p.is_symlink(),"direct entire source hierarchy")
        if p.is_dir():continue
        files[p.relative_to(root).as_posix()]=read(p)
    manifest=json.loads(files["source-manifest.json"])
    need(manifest["schema"]=="heptatorch.ND192.pure-explicit-reference-environment-source.v1","explicit independent source scope")
    need(set(files)==set(manifest["files"])|{"source-manifest.json"},"complete exact pure population")
    for name,want in manifest["files"].items():
        need(pin(files[name])==want,"every entire pure source byte")
        if name.endswith(".py"):ast.parse(files[name],filename=name)
    old={n[len("basis-source/"):]:b for n,b in files.items() if n.startswith("basis-source/")}
    old_manifest=json.loads(old["source-manifest.json"])
    need(len(old)==423 and set(old)==set(old_manifest["files"])|{"source-manifest.json"},"entire original423 pure source population")
    for name,want in old_manifest["files"].items():need(pin(old[name])==want,"all original pure source bytes unchanged")
    original=module(root/"basis-source/source_check.py","ND192_entire_original_common3692_pure_source_checker")
    prior=original.verify(root/"basis-source",Path(str(baseline_output)+".whole-original423"))
    need(prior["status"]=="PASS_COMPLETE_SPATIAL192_PURE_SOURCE_ONLY"
         and (prior["cases"],prior["cycles"],prior["snapshots"],prior["compared_fields"])==(192,384,2850,34200)
         and len(prior["source_corruption_controls"])==17 and all(v["status"]=="REJECTED" for v in prior["source_corruption_controls"])
         and prior["original_fixed_reference_unchanged"] is True and prior["original_fourteen_field_qualification"] is False,
         "all complete original source gates and original mathematical population preserved")
    row=json.loads(files["reference-worker-inverse.json"]);need(len(row["edits"])==6,"six explicit entire-worker source adaptations")
    inverse(old["pure.py"],files["pure.py"],row)
    source_inverse=json.loads(files["generation3-source-check-inverse.json"])
    need(len(source_inverse["edits"])==4,"four complete source-checker changes")
    inverse(files["basis-generation2-source_check.py"],files["source_check.py"],source_inverse)
    successor=module(root/"reference-successor/source_check.py","ND192_complete_reference_successor_source_checker")
    rebound=successor.verify(root/"reference-successor")
    need(rebound["status"]=="PASS_COMPLETE_ORIGINAL_ELEVEN_GENERATION3_REFERENCE_SOURCE_ONLY" and rebound["files"]==88
         and rebound["complete_fixed_producer_files"]==11 and rebound["historical_extra_provenance_sources"]==20 and rebound["original_current_custody_controls"]==14,
         "complete current reference sources and whole old reader inverse")
    for name,b in files.items():need(read(root/name)==b,"all complete pure sources unchanged")
    return dict(schema="heptatorch.ND192.pure-explicit-reference-environment-source-proof.v1",
        status="PASS_COMPLETE_SPATIAL192_PURE_SOURCE_ONLY",inputs={n:pin(b) for n,b in files.items()},
        complete_original_common3692_pure_source_gate=prior,complete_explicit_reference_successor_source_gate=rebound,
        whole_original_numerical_worker_inverse=row,complete_previous_reference_source_checker_inverse=source_inverse,cases=192,cycles=384,snapshots=2850,compared_fields=34200,public_tensor_fields=12,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,
        original_fourteen_field_qualification=False,original_fixed_reference_unchanged=True,old_current_custody_restored=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    report=verify(HERE,Path(str(a.report)+".public48.json"))
    with a.report.open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report[k] for k in ("status","cases","cycles","snapshots","compared_fields")}),flush=True)
if __name__=="__main__":main()
