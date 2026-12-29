"""Recover exact immutable SOURCE reference bytes from a complete pinned union and current physical runtime."""
import argparse, ast, concurrent.futures, copy, hashlib, json, os, resource, stat, sys, threading, time, traceback, zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))

def once(raw,before,after,label):
 need(type(before)is bytes and before and raw.count(before)==1,"one complete preimage "+label)
 return raw.replace(before,after,1)
def exact_zlib(raw,expected):
 d=zlib.decompressobj();body=d.decompress(raw,expected["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"single entire bounded union stream")
 body+=d.flush();need(pin(body)==ident(expected),"whole decoded union")
 return body
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original Python")
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 qr=read(a.request,dict(bytes=a.request_bytes,sha256=a.request_sha256));q=json.loads(qr)
 need(q["schema"]=="r47.current-source-reference-recovery.request.v1"and q["ready"]is True,"fixed recovery request")
 need(q["resource"]==dict(cpu_seconds=20,timeout_seconds=60,memory_max_bytes=1073741824,nice=19),"original short recovery budget")
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 wall=time.monotonic_ns();cpu=time.process_time_ns();watched={}
 def get(row):
  body=read(row["path"],row);watched[row["path"]]=(row,body);return body
 own=get(q["controller"]);need(own==read(Path(__file__).absolute(),q["controller"]),"entire executed recovery controller")
 packed=get(q["transport"]["compressed"]);data=exact_zlib(packed,q["transport"]["decoded"]);transport=json.loads(data)
 need(transport["schema"]=="r47.current47.complete-union-utf8-transport.v1"and set(transport["files"])=={"delta","factory","projection","report","union"},"complete existing union transport")
 source={}
 for name,row in transport["files"].items():
  raw=row["utf8"].encode();need(pin(raw)==ident(row["pin"])and raw.decode()==row["utf8"],"every entire original union member")
  source[name]=raw
 need(set(q["logical_outputs"])=={"source_delta","union_spec","projection","owner_baseline","semantic_reference"},"all five immutable reference outputs")
 for name,key in(("delta","source_delta"),("union","union_spec"),("projection","projection")):
  need(pin(source[name])==ident(q["logical_outputs"][key]),"each exact requested logical source identity")
 physical=get(q["physical_runtime"]);before=get(q["query_before"]);after=get(q["query_after"])
 projection=json.loads(source["projection"]);union=json.loads(source["union"]);target="native_f32_graph_external_owner_r46_v1"
 need(len(projection["functions"])==33 and target in projection["functions"],"entire original33 projection")
 need(projection["functions"][target]["physical"]["text"].encode()==before,"exact original Query body")
 prior=once(physical,after,before,"current Query back to complete prior runtime")
 need(pin(prior)==projection["physical"]and once(prior,before,after,"prior Query to current")==physical,"entire current-to-prior Query forward and inverse")
 semantic=physical;steps=[]
 for name,row in projection["functions"].items():
  old=row["physical"]["text"].encode();new=row["semantic"]["text"].encode()
  need(pin(old)==ident(row["physical"])and pin(new)==ident(row["semantic"]),"whole original projection bodies")
  actual=after if name==target else old
  b=pin(semantic);semantic=once(semantic,actual,new,"current physical projection "+name)
  steps.append(dict(function=name,whole_before=b,whole_after=pin(semantic),removed=pin(actual),inserted=pin(new)))
 need(pin(semantic)==projection["semantic"]==ident(q["logical_outputs"]["semantic_reference"]),"complete recovered current semantic runtime")
 reverse=semantic
 for name,row in reversed(list(projection["functions"].items())):
  actual=after if name==target else row["physical"]["text"].encode()
  reverse=once(reverse,row["semantic"]["text"].encode(),actual,"full physical inverse "+name)
 need(reverse==physical,"entire original physical source recovered")
 del reverse,prior
 need(len(union["functions"])==70 and len(union["new_helpers"])==5,"entire original70 plus5 union")
 baseline=semantic;union_steps=[]
 for name,row in union["functions"].items():
  old,new=(row[key]["text"].encode()for key in("before","after"))
  need(pin(old)==ident(row["before"])and pin(new)==ident(row["after"]),"whole complete function endpoints")
  b=pin(baseline);baseline=once(baseline,new,old,"entire union inverse "+name)
  union_steps.append(dict(function=name,whole_before=b,whole_after=pin(baseline),removed=pin(new),inserted=pin(old)))
 removed=[]
 for name in sorted(union["new_helpers"],key=lambda name:semantic.index(union["new_helpers"][name]["text"].encode())):
  row=union["new_helpers"][name];raw=row["text"].encode()
  need(pin(raw)==ident(row)and baseline.count(raw)==1,"one entire helper body at its actual position")
  at=baseline.index(raw);b=pin(baseline);baseline=baseline[:at]+baseline[at+len(raw):]
  removed.append(dict(function=name,offset_after_prior_removals=at,whole_before=b,whole_after=pin(baseline),body=pin(raw)))
 need(pin(baseline)==union["parent_runtime"]==ident(q["logical_outputs"]["owner_baseline"]),"entire original baseline recovered")
 forward=baseline
 for row in reversed(removed):
  at=row["offset_after_prior_removals"];raw=union["new_helpers"][row["function"]]["text"].encode()
  need(pin(forward)==row["whole_after"]and 0<=at<=len(forward),"entire helper inverse stage")
  forward=forward[:at]+raw+forward[at:];need(pin(forward)==row["whole_before"],"entire helper positional replay")
 for name,row in reversed(list(union["functions"].items())):
  forward=once(forward,row["before"]["text"].encode(),row["after"]["text"].encode(),"entire union forward "+name)
 need(forward==semantic,"whole current semantic replay from exact baseline")
 del forward
 payload=dict(source_delta=source["delta"],union_spec=source["union"],projection=source["projection"],owner_baseline=baseline,semantic_reference=semantic)
 for key,raw in payload.items():need(pin(raw)==ident(q["logical_outputs"][key]),"every whole recovered logical input")
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);aliases=[]
 for key,raw in payload.items():
  written=put(out/(key+Path(q["logical_outputs"][key]["path"]).suffix),raw)
  aliases.append(dict(role=key,logical=q["logical_outputs"][key],actual=written,complete_bytes_equal=True))
 for row,raw in watched.values():need(read(row["path"],row)==raw,"every entire original input unchanged")
 need(read(a.request,pin(qr))==qr,"entire request unchanged")
 proof=put(out/"COMPLETE_RECOVERY_PROOF.json",dict(schema="r47.current-source-reference-whole-recovery.v1",
  original_transport=q["transport"],current_physical=pin(physical),semantic=pin(semantic),baseline=pin(baseline),
  complete33_projection_steps=steps,complete70_function_inverse_steps=union_steps,all5_real_helper_positions=removed,
  all_physical_semantic_and_baseline_whole_inverses=True,all_original_transport_members_verified=True))
 amap=put(out/"READ_ALIASES.json",dict(schema="r47.current-source-reference-read-aliases.v1",aliases=aliases,
  logical_inputs_unmodified=True,current_source_index_unmodified=True,full_SOURCE_admission=None))
 report=dict(schema="r47.current-source-reference-recovery-report.v1",status="PASS_EXACT_CURRENT_SOURCE_REFERENCES_RECOVERED",
  controller=q["controller"],request=dict(path=a.request,**pin(qr)),proof=proof,aliases=amap,recovered_files=len(aliases),
  recovered_bytes=sum(row["actual"]["bytes"]for row in aliases),inputs=[dict(path=p,**pin(raw))for p,(row,raw)in watched.items()],
  all_input_bytes_reread=True,all_output_bytes_fsynced_and_reread=True,source_index_modified=False,
  HIA_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None,resource=q["resource"],
  elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 rp=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp,aliases=amap,proof=proof),sort_keys=True),flush=True)
if __name__=="__main__":main()
