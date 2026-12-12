#!/usr/bin/env python3
"""Unchanged original96 selection and three independently observed Torch cases.
No HIA or native output supplies an expectation; original spec indices stay intact.
"""
import collections,hashlib,json,stat
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
REF=B/"rankn-i64-dims-reference-recovery-v1/observations.jsonl"
RS="519576b0560600e3a3cb604a536720b44586a1190113f579e9620c56c828f48f";WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(x):return(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns,x.st_nlink)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete input");b=path.read_bytes();z=path.lstat()
 need(meta(a)==meta(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"whole stable source "+str(path));row=dict(bytes=len(b),sha256=sha(b))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"one immutable input");WATCH[str(path)]=row;return b
def select_rows():
 a=REF.lstat();h=hashlib.sha256();size=count=0;buckets={"fast":{},"general":{}}
 with REF.open("rb")as f:
  for line in f:
   need(line.endswith(b"\n"),"whole original JSONL");h.update(line);size+=len(line);row=json.loads(line);spec=row["spec"]
   need(spec["index"]==count,"original sequential135318");count+=1
   if row["status"]!="SUCCESS":continue
   g=spec["geometry"];bc=row["before"]["numel"];oc=row["output"]["numel"]
   if g["rank"]not in {0,1,2,4,5,7,8,16,63,64}or bc>24 or oc>24 or row["before"]["storage_bytes"]>8192:continue
   mode="fast"if bc>0 and bc==oc else"general";layout="constant"if all(x==0 for x in g["strides"])else("C"if row["before"]["contiguous"]else g["layout"])
   key=(g["rank"],layout,spec["operation"],int(spec["keepdim"]),int(bc>1));buckets[mode].setdefault(key,(row,line))
 z=REF.lstat();need(meta(a)==meta(z)and count==135318 and size==355121195 and h.hexdigest()==RS,"entire frozen reference stream")
 WATCH[str(REF)]=dict(bytes=size,sha256=RS);chosen=[]
 for mode,limit in(("fast",72),("general",24)):
  ranks=collections.defaultdict(list)
  for key,pair in sorted(buckets[mode].items()):ranks[key[0]].append((key,*pair))
  group=[];seen=set();ordered=sorted(buckets[mode].items(),key=lambda x:(-x[0][4],x[0]))
  attributes=[(0,v)for v in sorted({k[0]for k,_ in ordered})]+[(1,v)for v in sorted({k[1]for k,_ in ordered})]+[(2,v)for v in ("sum","amin","amax")]+[(3,v)for v in (0,1)]+[(4,v)for v in (0,1)]
  def take(key,pair):
   if pair[0]["spec"]["index"]not in seen and len(group)<limit:
    seen.add(pair[0]["spec"]["index"]);group.append((mode,key,*pair))
  for axis,value in attributes:
   found=next(((k,pair)for k,pair in ordered if k[axis]==value),None)
   if found:take(*found)
  round_no=0
  for rank in ranks:ranks[rank].sort(key=lambda x:(-x[0][4],x[0]))
  while len(group)<limit:
   moved=False
   for rank in sorted(ranks):
    if round_no<len(ranks[rank]):
     key,row,line=ranks[rank][round_no];take(key,(row,line));moved=True
   if not moved:break
   round_no+=1
  chosen+=group
 need(any(k[0]==64 for _,k,_,_ in chosen)and any(k[1]=="constant"for _,k,_,_ in chosen),"rank64 and zero-stride fixed examples")
 return chosen,dict(original_cases=count,original_bytes=size,original_sha256=RS,eligible_buckets={k:len(v)for k,v in buckets.items()},selected=dict(collections.Counter(x[0]for x in chosen)))

def actual_tool(value):
 need(value.get("isError")is False,"successful actual H read")
 blocks=[x["text"]for x in value["content"]if x["type"]=="text"];need(len(blocks)==1,"one complete raw H object");return json.loads(blocks[0])
def supplemental_binding():
  refraw=read(T/"rankn_i64_dims_reference_v1/reference.py","312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e")
  supplement_root=B/"rankn152-singleton-three-fixed-reference-v1";supplement_source=T/"rankn_i64_dims_singleton_reference_v1"
  supplement_authority_raw=read(supplement_root/"actual-authority-raw-v1.json","e8ae87ae69b91f85f3031f448669f34865064e03e98f7a721a6a3b8cf90dbfeb")
  supplement_authority=json.loads(supplement_authority_raw);st=actual_tool(supplement_authority["status_response"]);sl=actual_tool(supplement_authority["launch_response"]);so=actual_tool(supplement_authority["output_response"])
  need(st["job_id"]==sl["job"]["id"]==so["job_id"]=="1a269bd2c0e-10ced-e133"and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual independent3 fixed-Torch authority")
  for name in("stdout","stderr"):
   stream=so[name];raw=bytes.fromhex(stream["bytes_hex"]);need(raw.decode()==stream["text"]and stream["offset"]==0 and stream["next_offset"]==stream["size"]==len(raw)and stream["eof"]is True,"complete new3 actual stream")
   need(st["log_bytes"][name]["seen"]==st["log_bytes"][name]["stored"]==len(raw)and st["log_synced"][name]is True and st["log_truncated"][name]is False and st["log_errors"][name]is None,"durable new3 stream")
  sr=supplement_authority["launch_request"];need(sr["timeout_seconds"]==1800 and sr["cpu_quota_percent"]==200 and sr["memory_max_bytes"]==4294967296 and sr["executable"]==str(B/"native-activation-oracle-v1/oracle/bin/python")and sr["args"]==["-I","-B",str(supplement_source/"reference.py"),"--output",str(supplement_root),"--oracle-lock",str(B/"native-activation-oracle-v1/strict-oracle.lock"),"--expected-contract-sha256","063067277692541056e42c8f127fcd4a6843ff1c91b2dab619ae77a77f5c5596"],"unchanged actual original oracle/lock/limits")
  supplement_report=json.loads(read(supplement_root/"report.json","17397a1900ddf282adb995da77640a529a014978825c7c01042f378bfce4f807"))
  need(json.loads(so["stdout"]["text"].splitlines()[-1])==supplement_report and so["stderr"]["size"]==0,"actual emitted complete3 report")
  need(supplement_report["status"]=="PASS_FIXED_REFERENCE_ONLY"and supplement_report["cases"]==3 and supplement_report["counts"]["success"]==3 and supplement_report["counts"]["rejected"]==0 and supplement_report["candidate_executed"]is False and supplement_report["native_executed"]is False,"independent new3 reference only")
  custody=supplement_report["custody"];need(custody["installed_before_members"]==custody["installed_after_members"]==12567 and len(custody["original_eleven_checks"])==11 and all(x is True for x in custody["original_eleven_checks"].values()),"original11 and12567 complete custody")
  supplement_contract=json.loads(read(supplement_source/"reference-contract.json","063067277692541056e42c8f127fcd4a6843ff1c91b2dab619ae77a77f5c5596"))
  need(supplement_report["source_contract_sha256"]==sha((supplement_source/"reference-contract.json").read_bytes()),"actual new3 contract pin")
  for name,pin in supplement_contract["local_inputs"].items():read(supplement_source/name,pin)
  need(read(supplement_source/"reference.py","312886d9443b8a1fb9b9661cef42c83182b50ebc10dbdf650d5c4bac7929af7e")==refraw,"whole original reference observer unchanged")
  read(supplement_source/"observer-derivation.json","92ade2e31c6a166c5d4dce391aa21fef1be195c4771f0c897956138326e4ff7b")
  manifest=supplement_contract["finite_matrix_manifest"];need(len(read(manifest["path"],manifest["sha256"]))==manifest["bytes"],"whole premeasurement cases")
  supplement_raw=read(supplement_root/"observations.jsonl","5423c4f58078177c9e29083945add45df4ed57b4fe637768938ce33289ab3abd");need(len(supplement_raw)==5678 and supplement_report["observations"]==dict(bytes=len(supplement_raw),sha256=sha(supplement_raw)),"complete actual frozen3 observations")
  supplement_rows=[json.loads(line)for line in supplement_raw.splitlines()];need(len(supplement_rows)==3,"new denominator exactly3")
  case_scope={};case_raw=read(supplement_source/"cases.py","95e88d89bf62435996a90d2472eaaf7c31f4fc839afb94c25e41050c4ee756b7");exec(compile(case_raw,str(supplement_source/"cases.py"),"exec"),case_scope)
  need([row["spec"]for row in supplement_rows]==case_scope["rows"]()and case_scope["digest"](case_scope["rows"]())==supplement_contract["cases_sha256"]==supplement_report["cases_sha256"],"actual original premeasurement cases unchanged")
  return supplement_rows,dict(report_sha256=sha((supplement_root/"report.json").read_bytes()),
   observations_sha256=sha(supplement_raw),observations_bytes=len(supplement_raw),
   actual_authority_sha256=sha(supplement_authority_raw),reference_contract_sha256="063067277692541056e42c8f127fcd4a6843ff1c91b2dab619ae77a77f5c5596",
   counts=supplement_report["counts"],matrix=supplement_report["matrix"],custody=custody)
def select_all():
 original,census=select_rows()
 need(len(original)==96 and census["selected"]=={"fast":72,"general":24},"complete original96 mode denominator")
 raw=b"".join(item[3]for item in original)
 need(sha(raw)=="010806e5b84c31a445242e7482c8afe9159852b0cc5047f80bc731469a9b9a66","exact original96 lines and order")
 extra,supplement=supplemental_binding()
 selected=[dict(selection_index=i,reference_namespace="original135318",mode=mode,bucket=list(key),row=row)
           for i,(mode,key,row,line)in enumerate(original)]
 selected.extend(dict(selection_index=96+i,reference_namespace="independent3",mode="fast",bucket=None,row=row)
                 for i,row in enumerate(extra))
 counts={op:dict(success=0,rejected=0)for op in("sum","amin","amax")}
 for i,item in enumerate(selected):
  row=item["row"];need(item["selection_index"]==i and row["status"]=="SUCCESS"
   and row["before"]==row["input_after"] and row["same_tensor"]is False and row["same_storage"]is False,"all99 actual fixed success identities")
  counts[row["spec"]["operation"]]["success"]+=1
 need(len(selected)==99,"96+3 separate reference populations")
 return selected,dict(original_selection=census,original_selected_sha256=sha(raw),
   supplemental_reference=supplement,selected_counts=counts,selected_original=96,selected_supplemental=3,
   selected_total=99,selected_modes=dict(collections.Counter(x["mode"]for x in selected)),
   original_complete_reference_is_not_native_qualification=True)
