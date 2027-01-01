#!/usr/bin/env python3
"""Bind the complete native/MACHINE CI to the fixed typed-state source."""
import argparse,ast,hashlib,json,os,re,resource,signal,subprocess,time,types
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
OLD=B/"precision/composed-alpha-full65-ci-v1"
ORIG="tools/current_runtime/composed_public_optimizers_alpha_ci_v1"
PREFIX="tools/current_runtime/typed_lowprecision_optimizers_ci_v1"
V6="tools/current_runtime/adam_lowp96c6_native65_machine64_v1"
WORKFLOW=".github/workflows/heptatorch-typed-lowprecision-optimizers-full65-once-v1.yml"
h=types.ModuleType("_typed_ci_source_helpers");h.__file__=str(Path(__file__).with_name("RESTORE_CURRENT_SOURCE.py"))
_HELPER_RAW=Path(h.__file__).read_bytes()
assert len(_HELPER_RAW)==6033 and hashlib.sha256(_HELPER_RAW).hexdigest()=="f12b88134af8deb1bac7aed4f805e8a5b127b3468d8c28ab881f1c2a7462f323"
exec(compile(_HELPER_RAW,h.__file__,"exec",dont_inherit=True,optimize=0),h.__dict__)
pin,whole,create,parse,enc,need=h.pin,h.whole,h.create,h.parse,h.enc,h.need
SOURCE=PROFILE=COUNTS=IMPORTS=None
RELATIONS=[];INPUTS=[]
def get(p,w=None):
 raw,row=whole(p,w);INPUTS.append(row);return raw
def transform(name,before,edits):
 text=before.decode();applied=[]
 for old,new in edits:
  need(old!=new and old in text,"present binding "+name+" "+old[:70])
  count=text.count(old);text=text.replace(old,new);applied.append({"before":old,"after":new,"count":count})
 inverse=text
 for edit in reversed(applied):
  need(inverse.count(edit["after"])==edit["count"],"unique complete inverse "+name)
  inverse=inverse.replace(edit["after"],edit["before"])
 need(inverse.encode()==before,"whole original recovered "+name)
 if name.endswith(".py"):ast.parse(text);compile(text,name,"exec",dont_inherit=True,optimize=0)
 RELATIONS.append({"path":PREFIX+"/"+name,"before":{"text":before.decode(),**pin(before)},"after":{"text":text,**pin(text.encode())},"edits":applied,"entire_inverse_equal":True})
 return text.encode()
def assignment(text,name,value):
 old=re.findall("^"+re.escape(name)+"=.*$",text,re.M);need(len(old)==1,"unique assignment "+name);return old[0],name+"="+value
def population_edits(raw):
 edits=[]
 for line in raw.decode().splitlines():
  new=line
  for old,value in (("4588",str(COUNTS["functions"])),("44768",str(COUNTS["blocks"])),("211656",str(COUNTS["instructions"])),("27035",str(IMPORTS))):
   new=re.sub(r"(?<![A-Za-z0-9_])"+old+r"(?![A-Za-z0-9_])",value,new)
  if new!=line and (line,new) not in edits:edits.append((line,new))
 return edits
def main():
 global SOURCE,PROFILE,COUNTS,IMPORTS
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--capture",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,"fixed preparation budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("CI preparation90wall")));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=h.clean(a.output);repo=out/"checkout";repo.mkdir(parents=True,exist_ok=False);dest=repo/PREFIX
 capture=h.clean(a.capture);index_raw=get(capture/"frozen/SOURCE_CAPSULE_INDEX.json");index=parse(index_raw)
 SOURCE=index["source"];PROFILE=index["profile"];profile_raw=get(capture/"frozen/PROFILE.json",PROFILE);COUNTS=parse(profile_raw)["source_counts"]
 need(index["schema"]=="heptatorch.typed-lowprecision.standalone113.capsule.v1" and len(index["files"])==114 and COUNTS["units_planned"]==64,"fixed complete source capsule")
 captured=parse(get(capture/"REPORT.json"));need(captured["status"]=="PASS_COMPLETE114_BYTE_CAPSULE_AND_WHOLE64_IMPORT_CENSUS" and captured["source"]==SOURCE and captured["profile"]==PROFILE and captured["source_counts"]==COUNTS and captured["all_final_source_inputs_unchanged"] is True,"actual complete source capture")
 census=parse(get(capture/"COMPLETE_SOURCE_IMPORT_CENSUS.json"));IMPORTS=census["imported_calls"]
 need(census["source"]==SOURCE and census["profile"]==PROFILE and len(census["units"])==64 and sum(r["imported_call_occurrences"] for r in census["units"])==IMPORTS==captured["imported_calls"],"fixed whole64 import census")
 old_manifest=parse(get(OLD/"CHECKOUT_INPUTS.v2.json"));dependency=[]
 for row in old_manifest["files"]:
  if row["path"].startswith(V6+"/"):
   raw=get(OLD/"local-checkout-v1"/row["path"],row);create(repo/row["path"],raw);dependency.append(row)
 need(len(dependency)==128,"all original toolchain/header dependencies")
 for p in sorted((capture/"frozen").iterdir()):create(dest/"frozen"/p.name,get(p))
 for part in index["parts"]:create(dest/"source-capsule"/part["path"],get(capture/"source-capsule"/part["path"],part))
 old_common=get(OLD/"COMMON.py");tree=ast.parse(old_common)
 fixed=ast.literal_eval(next(n.value.args[0] for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="FIXED" for t in n.targets)))
 old_fixed=parse(fixed);new_fixed={}
 for name,want in old_fixed.items():
  if name in ("COMPLETE113_DELTA.json","RESTORE_ALPHA_SOURCE.py"):continue
  raw=get(capture/"frozen"/name) if name in ("ENTRY.py","PROFILE.json") else get(OLD/"local-checkout-v1"/ORIG/"frozen"/name,want)
  if name not in ("ENTRY.py","PROFILE.json"):create(dest/"frozen"/name,raw)
  new_fixed[name]=pin(raw)
 for name in ("SOURCE_CAPSULE_INDEX.json","RESTORE_CURRENT_SOURCE.py"):new_fixed[name]=pin(get(capture/"frozen"/name))
 common=old_common.decode()
 old_client=common[common.index(' delta=parse(read(a.repo/PREFIX/"frozen/COMPLETE113_DELTA.json"'):common.index(' e.recheck(c);return e,c,result')]
 new_client=' index=parse(read(a.repo/PREFIX/"frozen/SOURCE_CAPSULE_INDEX.json",FIXED["SOURCE_CAPSULE_INDEX.json"])[0])\n need(index["package_files"]==113 and index["entry_files"]==1 and len(index["files"])==114,"complete standalone113 plus ENTRY")\n for row in index["files"]:read(relative(root,row["path"]),row)\n'
 common_edits=[
  (ORIG,PREFIX),
  assignment(common,"FIXED","json.loads("+repr(json.dumps(new_fixed,separators=(",",":")))+")"),
  assignment(common,"SOURCE",json.dumps(SOURCE,separators=(",",":"))),
  assignment(common,"PROFILE",json.dumps(PROFILE,separators=(",",":"))),
  assignment(common,"COUNTS",json.dumps(COUNTS,separators=(",",":"))),
  ("complete4588 source population","complete"+str(COUNTS["functions"])+" source population"),
  (old_client,new_client)]
 common_new=transform("COMMON.py",old_common,common_edits);create(dest/"COMMON.py",common_new);common_pin=pin(common_new)
 header_old='assert len(_RAW)==8907 and hashlib.sha256(_RAW).hexdigest()=="db0675c076c427a10e77c618664349b821c86cea80849baf641226d67159077a"'
 header_new='assert len(_RAW)=='+str(common_pin["bytes"])+' and hashlib.sha256(_RAW).hexdigest()=="'+common_pin["sha256"]+'"'
 shared=[(header_old,header_new),("heptatorch-composed-alpha-","heptatorch-typed-lowprecision-")]
 for name in ("PREPARE_CONTROLS.py","RUN_STAGE.py","CHECK_PREFLIGHT.py","CHECK_FINAL.py"):
  raw=get(OLD/name);text=raw.decode();edits=[p for p in shared if p[0] in text]+population_edits(raw)
  if name=="PREPARE_CONTROLS.py":
   edits += [
    ("exact0b78d42f composed alpha runtime","exact"+SOURCE["sha256"][:8]+" typed low-precision optimizer runtime"),
    ("heptatorch.composed0b78d42f.new-ci-original65-observer.v1","heptatorch.typed"+SOURCE["sha256"][:8]+".new-ci-original65-observer.v1"),
    ("composedalpha0b78d42f","typedlowp"+SOURCE["sha256"][:8])]
  if name=="CHECK_PREFLIGHT.py":
   old=text[text.index('  source_delta=parse(f["COMPLETE113_DELTA.json"])'):text.index('  python=[]')]
   new='  source_index=parse(f["SOURCE_CAPSULE_INDEX.json"])\n  need(source_index["package_files"]==113 and source_index["entry_files"]==1 and len(source_index["files"])==114,"complete standalone113 plus ENTRY")\n  declared={r["path"]:r for r in source_index["files"]}\n  need(len(declared)==114 and len([n for n in declared if n.startswith("package/")])==113,"whole unique package roles")\n  for name,role in (("ENTRY.py","ENTRY.py"),("PROFILE.json","package/PROFILE.json")):\n   need(pin(f[name])=={k:declared[role][k] for k in ("bytes","sha256","git_blob_sha")},"entire fixed source entry/profile")\n  same(short(declared["package/source82/tools/current_runtime/source/runtime.hepta"]),SOURCE,"exact complete final runtime")\n  same(short(declared["package/PROFILE.json"]),PROFILE,"exact complete final profile")\n  need(sum(r["bytes"] for r in declared.values())==source_index["decoded_bytes"],"complete decoded source size")\n'
   edits += [(old,new),(".github/workflows/heptatorch-composed-public-optimizers-alpha-full65-once-v1.yml",WORKFLOW)]
  if name=="CHECK_FINAL.py":
   old=text[text.index('  checks["parent"]='):text.index('  checks["v6"]=')]
   new='  checks["source_restore"]=preceding_process(a,"source-restore-process",["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/"frozen/RESTORE_CURRENT_SOURCE.py"),"--capsule",str(a.repo/PREFIX/"source-capsule"),"--index",str(a.repo/PREFIX/"frozen/SOURCE_CAPSULE_INDEX.json"),"--index-bytes",str(FIXED["SOURCE_CAPSULE_INDEX.json"]["bytes"]),"--index-sha256",FIXED["SOURCE_CAPSULE_INDEX.json"]["sha256"],"--output",str(a.root/"alpha-source")],60,90,536870912,"PASS_COMPLETE113_SOURCE_AND_ENTRY_BYTE_EXACT")\n'
   old_restores='(("parent","parent-source/RESTORE_REPORT.json","PASS_ALL18_PARTS_AND138_MEMBERS_COMPLETE_INVERSE"),("alpha","alpha-source/RESTORE_REPORT.json","PASS_COMPLETE113_AND14_CLIENT_ALPHA_SOURCE_INVERSE"),("v6","v6-restore/REPORT.json","PASS_ALL123_PARTS_AND375_MEMBERS_COMPLETE_INVERSE"))'
   new_restores='(("source_restore","alpha-source/RESTORE_REPORT.json","PASS_COMPLETE113_SOURCE_AND_ENTRY_BYTE_EXACT"),("v6","v6-restore/REPORT.json","PASS_ALL123_PARTS_AND375_MEMBERS_COMPLETE_INVERSE"))'
   edits += [(old,new),(old_restores,new_restores)]
  derived=transform(name,raw,edits);create(dest/name,derived)
 # Keep the tested pack/restore protocol unchanged; the source restoration is one stage.
 for name,original in (
  ("EMIT_RESULT_LOG.py",B/"root-log-emitter-main-v2/frozen/EMIT_RESULT_LOG.py"),
  ("READ_PACKED_RESULT_LOG.py",B/"root-log-emitter-main-v2/frozen/READ_PACKED_RESULT_LOG.py")):
  raw=get(original);text=raw.decode();edits=[]
  if ORIG in text:edits.append((ORIG,PREFIX))
  tree=ast.parse(text);node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="ALLOWLIST" for t in n.targets))
  old_list=ast.get_source_segment(text,node);old_roles=ast.literal_eval(node.value)
  new_roles=tuple(n.replace("alpha-restore-process/","source-restore-process/") for n in old_roles if not n.startswith("parent-restore-process/") and n!="parent-source/RESTORE_REPORT.json")
  need(len(old_roles)==66 and len(new_roles)==61,"complete source-role substitution")
  new_list="ALLOWLIST=(\n"+"".join(" "+repr(n)+",\n" for n in new_roles)+")"
  edits.append((old_list,new_list))
  if "len(ALLOWLIST)==66" in text:edits.append(("len(ALLOWLIST)==66","len(ALLOWLIST)==61"))
  if "len(set(ALLOWLIST))==66" in text:edits.append(("len(set(ALLOWLIST))==66","len(set(ALLOWLIST))==61"))
  if "literal66" in text:edits.append(("literal66","literal61"))
  derived=transform(name,raw,edits);create(dest/name,derived)
 # Preserve all resource properties and actual stage joins from the original workflow.
 workflow_raw=get(OLD/"WORKFLOW_TEMPLATE.json")
 wf=parse(workflow_raw.decode().replace(ORIG,PREFIX).replace(".github/workflows/heptatorch-composed-public-optimizers-alpha-full65-once-v1.yml",WORKFLOW).replace("heptatorch-composed-alpha-","heptatorch-typed-lowprecision-").replace("COMPOSED_CI_ROOT","TYPED_CI_ROOT"))
 wf["name"]="Typed low-precision optimizers complete native65 and MACHINE64 once"
 wf["concurrency"]["group"]="heptatorch-typed-lowprecision-optimizers-full65-once-v1"
 steps=wf["jobs"]["full65"]["steps"];new_steps=[]
 for step in steps:
  if step["name"]=="Restore all138 original composed source members":continue
  if "uses" in step and step["uses"].startswith("actions/checkout@"):
   step["with"]["sparse-checkout"]="/"+PREFIX+"/\n/"+V6+"/\n/"+WORKFLOW+"\n"
  if step["name"]=="Apply exact whole-function alpha inverse and restore113 plus client14":
   step["name"]="Restore complete standalone113 HIA source and its fixed ENTRY"
   step["run"]=(
    'set -euo pipefail\n/usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/'+V6+'/RUN_BOUNDED.py" --cpu 60 --wall 90 --as-bytes 536870912 --output "$TYPED_CI_ROOT/source-restore-process" -- /usr/bin/python3 -I -S -B "$GITHUB_WORKSPACE/'+PREFIX+'/frozen/RESTORE_CURRENT_SOURCE.py" --capsule "$GITHUB_WORKSPACE/'+PREFIX+'/source-capsule" --index "$GITHUB_WORKSPACE/'+PREFIX+'/frozen/SOURCE_CAPSULE_INDEX.json" --index-bytes '+str(len(index_raw))+' --index-sha256 '+pin(index_raw)["sha256"]+' --output "$TYPED_CI_ROOT/alpha-source"\n')
  if "with" in step and step.get("uses","").startswith("actions/upload-artifact@"):
   step["with"]["name"]="typed-lowprecision-full65-machine64-v1-complete-${{ github.run_id }}-${{ github.run_attempt }}"
  new_steps.append(step)
 wf["jobs"]["full65"]["steps"]=new_steps
 template=enc(wf);create(dest/"WORKFLOW_TEMPLATE.json",template)
 RELATIONS.append({"path":WORKFLOW,"before":{"text":workflow_raw.decode(),**pin(workflow_raw)},"after":{"text":template.decode(),**pin(template)},"kind":"source-restoration-role-and-path-substitution","original_stage_resources_and_process_gates_unchanged":True})
 relation_raw=enc({"schema":"heptatorch.typed-lowprecision.complete-ci-source-bindings.v1","source":SOURCE,"profile":PROFILE,"source_counts":COUNTS,"expected_imported_calls":IMPORTS,"files":RELATIONS,"native_compiler_decoder_stack_header_algorithms_unchanged":True,"standalone_source_restoration_replaces_parent_and_alpha_restore":True,"source_original_raw_bytes_preserved":True,"actual_CI_or_native_executed":False})
 create(dest/"COMPLETE_CONTROL_DERIVATION.json",relation_raw)
 rows=list(dependency)
 for path in sorted(dest.rglob("*")):
  if path.is_file():
   raw,_=whole(path);rows.append({"path":path.relative_to(repo).as_posix(),**pin(raw)})
 need(len({r["path"] for r in rows})==len(rows),"whole unique checkout manifest")
 manifest={"schema":"heptatorch.composed-alpha.full65-ci.checkout.v1","file_count":len(rows),"original_dependency_count":len(dependency),"files":sorted(rows,key=lambda r:r["path"])}
 manifest_raw=enc(manifest);create(dest/"CHECKOUT_INPUTS.json",manifest_raw)
 actual=template.replace(b"__MANIFEST_BYTES__",str(len(manifest_raw)).encode()).replace(b"__MANIFEST_SHA256__",pin(manifest_raw)["sha256"].encode())
 need(b"__MANIFEST_" not in actual,"whole manifest binding")
 create(repo/WORKFLOW,actual)
 for row in INPUTS:
  _,now=whole(Path(row["path"]),row);need(now==row,"complete original preparation input unchanged")
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=60 and elapsed<=90,"fixed complete preparation budget")
 report={"schema":"heptatorch.typed-lowprecision.ci-preparation.v1","status":"PASS_COMPLETE_SOURCE_AND_ORIGINAL_CONTROLLER_BINDINGS_PREPARED","source":SOURCE,"profile":PROFILE,"source_counts":COUNTS,"expected_imported_calls":IMPORTS,"manifest":pin(manifest_raw),"declared_files":len(rows),"original_dependency_files":len(dependency),"workflow":pin(actual),"control_derivation":pin(relation_raw),"inputs":INPUTS,"all_final_inputs_unchanged":True,"CPU_seconds":used,"wall_seconds":elapsed,"native_or_CI_executed":False}
 create(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"manifest":report["manifest"],"declared_files":len(rows),"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
