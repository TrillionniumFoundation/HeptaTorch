"""Prepare unchanged original3043 requests after actual current SOURCE/cold admission."""
import argparse,ast,copy,hashlib,json,os,stat,types
from pathlib import Path
ALLOWED=set("binding binding_request client_kind client_root cold_authority cold_report native output purpose schema source_index worker saved_axes_binding_contract".split())
ADDED=set("original_case_controller original_case_request current_control_projection current_request_projection current_source_contract new_execution_contract".split())
ACTUAL_ALLOWED=set("binding binding_request client_kind client_root cold_authority cold_report current_control_projection current_source_contract native original_case_controller original_case_request output source_index worker".split())
IDS={
"controller":(29175,"f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f"),
"published_controller":(14916,"86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e"),
"published_request":(33784,"2406e578c72dac395e8dc2b99ec9b6001fe8c1db14812cdba976ca596d26a283"),
"actual544_request":(38844,"54c8f3e04412619ba37d51829f5818ffcf7abb66e73cbe027d04a8e0d9ef8661"),
"controller_inverse":(96544,"78d6a1b398c5c17b7d11c450063a6f86c9fde9cfd78583e1d2920fc2c9e85bdb"),
"canonical":(38354,"c49245e68ef54efc11ac29d0788f2c7dcc14df6a078bf6397032a0634a36301d"),
"matching":(38341,"e3a976895ac8176f55920f715fd9ed5c8d6866c473efdcd911da8c4e474ac0a5"),
"target_index":(41555,"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b")}
ANCHOR=b'\nreference_code=read(q["fixed_reference_controller"]).decode();comparer_code=read(q["strict_comparer"]).decode()\n'
TAIL=dict(bytes=9567,sha256="fca398ce467827a70d2b856e45bd51cd2f27b82192eb85919c0f834837208de5")
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymlink input")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"regular single-link input")
  physical=lambda x:tuple(getattr(x,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
  before=physical(s);b=f.read();need(before==physical(os.fstat(f.fileno()))==physical(p.stat()),"stable full input")
 need(pin(b)==ident(e),"whole pinned input: "+str(p));WATCH[str(p)]=e;return b
def put(path,x):
 p=Path(path);b=x if isinstance(x,bytes)else enc(x);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");return dict(path=str(p),**pin(b))
def definitions(b):
 lines=b.decode().splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def inverse(before,changes,after):
 cur=before.decode()
 for e in changes:
  need(cur.count(e["before"])==e["count"],"forward occurrence");cur=cur.replace(e["before"],e["after"],e["count"])
 need(cur.encode()==after,"whole forward identity")
 for e in reversed(changes):
  need(cur.count(e["after"])==e["count"],"inverse occurrence");cur=cur.replace(e["after"],e["before"],e["count"])
 need(cur.encode()==before,"whole inverse identity")
def projection(original_raw,actual_raw,q,actual_pin):
 original=json.loads(original_raw);actual=json.loads(actual_raw)
 after={k:copy.deepcopy(v)for k,v in q.items()if k!="current_request_projection"}
 need(set(q)==set(original)|ADDED,"exact original request fields")
 changes=[]
 for k,v in original.items():
  if after[k]!=v:
   need(k in ALLOWED,"unchanged original field: "+k);changes.append(dict(key=k,before=v,after=after[k]))
 added={k:after[k]for k in sorted(ADDED-{"current_request_projection"})}
 forward=copy.deepcopy(original)
 for e in changes:
  need(forward[e["key"]]==e["before"],"original forward before");forward[e["key"]]=e["after"]
 for k,v in added.items():
  need(k not in forward,"distinct added key");forward[k]=v
 need(forward==after,"whole original forward")
 back=copy.deepcopy(forward)
 for k,v in added.items():need(back.pop(k)==v,"added-field inverse")
 for e in reversed(changes):
  need(back[e["key"]]==e["after"],"original inverse after");back[e["key"]]=e["before"]
 need(back==original,"whole original inverse")
 before544={k:v for k,v in actual.items()if k!="current_request_projection"}
 need(set(before544)==set(after),"actual544 exact keys")
 changes544=[]
 for k,v in before544.items():
  if after[k]!=v:
   need(k in ACTUAL_ALLOWED,"unchanged actual544 field: "+k);changes544.append(dict(key=k,before=v,after=after[k]))
 f544=copy.deepcopy(before544)
 for e in changes544:
  need(f544[e["key"]]==e["before"],"actual544 forward");f544[e["key"]]=e["after"]
 need(f544==after,"whole actual544 forward")
 for e in reversed(changes544):
  need(f544[e["key"]]==e["after"],"actual544 inverse");f544[e["key"]]=e["before"]
 need(f544==before544,"whole actual544 inverse")
 return dict(schema="r47.cast-autograd.independent-new-request-inverse.v1",before=pin(original_raw),
  whole_before_utf8=original_raw.decode(),after_without_projection_pin=after,
  whole_after_without_projection_pin_utf8=enc(after).decode(),field_changes=changes,added_fields=added,
  actual_544_request=actual_pin,actual_544_field_changes=changes544,excluded_self_reference="current_request_projection",
  full_field_forward_inverse=True,historical_execution_qualification_transferred=False,
  historical_proofs_restored=False,original_keys_unchanged_except=sorted(ALLOWED))
def custody(c):
 raw={}
 for k,(size,digest)in IDS.items():
  need(ident(c[k])==dict(bytes=size,sha256=digest),"fixed original identity: "+k);raw[k]=read(c[k])
 old,cur=raw["published_controller"],raw["controller"]
 defs=definitions(old);need(len(defs)==13 and definitions(cur)==defs,"all thirteen original complete definitions")
 need(old.count(ANCHOR)==cur.count(ANCHOR)==1,"unique numerical tail")
 ot=old[old.index(ANCHOR)+1:];ct=cur[cur.index(ANCHOR)+1:]
 need(ot==ct and pin(ct)==TAIL,"unchanged whole numerical/Owner tail")
 inv=json.loads(raw["controller_inverse"])
 need(inv["whole_before_utf8"].encode()==old and inv["whole_after_utf8"].encode()==cur,"complete inverse endpoints")
 inverse(old,inv["edits"],cur)
 actual=inv["actual_544_execution"]
 need(actual["records"]["request"]["frozen_copy"]==c["actual544_request"],"exact actual544 request")
 ac=read(actual["records"]["controller"]["frozen_copy"])
 need(pin(ac)==dict(bytes=24741,sha256="f9864de3db5761a89838bf8f2909bde965a77069a288b58c1585d6db1db7e0f7"),"whole actual544 controller")
 inverse(ac,inv["actual_544_to_current_edits"],cur)
 bases={k:json.loads(raw[k])for k in("canonical","matching")}
 changed={k for k in bases["canonical"]if bases["canonical"][k]!=bases["matching"][k]}
 need(changed=={"client_kind","client_root","current_request_projection","output"},"only original role distinctions")
 for kind,q in bases.items():
  need(q["client_kind"]==kind and q["worker"]==c["controller"],"exact role and original worker")
  need(q["current_control_projection"]==c["controller_inverse"],"same complete controller inverse")
  need(q["original_case_controller"]==c["published_controller"]and q["original_case_request"]==c["published_request"],"whole original controller and request")
  need(q["new_execution_contract"]==inv["contract"],"original new-execution contract")
  need(q["new_execution_contract"]["selected_population"]==q["new_execution_contract"]["reference_population"]==3043,"full original population")
  projection(raw["published_request"],raw["actual544_request"],q,c["actual544_request"])
 return raw,bases
def qualified(c,ep):
 e=json.loads(read(ep))
 need(e["schema"]=="r47.current47.full3043.complete-endpoint.v1","explicit current endpoint")
 need(e["ready"]is True and e["full_SOURCE_admission"]is True,"actual complete SOURCE required")
 need(e["historical_qualification_transferred"]is False,"no inherited qualification")
 bq=json.loads(read(e["binding_request"]))
 m=types.ModuleType("_current47_full3043_binding");m.__file__=e["binding"]["path"]
 exec(compile(read(e["binding"]),m.__file__,"exec"),m.__dict__)
 ix,fact=m.verify(read,bq)
 for k in("source_index","cold_report","native"):need(bq[k]==e[k],"exact admitted endpoint: "+k)
 need(ix==json.loads(read(e["source_index"])),"whole current source index")
 target=json.loads(read(c["target_index"]))
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(ix[group])==len(target[group])==count and set(ix[group])==set(target[group]),"exact current110 member set")
  for name in target[group]:need(ident(ix[group][name])==ident(target[group][name]),"exact current110 member identity")
 need(fact["all65_record_bytes_checked"]is True and fact["all_stack_paths_recomputed"]is True,"complete actual65 and stack")
 clients=fact["complete_current_clients"]
 need(clients["all28_whole_files_checked"]is True and clients["separate_post_cold_overlay"]is False,"same complete clients")
 need(clients["source_index"]==clients["cold_source_index"]==e["source_index"],"same SOURCE/cold index")
 need(fact["status"]==e["binding_status"],"actual binding status")
 need(fact["complete_source_and_cold"]["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY","actual complete SOURCE/original65 contract")
 sc=json.loads(read(bq["source_cold_endpoint"]))
 need(sc["source_index"]==e["source_index"],"actual SOURCE/cold current index")
 cold=json.loads(read(e["cold_report"]))
 need(cold["status"]==e["cold_status"]and cold["source_index"]==e["source_index"]and cold["native"]==e["native"],"actual cold report")
 for kind,group in(("canonical","canonical_client14"),("matching","client14")):
  root=Path(e["client_roots"][kind])
  for rel,row in ix[group].items():need(row["path"]==str(root/rel),"exact client root");read(row)
 for row in ix["source82"].values():read(row)
 read(e["native"])
 return e,sc,fact
def main():
 p=argparse.ArgumentParser();p.add_argument("--control-inputs",required=True);p.add_argument("--self-check",action="store_true");p.add_argument("--endpoint")
 args=p.parse_args();need(args.self_check!=bool(args.endpoint),"select self-check or complete endpoint")
 cb=Path(args.control_inputs).read_bytes();c=json.loads(cb);raw,bases=custody(c)
 result=dict(schema="r47.current47.original3043-request-preparation.v1",original_controller=c["controller"],
  whole_original_tail=TAIL,unchanged_original_definitions=13,selected_cases=3043,batches_per_client=24,
  native_children_per_client=48,original_release_before_strict_diff=True,timeout_seconds=1200,
  memory_max_bytes=4294967296,original_observations_comparison_owner_and_population_unchanged=True,
  numerical_executed=False,full_SOURCE_admission=None,ready=False)
 if args.self_check:
  out=Path(c["self_check_output"]);out.mkdir(parents=True,exist_ok=False)
  result.update(status="PASS_ORIGINAL3043_CUSTODY_AND_REQUEST_PROJECTIONS_ONLY",complete_forward_inverse_roles=["canonical","matching"])
 else:
  path=Path(args.endpoint);eb=path.read_bytes();ep=dict(path=str(path),**pin(eb));e,sc,fact=qualified(c,ep)
  out=Path(c["prepared_output"]);out.mkdir(parents=True,exist_ok=False);roles={}
  for kind in("canonical","matching"):
   q=copy.deepcopy(bases[kind])
   for k in("binding","binding_request","source_index","cold_report","native"):q[k]=e[k]
   q["cold_authority"]=sc["cold_authority"];q["client_root"]=e["client_roots"][kind];q["output"]=str(Path(c["native_output"])/kind)
   q["current_source_contract"]["binding_status"]=e["binding_status"];q["current_source_contract"]["cold_status"]=e["cold_status"]
   need(q["current_source_contract"]["ready"]is True,"qualified request ready")
   proof=projection(raw["published_request"],raw["actual544_request"],q,c["actual544_request"])
   pp=put(out/kind/"COMPLETE_REQUEST_FORWARD_INVERSE.json",proof);q["current_request_projection"]=pp
   qb=enc(q);qp=put(out/kind/"REQUEST.json",qb)
   launch=dict(host="ai395",executable=q["current_source_contract"]["python_execution_mapping"]["physical"]["path"],
    args=["-I","-S","-B",q["worker"]["path"]],stdin=qb.decode(),cwd="/home/qq/HeptaTorch-work",
    env={"PYTHONHASHSEED":"0"},timeout_seconds=1200,memory_max_bytes=4294967296,nice=0,
    idempotency_key="r47-current47-full3043-"+e["source_index"]["sha256"][:16]+"-"+kind+"-v1")
   lp=put(out/kind/"LAUNCH.json",launch);roles[kind]=dict(request=qp,inverse=pp,launch=lp)
  result.update(status="PASS_CURRENT_COMPLETE_SOURCE_COLD_BOUND_ORIGINAL3043_PREPARATION_ONLY",
   ready=True,full_SOURCE_admission=True,endpoint=ep,actual_binding=fact,roles=roles)
 for row in list(WATCH.values()):read(row)
 result["watched_inputs"]=WATCH;result["control_inputs"]=put(out/"CONTROL_INPUTS.raw.json",cb)
 rp=put(out/"REPORT.json",result)
 print(json.dumps(dict(status=result["status"],report=rp,ready=result["ready"],numerical_executed=False),sort_keys=True),flush=True)
if __name__=="__main__":main()
