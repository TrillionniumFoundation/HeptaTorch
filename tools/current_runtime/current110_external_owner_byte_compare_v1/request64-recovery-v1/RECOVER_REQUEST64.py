#!/usr/bin/env python3
"""Recover exact already-measured request and machine bytes; never execute native tools."""
import argparse,hashlib,json,os,resource,runpy,signal,stat,struct,time,traceback
from pathlib import Path
MANIFEST={"bytes":160184,"sha256":"97ef98435a8b8bd79f589d30b211c246bae33c9676ba91f1243ee24e5e586a2d"}
PARENT_REQUEST={"bytes":20700500,"sha256":"9f0969e952e8e3f5f0b762359149eb5b3c304ed28122decc0979ff8b7b722e5f"}
EXPECTED={
 "REPORT.json":{"bytes":86531,"sha256":"8598b8716243a0e1f087cbadf38fb8e01b4ae79579878697912d8e9a930b71c1"},
 "PARENT_BUILD.json":{"bytes":104191,"sha256":"fd5edd39a3051249391c84be39278fbc5c0d213d9d949e8a58f718ffbb673a13"},
 "ALL64_BINDINGS.json":{"bytes":41011,"sha256":"ab81093b0b5cc62886efa8e0f390a1d1cd26b2d6d6eed1b73c9b57771b3f59ee"},
 "FULL_STACK.before.json":{"bytes":168008,"sha256":"1abb711409d38248ad3be13ccf5e7fc7b96b51f066f25505cf09981ab5b312e1"},
 "FULL_STACK.after.json":{"bytes":168008,"sha256":"ecc4162ca917c96b5d54d81f28458cea6ad3821fcdc03a6796bbf1b54c836f36"}
}
RECOVERED={
 "FULL64_MACHINE.before.json":{"bytes":3035169,"sha256":"dd1df37c57822a3945317fceaabf3bedc9d25516f991b9182c9fcd2d9448a61b"},
 "FULL64_MACHINE.after.json":{"bytes":3035184,"sha256":"00d87a42d07af86d8956b620b1614a1b5c3cca6a83caa3e0c2f992f2ae431000"},
 "link.request.bin":{"bytes":20702268,"sha256":"d2f4c01fb92847f40830d9c2e2caacb422a57349109c34a3124589fc3cb70c79"}
}
TARGET="native_f32_graph_external_owner_r46_v1"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def unique(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique)
def version(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,w=None):
 p=p.absolute();need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary complete input")
 with p.open("rb")as h:
  a=os.fstat(h.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");b=h.read();z=os.fstat(h.fileno())
 need(version(a)==version(z)==version(p.stat())and len(b)==a.st_size,"stable complete input")
 if w is not None:
  need(pin(b)=={k:w[k]for k in("bytes","sha256")},"complete input digest "+str(p))
  if "git_blob_sha"in w:need(git(b)==w["git_blob_sha"],"complete Git body")
 row={"path":str(p),**pin(b),"version":list(version(z))}
 if str(p)in WATCH:need(WATCH[str(p)]==row,"whole input version unchanged")
 else:WATCH[str(p)]=row
 return b
def safe(root,name):
 p=Path(name);need(not p.is_absolute()and p.as_posix()==name and".."not in p.parts,"closed relative path");return root/p
def put(p,b,w=None):
 if w is not None:need(pin(b)=={k:w[k]for k in("bytes","sha256")},"exact historical output "+str(p))
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary output path");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as h:h.write(b);h.flush();os.fsync(h.fileno())
 need(p.read_bytes()==b,"whole recovered output")
 return {"path":str(p),**pin(b),"git_blob_sha":git(b)}
def request(objects):return b"HIACGS01"+struct.pack("<3Q",len(objects),4,0)+b"step"+b"".join(struct.pack("<Q",len(obj))+obj for obj in objects)
def decode_request(b,units,limits):
 need(len(b)<=limits["link_bytes"]and b[:8]==b"HIACGS01"and len(b)>=36,"complete original bounded request")
 need(struct.unpack_from("<3Q",b,8)==(64,4,0)and b[32:36]==b"step","exact original64 entry and flags")
 objects=[];offset=36;seen=set()
 for row in units:
  name=row["name"];need(name not in seen,"unique original unit");seen.add(name)
  need(offset+8<=len(b),"whole object length");n=struct.unpack_from("<Q",b,offset)[0];offset+=8
  need(n<=limits["object_bytes"]and n==row["object_bytes"]and offset+n<=len(b),"complete bounded original object")
  obj=b[offset:offset+n];offset+=n
  need(pin(obj)=={"bytes":row["object_bytes"],"sha256":row["object_sha256"]},"all original64 object digests "+name)
  need(len(obj)>=64 and obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",obj,16)==(1,62),"complete original ELF object")
  objects.append(obj)
 need(len(objects)==64 and offset==len(b)and request(objects)==b,"entire64 request with no pending or extra byte")
 return objects
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--parent-request",type=Path,required=True);ap.add_argument("--restored252",type=Path,required=True);ap.add_argument("--capsule-manifest",type=Path,required=True);ap.add_argument("--frozen-link-reports",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));os.nice(19)
 def alarm(signum,frame):raise TimeoutError("original pure-reader 90-second wall budget")
 signal.signal(signal.SIGALRM,alarm);signal.alarm(90);start=time.monotonic();out=a.output.absolute();need(not out.exists(),"fresh recovery output");out.mkdir(parents=True);code=1
 report={"schema":"heptatorch.external-owner.whole-request64-and-machine-custody-recovery.v1","status":"CHECKING","native_tools_executed":False,"subprocesses_started":0,"new_build_or_link":False,"fresh65_qualification":False,"aggregate_cgroup_qualification":False,"runtime_qualification":False,"historical_process_records_replayed":False,"historical_file_versions_assigned":False,"full_prefix_gzip_CRC_or_EOF_inherited":False,"readback_resources":{"cpu_seconds":60,"wall_seconds":90,"address_space_bytes":1073741824},"native_image_raw_recovered":False}
 try:
  frozen={n:read(a.frozen_link_reports/n,w)for n,w in EXPECTED.items()};actual=parse(frozen["REPORT.json"]);parent=parse(frozen["PARENT_BUILD.json"])
  need(actual["status"]=="PASS_COMPLETE64_STACK_AND_ONE_ACTUAL_LINK"and actual["old_request"]==PARENT_REQUEST and actual["new_request"]==RECOVERED["link.request.bin"],"complete historical actual link result")
  need(parent["status"]=="PASS_NATIVE_BUILD_ONLY"and len(parent["units"])==64 and len(parent["processes"])==65,"original parent build population")
  need(all(r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 for r in parent["processes"]),"historical65 complete terminal records")
  manifest=parse(read(a.capsule_manifest,MANIFEST));need(len(manifest["files"])==252,"all252 frozen logical bodies");complete={}
  for r in manifest["files"]:
   need(r["path"]not in complete,"unique capsule logical body");complete[r["path"]]=read(safe(a.restored252,r["path"]),r)
  profiles={label:parse(complete[label+"/PROFILE.json"])for label in("parent112","successor112")}
  need(pin(complete["successor112/PROFILE.json"])==actual["candidate_profile"],"exact measured successor profile")
  oldp=profiles["parent112"];newp=profiles["successor112"];need(oldp["original14_limits"]==newp["original14_limits"]==parent["limits"]==actual["original14_limits"],"all14 original caps")
  limits=parent["limits"];pb=a.restored252/"parent112";sb=a.restored252/"successor112"
  need(oldp["builder"]==newp["builder"]and complete["parent112/"+oldp["builder"]["path"]]==complete["successor112/"+newp["builder"]["path"]],"one complete unchanged builder")
  M=runpy.run_path(str(sb/newp["builder"]["path"]),run_name="_fixed_original_source_checker")
  need(M["LIMITS"]==limits,"whole original limit table")
  before_runtime,before_units,before_summary=M["check_sources"](parse(complete["parent112/"+oldp["source_manifest"]]),(pb/oldp["source_manifest"]).parent,M["read_file"])
  after_runtime,after_units,after_summary=M["check_sources"](parse(complete["successor112/"+newp["source_manifest"]]),(sb/newp["source_manifest"]).parent,M["read_file"])
  need(len(before_units)==len(after_units)==64 and {k:after_summary[k]for k in("functions","blocks","instructions","units_planned")}==newp["source_counts"],"complete two-source64 checks")
  need(pin(before_runtime)=={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}and pin(after_runtime)=={"bytes":15679548,"sha256":"deddf170718032bc67c9ba293b0bffe17262dbcc99f351e07eddfe060d619356"},"full exact runtime pair")
  inspector=complete["controls/native/inspect_stack.py"];need(pin(inspector)=={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"whole unchanged machine inspector")
  I={};exec(compile(inspector,"<fixed-original-machine-inspector>","exec"),I)
  old_request=read(a.parent_request,PARENT_REQUEST);oldobjects=decode_request(old_request,parent["units"],limits)
  new27=complete["native-unit27/OBJECT.after.o"];need(pin(new27)=={"bytes":997616,"sha256":"1204211b48f1dc14470dabb19b5137f20cd919be923ab5f3e067e8d49e206076"},"whole actual prior unit27 object")
  oldviews=[];newviews=[];newobjects=[];bindings=[];recovered=[]
  for index,(before,after,historical,obj)in enumerate(zip(before_units,after_units,parent["units"],oldobjects)):
   be,bs,bparse=before;ae,src,aparse=after;name=be["name"];need(name==ae["name"]==historical["name"],"exact original64 source/object order")
   need(pin(bs)["sha256"]==historical["source_sha256"],"whole original source bound to object "+name)
   if name=="scan3920v1_27":
    use=new27;need(bs==complete["native-unit27/SOURCE.before.hepta"]and src==complete["native-unit27/SOURCE.after.hepta"]and obj==complete["native-unit27/OBJECT.before.o"],"complete prior actual unit27 relation")
   else:use=obj;need(bs==src,"unchanged whole63 source "+name)
   oldviews.append(I["inspect"](bs,obj));newviews.append(I["inspect"](src,use));newobjects.append(use)
   bindings.append({"name":name,"source_before":pin(bs),"source_after":pin(src),"object_before":pin(obj),"object_after":pin(use),"object_provenance":"separate_single_unit27_actual_compilation"if name=="scan3920v1_27"else"fixed_parent_actual_full65"})
   recovered.append(put(out/"parent64-objects"/(name+".o"),obj,{"bytes":historical["object_bytes"],"sha256":historical["object_sha256"]}))
  oldstack=I["longest"](oldviews);newstack=I["longest"](newviews)
  need({k:v for k,v in oldstack.items()if k!="per_function_path_bytes"}==parent["stack"],"entire original measured stack")
  need(newstack["maximum_path_bytes"]<=limits["stack_path_bytes"]and newstack["required_stack_bytes"]<=limits["stack_bytes"],"same full original stack limits")
  outputs={"FULL64_MACHINE.before.json":enc(oldviews),"FULL64_MACHINE.after.json":enc(newviews),"FULL_STACK.before.json":enc(oldstack),"FULL_STACK.after.json":enc(newstack),"ALL64_BINDINGS.json":enc(bindings),"link.request.bin":request(newobjects)}
  for name,b in outputs.items():
   expected=RECOVERED[name]if name in RECOVERED else EXPECTED[name]
   if name in frozen:need(b==frozen[name],"entire frozen original result byte equality")
   recovered.append(put(out/name,b,expected))
  need(len(bindings)==64 and len(newobjects)==64,"full original populations unchanged")
  for row in list(WATCH.values()):read(Path(row["path"]),row)
  report.update(status="PASS_ALL64_ORIGINAL_OBJECTS_AND_EXACT_HISTORICAL_REQUEST_MACHINE_BYTES",elapsed_seconds=time.monotonic()-start,all_inputs_unchanged=True,source_capsule_logical_files=252,parent_request=PARENT_REQUEST,recovered=recovered,whole_old_new_machine_records_equal_to_prior_measured_pins=True,whole_successor_request_equal_to_prior_measured_pin=True,before_stack={k:v for k,v in oldstack.items()if k!="per_function_path_bytes"},after_stack={k:v for k,v in newstack.items()if k!="per_function_path_bytes"},historical_native_image_expected=actual["native"],native_image_raw_recovered=False,historical_actual_link_report=EXPECTED["REPORT.json"],all_input_bindings=list(WATCH.values()));code=0
 except BaseException as error:report.update(status="FAIL_CUSTODY_RECOVERY",elapsed_seconds=time.monotonic()-start,error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
 finally:
  raw=enc(report);put(out/"RECOVERY_REPORT.json",raw);signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(raw),"native_tools_executed":False,"elapsed_seconds":time.monotonic()-start},sort_keys=True))
 return code
if __name__=="__main__":raise SystemExit(main())
