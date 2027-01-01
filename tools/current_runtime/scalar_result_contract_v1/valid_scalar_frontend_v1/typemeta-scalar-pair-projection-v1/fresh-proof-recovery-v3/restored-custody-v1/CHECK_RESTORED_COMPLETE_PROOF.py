#!/usr/bin/env python3
"""Re-read one already completed fixed proof and all seven transport parts; never execute its model."""
import argparse,base64,hashlib,importlib.util,io,json,os,resource,signal,stat,sys,time,traceback,zipfile
from pathlib import Path
COMMON={"bytes":17951,"sha256":"28aef3bba3cccb07ffc7d2159a5e7a943c2ba5819a19f9d714487176e96e28e4"}
ADMISSION={"bytes":10878,"sha256":"ebdb7d60bf701172fde797eb45a46a551b5586c016226a4a02ca6750318873fa"}
INDEX={"bytes":1746,"sha256":"95075af786b57eb94095227abfae7e06062688185c31490f03a71f0ee1931e1d"}
ARCHIVE={"bytes":3518209,"sha256":"3ddff4bf3f7d7243caf0c8eb4fb224a56237cd7237510407967214852abe93e0"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def nine(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single-link ordinary input");b=f.read();after=os.fstat(f.fileno())
 need(nine(before)==nine(after)==nine(p.stat())and len(b)==before.st_size,"whole stable read")
 if want:need(pin(b)=={k:want[k]for k in("bytes","sha256")},"fixed whole identity "+str(p))
 return b,dict(path=str(p),**pin(b),git_blob_sha=git(b),nine_fields=nine(before),whole_EOF=True)
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return pin(b)
def module(raw,path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def forbid(event,args):
 if event=="subprocess.Popen"or event=="os.system"or event in("os.fork","os.forkpty","os.posix_spawn")or event.startswith("os.exec")or event.startswith("socket."):raise AssertionError("read-only proof custody forbids process/network execution")
def main():
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 start=time.monotonic();root=a.input.resolve(strict=True);out=a.output.absolute();need(not out.exists(),"fresh custody output");out.mkdir(parents=True)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90),"actual original90 CPU");need(resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456),"actual original256MiB AS");need(os.getpriority(os.PRIO_PROCESS,0)==19,"actual nice19");signal.alarm(120);sys.addaudithook(forbid)
 control=Path(__file__).resolve().parent;cb,cr=read(control/"COMMON.py",COMMON);ab,ar=read(control/"ADMIT_FRESH_PAIR_PROOF.py",ADMISSION)
 C=module(cb,control/"COMMON.py","restored_pair_original_common");A=module(ab,control/"ADMIT_FRESH_PAIR_PROOF.py","restored_pair_frozen_admission")
 ib,ir=read(root/"TRANSPORT_INDEX.json",INDEX);idx=parse(ib);need(idx["archive"]==ARCHIVE and idx["complete_readback_equal"]is True and len(idx["parts"])==7,"whole original seven-part index")
 parts=[];joined=bytearray();partrows=[]
 for i,row in enumerate(idx["parts"]):
  need(row["name"]=="part-%03d.json"%i,"all ordered part names")
  raw,physical=read(root/"transport"/row["name"],row);need(git(raw)==row["git_blob_sha"],"complete transport Git identity");v=parse(raw)
  need(set(v)=={"schema","index","offset","next_offset","part","complete_archive","data_base64"}and v["schema"]=="heptatorch.complete-fixed-capsule.transport-part.v1","original full transport schema")
  data=base64.b64decode(v["data_base64"],validate=True);need(base64.b64encode(data).decode()==v["data_base64"],"canonical full base64")
  need(v["index"]==i and v["offset"]==len(joined)and v["next_offset"]==len(joined)+len(data)and v["complete_archive"]==ARCHIVE and v["part"]==pin(data),"full part offsets and bytes")
  need(len(data)==min(524288,ARCHIVE["bytes"]-len(joined)),"exact original part boundary");joined.extend(data);partrows.append(dict(physical=physical,decoded=pin(data),offset=v["offset"],next_offset=v["next_offset"]))
 archive,physical=read(root/"complete.zip",ARCHIVE);need(bytes(joined)==archive,"all seven parts recover entire original ZIP byte for byte")
 members=[]
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  names=set()
  for e in z.infolist():
   name=Path(e.filename);need(e.filename not in names and str(name)==e.filename and not name.is_absolute()and ".."not in name.parts and "\\"not in e.filename and not e.is_dir()and not(e.flag_bits&1)and not stat.S_ISLNK(e.external_attr>>16),"unique ordinary ZIP member")
   names.add(e.filename);b=z.read(e);need(len(b)==e.file_size,"complete member CRC/EOF");members.append(dict(path=e.filename,**pin(b),git_blob_sha=git(b),crc32=e.CRC,whole_CRC_EOF=True))
 need(len(members)==33 and sum(x["bytes"]for x in members)==3513367,"all original33 members")
 admission=A.admit(C,root)
 _,after=read(root/"complete.zip",ARCHIVE);need(after==physical,"whole original capsule remains same physical file")
 census=put(out/"COMPLETE_MEMBER_CENSUS.json",enc(dict(files=members,all33=True,all_member_CRC_SHA_Git_EOF=True)))
 full=put(out/"COMPLETE_ORIGINAL_ADMISSION.json",enc(admission))
 report=dict(schema="heptatorch.pair-proof.restored-custody-readback.v1",status="PASS_COMPLETE_ALREADY_EXECUTED_PAIR_PROOF_RESTORED",elapsed_seconds=time.monotonic()-start,actual_controller=read(Path(__file__).resolve())[1],controls=[cr,ar],original_index=ir,seven_parts=partrows,original_zip=physical,complete_member_census=census,complete_original_admission=full,complete_rows=admission["complete_proof"]["complete_rows"],original_model_elapsed=admission["terminal"]["elapsed_seconds"],model_executed=False,prior_model_reexecuted=False,native_executed=False,aggregate_resource_admission=False,qualification_changed=False,CPU_seconds=90,alarm_seconds=120,outer_seconds=150,address_space_bytes=268435456,nice=19,original_capture_physical_identity_not_replaced=True)
 put(out/"REPORT.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
