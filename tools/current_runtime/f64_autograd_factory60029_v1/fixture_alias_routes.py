"""Derive only the 77 fixed aliases of the three reviewed factory writers.

Every output is an explicit new source. No historical source tree is edited.
Whole-file identity and whole-function identity are both mandatory.
"""
import argparse,ast,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
INVENTORY_SHA="04d59db7c81b5313d411f15f98c40628ae2d5acb190c3aa6cf9db29ed0856414"
WRITER_PRODUCER_SHA="3c0a8948e0984eb79da934ed3122e88c7e54ff380f411730279e1403c46d136f"
CONTROL_SHA="29a54c5cfd04a65519f26c6c1f09b6f2e09698b05ad2dd3d37f027a70d4863b6"
COMMIT="0eed51343a919fdf15775ef25a3b4135dfda0519"
def need(v,m):
 if not v:raise ValueError("fixed writer alias migration: "+str(m))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(p,n,sha):
 raw=p.read_bytes();need(pin(raw)["sha256"]==sha,"complete fixed source module")
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
 need(p.read_bytes()==raw,"whole module unchanged after import");return m
def inventory():
 b=(HERE/"writer-aliases.json").read_bytes();need(pin(b)["sha256"]==INVENTORY_SHA,"entire fixed-tree alias inventory")
 rows=json.loads(b);need(len(rows)==9 and sum(len(x["paths"]) for x in rows)==77,"full nine bodies and77paths")
 result={}
 for row in rows:
  need(row["exact_body_equal"] is True and row["AST_equal"] is True,"exact byte and AST writer identity")
  for path in row["paths"]:
   q=Path(path);need(not q.is_absolute() and ".." not in q.parts and path not in result,"canonical unique recorded subject")
   result[path]=row
 return result
def function(raw,name,cls=None):
 t=ast.parse(raw);scope=t.body
 if cls is not None:
  match=[x for x in scope if isinstance(x,ast.ClassDef) and x.name==cls];need(len(match)==1,"unique entire class")
  scope=match[0].body
 match=[x for x in scope if isinstance(x,ast.FunctionDef) and x.name==name];need(len(match)==1,"unique complete function")
 n=match[0];lines=raw.splitlines(keepends=True);start=sum(map(len,lines[:n.lineno-1]));end=sum(map(len,lines[:n.end_lineno]))
 return raw[start:end],start,end
def derive(relative,raw,originals,producer):
 rows=inventory();need(relative in rows,"declared source path only");r=rows[relative]
 need(type(raw)is bytes and pin(raw)==r["source"] and git(raw)==r["git_blob_sha1"],"complete original alias file")
 family=r["kind"]
 canonical_kind={"numeric":"numeric-native","probe":"matmul-probe","literal":"literal-cases"}[family]
 canonical_oid=producer.SPECS[canonical_kind][3];canonical=originals[canonical_oid]
 canonical_derived,canonical_proof=producer.derive(canonical_kind,canonical)
 if family=="literal":
  need(raw==canonical,"whole canonical literal factory")
  derived=canonical_derived;inverse=canonical_proof
  edits=canonical_proof["edits"]
 else:
  old,start,end=function(raw,"create","Observer")
  basis,_,_=function(canonical,"create","Observer")
  new,_,_=function(canonical_derived,"create","Observer")
  need(old==basis and pin(old)==r["function_bytes"],"whole alias create equals reviewed canonical create")
  derived=raw[:start]+new+raw[end:]
  need(derived[:start]+old+derived[start+len(new):]==raw,"whole alias inverse")
  edits=[dict(offset=start,old=old.decode(),new=new.decode())];inverse=None
  ta=ast.parse(raw);tb=ast.parse(derived)
  for n in ta.body:
   if isinstance(n,ast.FunctionDef):need(function(raw,n.name)[0]==function(derived,n.name)[0],"every other module function unchanged")
   elif isinstance(n,ast.ClassDef):
    for method in n.body:
     if isinstance(method,ast.FunctionDef) and (n.name,method.name)!=("Observer","create"):
      need(function(raw,method.name,n.name)[0]==function(derived,method.name,n.name)[0],"every other class method unchanged")
 ast.parse(derived)
 return derived,dict(status="PASS_FIXED_ALIAS_WHOLE_FILE_ROUTE_INVERSE_SOURCE_ONLY",
  original_commit=COMMIT,original_relative_path=relative,writer_family=family,
  original=pin(raw),original_git_sha1=r["git_blob_sha1"],derived=pin(derived),
  full_original_file_inverse=True,edits=edits,canonical_derivation=canonical_proof,
  literal_full_inverse=inverse,all_other_file_bytes_unchanged=True,
  data_and_assertions_preserved=True,mode="explicit new output; historical originals unchanged",
  native_or_Torch_executed=False,qualification_transferred=False)
def source_paths():
 return [Path(__file__).resolve(),HERE/"writer-aliases.json",HERE/"fixture_routes.py",HERE/"fixture_controls.py"]
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--originals",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();need(a.originals.resolve()!=a.output.resolve(),"new separate output root")
 a.output.mkdir(parents=True,exist_ok=False)
 before={str(p):p.read_bytes() for p in source_paths()}
 producer=module(HERE/"fixture_routes.py","canonical_whole_writer_route",WRITER_PRODUCER_SHA)
 controls=module(HERE/"fixture_controls.py","canonical_writer_semantic_controls",CONTROL_SHA)
 inv=inventory();oids=sorted(set(r["git_blob_sha1"] for r in inv.values()))
 originals={oid:(a.originals/(oid+".py")).read_bytes() for oid in oids}
 need(all(git(raw)==oid for oid,raw in originals.items()),"all nine whole originals")
 proofs={};unique={};all_paths=[]
 for relative,row in sorted(inv.items()):
  raw=originals[row["git_blob_sha1"]];derived,proof=derive(relative,raw,originals,producer)
  target=a.output/"derived"/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as f:f.write(derived)
  target.chmod(0o644);need(target.read_bytes()==derived,"whole generated alias reread")
  proofs[relative]=proof;unique[row["git_blob_sha1"]]=(row["kind"],raw,derived);all_paths.append(relative)
 results={}
 for oid,(family,raw,derived) in unique.items():
  check={"numeric":controls.numeric_relation,"probe":controls.probe_relation,"literal":controls.literal_relation}[family]
  vectors=check(raw,derived);results[oid]=dict(family=family,vectors=vectors,vector_count=len(vectors))
 negative=[]
 sample=next(k for k,v in inv.items() if v["kind"]=="numeric");raw=originals[inv[sample]["git_blob_sha1"]]
 for name,path,b in [("unknown_relative",sample+".unknown",raw),("whole_file_changed",sample,raw+b"\n")]:
  error=None
  try:derive(path,b,originals,producer)
  except ValueError as exc:error=str(exc)
  need(error is not None,"input-boundary mutation rejected");negative.append(dict(name=name,rejected=error))
 need(len(proofs)==77 and len(results)==9,"exact original alias population")
 need(sum(x["vector_count"] for x in results.values())==768,"all nine actual writer vector sets")
 need(all(Path(q).read_bytes()==b for q,b in before.items()),"complete producer originals unchanged")
 need(all((a.originals/(oid+".py")).read_bytes()==b for oid,b in originals.items()),"all original alias files unchanged")
 report=dict(status="PASS_COMPLETE77_PINNED_WRITER_ALIAS_SOURCE_INVERSES_ONLY",
  paths=77,whole_original_bodies=9,synthetic_packet_vectors=768,
  proofs=proofs,source_controls=results,input_rejections=negative,
  complete_original_inventory_sha256=INVENTORY_SHA,native_or_Torch_executed=False,
  dynamic_suite_loaders_or_hardcoded_recipe_pins_not_rewritten=True,
  original_numerical_populations_not_executed_or_reduced=True,qualification_transferred=False)
 (a.output/"report.json").write_bytes(encode(report))
 print(json.dumps({k:report[k] for k in ["status","paths","whole_original_bodies","synthetic_packet_vectors","native_or_Torch_executed"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
