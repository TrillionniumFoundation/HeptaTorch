#!/usr/bin/env python3
"""Actual local complete source/inverse and exact-reader declaration checks."""
import ast,copy,hashlib,json,sys,types
from pathlib import Path
ROOT=Path(__file__).parent;OUT=ROOT/"prepared"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(n):return(ROOT/n).read_bytes()
def obj(n):return json.loads(read(n))
def ident(r):return{k:r[k]for k in("bytes","sha256")}
def row(r):return{k:r[k]for k in("path","bytes","sha256")}
def main():
 io=obj("prepared/IO_BINDINGS.json");oldio=obj("original-v2/stage/IO_BINDINGS.json")
 aliases=obj("original-v2/original-io/READ_ALIASES.json");dirs=obj("original-v2/original-io/DIRECTORY_ALIASES.json")
 manifest=obj("prepared/CONTROL_MANIFEST.json");closure=obj("prepared/INPUT_CLOSURE.json")
 allowed={};domains={}
 def add(r,domain):
  r=row(r);p=r["path"];need(p not in allowed or allowed[p]==r,"one exact declaration "+p);allowed[p]=r;domains.setdefault(p,set()).add(domain)
 for x in aliases["aliases"]:add(x["logical"],"original_logical");add(x["actual"],"original_actual")
 for n,r in manifest["files"].items():add(dict(path=io["stage_root"]+"/"+n,**r),"actual_stage")
 add(dict(path=io["stage_root"]+"/CONTROL_MANIFEST.json",**pin(read("prepared/CONTROL_MANIFEST.json"))),"actual_stage")
 for r in io["current_inputs"]:add(r,"declared_current")
 for k in("read_aliases","directory_aliases","current_location_aliases"):add(io[k],"fixed_document")
 mc=obj("prepared/MODEL_ENTITY_BINDING.json")
 for k in("origin_custody","copy_custody"):add(mc[k],"fixed_custody")
 # Reuse the entire already published static declaration parser, not an eval of arbitrary expressions.
 raw=read("original-v2/installer/AUDIT_COMPLETE_DECLARATIONS.original.py")
 original=ast.parse(raw);names={"collect","constant","assign","Unresolved"}
 text="\n\n".join(ast.get_source_segment(raw.decode(),n)for n in original.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names)
 ns=dict(ast=ast,json=json,Path=Path,occurrences=[]);exec(compile(text,"original_static_parser.py","exec"),ns)
 occurrences=ns["occurrences"];dynamic=[];compiled=[]
 for name in sorted(set(manifest["files"])|{"CONTROL_MANIFEST.json"}):
  b=read("prepared/"+name)
  if name in manifest["files"]:need(pin(b)==manifest["files"][name],"full stage pin "+name)
  if name.endswith(".json"):ns["collect"](json.loads(b),name,"complete_json")
  elif name.endswith(".py"):
   tree=ast.parse(b);compile(b,name,"exec");compiled.append(name)
   for n in ast.walk(tree):
    if isinstance(n,ast.Dict):
     try:v=ast.literal_eval(n)
     except(ValueError,TypeError,SyntaxError):continue
     ns["collect"](v,name,"literal_dict_line_"+str(n.lineno))
   env={}
   for n in tree.body:
    if isinstance(n,(ast.Assign,ast.AnnAssign)):
     try:
      v=ns["constant"](n.value,env);ns["collect"](v,name,"static_assignment_line_"+str(n.lineno))
      for target in n.targets if isinstance(n,ast.Assign)else[n.target]:ns["assign"](target,v,env)
     except(ValueError,TypeError,SyntaxError,ns["Unresolved"],KeyError):
      dynamic.append(dict(source=name,line=n.lineno,source_text=ast.get_source_segment(b.decode(),n)))
 unknown={};mismatch={};known=[]
 for x in occurrences:
  r=x["row"];p=r["path"]
  if p not in allowed:unknown.setdefault(p,[]).append(x)
  elif allowed[p]!=r:mismatch.setdefault(p,[]).append(x)
  else:known.append(x)
 expected_unknown={manifest["prior_ai_stage_manifest"]["path"],"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch"}
 need(set(unknown)==expected_unknown and not mismatch,"only original two inert provenance/native declarations remain excluded: "+repr((list(unknown),list(mismatch))))
 oldrows={r["path"]:r for r in oldio["current_inputs"]};newrows={r["path"]:r for r in io["current_inputs"]}
 need(len(oldrows)==1192 and all(newrows[p]==v for p,v in oldrows.items()),"all original1192 exact rows retained")
 for k in("read_aliases","directory_aliases","input_root","input_count","input_bytes","directory_count","closed_scope_counts","resource","original_source_reader"):need(io[k]==oldio[k],"complete original root/count/resource "+k)
 inverse_rows=[]
 for n in("SOURCE_CURRENT.py.whole_inverse.json","RUN_SOURCE_CURRENT.py.whole_inverse.json","CURRENT_SOURCE_SUPPORT.py.whole_inverse.json","AI_SOURCE_IO.py.whole_inverse.json","STATIC_HELPER_WHOLE_INVERSE.json"):
  v=obj("prepared/"+n);b=v["before"]["whole_utf8"].encode();a=v["after"]["whole_utf8"].encode()
  need(pin(b)==ident(v["before"])and pin(a)==ident(v["after"]),"whole source endpoints "+n);x=b
  for e in v["edits"]:
   old=e["before"].encode();new=e["after"].encode();at=e["offset"]
   need(pin(x)==e["whole_before"]and x[at:at+len(old)]==old,"complete forward edit before "+n);x=x[:at]+new+x[at+len(old):];need(pin(x)==e["whole_after"],"complete forward edit after "+n)
  need(x==a,"complete current source "+n)
  for e in reversed(v["edits"]):
   old=e["before"].encode();new=e["after"].encode();at=e["offset"]
   need(pin(x)==e["whole_after"]and x[at:at+len(new)]==new,"whole inverse edit before "+n);x=x[:at]+old+x[at+len(new):];need(pin(x)==e["whole_before"],"whole inverse edit after "+n)
  need(x==b,"complete inverse original "+n);inverse_rows.append(dict(file=n,before=pin(b),after=pin(a),edits=len(v["edits"])))
 n={};code=read("prepared/AI_SOURCE_IO.py");exec(compile(code,"AI_SOURCE_IO.py","exec"),n)
 new=n["AliasIO"];old=n["CI147_OriginalAliasIO"]
 for name in("location","read","query_path","directory","scan_directories","stage_readback","_model_record_controls","verify_model_record_result","seven_directory_plan","seven_directory_binding"):
  need(getattr(new,name)is getattr(old,name),"original inherited complete reader "+name)
 location=obj("prepared/CURRENT_LOCATION_ALIASES.json");mapped={x["logical"]["path"]:x["actual"]for x in location["aliases"]}
 # Meaningful exact-reader permission checks with actual declarations and known payload bytes.
 holder=object.__new__(new);holder.files={x["logical"]["path"]:x for x in aliases["aliases"]};holder.actual_files={x["actual"]["path"]:x for x in aliases["aliases"]}
 holder.stage_files={p:r for p,r in allowed.items()if"actual_stage"in domains[p]};holder.fixed_documents={p:r for p,r in allowed.items()if any(x.startswith("fixed_")for x in domains[p])}
 holder.current_files={p:mapped.get(p,r)for p,r in newrows.items()if p not in holder.files and p not in holder.actual_files}
 holder.output_roots=tuple(Path(io[k])for k in("source_output","actual_output"));checks=[]
 for logical,actual in mapped.items():need(holder.location(logical)==actual,"complete exact mapped location");checks.append(dict(kind="allowed_exact_file",logical=logical,actual=actual))
 for p in sorted(expected_unknown|{str(Path(io["current_endpoint"]["source_index"]["path"]).parent),io["stage_root"]+"/unknown.py",io["input_root"]+"/not-declared","/heptatorch/current110-source147-inputs-v1/not-declared","/tmp/unregistered-source147"}):
  try:holder.location(p)
  except AssertionError:checks.append(dict(kind="unknown_path_rejected",path=p))
  else:raise AssertionError("unexpected input authorization "+p)
 # Exact aliases delegate the original expected row, preserving authority and bytes.
 sample=closure["new_local_payloads"][0];expected=sample["input"];body=read(sample["local_name"]);calls=[]
 def strict(path,declared):
  calls.append(dict(path=path,expected=declared))
  need(path==sample["output"]["path"]and declared==expected,"same original expected authority and one exact physical path");return body
 holder.strict=strict
 need(holder.read(expected["path"],expected)==body and calls==[dict(path=sample["output"]["path"],expected=expected)],"original full reader delegation actually executed")
 altered=dict(expected,sha256="0"*64)
 try:holder.read(expected["path"],altered)
 except AssertionError:checks.append(dict(kind="altered_expected_hash_rejected"))
 else:raise AssertionError("altered hash accepted")
 launch=obj("prepared/SOURCE_EXECUTION_ARGS.json");run=obj("prepared/RUN_SOURCE_INPUTS.json")
 need(launch["args"]==["-I","-S","-B",io["stage_root"]+"/RUN_SOURCE_CURRENT.py"]and launch["cwd"]==io["stage_root"]and launch["timeout_seconds"]==420 and launch["memory_max_bytes"]==2147483648,"exact existing outer CLI and budget")
 need(run["stage"]["timeout_seconds"]==180 and run["stage"]["memory_max_bytes"]==2147483648 and run["io_bindings"]==dict(path=io["stage_root"]+"/IO_BINDINGS.json",**pin(read("prepared/IO_BINDINGS.json"))),"original inner budget and exact IO graph")
 result=dict(schema="heptatorch.current110.source147.complete-local-control-checks.v1",status="PASS_COMPLETE_SOURCE_INVERSES_AND_EXACT_IO_DECLARATIONS_ONLY",
  stage_controls=27,compiled_complete_python=compiled,all_original1192_rows_preserved=True,new_current_count=len(newrows),new_current_bytes=sum(r["bytes"]for r in newrows.values()),
  original1833_inputs_retained=True,original26_closures_retained=True,complete_source_inverses=inverse_rows,exact_reader_controls=checks,
  static_declarations=dict(total=len(occurrences),known=len(known),unknown=unknown,identity_mismatch=mismatch,unresolved_assignments=dynamic),
  parser_original_source=pin(raw),parser_complete_helpers_retained=sorted(names),models_executed=False,H_executed=False,full_SOURCE_admission=None,original32_admission=None)
 (OUT/"LOCAL_CONTROL_CHECKS.json").write_bytes(enc(result));print(json.dumps(dict(status=result["status"],compiled=len(compiled),inverse_steps=sum(x["edits"]for x in inverse_rows),declarations=len(occurrences),unknown=len(unknown),reader_checks=len(checks),report=pin(enc(result))),sort_keys=True))
if __name__=="__main__":main()
