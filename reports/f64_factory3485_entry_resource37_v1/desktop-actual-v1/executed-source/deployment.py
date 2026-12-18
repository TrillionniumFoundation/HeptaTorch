"""Deploy and capture only the complete ordinary-Python resource source proof."""
from pathlib import Path
import base64,gzip,hashlib,json,os,shutil,stat,subprocess,sys,time,traceback,zipfile
ROOT=Path("/tmp/heptatorch-entry3485-resource37-desktop-c10d-v1")
PYTHON=Path("/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12")
PYTHON_PIN=dict(bytes=13363368,sha256="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
JOIN=json.loads("{\"files\":196,\"full_bytes\":32078323,\"manifest\":{\"bytes\":76167,\"sha256\":\"949b59d76d10192e3292522c9c3416b1cca124ee481fa92f5069a399217e3da7\"},\"parts\":[{\"bytes\":786432,\"name\":\"part-000.bin\",\"offset\":0,\"sha256\":\"4215fb6e0faa07aaf5d68106f54689f174f045909c1de08156747b5b615ed4d9\",\"git_blob_sha1\":\"b44ca112ca7275e1f9cf4d1e0c4b5ea97785d09b\"},{\"bytes\":786432,\"name\":\"part-001.bin\",\"offset\":786432,\"sha256\":\"15b6d4299d3fb69c4dff68aa55c8b1a597bf1f9be313d5a04e4ad9d9033a10b1\",\"git_blob_sha1\":\"3b5af4763cb55e330ca4866b9a94bb7fcfe80064\"},{\"bytes\":786432,\"name\":\"part-002.bin\",\"offset\":1572864,\"sha256\":\"c773cca0dc59150d95884eb7784558c4d0ffb7b88b01bc87717e08d87a694b70\",\"git_blob_sha1\":\"34c8d9d531ceda1bdde04d3563d2a334dd9637fc\"},{\"bytes\":786432,\"name\":\"part-003.bin\",\"offset\":2359296,\"sha256\":\"10523b3067eca8ad05bdd5701f2b3fa76b28af4587343081635be76eb6b5293b\",\"git_blob_sha1\":\"80d5f378a28fe9c5c25af86c09c31ea02469e186\"},{\"bytes\":786432,\"name\":\"part-004.bin\",\"offset\":3145728,\"sha256\":\"da77eb1e00d92cf659c58e0e4970d6f9226b37dfe6104ded7aef93aed0df128f\",\"git_blob_sha1\":\"4da36c2122bf44627207531e2cde52e1085a61c4\"},{\"bytes\":786432,\"name\":\"part-005.bin\",\"offset\":3932160,\"sha256\":\"32a3cdfbd5e7f05b89abdad323212112ecd008efb11b5b9ed2d6138cadfbfad6\",\"git_blob_sha1\":\"b5fef30c1c731593b8b35b08e5ea187e72701cf7\"},{\"bytes\":786432,\"name\":\"part-006.bin\",\"offset\":4718592,\"sha256\":\"7ce7b9be81c11e35efc61557f09b192e14fe6fb33daf104efe5ce8057eb5d4bf\",\"git_blob_sha1\":\"72b01faa6242a50bd3e6c55cb3a8a0fb948f2103\"},{\"bytes\":786432,\"name\":\"part-007.bin\",\"offset\":5505024,\"sha256\":\"c5b9527c18c2a16a290c938c78e27c45e21b2c3424419d67efd0c57bba420a54\",\"git_blob_sha1\":\"017e38eb55a3af15f7dfb5d5388469b0bc657593\"},{\"bytes\":71751,\"name\":\"part-008.bin\",\"offset\":6291456,\"sha256\":\"fbc78aa21020ccbd3e8c2489dd8850e6ae310d5c84b9c80949b24fd2d4d99874\",\"git_blob_sha1\":\"681ca951d690c8d07ff8018d6b5945712000fa70\"}],\"status\":\"SOURCE_ONLY_DEPLOYMENT_CAPSULE_WITH_TWO_FAILED_LOCAL_ATTEMPTS\",\"zip\":{\"bytes\":6363207,\"name\":\"complete-source-inputs.zip\",\"sha256\":\"c4236ae3230621085562b56581c6525c507de38f7df8a66e0a7187fdadb0dd42\"},\"source_proof_passed\":false,\"desktop_source_job_started\":false,\"compiler_executed\":false,\"native_executed\":false,\"Torch_executed\":false,\"original_child_budget\":{\"wall_seconds\":300,\"cpu_seconds\":300,\"memory_max_bytes\":4294967296,\"cpu_count\":1,\"nice\":10},\"local_attempts\":[{\"session_id\":26306,\"terminal_chunk\":\"44cb16\",\"returncode\":-9,\"seconds\":7.918354161000025,\"timed_out\":false,\"stdout_bytes\":0,\"stderr_bytes\":0,\"both_eof\":true},{\"session_id\":40122,\"terminal_chunk\":\"b9efb7\",\"returncode\":-9,\"seconds\":31.252931802002422,\"timed_out\":false,\"stdout_bytes\":0,\"stderr_bytes\":0,\"both_eof\":true}],\"actual_source\":{\"bytes\":11582524,\"sha256\":\"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8\"},\"parent_subject\":{\"bytes\":11582508,\"sha256\":\"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f\"},\"notes\":[\"The source capsule contains all196 whole files and both failed local attempts.\",\"No SIGKILL cause is asserted. The second attempt records global oom_kill observations.\",\"The remote full source check has not been started at this checkpoint.\"]}")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("entry3485 desktop source capture: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b,mode=0o644):
 need(not p.exists() and not p.is_symlink(),"fresh file "+str(p));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b,"whole write")
def whole(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.resolve(strict=True)==p,"one regular input")
 b=p.read_bytes();t=p.lstat()
 need(len(b)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in FIELDS),"whole stable input")
 return b,dict(**pin(b),physical={k:getattr(t,k) for k in FIELDS})
def run(label,argv,timeout):
 out=ROOT/"transport"/label;out.mkdir(parents=True)
 write(out/"request.json",js(dict(command=argv,timeout_seconds=timeout)))
 started=time.monotonic();timed=False
 with (out/"stdout").open("xb") as stdout,(out/"stderr").open("xb") as stderr:
  child=subprocess.Popen(argv,stdout=stdout,stderr=stderr,cwd=ROOT)
  try:code=child.wait(timeout=timeout)
  except subprocess.TimeoutExpired:timed=True;child.kill();code=child.wait()
 result=dict(returncode=code,timed_out=timed,seconds=time.monotonic()-started,
  stdout=dict(**pin((out/"stdout").read_bytes()),eof=True),stderr=dict(**pin((out/"stderr").read_bytes()),eof=True))
 write(out/"terminal.json",js(result))
 return result,(out/"stdout").read_bytes(),(out/"stderr").read_bytes()
def archive():
 dest=ROOT/"complete-originals.zip"
 paths=sorted(p for p in ROOT.rglob("*") if p!=dest and (p.is_file() or p.is_symlink()))
 rows=[]
 for p in paths:
  s=p.lstat();rel=p.relative_to(ROOT).as_posix()
  if stat.S_ISLNK(s.st_mode):
   need(rel.endswith(("/physical-refusals/symlink.py","/new-physical-controls/source-link.py")),
        "only the original explicit negative-control symbolic links")
   b=os.readlink(p).encode();kind="symlink"
  else:
   b,_=whole(p);kind="regular"
  rows.append(dict(path=rel,kind=kind,bytes=len(b),sha256=pin(b)["sha256"],mode=stat.S_IMODE(s.st_mode)))
 manifest=js(dict(schema="heptatorch.entry-resource37.complete-actual-originals.v1",files=rows,
  all_files_in_original_root_included=True,native_executed=False,Torch_executed=False))
 with zipfile.ZipFile(dest,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  z.writestr("complete-file-manifest.json",manifest)
  for p,row in zip(paths,rows):
   b=os.readlink(p).encode() if row["kind"]=="symlink" else whole(p)[0]
   need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"input unchanged during packaging")
   info=zipfile.ZipInfo("tree/"+row["path"]);info.create_system=3
   info.external_attr=((stat.S_IFLNK if row["kind"]=="symlink" else stat.S_IFREG)|row["mode"])<<16
   info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 with zipfile.ZipFile(dest) as z:
  need(z.testzip() is None and z.read("complete-file-manifest.json")==manifest,"whole ZIP CRC")
  need(len(z.infolist())==len(rows)+1,"all original files, exactly")
  for row in rows:
   i=z.getinfo("tree/"+row["path"]);b=z.read(i)
   need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(i.external_attr>>16)==row["mode"],
        "complete member bytes and mode")
   expected=stat.S_IFLNK if row["kind"]=="symlink" else stat.S_IFREG
   need(stat.S_IFMT(i.external_attr>>16)==expected,"complete member type")
 for p,row in zip(paths,rows):
  b=os.readlink(p).encode() if row["kind"]=="symlink" else whole(p)[0]
  need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"all original files still unchanged")
 b,_=whole(dest)
 result=dict(path=str(dest),**pin(b),files=len(rows),regular_files=sum(r["kind"]=="regular" for r in rows),
  negative_symlinks=sum(r["kind"]=="symlink" for r in rows),full_bytes=sum(r["bytes"] for r in rows),
  manifest=pin(manifest),whole_member_bytes_modes_crc_and_eof=True,original_inputs_unchanged=True)
 write(ROOT/"archive-receipt.json",js(result));return result
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated ordinary Python only")
 need(not ROOT.exists(),"fresh remote source identity")
 ROOT.mkdir();result=dict(status="FAIL_DESKTOP_ENTRY3485_SOURCE",source_only=True,native_executed=False,Torch_executed=False)
 try:
  self_bytes,_=whole(Path(__file__).absolute())
  need(git(self_bytes)==sys.argv[1],"entire actual deployment program equals its fixed Git object")
  write(ROOT/"deployment.py",self_bytes);write(ROOT/"join.json",js(JOIN))
  py,pybefore=whole(PYTHON);need(pin(py)==PYTHON_PIN,"exact original CPython3.12.16 executable")
  version,stdout,stderr=run("python-version",[str(PYTHON),"-I","-S","-B","-c",
   "import sys,json; assert sys.implementation.name=='cpython' and sys.version_info[:3]==(3,12,16); print(json.dumps({'version':sys.version,'executable':sys.executable}))"],30)
  need(version["returncode"]==0 and not version["timed_out"] and not stderr,"actual fixed Python version")
  gh=shutil.which("gh");need(gh is not None,"existing authorized GitHub CLI")
  rate,raw,stderr=run("natural-rate",[gh,"api","rate_limit"],60)
  need(rate["returncode"]==0 and not rate["timed_out"] and not stderr,"ordinary existing credential read")
  quota=json.loads(raw)["resources"]["core"]
  write(ROOT/"natural-rate.json",js(quota))
  need(quota["remaining"]>=len(JOIN["parts"])+3,"natural quota sufficient before ordinary immutable GETs")
  parts=[];downloads=ROOT/"downloads";downloads.mkdir()
  for index,row in enumerate(JOIN["parts"]):
   receipt,raw,stderr=run("part-%03d"%index,[gh,"api","repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+row["git_blob_sha1"]],120)
   need(receipt["returncode"]==0 and not receipt["timed_out"] and not stderr,"complete original blob GET")
   payload=json.loads(raw);need(payload["sha"]==row["git_blob_sha1"] and payload["encoding"]=="base64","immutable original Git blob")
   b=base64.b64decode("".join(payload["content"].split()),validate=True)
   need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and git(b)==row["git_blob_sha1"] and len(b)==payload["size"],"all part bytes")
   p=downloads/row["name"];write(p,b);parts.append(p)
  complete=b"".join(whole(p)[0] for p in parts)
  need(pin(complete)=={k:JOIN["zip"][k] for k in ("bytes","sha256")},"the complete original ZIP")
  capsule=ROOT/"complete-source-inputs.zip";write(capsule,complete)
  tree=ROOT/"tree";tree.mkdir()
  with zipfile.ZipFile(capsule) as z:
   need(z.testzip() is None,"all source ZIP CRC")
   manifest_raw=z.read("complete-file-manifest.json")
   need(pin(manifest_raw)==JOIN["manifest"],"complete source manifest")
   manifest=json.loads(manifest_raw)
   need(manifest["count"]==JOIN["files"]==196 and manifest["full_bytes"]==JOIN["full_bytes"],"all196 original source/failure files")
   need(len(z.infolist())==197 and len({i.filename for i in z.infolist()})==197,"exact source ZIP population")
   expected={"complete-file-manifest.json"}|{"tree/"+r["path"] for r in manifest["files"]}
   need(set(z.namelist())==expected,"no missing or extra source ZIP entries")
   for row in manifest["files"]:
    rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"strict complete source path")
    info=z.getinfo("tree/"+row["path"]);need(stat.S_ISREG(info.external_attr>>16),"source capsule contains only regular originals")
    b=z.read(info);need(pin(b)=={k:row[k] for k in ("bytes","sha256")} and stat.S_IMODE(info.external_attr>>16)==row["mode"],"whole source bytes and modes")
    write(tree/rel,b,row["mode"])
  inputbefore={r["path"]:whole(tree/r["path"])[1] for r in manifest["files"]}
  write(ROOT/"deployment-readback.json",js(dict(status="PASS_ALL196_COMPLETE_SOURCE_INPUTS",inputbefore=inputbefore,
    full_zip=pin(complete),python=pybefore,resource_meminfo=Path("/proc/meminfo").read_text(),
    disk_free=shutil.disk_usage(ROOT).free,native_executed=False,Torch_executed=False)))
  old=whole(tree/"run_entry_resource.py")[0]
  need(pin(old)==dict(bytes=2518,sha256="98372e6acc9dbd841b55b93cad2a36c3e2cc73d1111d094b1bf1fb9a5a23724d"),"whole original300s supervisor")
  before=b'OUT=ROOT/"actual-process-v1"';after=b'OUT=ROOT/"desktop-actual-v1"'
  need(old.count(before)==1 and after not in old,"unique new output identity")
  new=old.replace(before,after,1);need(new.replace(after,before,1)==old,"whole original supervisor inverse")
  write(tree/"run_desktop_resource.py",new)
  write(ROOT/"desktop-supervisor-inverse.json",js(dict(before=pin(old),after=pin(new),
   complete_old_bytes_recovered=True,only_output_directory_changed=True,wall_seconds=300,
   cpu_seconds=300,memory_max_bytes=4294967296,cpu_count=1,nice=10)))
  actual,stdout,stderr=run("actual-source-supervisor",[str(PYTHON),"-I","-S","-B",str(tree/"run_desktop_resource.py")],330)
  inputafter={r["path"]:whole(tree/r["path"])[1] for r in manifest["files"]}
  need(inputbefore==inputafter and whole(PYTHON)[1]==pybefore,"every original input and exact interpreter unchanged")
  terminal_path=tree/"desktop-actual-v1/terminal.json"
  terminal=json.loads(whole(terminal_path)[0]) if terminal_path.exists() else None
  summary_path=tree/"desktop-actual-v1/proof/summary.json"
  summary=json.loads(whole(summary_path)[0]) if summary_path.exists() else None
  success=actual["returncode"]==0 and not actual["timed_out"] and not stderr and terminal is not None and terminal["returncode"]==0 and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0 and summary is not None and summary["status"]=="PASS_COMPLETE_ENTRY3485_RESOURCE37_SOURCE_ONLY"
  result.update(status="PASS_COMPLETE_DESKTOP_ENTRY3485_SOURCE" if success else "FAIL_COMPLETE_DESKTOP_ENTRY3485_SOURCE",
   outer_source_process=actual,original_child_terminal=terminal,complete_summary=summary,
   all196_original_inputs_unchanged=True,interpreter_unchanged=True,actual_cold_profile_supplied=False)
 except BaseException:
  result.update(error=traceback.format_exc())
 write(ROOT/"result.json",js(result))
 saved=archive()
 print(json.dumps(dict(status=result["status"],result=str(ROOT/"result.json"),archive=saved,
  source_only=True,native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_COMPLETE_DESKTOP_ENTRY3485_SOURCE" else 1
if __name__=="__main__":raise SystemExit(main())
