import argparse,copy,json,re,types
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from bundle_common import namespace,payload,read,pin,enc
def module(path,name):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(read(path),str(path),"exec"),m.__dict__);return m
def verify(root,ns):
 root=Path(root);ns=Path(ns);namespace(ns);B=payload(root,ns);E=json.loads(read(root/"EVIDENCE.json"));M=module(root/"parent/basis/tools/current_runtime/build.py","fixed_builder")
 assert M.LIMITS==E["limits"]
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";prefix="tools/current_runtime/source/"
 trees={};parses={};units={};summaries={};manifests={};owners={};clients={}
 for kind in("parent","forward","clone"):
  src=root/kind/"basis";rows=E[kind]["source82"];cs=E[kind]["client14"]
  tree={r:read(src/r,e)for r,e in rows.items()};assert len(tree)==82
  client={r:read(root/kind/"client14"/r,e)for r,e in cs.items()};assert len(client)==14
  assert {p.relative_to(src).as_posix()for p in src.rglob("*")if p.is_file()}==set(rows)
  assert {p.relative_to(root/kind/"client14").as_posix()for p in(root/kind/"client14").rglob("*")if p.is_file()}==set(cs)
  mf=json.loads(tree[mr]);raw,us,sm=M.check_sources(mf,src/prefix,read);P=M.parse_source(raw);assert raw==tree[rr]and P["functions"]==E[kind]["functions"]and sm["units_planned"]==64
  o={n:e["name"]for e,b,p in us if e["name"]not in M.SUPPORT for n in p["definitions"]};assert len(o)==P["functions"]
  ext=sum(sum(t.decode()in p["imports"]for t in M.CALL.findall(body))for e,b,p in us for body in p["definitions"].values());assert ext==E[kind]["external_calls"]
  trees[kind]=tree;clients[kind]=client;parses[kind]=P;units[kind]={e["name"]:(e,b,p)for e,b,p in us};summaries[kind]=sm;manifests[kind]=mf;owners[kind]=o
 base=parses["parent"]["definitions"];base_tree=trees["parent"];assert len(base)==4361
 results={}
 for kind in("forward","clone"):
  P=parses[kind];tree=trees[kind];mf=manifests[kind];assert clients[kind]==clients["parent"]
  assert set(P["definitions"])>=set(base)and all(P["signatures"][n]==parses["parent"]["signatures"][n]and owners[kind][n]==owners["parent"][n]for n in base)
  G=module(root/"proofs"/kind/"TRANSFORM.py","whole_"+kind)
  if kind=="forward":
   changes,added,proof=G.forward_transform({n:base[n]for n in G.MODES});affected="scan3920v1_16"
  else:
   changes,added,proof=G.clone_transform({n:base[n]for n in(G.TARGET,G.CANON,G.GET_OLD,G.GET_NEW,G.CALLER)});affected="scan3920v1_19"
   callers=sorted(n for n,b in base.items()if G.TARGET.encode()in M.CALL.findall(b));assert callers==[G.CALLER]
   assert owners["parent"][G.CANON]=="silu_inplace_f32_forward_v1"and owners["parent"][G.CANON]in summaries["parent"]["module_dependencies"][affected]
  assert enc(proof)==read(root/"proofs"/kind/"PROOF.json")
  assert set(P["definitions"])==set(base)|set(added)
  for n,b in base.items():assert P["definitions"][n]==changes.get(n,b)
  for n,b in added.items():assert P["definitions"][n]==b and owners[kind][n]==affected
  unitpath=prefix+units["parent"][affected][0]["path"];before_unit=units["parent"][affected][1];after_unit=units[kind][affected][1]
  inverse=dict(tree)
  for n,b in added.items():
   for r in(rr,unitpath):assert inverse[r].count(b)==1;inverse[r]=inverse[r].replace(b,b"",1)
  for n,b in changes.items():
   for r in(rr,unitpath):assert inverse[r].count(b)==1;inverse[r]=inverse[r].replace(b,base[n],1)
  old_exports=units["parent"][affected][2]["exports"];new_exports=units[kind][affected][2]["exports"];assert new_exports==old_exports+list(added)
  x=("exports("+",".join(old_exports)+")\n").encode();y=("exports("+",".join(new_exports)+")\n").encode();assert inverse[unitpath].count(y)==1;inverse[unitpath]=inverse[unitpath].replace(y,x,1)
  for u,(entry,body,up)in units[kind].items():
   old=units["parent"][u][2];expected=set(old["imports"])|({G.CANON}if kind=="clone"and u==affected else set())
   assert set(up["imports"])==expected and all(up["signatures"][n]==v for n,v in old["signatures"].items())
   if u!=affected:assert body==units["parent"][u][1]
  if kind=="clone":
   h=base[G.CANON].split(b"\n",1)[0];assert h.endswith(b" entry(b0)");decl=h[:-len(b" entry(b0)")]+b" external()\n";assert inverse[unitpath].count(decl)==1;inverse[unitpath]=inverse[unitpath].replace(decl,b"",1)
  assert inverse[unitpath]==before_unit and inverse[rr]==base_tree[rr]
  bm=manifests["parent"];assert set(mf)==set(bm)and all(mf[k]==v for k,v in bm.items()if k not in("name","runtime","units"))
  assert len(mf["units"])==len(bm["units"])==64
  for a,b in zip(mf["units"],bm["units"]):
   assert {k:v for k,v in a.items()if k!="sha256"}=={k:v for k,v in b.items()if k!="sha256"}
  im=copy.deepcopy(mf)
  for k in("name","runtime","units"):im[k]=bm[k]
  assert enc(im)==base_tree[mr];inverse[mr]=enc(im);assert inverse==base_tree
  assert summaries[kind]["module_dependencies"]==summaries["parent"]["module_dependencies"]
  results[kind]={"functions":P["functions"],"whole_parent82_inverse":True,"client14_unchanged":True,"old4361_ABIs_owners_preserved":True,"all14limits_and_module_edges_preserved":True,"complete_whole_function_proof_replayed":True,"behavior_qualified":False}
 return {"status":"PASS_COMPLETE_PORTABLE_SOURCE_AND_WHOLE_DONOR_PROOFS","parent_functions":4361,"components":results,"native_or_Torch_executed":False}
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",required=True);a=p.parse_args();print(json.dumps(verify(a.root,Path(__file__).resolve().parent),sort_keys=True))
