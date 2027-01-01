#!/usr/bin/env python3
"""Exact source derivation and typed local control checks; no native/model execution."""
import argparse,hashlib,importlib.util,json,os,pathlib,re,resource,signal,time
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole source output readback")
def functions(b):
 rows=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",b,re.M))
 out={r[1].decode():r[0].decode() for r in rows};need(len(out)==len(rows),"unique complete function names");return out
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","relation","vm","output"):ap.add_argument("--"+n,type=pathlib.Path,required=True)
 a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)));began=time.monotonic()
 before=a.parent.read_bytes();need((len(before),hashlib.sha256(before).hexdigest())==(15748233,"4a6788e2a7887f41c3a20b9c1af3bc4f66138af8cb0ba2e59aacf1cd05ed81a1"),"whole4502 fixed parent")
 relation_raw=a.relation.read_bytes();need((len(relation_raw),hashlib.sha256(relation_raw).hexdigest())==(67107,"9be95bde64225e8a4c145a20e489d8e247bd20e47646b78db0804613348cecbd"),"whole full source relation")
 R=json.loads(relation_raw);old=functions(before);need(len(old)==4502,"whole4502 old source")
 after=before;changes=[];relations=R["relations"]
 need(len(relations)==7 and len(R["new_helpers"])==4 and len(R["changed_loops"])==4,"all four loops/three clones/four helpers")
 for row in relations:
  b=row["full_before"];c=row["full_after"];need(pin(b.encode())=={k:row["before_pin"][k] for k in ("bytes","sha256","git_blob_sha")} and pin(c.encode())=={k:row["after_pin"][k] for k in ("bytes","sha256","git_blob_sha")},"full relation body identities")
  replay=b
  for e in row["edits"]:
   need(replay.count(e["before"])==1,"one exact source edit");replay=replay.replace(e["before"],e["after"],1)
  need(replay==c,"entire source forward")
  for e in reversed(row["edits"]):
   need(replay.count(e["after"])==1,"one exact inverse edit");replay=replay.replace(e["after"],e["before"],1)
  need(replay==b,"entire source inverse")
  if row["name"] in R["changed_loops"]:
   need(old[row["name"]]==b and after.count(b.encode())==1,"original complete loop identity")
   after=after.replace(b.encode(),c.encode(),1);changes.append(dict(name=row["name"],before=pin(b.encode()),after=pin(c.encode()),full_inverse=True))
  else:
   original_name=re.match(r"fn (\w+)\(",b)[1];need(old[original_name]==b and R["new_helpers"][row["name"]]==c,"complete cloned original helper source")
 appended="\n"+"\n".join(R["new_helpers"].values());after+=appended.encode()
 new=functions(after);need(len(new)==4506 and set(new)==set(old)|set(R["new_helpers"]),"complete4506 function set")
 for n,b in old.items():
  if n not in R["changed_loops"]:need(new[n]==b,"all4498 untouched existing bodies "+n)
 inverse=after[:-len(appended.encode())]
 for row in reversed(relations):
  if row["name"] in R["changed_loops"]:inverse=inverse.replace(row["full_after"].encode(),row["full_before"].encode(),1)
 need(inverse==before,"whole15748233 parent inverse")
 vmraw=a.vm.read_bytes();need((len(vmraw),hashlib.sha256(vmraw).hexdigest())==(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),"entire unchanged original parser/VM")
 spec=importlib.util.spec_from_file_location("original_vm_for_parsing_only",a.vm);VM=importlib.util.module_from_spec(spec);spec.loader.exec_module(VM)
 headers={n:VM.HEAD.fullmatch(b.splitlines()[0]) for n,b in new.items()};need(all(headers.values()),"every original/new signature")
 signatures={n:([v.split(":")[1] for v in VM.args(h[2])],VM.args(h[3])) for n,h in headers.items()}
 proofs=[]
 def compatible(actual,want):return actual==want or (actual=="mutbuf" and want=="readbuf")
 for n in R["changed_loops"]+list(R["new_helpers"]):
  f=VM.parse(new[n]);need([t for _,t in f["blocks"][f["entry"]]["params"]]==signatures[n][0],"entry signature "+n)
  block_proofs=[]
  for label,block in f["blocks"].items():
   scope=dict(block["params"]);need(len(scope)==len(block["params"]),"block parameter names")
   def values(names):need(all(v in scope for v in names),"block-local defined SSA");return [scope[v] for v in names]
   def edge(target,args):
    need(target in f["blocks"],"real block edge");types=values(args);expected=[t for _,t in f["blocks"][target]["params"]]
    need(len(types)==len(expected) and all(compatible(a,b) for a,b in zip(types,expected)),"typed complete edge")
   for position,inst in enumerate(block["code"]):
    kind=inst[0]
    if kind=="op":
     _,outputs,op,args,attrs=inst;argtypes=values(args)
     if op=="call":
      need(attrs["function"] in signatures,"complete fixed callee");params,returns=signatures[attrs["function"]]
      need(len(argtypes)==len(params) and all(compatible(x,y) for x,y in zip(argtypes,params)) and [t for _,t in outputs]==returns,"entire typed call "+n)
     for name,typ in outputs:need(name not in scope,"single assignment within complete block");scope[name]=typ
    else:
     need(position==len(block["code"])-1,"one final terminator")
     if kind=="jump":edge(inst[1],inst[2])
     elif kind=="branch":need(values([inst[1]])==["bool"],"boolean branch");edge(inst[2],inst[3]);edge(inst[4],inst[5])
     elif kind=="ret":need(values(inst[1])==signatures[n][1],"complete return ABI")
     else:raise AssertionError("unknown control")
   need(block["code"][-1][0] in ("jump","branch","ret"),"complete block terminal")
   block_proofs.append(dict(name=label,params=block["params"],full_ordered_instructions=block["code"]))
  proofs.append(dict(name=n,whole_source=new[n],pin=pin(new[n].encode()),blocks=block_proofs))
 callers={n:[] for n in R["new_helpers"]}
 for name,body in new.items():
  for target in re.findall(r'\{"function":"(\w+)"\}',body):
   if target in callers:callers[target].append(name)
 expected={"r56_sgd_rankn_active_rank_v4":9,"r56_sgd_rankn_cached_address_v4":2,"r56_sgd_rankn_cached_get_v4":7,"r56_sgd_rankn_cached_store_v4":4}
 need({n:len(v)for n,v in callers.items()}==expected,"whole4506 exact new call-site population")
 need(set(callers["r56_sgd_rankn_active_rank_v4"])==set(R["changed_loops"]) and set(callers["r56_sgd_rankn_cached_get_v4"])==set(R["changed_loops"]) and set(callers["r56_sgd_rankn_cached_store_v4"])==set(R["changed_loops"]),"all cached ranks stay in four exact admitted loops")
 need(set(callers["r56_sgd_rankn_cached_address_v4"])=={"r56_sgd_rankn_cached_get_v4","r56_sgd_rankn_cached_store_v4"},"only two exact typed access wrappers")
 need(not a.output.exists(),"new derived output directory");a.output.mkdir(parents=True)
 write(a.output/"runtime.candidate.hepta",after);proof=enc(dict(complete_typed_blocks=proofs,whole4506_new_helper_callers=callers,all_loop_source_inverses=changes));write(a.output/"COMPLETE_LOCAL_TYPED_SOURCE_PROOF.json",proof)
 report=dict(schema="heptatorch.rankn-sgd.cached-address-complete-source-derivation.v1",status="PASS_COMPLETE_SOURCE_INVERSES_AND_LOCAL_TYPED_BLOCKS_ONLY",before=pin(before),after=pin(after),function_count=4506,unchanged_old_functions=4498,changed_old_functions=4,new_functions=4,relation=pin(relation_raw),original_parser_VM=pin(vmraw),proof=pin(proof),controller=pin(pathlib.Path(__file__).read_bytes()),elapsed_seconds=time.monotonic()-began,model_executed=False,native_executed=False,all_domain_Owner_and_trap_proof_completed=False,precondition=R["precondition"],qualified=False)
 write(a.output/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
