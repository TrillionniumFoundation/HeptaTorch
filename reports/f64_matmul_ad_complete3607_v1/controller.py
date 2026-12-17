#!/usr/bin/env python3
import hashlib,importlib.util,inspect,json,os,pathlib,stat,sys,zipfile
ROOT=pathlib.Path("/tmp/heptatorch-root-f64-matmul-ad-cloud-v1")
OUT=pathlib.Path("/tmp/heptatorch-f64ad-complete3607-r52-v1")
HELPERS=pathlib.Path("/tmp/heptatorch-combined2806-full4648-recovered-r52-v1/source")
SUPERVISOR=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1/repository/tools/current_runtime/combined_matmul2806_v1/leaf/process.py")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),blob=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest())
def ordinary(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary original")
    raw=path.read_bytes();b=path.lstat()
    fields=lambda x:[x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns]
    need(fields(a)==fields(b),"stable full original")
    return dict(**pin(raw),mode=stat.S_IMODE(b.st_mode),identity=fields(b),nlink=b.st_nlink)
def write(path,obj):
    with path.open("x") as f:f.write(json.dumps(obj,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated controller")
OUT.mkdir(exist_ok=False);source=OUT/"source";source.mkdir()
copies=[]
for name,old in [("capture.py",HELPERS/"capture.py"),("restore.py",HELPERS/"restore.py"),("process.py",SUPERVISOR)]:
    raw=old.read_bytes();target=source/name;target.write_bytes(raw);target.chmod(stat.S_IMODE(old.stat().st_mode))
    need(target.read_bytes()==raw and target.stat().st_ino!=old.stat().st_ino,"ordinary complete helper copy")
    copies.append(dict(path=name,original=str(old),**pin(raw),mode=stat.S_IMODE(target.stat().st_mode)))
need(copies[2]["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","original supervisor")
write(OUT/"helper-copies.json",dict(files=copies,numerical_execution=False))
initial=sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file())
need(len(initial)==3607,"explicit cutoff census")
write(OUT/"cutoff.json",dict(root=str(ROOT),files=len(initial),paths=initial,new_numerical_execution=False,scope="all physical files under root at this explicit census; original failures and successors preserved"))
spec=importlib.util.spec_from_file_location("f64_archive_process",source/"process.py");process=importlib.util.module_from_spec(spec);sys.modules[spec.name]=process;spec.loader.exec_module(process)
def execute(name,argv,timeout):
    folder=OUT/name;folder.mkdir()
    request=dict(argv=argv,cwd="/tmp",timeout_seconds=timeout)
    write(folder/"request.json",request)
    inspect.signature(process.execute).bind(argv,folder,timeout,cwd="/tmp",mirror_stderr=True)
    r=process.execute(argv,folder,timeout,cwd="/tmp",mirror_stderr=True)
    need(r["argv"]==argv and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("timed_out") and not r.get("execution_error") and not r.get("cleanup_errors"),"complete actual process authority "+name)
    return r
capture=execute("capture-authority",[sys.executable,"-I","-S","-B",str(source/"capture.py"),"--root",str(ROOT),"--output",str(OUT/"package")],600)
packet=json.loads((OUT/"package/packet.json").read_bytes());manifest=json.loads((OUT/"package/files.json").read_bytes())
need(packet["file_count"]==3607 and packet["logical_bytes"]==373787693,"complete frozen cutoff")
need([r["path"] for r in manifest["files"]]==initial,"exact complete captured census")
need(sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file())==initial,"no new original file")
for r in manifest["files"]:
    need(ordinary(ROOT/r["path"])=={k:r[k] for k in ("bytes","sha256","blob","mode","identity","nlink")},"complete final original comparison "+r["path"])
write(OUT/"final-original-comparison.json",dict(status="PASS_EXACT_FULL_CUTOFF_CENSUS_BYTES_MODE_IDENTITY",files=3607,logical_bytes=373787693,new_numerical_execution=False))
packet_pin=pin((OUT/"package/packet.json").read_bytes())
restore=execute("restore-authority",[sys.executable,"-I","-S","-B",str(source/"restore.py"),"--package",str(OUT/"package"),"--packet-sha256",packet_pin["sha256"],"--output",str(OUT/"restored")],600)
rr=json.loads((OUT/"restored-restore-report.json").read_bytes())
need(rr["files"]==3607 and rr["logical_bytes"]==373787693 and rr["audit"]=={"original_path_read_attempts":0,"process_attempts":0},"independent all-original bytes modes")
report=dict(status="PASS_COMPLETE3607_ORIGINAL_CAPTURE_AND_INDEPENDENT_PHYSICAL_RESTORE",files=3607,logical_bytes=373787693,packet=packet_pin,archive=packet["archive"],capture_exit_code=capture["exit_code"],restore_exit_code=restore["exit_code"],original_path_reads_in_restore=0,new_numerical_execution=False)
write(OUT/"report.json",report)
pairs=[("package/"+p.relative_to(OUT/"package").as_posix(),p) for p in sorted((OUT/"package").rglob("*")) if p.is_file() and p.name!="complete.tar.xz"]
for sub in ("source","capture-authority","restore-authority"):
    pairs.extend((sub+"/"+p.relative_to(OUT/sub).as_posix(),p) for p in sorted((OUT/sub).rglob("*")) if p.is_file())
for name in ("helper-copies.json","cutoff.json","final-original-comparison.json","restored-restore-report.json","report.json"):
    pairs.append((name,OUT/name))
pairs.append(("controller.py",pathlib.Path(__file__)))
zip_path=OUT/"HeptaTorch-F64-matmul-AD-complete-3607-files.zip"
with zipfile.ZipFile(zip_path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,p in pairs:
        i=zipfile.ZipInfo(name,date_time=(2026,12,17,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|stat.S_IMODE(p.stat().st_mode))<<16;i.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(i,p.read_bytes())
with zipfile.ZipFile(zip_path) as z:
    need(z.namelist()==[n for n,p in pairs],"whole ZIP census")
    for n,p in pairs:need(z.read(n)==p.read_bytes() and stat.S_IMODE(z.getinfo(n).external_attr>>16)==stat.S_IMODE(p.stat().st_mode),"whole ZIP original byte/mode")
report["library_zip"]=dict(path=str(zip_path),**pin(zip_path.read_bytes()),members=len(pairs))
write(OUT/"library-proof.json",report)
print(json.dumps(report,sort_keys=True),flush=True)
