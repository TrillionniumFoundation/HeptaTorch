"""Compose full parent 3845, private scan18 math, and public graph candidate."""
from pathlib import Path
import hashlib,importlib.util,json,os,re,stat,sys
ROOT=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2")
PARENT=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta")
MATH=Path("/tmp/HeptaTorch-cumsum63321-private-source-H-v1/generated/functions.hepta")
CHECKERS=Path("/tmp/HeptaTorch-float-cumprod3844-paired-native-H-v1/package/expected-projection-package")
PINS={"basis-build-portable.py":(18770,"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"),"basis-source-checker.py":(9493,"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),"basis-ssa-slot-checker.py":(3762,"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7")}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"ordinary input "+str(p))
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,"stable whole input")
 if want is not None:need((len(b),hashlib.sha256(b).hexdigest())==tuple(want),"exact input "+str(p))
 row=dict(path=str(p),**pin(b),identity=ident(s));need(str(p)not in INPUTS or INPUTS[str(p)]==row,"same complete input");INPUTS[str(p)]=row;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 need(p.read_bytes()==b,"output readback")
def module(p,name):
 sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def cycle_path(graph):
 done=set();active=set();path=[]
 def walk(n):
  if n in active:return path[path.index(n):]+[n]
  if n in done:return None
  active.add(n);path.append(n)
  for child in sorted(graph.get(n,())):
   got=walk(child)
   if got:return got
  active.remove(n);path.pop();done.add(n);return None
 for n in sorted(graph):
  got=walk(n)
  if got:return got
 return []
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked interpreter")
 out=ROOT/"generated";out.mkdir(parents=True,exist_ok=False);os.umask(0o022)
 report=dict(schema="heptatorch.scan63320-63321.complete-public-graph-source.v1",status="CHECKING",native_runtime_executed=False,Torch_executed=False,full_graph_qualified=False,full_pytorch_rewrite_complete=False)
 try:
  for n,p in PINS.items():save(out/"checker"/n,read(CHECKERS/n,p))
  P=module(out/"checker/basis-build-portable.py","scan_original_parser")
  C=module(out/"checker/basis-source-checker.py","scan_original_checker")
  S=module(out/"checker/basis-ssa-slot-checker.py","scan_original_ssa")
  index=json.loads(read(ROOT/"source/source-index.json"));inputs={n:read(ROOT/"source"/n,(w["bytes"],w["sha256"]))for n,w in index["files"].items()}
  new={n:s.encode()for n,s in json.loads(inputs["functions.json"]).items()};proof=json.loads(inputs["derivation.json"]);hooks=proof["hooks"];forks=proof["forks"]
  previous_raw=inputs["predecessor-functions.json"];previous=json.loads(previous_raw);delta=json.loads(inputs["predecessor-inverse.json"])
  need(pin(previous_raw)==delta["previous"],"complete actual3923 common source")
  restored={n:s.decode()for n,s in new.items()}
  for name in delta["added_functions"]:
   need(name in restored and name not in previous,"new derivative name");del restored[name]
  for e in reversed(delta["edits"]):
   need(restored[e["name"]].count(e["after"])==1,"complete predecessor inverse context");restored[e["name"]]=restored[e["name"]].replace(e["after"],e["before"],1)
  need(restored==previous and(json.dumps(restored,indent=2)+"\n").encode()==previous_raw,"entire actual3923 common source inverse")
  parent=read(PARENT,(12613081,"096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6"));before=C.functions(parent)
  need(before["publiccumsum3595_add"]==inputs["basis-publiccumsum3595-add.hepta"],"entire original preserved-payload F64 addition dependency")
  math_original=read(MATH,(61645,"8acffd7fbfb36d776fe89aa83f53fe5adb27f7da38c965baa16ac152665ccc33"))
  need(math_original==inputs["math-before.hepta"],"entire original18 math dependency")
  math=inputs["math-after.hepta"];math_inverse=json.loads(inputs["math-inverse.json"])
  mf_original=C.functions(math_original);mf=C.functions(math);target=math_inverse["function"]
  need(pin(math_original)==math_inverse["complete_functions_before"]and pin(math)==math_inverse["complete_functions_after"],"both whole math module pins")
  need(target=="cumprodad3845_lane"and len(mf)==len(mf_original)==18 and list(mf)==list(mf_original),"complete unchanged18 name order")
  old_body=mf_original[target];new_body=mf[target];old_call=math_inverse["edit"]["old"].encode();new_call=math_inverse["edit"]["new"].encode()
  need(pin(old_body)==math_inverse["before"]and pin(new_body)==math_inverse["after"],"both complete math function pins")
  need(old_body.count(old_call)==new_body.count(new_call)==math_inverse["edit"]["occurrences"]==1,"one math operand-order edit")
  need(old_body.replace(old_call,new_call,1)==new_body and new_body.replace(new_call,old_call,1)==old_body,"entire math body forward and inverse")
  need(math_original.count(old_body)==math.count(new_body)==1 and math_original.replace(old_body,new_body,1)==math and math.replace(new_body,old_body,1)==math_original,"entire original18 math module inverse")
  need([n for n in mf if mf[n]!=mf_original[n]]==[target],"all17 other private math bodies unchanged")
  need(len(before)==3845 and b"".join(mf.values())==math,"complete fixed basis")
  need(len(hooks)==len(set(hooks))and set(new)&set(before)==set(hooks),"exact declared public hooks")
  need(not set(mf)&(set(new)|set(before)),"no math collisions");need(len(forks)==len({r["name"]for r in forks}),"unique derivations")
  for r in forks:
   original=before[r["basis"]];derived=new[r["name"]]
   need(pin(original)["sha256"]==r["original_sha256"]and pin(derived)["sha256"]==r["derived_sha256"],"whole fork pins "+r["name"]);replay=original
   for a,b in r["edits"]:
    a=a.encode();b=b.encode();need(a in replay,"forward edit exists");replay=replay.replace(a,b)
   need(replay==derived,"whole forward "+r["name"])
   for a,b in reversed(r["edits"]):
    a=a.encode();b=b.encode();need(b in replay,"inverse edit exists");replay=replay.replace(b,a)
   need(replay==original,"whole inverse "+r["name"])
  replacement=parent
  for n in hooks:
   need(replacement.count(before[n])==1,"one whole original hook");replacement=replacement.replace(before[n],new[n],1)
  suffix=math+b"".join(v for n,v in new.items()if n not in before);aggregate=replacement+suffix;after=C.functions(aggregate)
  need(len(after)==3845+18+len(new)-len(hooks)and set(after)==set(before)|set(mf)|set(new),"exact successor inventory")
  changed=[n for n in before if before[n]!=after[n]];need(set(changed)==set(hooks),"only declared hooks change");recover=aggregate[:-len(suffix)]
  for n in reversed(hooks):
   need(recover.count(new[n])==1,"one hook inverse");recover=recover.replace(new[n],before[n],1)
  need(recover==parent,"complete original source inverse");need(C.external(after)==C.external(before),"no new external runtime dependency")
  parsed=P.parse_source(aggregate);checked=[]
  for n,b in {**mf,**new}.items():
   C.check_function(n,b);slot=S.highest_slot(b);need(slot<=S.LIMIT,"original SSA2047 bound "+n);checked.append(dict(function=n,source=pin(b),highest_ssa_slot=slot))
  for n in hooks:need(P.signature(P.HEADER.match(before[n]))==P.signature(P.HEADER.match(new[n])),"unchanged public signature/effects "+n)
  graph={n:set(t)&set(after)for n,t in parsed["calls"].items()};cycle=cycle_path(graph);report["call_cycle"]=cycle
  need(not cycle,"complete call graph cycle: "+" -> ".join(cycle))
  raw_new=b"".join(new.values());save(out/"functions.hepta",raw_new);save(out/"aggregate.hepta",aggregate)
  for n,b in new.items():save(out/"functions"/(n+".hepta"),b)
  report.update(status="PASS_COMPLETE_PUBLIC_GRAPH_SOURCE_ONLY",parent=pin(parent),private_math=pin(math),original_private_math=pin(math_original),complete_private_math_inverse=True,changed_private_math_functions=[target],source=pin(aggregate),new_functions=pin(raw_new),parent_functions=3845,functions=len(after),common_function_bodies=len(new),added_common_functions=len(new)-len(hooks),changed_parent_functions=changed,unchanged_parent_functions=3845-len(hooks),complete_parent_inverse=True,complete_fork_inverses=len(forks),checked=checked,maximum_highest_ssa_slot=max(r["highest_ssa_slot"]for r in checked),original_limits=P.LIMITS,external_dependencies=sorted(C.external(after)))
  for p,r in list(INPUTS.items()):read(p,(r["bytes"],r["sha256"]))
  report.update(inputs=INPUTS,all_inputs_unchanged=True)
 except Exception as e:
  report.update(status="FAIL",error=type(e).__name__+": "+str(e),inputs=INPUTS);save(out/"report.json",encode(report));raise
 save(out/"report.json",encode(report));print(json.dumps({k:report[k]for k in("status","parent","source","functions","added_common_functions","changed_parent_functions","complete_parent_inverse","complete_fork_inverses","maximum_highest_ssa_slot")},sort_keys=True),flush=True)
if __name__=="__main__":main()
