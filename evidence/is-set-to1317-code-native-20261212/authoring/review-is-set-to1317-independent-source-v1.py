#!/usr/bin/env python3
"""Independent whole-byte/source review, no tensor or native execution."""
from pathlib import Path
import hashlib,json,re,stat,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");S=B/"is-set-to1317-draft-v1/source-v1";P=B/"integrated-memory-formats1313-draft-v1/source-v1";O=B/"scope-is-set-to1317-independent-source-review-v1"
seen={}
def sha(x):return hashlib.sha256(x).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();x=p.read_bytes();b=p.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(b)and len(x)==a.st_size,str(p)
 assert pin is None or sha(x)==pin,str(p)
 seen[str(p)]={"path":str(p),"bytes":len(x),"sha256":sha(x)};return x
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);x=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with p.open("xb")as f:f.write(x)
 return {"path":str(p),"bytes":len(x),"sha256":sha(x)}
def bodies(x):
 a=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",x,re.M|re.S));d={m[1].decode():m[0]for m in a};assert len(a)==len(d);return d
def main():
 O.mkdir(exist_ok=False);cr=read(S/"source-contract.json","69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a");contract=json.loads(cr)
 source=read(S/"aggregate.hepta",contract["source_sha256"]);parent=read(P/"aggregate.hepta",contract["previous_source_sha256"])
 for p,h in contract["local_inputs"].items():read(S/p,h)
 old,new=bodies(parent),bodies(source);assert len(old)==1313 and len(new)==1317
 additions=contract["added_previous_functions"];changed={n for n in old if old[n]!=new[n]};assert changed=={"command"}and set(new)-set(old)==set(additions)
 before=read(S/"before/command.hepta");after=read(S/"after/command.hepta");assert old["command"]==before and new["command"]==after
 alias=read(S/"added/is_set_to_previous_command.hepta");assert alias==before.replace(b"fn command(",b"fn is_set_to_previous_command(",1)
 tail=b"".join(read(S/"added"/(n+".hepta"))for n in additions)
 assert source==parent.replace(before,after,1)+tail
 restored=source[:-len(tail)].replace(after,before,1);assert restored==parent
 calls={n:sorted(set(a.decode()for a in re.findall(rb'"function"\s*:\s*"([^"]+)"',v)))for n,v in new.items()}
 todo=["native_tensor_is_set_to_command"];closure=set()
 while todo:
  n=todo.pop()
  if n in closure:continue
  closure.add(n);todo.extend(c for c in calls[n]if c in new and c not in closure)
 rows=[]
 for n in sorted(closure):rows.append(dict(name=n,**put(O/"closure"/(n+".hepta"),new[n]),calls=calls[n]))
 offset=[n for n,v in old.items()if b'"value":9223372036854775808'in v and b'"value":232'in v and re.search(r"f64|as_strided|taddr|dtype|view",n)]
 for n in offset:put(O/"offset-encoding"/(n+".hepta"),old[n])
 upstream=read(B/"continuation-inputs/scope-fixed31a77-TensorProperties.cpp","e5250ad876b5b6d57146ab43ee8ebf5a6b5155b1eb5583913a386ef39ae8c820")
 assert hashlib.sha1(b"blob "+str(len(upstream)).encode()+b"\0"+upstream).hexdigest()=="146cd7342b191fc6de6333c2504cff3bd99f4dee"
 put(O/"TensorProperties.cpp",upstream)
 report={"status":"PASS_INDEPENDENT_STATIC_BYTES_AND_WHOLE_PARENT_INVERSE_ONLY","source_sha256":sha(source),"parent_source_sha256":sha(parent),"functions":1317,"whole_parent_inverse":True,"other1312_functions_byte_identical":True,"entire_previous_command_alias_identical":True,"changed":["command"],"added":additions,"query_call_closure_functions":len(closure),"offset_encoding_bodies":offset,"arithmetic_helpers_for_separate_scan_audit":[n for n in old if re.search(r"add64|mul64|widen|narrow|to_f64|to_f32",n)],"input_count":len(seen),"native_or_reference_or_model_execution":False,"new_HIA_modified":False}
 for p,row in list(seen.items()):assert sha(read(p))==row["sha256"]
 put(O/"complete-call-closure.json",rows);put(O/"input-inventory.json",list(seen.values()));put(O/"report.json",report);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":
 try:main()
 except BaseException as e:
  if O.exists():put(O/"failure.json",{"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
  raise
