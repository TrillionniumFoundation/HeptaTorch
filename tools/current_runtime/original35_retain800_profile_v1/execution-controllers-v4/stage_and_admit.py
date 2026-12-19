#!/usr/bin/env python3
"""Copy the whole declared original source tree, then admit the current profile."""
import argparse,hashlib,importlib.util,json,os,stat,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGIN=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
    p=Path(p);a=physical(p)
    need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a[2])and a[3]==1,"whole canonical single-link source "+str(p))
    b=p.read_bytes();need(physical(p)==a and len(b)==a[4],"stable entire source")
    if want:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"entire expected source "+str(p))
    return b,a
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(mode);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode,"whole new source copy")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("package","output"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--expected-manifest-sha256",required=True)
    ap.add_argument("--expected-controller-lock-sha256",required=True)
    a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated source execution")
    need(sys.version_info[:2]==(3,12),"the complete frozen source gate requires CPython3.12")
    lockraw,_=read(HERE/"source-lock.json");need(pin(lockraw)["sha256"]==a.expected_controller_lock_sha256,"whole controller lock")
    lock=json.loads(lockraw);need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}=={r["path"]for r in lock["files"]}|{"source-lock.json"},"closed complete controller sources")
    for row in lock["files"]:
        b,ident=read(HERE/row["path"],row);need(stat.S_IMODE(ident[2])==row["mode"]==0o644,"all source controller modes")
    predecessor,_=read(HERE/"basis-stage-and-admit-v1.py")
    actual,_=read(Path(__file__).resolve())
    inverse_raw,_=read(HERE/"stage-v1-to-v2-inverse.json");inverse=json.loads(inverse_raw)
    need(pin(predecessor)==inverse["original"] and pin(actual)==inverse["derived"],"whole source-controller inverse endpoints")
    value=predecessor
    for edit in inverse["edits"]:
        left,right=edit["before"].encode(),edit["after"].encode();need(value.count(left)==1,"exact original source controller context");value=value.replace(left,right)
    need(value==actual,"entire current source controller")
    for edit in reversed(inverse["edits"]):
        left,right=edit["before"].encode(),edit["after"].encode();need(value.count(right)==1,"complete source controller reverse context");value=value.replace(right,left)
    need(value==predecessor and len(inverse["edits"])==3,"all original source controller bytes and checks preserved")
    source_raw,_=read(a.package/"publication-manifest.json");need(pin(source_raw)["sha256"]==a.expected_manifest_sha256,"whole frozen current profile publication")
    publication=json.loads(source_raw);need(len(publication["files"])==42,"all42 profile publication members")
    need({p.relative_to(a.package).as_posix()for p in a.package.rglob("*")if p.is_file()}=={r["path"]for r in publication["files"]}|{"publication-manifest.json"},"all43 closed frozen profile sources")
    for row in publication["files"]:
        b,ident=read(a.package/row["path"],row);need(stat.S_IMODE(ident[2])==row["mode"]==0o644,"whole current profile source modes")
    procraw,_=read(HERE/"basis-process.py",dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
    spec=importlib.util.spec_from_file_location("retained800_original_process",HERE/"basis-process.py");P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);repo=out/"repository";repo.mkdir()
    catalograw,catalog_identity=read(ORIGIN/"original-materialized-files.json",dict(bytes=3481348,sha256="316b01b975817761e15e56f1af516a17f3975a7fa5b5032aa92fcf0d188c1ef0"))
    catalog=json.loads(catalograw);put(out/"inputs/original-materialized-files.json",catalograw)
    rows={k.removeprefix("repository/"):v for k,v in catalog.items()if k.startswith("repository/")}
    need(len(rows)==3310 and sum(v["bytes"]for v in rows.values())==126219155,"all3310 original declared source files")
    overlays={r["path"].removeprefix("repository/"):r for r in publication["files"]if r["path"].startswith("repository/")}
    need(len(overlays)==40 and set(rows)&set(overlays)=={"tools/current_runtime/successor_admission/profile.py"},"only the explicit full profile replaces a declared repository source")
    alias_raw,_=read(HERE/"missing-input-bindings.json");alias_record=json.loads(alias_raw)
    need(alias_record["source_catalog"]==pin(catalograw) and set(alias_record["bindings"])=={"validation/differentiable-view-r1-build-history/complete.tar.xz"},"only the one recorded absent declared source may use its exact restored blob")
    aliases=alias_record["bindings"]
    copied={}
    for relative,row in sorted(rows.items()):
        path=Path(relative);need(not path.is_absolute()and ".."not in path.parts and path.as_posix()==relative,"canonical declared source path")
        origin=ORIGIN/"repository"/path
        if relative in aliases:
            selected=aliases[relative]
            need(selected["expected"]=={k:row[k]for k in("bytes","sha256","git_blob","mode")},"the unchanged full original catalog identity")
            origin=Path(selected["path"])
        b,identity=read(origin,row)
        need(stat.S_IMODE(identity[2])==row["mode"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob"],"all original full Git blobs and modes")
        target=(out/"original-replaced"/path)if relative in overlays else(repo/path)
        put(target,b,row["mode"]);copied[relative]=dict(source=str(origin),source_identity=identity,original=row,copy=str(target),copy_identity=physical(target))
    for relative,row in sorted(overlays.items()):
        b,_=read(a.package/row["path"],row);put(repo/relative,b,0o644)
    put(out/"original-source-copy-ledger.json",enc(copied))
    processes=[]
    def execute(name,argv,seconds):
        control=out/(name+"-control");control.mkdir()
        put(control/"request-intent.json",enc(dict(argv=argv,cwd=str(repo),timeout_seconds=seconds)))
        terminal=P.execute(argv,control,seconds,cwd=repo);put(control/"terminal.json",enc(terminal))
        processes.append(dict(name=name,terminal=terminal))
        need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]
             and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in BAD),"whole supervised phase terminal "+name)
        return terminal,control
    git=["/bin/git","-c","gc.auto=0","-c","maintenance.auto=false"]
    execute("git-init",git+["init","--quiet"],1200)
    execute("git-add",git+["add","-f","--all"],1200)
    _,gitcontrol=execute("git-index",git+["ls-files","-z"],1200)
    namesraw=(gitcontrol/"runner.stdout").read_bytes();names=namesraw.decode().split("\0")
    need(names[-1]==""and len(names[:-1])==len(set(names[:-1]))and set(names[:-1])==set(rows)|set(overlays),
         "the fresh actual Git index tracks every declared original source and exact new helper")
    put(out/"fresh-index-names.bin",namesraw)
    profile_argv=[sys.executable,"-I","-S","-B",str(HERE/"run_profile.py"),"--repository",str(repo),
        "--package",str(a.package),"--expected-manifest-sha256",a.expected_manifest_sha256,
        "--output",str(out/"profile")]
    execute("profile-admission",profile_argv,1200)
    admitted=json.loads((out/"profile/admission.json").read_bytes())
    need(admitted["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and admitted["profile"]["functions"]==3632 and admitted["profile"]["units"]==31
         and admitted["profile"]["source_sha256"]=="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
         and admitted["profile"]["native_sha256"]=="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
         and admitted["numerical_qualification_transferred"]is False,"one complete real current physical profile")
    for relative,row in copied.items():
        b,ident=read(Path(row["source"]),row["original"])
        need(ident==row["source_identity"],"every original source identity unchanged after admission")
        target=Path(row["copy"]);need(target.read_bytes()==b and physical(target)==row["copy_identity"],"all original source copies unchanged")
    need(read(ORIGIN/"original-materialized-files.json")[0]==catalograw and physical(ORIGIN/"original-materialized-files.json")==catalog_identity,"complete original source catalog unchanged")
    for relative,row in overlays.items():
        b,_=read(repo/relative,row);need(b==read(a.package/row["path"],row)[0],"all exact new source bytes unchanged")
    report=dict(schema="heptatorch.original35.retained800.fresh-source-and-profile.v1",
        status="PASS_COMPLETE_ORIGINAL_SOURCE_COPY_AND_ACTUAL_CURRENT_PROFILE_ONLY",
        source_repository=str(repo),source_package=str(a.package),source_publication=pin(source_raw),
        original_repository=str(ORIGIN/"repository"),original_catalog=pin(catalograw),
        original_files=3310,original_bytes=126219155,new_profile_files=40,
        original_source_copy_ledger=pin((out/"original-source-copy-ledger.json").read_bytes()),
        fresh_Git_index_names=pin(namesraw),fresh_Git_index_files=len(names)-1,
        complete_admission=pin((out/"profile/admission.json").read_bytes()),
        complete_profile=pin((out/"profile/profile.json").read_bytes()),
        original_supervised_processes=processes,original_phase_timeout_seconds=1200,outer_timeout_seconds=3600,
        all_original_sources_and_current_copies_reread_unchanged=True,
        full_validation_inventory_pending_original_preparation=True,
        original_validation_source=str(ORIGIN/"validation-source"),
        original35_qualified=False,same_image_F64_qualified=False,native_Torch_or_Owner_executed=False)
    put(out/"report.json",enc(report))
    print(json.dumps({k:report[k]for k in("status","original_files","original_bytes","new_profile_files","fresh_Git_index_files","complete_admission","complete_profile","original35_qualified")},sort_keys=True),flush=True)
if __name__=="__main__":main()
