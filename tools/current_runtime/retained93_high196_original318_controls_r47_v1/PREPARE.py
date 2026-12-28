"""Materialize frozen original318 controls and execute only their complete pre-native input prefix."""
import argparse,ast,hashlib,io,json,os,resource,stat,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
WATCH={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one-link regular input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 need(pin(b)==ident(e),"whole input identity: "+str(p));WATCH[str(p)]=e;return b
def put(path,b):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 e=dict(path=str(path),**pin(b));need(read(e)==b,"complete readback");return e
def obj(path,x):return put(path,enc(x))
def exact_nodes(b):
 lines=b.splitlines(keepends=True)
 return [(n.name,b"".join(lines[n.lineno-1:n.end_lineno]))for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
def guard(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("os.exec","os.spawn","socket.connect")):raise RuntimeError("readonly prefix may not launch any process or network operation")
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 ap.add_argument("--packet",type=Path,required=True);ap.add_argument("--packet-sha256",required=True);ap.add_argument("--output",type=Path,required=True)
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated flags")
 out=a.output.absolute();need(not out.exists(),"fresh preflight output");out.mkdir(parents=True,exist_ok=False)
 R=dict(schema="r47.retained93-high196267.original318.preparation.v1",status="CHECKING",native_executed=False,compiler_executed=False,reference_reexecuted=False,new318_qualification=None,actual_tasks_dispatched=[])
 rc=1
 try:
  resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
  packet_raw=a.packet.read_bytes();need(pin(packet_raw)["sha256"]==a.packet_sha256,"frozen full packet")
  P=parse(packet_raw);need(P["schema"]=="r47.retained93-high196267.original318.materialization-packet.v1","explicit packet")
  read(dict(path=str(a.packet.absolute()),**pin(packet_raw)))
  need(pin(Path(sys.executable).read_bytes())==P["python_identity"],"same original Python bytes")
  roots=[Path(p)for p in P["allowed_output_roots"]];created=[];present=[]
  for path,row in P["files"].items():
   p=Path(path);need(any(p.is_relative_to(root)for root in roots),"explicit output namespace")
   b=row["whole_utf8"].encode();need(pin(b)==row["pin"],"packet whole member")
   if path.endswith(".py"):ast.parse(b);compile(b,path,"exec")
   if p.exists():need(read(dict(path=path,**row["pin"]))==b,"existing exact file");present.append(path)
   else:put(p,b);created.append(path)
  R["created"]=created;R["already_identical"]=present
  inv=parse(read(P["binding_inverse"]));before=inv["whole_before_utf8"].encode();after=inv["whole_after_utf8"].encode()
  need(pin(before)==ident(inv["before"])and pin(after)==ident(inv["after"]),"whole binder identities")
  need(read(inv["before"])==before and read(inv["after"])==after,"actual old/new binder")
  current=before.decode()
  for e in inv["exact_edits"]:need(current.count(e["before"])==1,"unique binder forward");current=current.replace(e["before"],e["after"],1)
  need(current.encode()==after,"whole binder forward")
  for e in reversed(inv["exact_edits"]):need(current.count(e["after"])==1,"unique binder reverse");current=current.replace(e["after"],e["before"],1)
  need(current.encode()==before,"whole binder inverse")
  oldnodes=exact_nodes(before);newnodes=exact_nodes(after)
  need(oldnodes[-1][0]==newnodes[-1][0]=="verify","final dispatch")
  need(oldnodes[:-1]==[x for x in newnodes[:-1]if x[0]!="verify_retained93_high196267"],"all old complete functions unchanged")
  method=inv["new_method"];current=method["whole_before_utf8"]
  for e in method["exact_edits"]:need(current.count(e["before"])==1,"unique method forward");current=current.replace(e["before"],e["after"],1)
  need(current==method["whole_after_utf8"],"complete method forward")
  for e in reversed(method["exact_edits"]):need(current.count(e["after"])==1,"unique method inverse");current=current.replace(e["after"],e["before"],1)
  need(current==method["whole_before_utf8"],"complete method inverse")
  inverse=parse(read(P["request_inverse"]))
  for row in inverse["pairs"]:
   old=parse(row["whole_before_utf8"]);new=parse(row["whole_after_utf8"])
   need(pin(row["whole_before_utf8"].encode())==ident(row["before"])and pin(row["whole_after_utf8"].encode())==ident(row["after"]),"full request pair pins")
   need(read(row["before"])==row["whole_before_utf8"].encode()and read(row["after"])==row["whole_after_utf8"].encode(),"actual request pair")
   forward=dict(old)
   for e in row["fields"]:
    if e["after_present"]:forward[e["key"]]=e["after"]
    else:forward.pop(e["key"],None)
   need(enc(forward)==row["whole_after_utf8"].encode(),"full JSON forward")
   reverse=dict(new)
   for e in reversed(row["fields"]):
    if e["before_present"]:reverse[e["key"]]=e["before"]
    else:reverse.pop(e["key"],None)
   need(reverse==old,"full JSON inverse with original bytes retained")
   if row["kind"].endswith("-request"):
    for k in("schema","client_kind","original_resources","read_rebindings","original_request","original_worker","controller_inverse"):need(old[k]==new[k],"original observer/reference custody unchanged")
   if row["kind"].endswith("-launch"):
    for k in old:
     if k not in("args","stdin","idempotency_key"):need(old[k]==new[k],"original launch resource unchanged")
  for e in P["operator_files"]:read(e)
  worker=read(P["worker"]);need(pin(worker)==dict(bytes=24677,sha256="c1090e9bbd6ceb281bef409b30e5d5fa3927d189a056c6a829874542b8c4edf6"),"unchanged original observer")
  marker=b"try:\n for case_index,(c,want) in enumerate(zip(selected_cases,selected_expected)):"
  need(worker.count(marker)==1,"unique actual native loop")
  at=worker.index(marker);prefix=worker[:at];tail=worker[at:]
  need(pin(prefix)==P["prefix_identity"]and pin(tail)==P["native_tail_identity"]and len(tail)==2772,"complete frozen prefix/tail boundary")
  qraw=read(P["canonical_request"]);original_q=parse(qraw);preflight_q=dict(original_q);preflight_q["output"]=P["prefix_output"]
  need(not Path(preflight_q["output"]).exists(),"fresh exact prefix output")
  projection=obj(out/"PREFIX_ONLY_REQUEST_PROJECTION.json",dict(whole_original_request_utf8=qraw.decode(),whole_prefix_request_utf8=enc(preflight_q).decode(),only_changed_field="output",native_tail_executed=False))
  namespace=dict(__name__="original318_complete_readonly_prefix",__file__=P["worker"]["path"])
  sys.addaudithook(guard);old_stdin=sys.stdin
  try:
   sys.stdin=io.TextIOWrapper(io.BytesIO(enc(preflight_q)),encoding="utf-8")
   exec(compile(prefix,P["worker"]["path"],"exec"),namespace,namespace)
  finally:sys.stdin=old_stdin
  need(namespace["children"]==[]and namespace["batches"]==[]and namespace["observations"]==[]and namespace["session"]is None and namespace["collector"]is None,"no native session or original case executed")
  need(namespace["counts"]==dict(cases=318,observed=0,matched=0,mismatched=0,fields=0,values=0,errors=0),"zero native results")
  need(len(namespace["selected_cases"])==len(namespace["selected_expected"])==318,"complete original318 population")
  need(namespace["current_fact"]["native"]==P["native"]and namespace["current_fact"]["source_index"]==P["source_index"],"new actual endpoint")
  selected=obj(out/"SELECTED318_IDENTITIES.json",dict(cases=pin(enc(namespace["selected_cases"])),expected=pin(enc(namespace["selected_expected"])),case_ids=namespace["selected_ids"],reference=namespace["q"]["reference"],strict_comparer=namespace["q"]["strict_comparer"],original_resources=original_q["original_resources"]))
  fact=obj(out/"COMPLETE_SOURCE_COLD_CLIENT_BINDING.json",namespace["current_fact"])
  for e in list(namespace["watched"].values()):namespace["original_read"](e)
  watched=obj(out/"COMPLETE_ORIGINAL_INPUTS_READBACK.json",namespace["watched"])
  for e in list(WATCH.values()):read(e)
  R.update(status="PASS_COMPLETE_ORIGINAL318_INPUT_PREFIX_ONLY",binding_inverse=P["binding_inverse"],request_inverse=P["request_inverse"],worker=P["worker"],prefix=pin(prefix),unexecuted_native_tail=pin(tail),source_cold_binding=fact,original_input_readback=watched,selected318=selected,explicit_prefix_request_projection=projection,all_original_functions_unchanged=True,all_original_comparers_unchanged=True,operator_profile="native318",prepared_roles=["canonical","matching"],actual_native_cases=0)
  rc=0
 except BaseException as e:R.update(status="FAIL_ORIGINAL318_INPUT_PREFIX",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
 report=obj(out/"REPORT.json",R)
 handoff=obj(out/"HANDOFF.json",dict(status=R["status"],report=report,native_executed=False,compiler_executed=False,new318_qualification=None,source_cold_binding=R.get("source_cold_binding"),selected318=R.get("selected318")))
 print(json.dumps(dict(status=R["status"],report=report,handoff=handoff,error=R.get("error")),sort_keys=True),flush=True)
 return rc
if __name__=="__main__":raise SystemExit(main())
