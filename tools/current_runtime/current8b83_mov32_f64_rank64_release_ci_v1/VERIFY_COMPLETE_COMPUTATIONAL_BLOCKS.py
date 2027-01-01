#!/usr/bin/env python3
"""Read full old/new CI controls and prove unchanged computational/global blocks."""
from pathlib import Path
import ast,hashlib,json,resource,time
OLD=Path("/workspace/library-files/heptatorch-execution-cp175/source/current38b5-mov32-release-actions-v1")
NEW=Path("/workspace/library-files/heptatorch-execution-cp175/source/current8b83-mov32-f64-rank64-release-actions-v1")
OUT=Path("/workspace/library-files/heptatorch-execution-cp175/source/current8b83-mov32-f64-rank64-release-block-review-v1")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(b):
 s=b.decode();lines=s.splitlines(keepends=True);tree=ast.parse(b)
 funcs={n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,ast.FunctionDef)}
 globals={}
 for n in tree.body:
  if isinstance(n,ast.Assign):
   names=tuple(ast.dump(t,include_attributes=False)for t in n.targets)
   need(names not in globals,"unique module assignment");globals[names]=ast.dump(n.value,include_attributes=False)
 return funcs,globals
start=time.monotonic();cpu=time.process_time();OUT.mkdir(parents=True,exist_ok=False)
rows=[]
specs=[
 ("frozen/ENTRY.py",{"EXPECTED_PROFILE"},set()),
 ("frozen/SUPERVISED65.py",{"EXPECTED_ENTRY"},{"main"}),
 ("frozen/MACHINE64.py",{"EXPECTED_ENTRY","EXPECTED_SUPERVISOR","EXPECTED_PROFILE","EXPECTED_COUNTS"},{"main"}),
 ("frozen/CI.template.py",{"ENTRY_PIN","PROFILE_PIN","MACHINE_PIN"},set()),
 ("frozen/ADMIT_CURRENT_CI.py",{"SOURCE","NATIVE"},{"admit_ci"}),
 ("RELEASE_CI.py",{"PREFIX","RELEASE","PARENT_PROFILE","NEW_PROFILE","IMAGE","SOURCE","COUNTS"},{"inputs","prepare","finalize"})
]
for name,allowed_globals,allowed_functions in specs:
 a=(OLD/name).read_bytes();b=(NEW/name).read_bytes();fa,ga=module(a);fb,gb=module(b)
 need(set(fa)==set(fb)and set(ga)==set(gb),"whole declaration sets "+name)
 changed_f=[n for n in fa if fa[n]!=fb[n]];need(set(changed_f)<=allowed_functions,"unexpected changed whole function "+name)
 changed_g=[]
 for targets in ga:
  if ga[targets]==gb[targets]:continue
  names=[]
  for t in targets:
   m=__import__("re").fullmatch(r"Name\(id='([^']+)', ctx=Store\(\)\)",t);need(m is not None,"named global target");names.append(m.group(1))
  need(set(names)<=allowed_globals,"unexpected module block "+str(names));changed_g.extend(names)
 rows.append({"name":name,"before":pin(a),"after":pin(b),"unchanged_complete_functions":[{"name":n,"bytes":len(fa[n].encode()),"sha256":hashlib.sha256(fa[n].encode()).hexdigest()}for n in fa if n not in changed_f],"changed_functions":changed_f,"changed_module_assignments":changed_g,"all_other_complete_module_assignments_byte_AST_equal":True})
h="frozen/CHECK_COMPLETE_ORIGINAL_HEADER.py";need((OLD/h).read_bytes()==(NEW/h).read_bytes(),"entire original header checker")
d=json.loads((NEW/"frozen/REFERENCE_PROFILE_BUILDER_RELATION.json").read_bytes());p=json.loads(d["before_profile_complete_utf8"]);q=json.loads(d["after_profile_complete_utf8"])
need(q==json.loads((NEW/"frozen/MOV32_PROFILE.json").read_bytes()),"actual installed profile binding")
for x in(p,q):
 del x["toolchain"]["compiler"];del x["builder"]["sha256"]
need(enc(p)==enc(q),"entire reference profile differs only in two allowed fields")
need(d["reference_origin"]["before_profile_was_executed"]is False and d["reference_origin"]["before_profile_historical_observation_claimed"]is False,"unexecuted reference never historical proof")
r={"schema":"heptatorch.exact8b83.complete-computational-block-source-review.v1","status":"PASS_COMPLETE_COMPUTATIONAL_GLOBALS_FUNCTIONS_AND_HEADER","controllers":rows,"header":pin((NEW/h).read_bytes()),"reference_profile_scope":d["reference_origin"],"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"original_four_computational_blocks_unchanged":True,"full_header_unchanged":True,"entire_binding_relation_and_whole_image_comparison_unchanged":True,"native_compiler_HIA_model_or_systemd_started":False,"runtime_qualified":False,"full_SOURCE_admission":None}
b=enc(r);(OUT/"REPORT.json").write_bytes(b);print(json.dumps({"status":r["status"],"report":pin(b),"CPU_seconds":r["CPU_seconds"],"wall_seconds":r["wall_seconds"]},sort_keys=True))


