import base64,gzip,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert tuple(sys.version_info[:3])==(3,12,16)
P="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
assert sys.executable==P
python=Path(P);s=python.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and python.resolve()==python
python_raw=python.read_bytes();assert len(python_raw)==13363368 and hashlib.sha256(python_raw).hexdigest()=="ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796"
PROBE=Path("/tmp/heptatorch-noalias-original35-foundation-fence-review-c10d-v3")
ANCESTORS=[dict(job_id="1a28a34b07d-774e-5f73",request_digest="654298f93f0e2e4adf4c20b7160c6dc543c8654fbd363b838b11410195e91263",fence_sha256="771047aaebaf7610974ae6fce4f60efbb3924bda8c2433a34eb6f84f3fac689c",output="/tmp/heptatorch-noalias-original35-deployment-c10d-v1")]
def need(value,message):
 if not value:raise ValueError("fixed input future fence: "+message)
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def write(path,data):
 with path.open("xb")as stream:stream.write(data)
 path.chmod(0o644);need(path.read_bytes()==data,"whole evidence readback")
need(not PROBE.exists()and not PROBE.is_symlink(),"fresh fence review")
PROBE.mkdir()
write(PROBE/"executed.py",Path(__file__).read_bytes())
records=[]
for index,item in enumerate(ANCESTORS):
    job=Path('/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs')/item['job_id']
    old=Path(item['output'])
    matches=[]
    for p in job.iterdir():
        st=p.lstat()
        if stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size==820:
            raw=p.read_bytes()
            if hashlib.sha256(raw).hexdigest()==item['fence_sha256']:
                matches.append(str(p))
                write(PROBE/('%02d-official-fence.json'%index),raw)
    need(len(matches)==1,'whole fixed official fence '+item['job_id'])
    need(not old.exists() and not old.is_symlink(),'prior output absent; historical outcome remains UNKNOWN')
    rows=[]
    for name,scope in [('user',['--user']),('system',[])]:
        argv=['/usr/bin/systemctl',*scope,'show','hepta-runtime-job-'+item['job_id'],'--no-pager','--property=LoadState,ActiveState,SubState,MainPID,ExecMainPID']
        child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,check=False)
        write(PROBE/('%02d-%s.stdout'%(index,name)),child.stdout)
        write(PROBE/('%02d-%s.stderr'%(index,name)),child.stderr)
        fields=dict(line.split('=',1) for line in child.stdout.decode().splitlines() if '=' in line)
        rows.append(dict(scope=name,argv=argv,exit_code=child.returncode,fields=fields,stdout=pin(child.stdout),stderr=pin(child.stderr)))
        need(fields.get('LoadState')=='not-found' and fields.get('ActiveState')=='inactive'
             and fields.get('MainPID','0')=='0' and fields.get('ExecMainPID','0')=='0','prior unit absent in '+name+' scope')
    need(not old.exists() and not old.is_symlink(),'prior output remains absent after actual unit reads')
    records.append(dict(**item,official_fence_paths=matches,actual_unit_reads=rows,historical_outcome='UNKNOWN'))
job=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a28a34b07d-774e-5f73")
directory=job.lstat()
need((directory.st_dev,directory.st_ino,directory.st_uid)==(2050,17488369,1000),"same official retired directory")
job_members=[]
for path in sorted(job.iterdir()):
 row=path.lstat()
 need(stat.S_ISREG(row.st_mode)and row.st_nlink==1 and row.st_uid==1000,"ordinary retired job member")
 data=path.read_bytes()
 is_fence=pin(data)==dict(bytes=820,sha256="771047aaebaf7610974ae6fce4f60efbb3924bda8c2433a34eb6f84f3fac689c")
 is_lock=(row.st_dev,row.st_ino,row.st_uid,row.st_size)==(2050,17488370,1000,0)
 need(is_fence or is_lock,"no prior workload artifact; only original fixed fence and launch lock")
 job_members.append(dict(path=str(path),**pin(data),device=row.st_dev,inode=row.st_ino,mode=stat.S_IMODE(row.st_mode),role="official-fence"if is_fence else "original-launch-lock"))
need(len(job_members)==2,"entire original retired job census")
new_root="/tmp/heptatorch-noalias-original35-deployment-c10d-v3"
need(not Path(new_root).exists()and not Path(new_root).is_symlink(),"new independent deployment root")
fence_report=dict(schema="heptatorch.original-input-deployment.future-fence-review.v1",status="PASS_FUTURE_FENCE_AND_CURRENT_UNIT_ARTIFACT_READS_ONLY",
 prior_attempts=records,complete_original_job_members=job_members,new_output=new_root,historical_execution_outcome="UNKNOWN",
 original_request_replayed=False,original_preflight_source=dict(bytes=6507,sha256="07cb742ee337d0cc301dfea3c544b34f635801625515f34200d773ca2ae24cea"),
 reused_preflight_region="entire records loop through original unit/output postreads",compiler_executed=False,native_executed=False,Torch_executed=False)
write(PROBE/"report.json",(json.dumps(fence_report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=fence_report["status"],historical_execution_outcome="UNKNOWN"),sort_keys=True),flush=True)
bundle=Path("/tmp/heptatorch-noalias-original35-foundation-bundle-c10d-v2.json")
before=bundle.lstat();assert stat.S_ISREG(before.st_mode)and before.st_nlink==1 and bundle.resolve()==bundle
body=bundle.read_bytes();assert len(body)==138829 and hashlib.sha256(body).hexdigest()=="fe090175dff4dacee366b782bc88c1c336c923bb946abfb3aa90a9d77a859f2b"
assert all(getattr(bundle.lstat(),k)==getattr(before,k)for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
request=json.loads(body)
assert request["commit"]=="84ac262e22259657c9bef6c42a6b3a71a21dff18"
root=Path(new_root)
assert not root.exists() and not root.is_symlink() and root.parent.resolve()==root.parent
old=os.umask(0o022);root.mkdir();program=root/"program";program.mkdir()
pins={"foundation.py":(18829,"b17952c0a8f8809d16d6cc1d623b7a026013587fbc0f61c4530db2ed76ed9fed","4484c695b6a6cdf652d491528e9b7954d8ff9dc9"),
"foundation-manifest.json":(680860,"873fe0fe9bf60b8f471d314deacb9310a206e7945ec7f4e0706ca74379aafcd3","940269900a2070bafec56e32924a13519d605180")}
assert len(request["files"])==len(pins) and {r["name"]for r in request["files"]}==set(pins)
records=[]
for row in request["files"]:
 packed=base64.b64decode(row["gzip_base64"],validate=True)
 assert len(packed)==row["gzip_bytes"] and hashlib.sha256(packed).hexdigest()==row["gzip_sha256"]
 data=gzip.decompress(packed);wanted=pins[row["name"]]
 assert (len(data),hashlib.sha256(data).hexdigest(),hashlib.sha1(b"blob "+str(len(data)).encode()+bytes([0])+data).hexdigest())==wanted
 path=program/row["name"]
 with path.open("xb")as stream:stream.write(data)
 path.chmod(0o644);assert path.read_bytes()==data and path.lstat().st_nlink==1
 records.append(dict(path=str(path),bytes=wanted[0],sha256=wanted[1],git_blob_sha1=wanted[2],mode=stat.S_IMODE(path.stat().st_mode)))
with (root/"launch-request.json").open("xb")as stream:stream.write(body)
argv=[P,"-I","-S","-B",str(program/"foundation.py"),"--manifest",str(program/"foundation-manifest.json"),"--output",str(root/"foundation-v1")]
launch=dict(schema="heptatorch.noalias-original35.foundation-launch.v1",commit=request["commit"],files=records,original_umask=old,explicit_umask=0o022,
python=P,python_version=sys.version,argv=argv,compiler_executed=False,native_executed=False,Torch_executed=False)
with (root/"launch.json").open("x")as stream:stream.write(json.dumps(launch,sort_keys=True,indent=2)+"\n")
assert python.read_bytes()==python_raw and all(getattr(python.lstat(),k)==getattr(s,k)for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
print(json.dumps(launch,sort_keys=True),flush=True)
os.execv(P,argv)
