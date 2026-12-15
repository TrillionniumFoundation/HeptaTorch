import sys,json,pathlib,hashlib,shutil,os,stat,subprocess,time,traceback
P=pathlib.Path
root=P("/home/qian-qi/heptatorch-1b03-cross-add224-source-v6")
root.mkdir(exist_ok=False);os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
(root/"payload.json").write_bytes(payload_raw);(root/"driver.py").write_text(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def rec(p):
 s=p.lstat();b=p.read_bytes();t=p.lstat()
 fields=lambda q:[q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns,q.st_nlink]
 assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and fields(s)==fields(t)
 return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode),physical=fields(s))
report=dict(schema="heptatorch.cross-add224.source-stage.v1",status="STARTED",native_executed=False)
try:
 assert os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>2<<30
 original=P("/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/source")
 before={str(p.relative_to(original)):rec(p)for p in original.rglob("*")if p.is_file()}
 source=root/"source";shutil.copytree(original,source,copy_function=shutil.copyfile)
 assert {n:rec(source/n)["sha256"]for n in before}=={n:r["sha256"]for n,r in before.items()}
 for name,text in payload["files"].items():
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True);p.open("x").write(text);p.chmod(0o400)
  compile(text,str(p),"exec",dont_inherit=True,optimize=0)
 before_new={str(p.relative_to(source)):rec(p)for p in source.rglob("*")if p.is_file()}
 argv=["/usr/bin/python3.12","-I","-S","-B",str(source/"tools/current_runtime/cross_family_add_v1/compose.py"),
       "--ancestor","/data/heptatorch-1b03-unified2191-build-v1/fresh/native/runtime.hepta",
       "--parent","/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/composed/aggregate.hepta",
       "--output",str(root/"composed")]
 tick=time.monotonic()
 with (root/"compose.stdout").open("xb")as a,(root/"compose.stderr").open("xb")as b:
  done=subprocess.run(argv,cwd=root,stdin=subprocess.DEVNULL,stdout=a,stderr=b,timeout=600,check=False)
 report.update(argv=argv,exit_code=done.returncode,elapsed_seconds=time.monotonic()-tick,stdout=rec(root/"compose.stdout"),
               stderr=rec(root/"compose.stderr"),stdout_EOF=True,stderr_EOF=True)
 assert done.returncode==0

 old_path=P("/home/qian-qi/heptatorch-1b03-cross-add224-source-v4/composed/aggregate.hepta")
 old_raw=old_path.read_bytes();assert sha(old_raw)=="91bab619a4947b9d04203e29448d50c5b64d7099823a788c07b3967504ddd790"
 import re
 def bodies(raw):
  marks=list(re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(",raw))
  return {m[1].decode():raw[m.start():marks[i+1].start()if i+1<len(marks)else len(raw)]for i,m in enumerate(marks)}
 new_raw=(root/"composed/aggregate.hepta").read_bytes();a=bodies(old_raw);b=bodies(new_raw)
 assert len(a)==len(b)==2280 and a.keys()==b.keys()
 changed=[n for n in a if a[n]!=b[n]];assert changed==["cross224_public_state"],changed
 n=changed[0];assert new_raw.count(b[n])==1 and new_raw.replace(b[n],a[n],1)==old_raw
 (root/"initial-public-state.hepta").write_bytes(a[n]);(root/"corrected-public-state.hepta").write_bytes(b[n])
 report["initial2280_full_inverse"]=dict(source=rec(old_path),changed_functions=changed,
  all2279_other_functions_unchanged=True,complete_byte_inverse=True,before=rec(root/"initial-public-state.hepta"),
  after=rec(root/"corrected-public-state.hepta"))
 assert before=={str(p.relative_to(original)):rec(p)for p in original.rglob("*")if p.is_file()}
 assert before_new=={str(p.relative_to(source)):rec(p)for p in source.rglob("*")if p.is_file()}
 report.update(status="PASS_NATIVE_SOURCE_COMPOSITION_ONLY",input_census=before_new,original_census=before,
               source=rec(root/"composed/aggregate.hepta"),admission=rec(root/"composed/source-admission.json"))
except BaseException as e:report.update(status="FAIL",error=str(e),traceback=traceback.format_exc());raise
finally:save(root/"report.json",report)
print(json.dumps({k:report[k]for k in("status","exit_code","source")}))
