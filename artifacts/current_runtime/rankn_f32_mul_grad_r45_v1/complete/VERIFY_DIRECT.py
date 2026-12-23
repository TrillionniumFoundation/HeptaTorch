import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");D=R/"artifacts/current_runtime/rankn_f32_mul_grad_r45_v1/complete";OUT=R/"build/f32-mul-complete-restore-verification-direct-v1"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def physical(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
start=time.monotonic();ir=(D/"INDEX.json").read_bytes();assert pin(ir)=={"bytes":1214,"sha256":"7e0b915842a3ab0077ae58d880cdf02e736ce341d95a7791de86a50723dda4cf"};index=json.loads(ir)
mr=(D/"ARCHIVE-MANIFEST.json").read_bytes();assert pin(mr)==index["manifest"];m=json.loads(mr)
archive=D/"evidence.tar.xz";ar=archive.read_bytes();assert pin(ar)==index["archive"]
h=hashlib.sha256();total=0
for row in index["parts"]:
 b=(D/row["path"]).read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")};h.update(b);total+=len(b)
assert {"bytes":total,"sha256":h.hexdigest()}==index["archive"]
assert pin((D/"RESTORE.py").read_bytes())==index["restore"]
old_failure={"request":pin((D/"restore.request.json").read_bytes()),"stdout":pin((D/"restore.stdout").read_bytes()),"stderr":pin((D/"restore.stderr").read_bytes()),"retained":True,"reason":"Original --index restore failed creating a temporary joined stream with OSError122 disk quota. The complete archive and all parts were already written and compared; the original failure files remain unchanged."}
put(D/"VERIFY_DIRECT.py",Path(__file__).read_bytes())
argv=[sys.executable,"-I","-S","-B",str(D/"RESTORE.py"),"--archive",str(archive),"--output",str(OUT)]
put(D/"restore-direct.request.json",{"argv":argv,"archive":index["archive"],"unchanged_restore_program":index["restore"],"prior_failed_index_attempt":old_failure})
done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);put(D/"restore-direct.stdout",done.stdout);put(D/"restore-direct.stderr",done.stderr)
assert done.returncode==0,done.stderr.decode(errors="replace")
for name,row in m["members"].items():
 source=R/name;target=OUT/name;assert physical(source)==row["physical"],name
 assert stat.S_IMODE(target.stat().st_mode)==row["mode"],name
 if row["type"]=="directory":assert source.is_dir()and target.is_dir(),name
 else:
  before=physical(source);a=source.read_bytes();b=target.read_bytes();assert a==b and pin(b)=={k:row[k]for k in("bytes","sha256")},name
  assert physical(source)==before==row["physical"],name
current={}
for name in m["selected_roots"]:
 p=R/name
 for q in [p]+(list(p.rglob("*"))if p.is_dir()else[]):current[str(q.relative_to(R))]=q
assert set(current)==set(m["members"]),"complete original member population"
for name,p in current.items():assert physical(p)==m["members"][name]["physical"],name
receipt={"schema":"heptatorch.complete-content-dedup-verification.v1","status":"PASS_LOSSLESS_COMPLETE_EVIDENCE","scope":m["scope"],"index":pin(ir),"archive":index["archive"],"parts":index["parts"],"manifest":index["manifest"],"original_files":index["original_files"],"original_directories":index["original_directories"],"original_bytes":index["original_bytes"],"unique_payload_bytes":index["unique_payload_bytes"],"all_original_file_bytes_and_modes_restored_and_compared":True,"all_original_nine_physical_fields_unchanged":True,"no_selected_member_omitted":True,"restore_process":{"argv":argv,"exit_code":done.returncode,"stdout":pin(done.stdout),"stderr":pin(done.stderr)},"original_failed_index_restore_preserved":old_failure,"raw_originals_preserved":True,"elapsed_seconds":time.monotonic()-start}
put(D/"VERIFICATION.json",receipt)
publication={}
for p in sorted(D.iterdir()):
 if p.is_file()and not(p.name=="evidence.tar.xz"and len(index["parts"])>1):
  b=p.read_bytes();rel=str(p.relative_to(R));publication[rel]={"absolute_path":str(p),"repository_path":rel,**pin(b),"mode":"100644","git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
doc={"schema":"heptatorch.complete-evidence-publication.v1","status":"PASS","files":publication,"counts":{"files":len(publication),"bytes":sum(x["bytes"]for x in publication.values())},"no_git_commit_or_ref_updated":True}
put(D/"TRANSFER.json",doc)
print(json.dumps({"status":receipt["status"],"destination":str(D),"transfer":{"path":str(D/"TRANSFER.json"),**pin((D/"TRANSFER.json").read_bytes())},"archive":index["archive"],"parts":index["parts"],"index":pin(ir),"verification":pin((D/"VERIFICATION.json").read_bytes()),"original_files":index["original_files"],"directories":index["original_directories"],"original_bytes":index["original_bytes"],"publication":doc["counts"],"elapsed_seconds":receipt["elapsed_seconds"]},sort_keys=True),flush=True)
