from pathlib import Path
import ast,hashlib,json
root=Path("/run/heptatorch-root-workbench/nd-generation3-source")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def argv(raw):
 values=[]
 for node in ast.walk(ast.parse(raw)):
  if isinstance(node,ast.Assign):
   try:v=ast.literal_eval(node.value)
   except (ValueError,TypeError):continue
   if isinstance(v,list) and "--fixed-producer" in v and "--output" in v:values.append(v)
 assert len(values)==1
 return values[0]
inputs={};deletions=[];python_files=0
for sub,count in (("original-fixed215",11),("original-transport",14)):
 base=root/"basis"/sub;raw=(base/"source-manifest.json").read_bytes();manifest=json.loads(raw)
 expected={**manifest["files"],"source-manifest.json":pin(raw)}
 assert len(expected)==count and {p.name for p in base.iterdir() if p.is_file()}==set(expected)
 for name,want in expected.items():
  body=(base/name).read_bytes();assert pin(body)=={k:want[k] for k in ("bytes","sha256")}
  inputs[sub+"/"+name]=pin(body)
  if name.endswith(".py"):
   python_files+=1
   for node in ast.walk(ast.parse(body)):
    if isinstance(node,ast.Call):
     f=node.func;name2=f.attr if isinstance(f,ast.Attribute) else f.id if isinstance(f,ast.Name) else ""
     if name2 in ("unlink","remove","rmdir","rmtree","removedirs"):deletions.append(dict(path=sub+"/"+name,call=name2,line=node.lineno))
record=json.loads((root/"original-argv-output-inverse.json").read_bytes())
before=argv((root/"basis"/"original-successor-guard.py").read_bytes())
after=argv((root/"generation-guard.py").read_bytes())
assert before==record["original_argv"] and after==record["derived_argv"] and len(before)==len(after)
diff=[dict(index=i,old=x,new=y) for i,(x,y) in enumerate(zip(before,after)) if x!=y]
assert diff==record["changed_arguments"] and len(diff)==1 and diff[0]["index"]==16 and before[-2]==after[-2]=="--output"
request=json.loads((root/"exact-request.json").read_bytes())
assert request["args"]==["-I","-S","-B","-c",(root/"generation-guard.py").read_text()]
assert request["timeout_seconds"]==record["original_timeout_seconds"]==3600
assert not deletions
print(json.dumps(dict(schema="heptatorch.root-nd192-new-generation-source-review.v1",status="PASS_WHOLE25_ORIGINAL_SOURCE_AND_OUTPUT_ONLY_ARGV",original_source_files=len(inputs),python_files_ast_checked=python_files,direct_file_deletion_calls=deletions,external_deletion_cause_known=False,source_inputs=inputs,argv_changes=diff,original_outer_timeout_seconds=3600,original_producer_modified=False,old_physical_identity_impersonated=False,new_generation_execution_attempted_here=False,current_custody_admission=False),sort_keys=True,indent=2))
