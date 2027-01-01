#!/usr/bin/env python3
"""Compare exact retained-ABI serialization with the complete original witness."""
import argparse,copy,gzip,hashlib,json,os,resource,signal,time,traceback,types
from pathlib import Path
EXPECTED=(6518492,"7126c7fa001abe9ee7a3923a5fd0ceedd86b221c6cccb1fce8004ede0d846115")
ENCODER=(2122,"c283f5a874e44f3b897400905c7f28b1cdf821562c40472e9d7b39660564a297")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w=None):
 s=p.stat();b=p.read_bytes();need(p.stat()==s and not p.is_symlink(),"stable original")
 if w:need((len(b),hashlib.sha256(b).hexdigest())==w,"complete fixed bytes")
 return b
def save(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole saved readback");return pin(b)
def decode_sig(value):
 need(type(value)is list and len(value)==3,"three original ABI groups")
 groups=[]
 for group in value:
  need(type(group)is list,"original ABI field list");items=[]
  for x in group:
   need(type(x)is dict and set(x)=={"ascii","bytes_hex"},"complete original encoded type")
   b=bytes.fromhex(x["bytes_hex"]);need(b.decode("ascii")==x["ascii"],"both original type encodings")
   items.append(b)
  groups.append(tuple(items))
 return tuple(groups)
def abi(value):
 if isinstance(value,bytes):return {"bytes_hex":value.hex(),"ascii":value.decode("ascii")}
 if isinstance(value,(list,tuple)):return [abi(x)for x in value]
 if isinstance(value,dict):return {k:abi(v)for k,v in value.items()}
 return value
def original(before,after,names):return enc([dict(name=n,parent=abi(before[n]),candidate=abi(after[n]),equal=True)for n in names])
def mod(raw,name):
 m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
def main():
 p=argparse.ArgumentParser();p.add_argument("--witness",required=True);p.add_argument("--encoder",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cp=time.process_time();out=Path(a.output);out.mkdir(parents=True,exist_ok=False);report=dict(status="FAIL",schema="heptatorch.exact-retained-ABI-JSON.full-byte-controls.v1",HIA_or_native_executed=False,source_resource_qualification=False)
 try:
  rb=read(Path(a.witness),EXPECTED);source=read(Path(a.encoder),ENCODER);E=mod(source,"fixed_encoder")
  rows=json.loads(rb);need(len(rows)==4483 and all(r["equal"]is True for r in rows),"complete original4483 witness")
  names=[r["name"]for r in rows];need(names==sorted(set(names)),"complete unique sorted original names")
  before={r["name"]:decode_sig(r["parent"])for r in rows};after={r["name"]:decode_sig(r["candidate"])for r in rows}
  t=time.process_time();old=original(before,after,names);old_cpu=time.process_time()-t
  need(old==rb,"entire original serializer reproduces existing witness")
  t=time.process_time();new,stats=E.encode_all_retained(before,after,names);new_cpu=time.process_time()-t
  need(new==old==rb,"every original witness byte unchanged")
  fixtures=[]
  sigs=[((),(),()),((b"buffer",),(b"u64",),(b"read",b"trap")),((b"mutbuf",b"u64"),(b"u64",),(b"read",b"write",b"trap"))]
  for ix,ns in enumerate([[],["z"],["a","b"],['quote"slash\\',"λ"],["a","b","c"]]):
   left={n:sigs[i%3]for i,n in enumerate(ns)};right={n:sigs[(i+ix)%3]for i,n in enumerate(ns)}
   want=original(left,right,ns);got,s=E.encode_all_retained(left,right,ns);need(got==want,"exact fixture bytes")
   fixtures.append(dict(names=ns,expected=pin(want),actual=pin(got),stats=s))
  mutants=[]
  changes=[("parent_only_key","key=(_key(before[name]),_key(after[name]))","key=(_key(before[name]),_key(before[name]))"),("dropped_names","json.dumps(name,ensure_ascii=True,allow_nan=False)","json.dumps(\"\",ensure_ascii=True,allow_nan=False)"),("dropped_candidate","candidate\":_abi(key[1])","candidate\":_abi(key[0])")]
  for label,oldtext,newtext in changes:
   text=source.decode();need(text.count(oldtext)==1,"unique actual mutation")
   text=text.replace(oldtext,newtext);M=mod(text.encode(),"mutant_"+label)
   ns=["a","b"];left={n:sigs[0]for n in ns};right={"a":sigs[1],"b":sigs[2]};want=original(left,right,ns)
   got,_=M.encode_all_retained(left,right,ns);need(got!=want,"effective serializer mutant")
   mutants.append(dict(name=label,rejected_by_full_byte_comparison=True,complete_mutant_source=text,pin=pin(text.encode())))
  compressed=gzip.compress(new,mtime=0);need(gzip.decompress(compressed)==rb,"complete compressed witness CRC EOF")
  save(out/"COMPLETE_UNCHANGED_WITNESS.json.gz",compressed)
  need(time.process_time()-cp<=10 and time.monotonic()-start<=15,"original source-control resource limits")
  report.update(status="PASS_FULL4483_EXACT_BYTES_AND_CONTROLS_ONLY",source=pin(source),original_witness=pin(rb),new_witness=pin(new),compressed_witness=pin(compressed),actual_original_serializer_cpu=old_cpu,actual_template_serializer_cpu=new_cpu,actual_stats=stats,fixtures=fixtures,effective_mutants=mutants,whole_original_output_equal=True)
 except BaseException as e:report.update(error=str(e),traceback=traceback.format_exc())
 report.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cp,observed_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 b=enc(report);save(out/"REPORT.json",b);signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(b)),sort_keys=True))
 return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
