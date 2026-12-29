"""Apply only two fully pinned metadata leaves; preserve both old file entities.
No SOURCE, supervisor, model, compiler or native entry point is invoked.
"""
import argparse,ctypes,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
STAGE=Path(H)/"ai-source-controls-v5"
ROOT=Path(H)/"ai-source-controls-v5b-repair-v1"
EXPECTED={
 "RUN_SOURCE_INPUTS.json":("1e5a2b6f4c53a6c71816978a534e3de914e061808dd1e0f591d82340a24af7e1","6979ac5b6c96633ba7b8f379bb6e70224836676c85c69c10cf294777a9b53a1f",2194),
 "CONTROL_MANIFEST.json":("3567795f038caccb99e1c52063ee1789d529bc7af5b146a38599166e7836f5e3","70d4ab70b660553b87b6857222a25322e80d27292d4b3429ccdf54a8870aa7c4",4250)}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(values):
 d={}
 for k,v in values:need(k not in d,"unique full JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def actual_stat(s):return {k:getattr(s,k)for k in FIELDS}
def ordinary(p):
 p=Path(p);need(p.is_absolute()and".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary controlled path");return p
def read(p,expected=None):
 p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one actual regular file entity")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat();need(actual_stat(a)==actual_stat(z)==actual_stat(c),"complete stable nine-field read")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"full expected input bytes "+str(p))
 return b,actual_stat(a)
def put(p,v):
 p=ordinary(p);b=v if type(v)is bytes else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 r,s=read(p);need(r==b,"whole create-only output readback")
 return dict(path=str(p),**pin(b))
def fsync_dir(p):
 fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated exact repair")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30);os.nice(19)
 ap=argparse.ArgumentParser();ap.add_argument("--request",type=Path,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
 qr,_=read(args.request);need(pin(qr)["sha256"]==args.request_sha256,"whole fixed repair request");q=parse(qr)
 need(q["schema"]=="r47.ai-source.v5-two-metadata-atomic-repair-request.v1"and q["ready"]is True
      and q["stage"]==str(STAGE)and q["output"]==str(ROOT/"actual")
      and q["resource"]==dict(cpu_seconds=10,alarm_seconds=30,memory_bytes=268435456)
      and q["allow_SOURCE_execution"]is False,"only the authorized two metadata targets")
 self_raw,_=read(q["controller"]["path"],q["controller"]);need(Path(__file__).absolute()==Path(q["controller"]["path"]),"actual frozen repair code")
 inverse_raw,_=read(q["inverse"]["path"],q["inverse"]);inv=parse(inverse_raw)
 bundle_raw,_=read(q["before_bundle"]["path"],q["before_bundle"]);bundle=parse(bundle_raw)
 need(inv["schema"]=="r47.ai-source.v5-exact-two-metadata-IO-identity-repair.v1"and inv["stage"]==str(STAGE)
      and inv["applied"]is False and len(inv["changes"])==2 and len(inv["unchanged_members"])==21,"entire frozen two-leaf inverse")
 rows={r["name"]:r for r in bundle["files"]}
 need(bundle["stage"]==str(STAGE)and len(rows)==len(bundle["files"])==23
      and {p.relative_to(STAGE).as_posix()for p in STAGE.rglob("*")if p.is_file()}==set(rows),"all23 original actual stage members")
 before={}
 for n,r in rows.items():
  b,s=read(STAGE/n,r);need(b==r["whole_utf8"].encode(),"every original full stage byte")
  before[n]=dict(row=dict(path=str(STAGE/n),**pin(b)),stat=s)
 changes={}
 for c in inv["changes"]:
  n=c["name"];need(n in EXPECTED and n not in changes and c["path"]==str(STAGE/n),"two exact target names")
  a,z=c["before"]["whole_utf8"].encode(),c["after"]["whole_utf8"].encode();x,y,size=EXPECTED[n]
  need(pin(a)==dict(bytes=size,sha256=x)==ident(c["before"])and pin(z)==dict(bytes=size,sha256=y)==ident(c["after"])
       and a==rows[n]["whole_utf8"].encode()and len(c["edits"])==1,"both fixed complete endpoints")
  e=c["edits"][0];eb,ez=e["before"].encode(),e["after"].encode()
  need(len(eb)==len(ez)==64 and a.count(eb)==z.count(ez)==1 and a.index(eb)==e["offset"]
       and a.replace(eb,ez,1)==z and z.replace(ez,eb,1)==a,"one exact64-hex forward and reverse leaf")
  changes[n]=dict(before=a,after=z)
 need(set(changes)==set(EXPECTED),"whole exact two-target population")
 cli=parse(changes["RUN_SOURCE_INPUTS.json"]["after"]);old_cli=parse(changes["RUN_SOURCE_INPUTS.json"]["before"])
 settings=rows["IO_BINDINGS.json"];expected_settings=dict(path=str(STAGE/"IO_BINDINGS.json"),**ident(settings))
 need(cli["io_bindings"]==expected_settings and dict(old_cli,io_bindings=expected_settings)==cli,"only the stale IO identity leaf changes")
 need(cli["stage"]==old_cli["stage"]and cli["stage"]["unit"]=="heptatorch-r47-c188-page-cursor-current47-source-v5-followupv2.service","same exact unexecuted unit and command")
 need(not Path(cli["proposal_output"]).exists()and not Path(cli["actual_output"]).exists(),"both original SOURCE output roots remain absent")
 mf=parse(changes["CONTROL_MANIFEST.json"]["after"])
 need(set(mf["files"])==set(rows)-{"CONTROL_MANIFEST.json"},"complete unchanged stage membership")
 for n,r in mf["files"].items():need(r==pin(changes[n]["after"])if n in changes else r==ident(rows[n]),"complete repaired manifest "+n)
 libc=ctypes.CDLL(None,use_errno=True);exchange=libc.renameat2
 exchange.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);exchange.restype=ctypes.c_int
 def swap(a,b):
  rc=exchange(-100,os.fsencode(a),-100,os.fsencode(b),2)
  if rc:raise OSError(ctypes.get_errno(),"exact renameat2 exchange failed")
 out=ROOT/"actual";need(not out.exists(),"new create-only actual repair record");out.mkdir(parents=True)
 holding=out/"original-entities";holding.mkdir()
 started=time.monotonic();swapped=[];events=[]
 R=dict(schema="r47.ai-source.v5-two-metadata-atomic-repair-result.v1",status="STARTING",stage=str(STAGE),SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 try:
  put(out/"COMPLETE_ORIGINAL_STAGE_READBACK.json",before);put(out/"COMPLETE_EXACT_INVERSE.json",inverse_raw)
  for n,c in changes.items():
   p=holding/n;put(p,c["after"]);a=(STAGE/n).stat()
   os.chmod(p,stat.S_IMODE(a.st_mode));need(p.stat().st_uid==a.st_uid and p.stat().st_gid==a.st_gid,"candidate same original ownership")
   old_attrs={k:os.getxattr(STAGE/n,k,follow_symlinks=False)for k in os.listxattr(STAGE/n,follow_symlinks=False)}
   for k,v in old_attrs.items():os.setxattr(p,k,v,follow_symlinks=False)
   new_attrs={k:os.getxattr(p,k,follow_symlinks=False)for k in os.listxattr(p,follow_symlinks=False)}
   need(old_attrs==new_attrs,"complete extended attributes retained")
   with p.open("rb")as f:os.fsync(f.fileno())
  fsync_dir(holding);fsync_dir(out)
  for n,c in changes.items():
   old,s=read(STAGE/n);new,_=read(holding/n)
   need(old==c["before"]and s==before[n]["stat"]and new==c["after"],"exact old entity and candidate immediately before atomic exchange")
   swap(STAGE/n,holding/n);swapped.append(n);fsync_dir(STAGE);fsync_dir(holding)
   after,s2=read(STAGE/n);archived,sold=read(holding/n)
   need(after==c["after"]and archived==c["before"],"both complete bytes after atomic exchange")
   need(all(sold[k]==before[n]["stat"][k]for k in FIELDS if k!="st_ctime_ns"),"original inode entity retained with its true rename ctime")
   event=dict(name=n,original=before[n],current=dict(path=str(STAGE/n),**pin(after),stat=s2),
              preserved_original=dict(path=str(holding/n),**pin(archived),stat=sold),
              original_entity_inode_preserved=True,original_entity_ctime_recorded_not_fabricated=True)
   events.append(event);put(out/("ATOMIC_EXCHANGE_%d.json"%len(events)),event)
  final={}
  for n,r in rows.items():
   b,s=read(STAGE/n);expected=changes[n]["after"]if n in changes else r["whole_utf8"].encode()
   need(b==expected,"complete final actual stage")
   if n not in changes:need(s==before[n]["stat"],"all21 untouched file entities")
   final[n]=dict(row=dict(path=str(STAGE/n),**pin(b)),stat=s)
  need({p.relative_to(STAGE).as_posix()for p in STAGE.rglob("*")if p.is_file()}==set(rows),"no additional stage member")
  need(not Path(cli["proposal_output"]).exists()and not Path(cli["actual_output"]).exists(),"SOURCE outputs still absent")
  need(read(q["controller"]["path"],q["controller"])[0]==self_raw and read(q["inverse"]["path"],q["inverse"])[0]==inverse_raw
       and read(q["before_bundle"]["path"],q["before_bundle"])[0]==bundle_raw and read(args.request)[0]==qr,"all complete repair inputs unchanged")
  final_row=put(out/"COMPLETE_FINAL_STAGE_READBACK.json",final)
  R.update(status="PASS_EXACT_TWO_METADATA_REPAIR_ONLY",changes=events,complete_final_readback=final_row,
   all23_members_read_before_and_after=True,all21_other_files_and_entities_unchanged=True,
   all_original_code_bytes_unchanged=True,original_unit_unchanged=cli["stage"]["unit"],
   original_controller_request_and_launch_resources_unchanged=True,original_two_file_entities_preserved=True,
   exact_two64hex_leaf_inverses=True,actual_manifest=dict(path=str(STAGE/"CONTROL_MANIFEST.json"),**pin(changes["CONTROL_MANIFEST.json"]["after"])))
 except BaseException as e:
  rollback=[]
  for n in reversed(swapped):
   try:
    need(read(STAGE/n)[0]==changes[n]["after"]and read(holding/n)[0]==changes[n]["before"],"exact rollback endpoints")
    swap(STAGE/n,holding/n);fsync_dir(STAGE);fsync_dir(holding)
    need(read(STAGE/n)[0]==changes[n]["before"],"whole original restored");rollback.append(dict(name=n,restored=True))
   except BaseException as re:rollback.append(dict(name=n,restored=False,error=repr(re)))
  R.update(status="FAIL_EXACT_TWO_METADATA_REPAIR",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),rollback=rollback)
 finally:
  R["elapsed_seconds"]=time.monotonic()-started
  report=put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=report),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_EXACT_TWO_METADATA_REPAIR_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
