#!/usr/bin/env python3
"""Strict complete original artifact restoration; executes no archived program."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
TRANSPORT={"bytes":63480,"sha256":"aadc2f9813d4abcb2689adf8fcc71506eb93f706a009d327f811b99837a050fe","git_blob_sha":"32f1bc32cdc468e34e7ebac83431d9d261667824"}
ARCHIVE={"bytes":24552329,"git_blob_sha":"552fa32084853ad3617e521d666724f31c041f36","sha256":"493ede0404373b3cc0e298a5502b1a3176bf52bff12ac93b4e1d02c4f8896961"}
CENSUS={"bytes":141366,"git_blob_sha":"3ada58833e6920fc1d441d1b96e98e3e14969c8e","name":"COMPLETE_ARTIFACT_READBACK.json","sha256":"58ad928862138cb10d36c0ed7b6b494cca3ab8f2935a87ca3e6658f35db272cc"}
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(v):raise ValueError("nonfinite JSON")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def version(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p,w=None,watch=True):
 p=Path(p);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"ordinary absolute path")
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 with os.fdopen(fd,"rb")as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size<=(ARCHIVE["bytes"]if w==ARCHIVE else 70000000),"bounded ordinary single-link file")
  b=f.read(before.st_size+1);need(len(b)==before.st_size and f.read(1)==b"","whole input EOF")
  need(version(before)==version(os.fstat(f.fileno()))==version(p.lstat()),"same complete physical input")
 h=pin(b)
 if w:need(h=={k:w[k]for k in("bytes","sha256","git_blob_sha")},"whole exact input identity")
 row={"path":str(p),**h,"physical":version(before)}
 if watch:
  if str(p)in WATCH:need(WATCH[str(p)]==row,"unchanged original input entity")
  WATCH[str(p)]=row
 return b,row
def relative(root,name):
 q=PurePosixPath(name);need(type(name)is str and q.as_posix()==name and not q.is_absolute()and ".."not in q.parts and "\\"not in name and "\0"not in name,"canonical safe member name")
 return root.joinpath(*q.parts)
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only inverse")
 p.chmod(mode);actual,row=read(p,pin(b),False);need(actual==b and stat.S_IMODE(p.stat().st_mode)==mode,"whole output bytes and mode")
 return row
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--transport",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--persistent-report",type=Path,required=True);x=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time();x.transport=x.transport.absolute();x.output=x.output.absolute();x.persistent_report=x.persistent_report.absolute()
 need(not any(p.is_symlink()for p in(x.output,*x.output.parents)),"ordinary new output path");x.output.mkdir(exist_ok=False)
 tb,_=read(x.transport/"TRANSPORT.json",TRANSPORT);t=parse(tb)
 need(t["schema"]=="heptatorch.original-GitHub-artifact-lossless-transport.v1"and t["run_id"]==53245903493 and t["attempt"]==1 and t["artifact_id"]==18444481654 and t["head"]=="a4e1554f4725edb98b9979d4bf8cb30694b83446"and t["original_run_conclusion"]=="success","exact original single run")
 need(t["archive"]==ARCHIVE and t["file_count"]==397 and t["decoded_bytes"]==130480266 and t["part_count"]==len(t["parts"])==125 and t["chunk_bytes"]==196608,"entire frozen population")
 cb,_=read(x.transport/"COMPLETE_ARTIFACT_READBACK.json",CENSUS);c=parse(cb);expected={r["path"]:r for r in c["files"]}
 need(len(expected)==397 and c["archive"]==ARCHIVE and c["decoded_bytes"]==130480266,"complete independent original census")
 need({p.name for p in x.transport.iterdir()}=={"TRANSPORT.json","COMPLETE_ARTIFACT_READBACK.json"}|{r["name"]for r in t["parts"]},"all and only complete650 carrier files")
 archive=x.output/"ORIGINAL_ARTIFACT.zip";position=0;joined_sha=hashlib.sha256();joined_git=hashlib.sha1(b"blob "+str(ARCHIVE["bytes"]).encode()+b"\0");parts=[]
 with archive.open("xb")as out:
  for i,row in enumerate(t["parts"]):
   need(type(row["index"])is int and row["index"]==i and type(row["offset"])is int and row["offset"]==position and row["name"]=="part-"+str(i).zfill(4)+".json","exact ordered carrier")
   eb,physical=read(relative(x.transport,row["name"]),row["encoded"]);e=parse(eb)
   need(e["schema"]=="heptatorch.original-GitHub-artifact-lossless-part.v1"and e["run_id"]==53245903493 and e["attempt"]==1 and e["artifact_id"]==18444481654 and e["archive"]==ARCHIVE and e["index"]==i and e["offset"]==position and e["decoded"]==row["decoded"],"whole exact carrier role")
   body=base64.b64decode(e["base64"],validate=True);need(base64.b64encode(body).decode()==e["base64"]and pin(body)==row["decoded"]and len(body)==min(196608,ARCHIVE["bytes"]-position),"complete canonical base64 inverse")
   need(out.write(body)==len(body),"whole original compressed sequence");joined_sha.update(body);joined_git.update(body);position+=len(body);parts.append(physical)
 need(position==ARCHIVE["bytes"]and joined_sha.hexdigest()==ARCHIVE["sha256"]and joined_git.hexdigest()==ARCHIVE["git_blob_sha"],"complete exact archive EOF and hash")
 raw,_=read(archive,ARCHIVE,False);members=[];decoded=0
 with zipfile.ZipFile(archive)as z:
  infos=z.infolist();need(len(infos)==397 and len({i.filename for i in infos})==397 and {i.filename for i in infos}==set(expected)and sum(i.file_size for i in infos)==130480266,"all397 exact original members")
  for i in infos:
   q=relative(x.output/"restored",i.filename);want=expected[i.filename];mode=i.external_attr>>16
   need(stat.S_ISREG(mode)and not i.is_dir()and i.compress_type==8 and i.external_attr==want["external_attributes"]and i.compress_size==want["compressed_bytes"]and i.CRC==want["zip_CRC32"],"exact original storage mode and CRC census")
   h=struct.unpack_from("<IHHHHHIIIHH",raw,i.header_offset);need(h[0]==0x04034b50 and h[3]==8 and not h[2]&1,"ordinary original local header")
   offset=i.header_offset+30+h[-2]+h[-1];need(offset+i.compress_size<=z.start_dir,"complete raw compressed member extent")
   dz=zlib.decompressobj(-15);body=dz.decompress(raw[offset:offset+i.compress_size],i.file_size+1)+dz.flush()
   need(dz.eof and not dz.unused_data and not dz.unconsumed_tail and body==z.read(i),"independent whole raw DEFLATE EOF and ZIP CRC")
   need(len(body)==i.file_size and zlib.crc32(body)==i.CRC and pin(body)=={k:want[k]for k in("bytes","sha256","git_blob_sha")},"whole original decoded byte identity")
   actual=put(q,body,stat.S_IMODE(mode));members.append({"name":i.filename,"original_archive_identity":want,"new_entity":actual,"original_physical_identity_inherited":False});decoded+=len(body)
 need(decoded==130480266 and read(archive,ARCHIVE,False)[0]==raw,"complete output population and entire archive recheck")
 for p,row in list(WATCH.items()):need(read(Path(p),row)[1]==row,"every complete input unchanged")
 report={"schema":"heptatorch.integrated240d-ci53245903493.all125-full-original-artifact-inverse.v1","status":"PASS_ALL125_PARTS_AND_ALL397_ORIGINAL_MEMBERS_COMPLETE_INVERSE","archive":ARCHIVE,"transport":TRANSPORT,"census":CENSUS,"run_id":53245903493,"attempt":1,"original_run_conclusion":"success","file_count":397,"decoded_bytes":decoded,"all125_input_entities":parts,"all397_original_members_and_new_entities":members,"all_CRC_SHA256_GitSHA_DEFLATE_EOF_original_modes":True,"original_JSON_bytes_unmodified":True,"original_64bit_stat_values_not_reserialized":True,"original_physical_identity_inherited":False,"original_CI_retried":False,"archived_programs_executed":False,"native_or_VM_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU":60,"wall":90,"AS":536870912,"nice":19}}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"full original inverse budget")
 rb=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();put(x.output/"REPORT.json",rb);rp=put(x.persistent_report,rb);signal.alarm(0)
 print(json.dumps({"status":report["status"],"members":397,"decoded_bytes":decoded,"report":{k:rp[k]for k in("bytes","sha256","git_blob_sha")}},sort_keys=True))
if __name__=="__main__":main()
