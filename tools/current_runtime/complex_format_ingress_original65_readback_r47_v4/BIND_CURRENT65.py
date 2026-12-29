"""Exact current diagnostic endpoint and genuine original65 binding; no compiler or model execution."""
import ast,hashlib,json,sys,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def relative(n):
 p=Path(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"exact relative member");return p
def module(read,name,e):
 b=read(e);ast.parse(b,e["path"]);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m;exec(compile(b,e["path"],"exec"),m.__dict__);return m
def reconstruct_source(read,q,endpoint):
 index_raw=read(q["source_index"]);I=parse(index_raw)
 assert pin(index_raw)==dict(bytes=44162,sha256="c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f")
 assert I["status"]=="PASS_FP8_QUERY8106_COMPLETE_PHYSICAL_SOURCE_AND_ALL_ORIGINAL_MODELS"
 physical=parse(read(q["physical_inputs"]));groups={}
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  assert len(I[g])==count and set(physical[g])==set(I[g]);groups[g]={}
  for n,e in physical[g].items():
   assert {k:e[k]for k in("bytes","sha256")}=={k:I[g][n][k]for k in("bytes","sha256")}
   groups[g][n]=read(e)
 assert sum(map(len,groups.values()))==110
 def inverse(control):
  before=read(control["before"]);after=read(control["after"]);iv=parse(read(control["inverse"]))
  assert before.decode()==iv["whole_before_utf8"]and after.decode()==iv["whole_after_utf8"]
  assert pin(before)==iv["before"]and pin(after)==iv["after"]
  forward=before
  for e in iv["edits"]:
   a=e["before_utf8"].encode();b=e["after_utf8"].encode();assert forward.count(a)==1;forward=forward.replace(a,b,1)
  assert forward==after;back=after
  for e in reversed(iv["edits"]):
   a=e["after_utf8"].encode();b=e["before_utf8"].encode();assert back.count(a)==1;back=back.replace(a,b,1)
  assert back==before
  return before,after
 source=groups["source82"];runtime="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json"
 assert [p["function"]for p in q["functions"]]==["cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor"]
 original_runtime=source[runtime];original_manifest=source[mr];patches={runtime:original_runtime};total_extra=0;total_blocks=0;total_calls=0;function_evidence=[]
 for control in q["functions"]:
  before,after=inverse(control);unit=control["unit"]
  assert unit in source and b"fn "+control["function"].encode()+b"("in before
  assert after.count(b"block ")-before.count(b"block ")==control["block_delta"]
  assert after.count(b" = call(")-before.count(b" = call(")==control["call_delta"]
  assert after.count(b" = ")-before.count(b" = ")==control["instruction_delta"]
  total_extra+=control["instruction_delta"];total_blocks+=control["block_delta"];total_calls+=control["call_delta"]
  for n in(unit,runtime):
   previous=patches.get(n,source[n]);assert previous.count(before)==1
   current=previous.replace(before,after,1);assert current.count(after)==1 and current.replace(after,before,1)==previous
   patches[n]=current
  function_evidence.append(dict(function=control["function"],unit=unit,before=pin(before),after=pin(after),inverse=control["inverse"],instruction_delta=control["instruction_delta"],block_delta=control["block_delta"],call_delta=control["call_delta"]))
 assert total_extra==40 and total_blocks==3 and total_calls==4 and len(patches)==4
 manifest=parse(original_manifest);assert set(manifest)=={"schema","name","runtime","units"}and len(manifest["units"])==64
 assert manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(original_runtime)["sha256"],functions=4460,blocks=44254,instructions=211151)
 for unit in set(patches)-{runtime}:
  name=Path(unit).stem;owner=[r for r in manifest["units"]if r["name"]==name];assert len(owner)==1
  assert owner[0]["sha256"]==pin(source[unit])["sha256"];owner[0]["sha256"]=pin(patches[unit])["sha256"]
 manifest["name"]+="-complex-export-copy-format-ingress-diagnostic-r47-v1"
 manifest["runtime"].update(sha256=pin(patches[runtime])["sha256"],blocks=44257,instructions=211191)
 patches[mr]=enc(manifest);client_patches={};client_evidence=[]
 assert [c["role"]for c in q["clients"]]==["canonical_client14","client14"]
 for control in q["clients"]:
  before,after=inverse(control);g=control["role"];name="heptatorch/_tensor.py"
  assert groups[g][name]==before;ast.parse(before);ast.parse(after);client_patches[g]=after
  client_evidence.append(dict(group=g,name=name,before=pin(before),after=pin(after),inverse=control["inverse"]))
 rows={};changed=[];actual_groups={}
 for g,members in groups.items():
  need(set(endpoint[g])==set(members),"all original logical members")
  rows[g]={};actual_groups[g]={}
  for n,b in members.items():
   actual=patches[n]if g=="source82"and n in patches else client_patches[g]if g in client_patches and n=="heptatorch/_tensor.py"else b
   e=dict(path=str(Path(q["output"])/"candidate"/g/relative(n)),**pin(actual))
   need(endpoint[g][n]==e and read(e)==actual,"complete current physical member")
   rows[g][n]=e;actual_groups[g][n]=actual
   if actual!=b:changed.append(dict(group=g,name=n,before=pin(b),after=pin(actual)))
 need(len(changed)==7 and sum(r["group"]=="source82"for r in changed)==5,"exact seven changed files")
 relation=dict(schema="r47.complex-export-copy-format-exact-composition.v1",original_index=q["source_index"],physical_inputs=q["physical_inputs"],functions=function_evidence,clients=client_evidence,changed=changed,all110_inputs_fully_read=True,unchanged_files=103,all28_clients_bound=True,unchanged_client_files=26,whole_function_replacements=8,complete_inverse_equal_original=True,new_functions=0,new_blocks=3,new_calls=4,new_instructions=40,qualification=None)
 need(read(endpoint["composition"])==enc(relation),"complete original composition report bytes")
 expected=dict(schema="r47.complex-export-copy-format-diagnostic-source-index.v1",original_index=q["source_index"],physical_inputs=q["physical_inputs"],composition=endpoint["composition"],**rows,functions=4460,blocks=44257,instructions=211191,external_calls=25249,unit_count=64,limits=I["limits"],full_SOURCE_admission=None,actual_native=None,qualification=None)
 need(endpoint==expected,"complete fixed current source index")
 restored={g:dict(members)for g,members in actual_groups.items()}
 for control in reversed(q["functions"]):
  before=read(control["before"]);after=read(control["after"])
  for n in(control["unit"],runtime):
   b=restored["source82"][n];need(b.count(after)==1,"whole inverse function occurs once");restored["source82"][n]=b.replace(after,before,1)
 restored["source82"][mr]=original_manifest
 for control in q["clients"]:
  g=control["role"];need(restored[g]["heptatorch/_tensor.py"]==read(control["after"]),"whole inverse client postimage")
  restored[g]["heptatorch/_tensor.py"]=read(control["before"])
 need(restored==groups,"whole original110 inverse")
 return actual_groups,relation
def verify(read,q):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated interpreter")
 need(q["schema"]=="r47.complex-format-ingress.current65-machine-binding.v1","exact binding schema")
 raw_index=read(q["source_index"]);I=parse(raw_index)
 need(pin(raw_index)==dict(bytes=38509,sha256="7082130c5ff7d8a5cb8f5945699e14e24a1d474151855b10713bbcdf3bd71f73"),"new source endpoint identity")
 corrected_raw=read(q["corrected_source_index"]);CI=parse(corrected_raw)
 need(pin(corrected_raw)==dict(bytes=38509,sha256="c62fc6fe52b198aad4af421adac21562f493106445dd9f032e9920ec19c0442c"),"fixed independently corrected diagnostic index")
 correction=parse(read(q["source_index_correction"]))
 need(correction["schema"]=="r47.e09.diagnostic-index-external-call-correction.v1"and correction["before"]==q["source_index"]and correction["after"]==q["corrected_source_index"],"both complete index identities")
 need(correction["whole_before_utf8"].encode()==raw_index and correction["whole_after_utf8"].encode()==corrected_raw,"full original and corrected index bytes")
 a=b'  "external_calls": 25249,\n';z=b'  "external_calls": 25246,\n'
 need(raw_index.count(a)==corrected_raw.count(z)==1 and raw_index.replace(a,z,1)==corrected_raw and corrected_raw.replace(z,a,1)==raw_index,"single raw field forward and inverse")
 need(correction["changed_fields"]==["external_calls"]and correction["before_json_value"]==I["external_calls"]==25249 and correction["after_json_value"]==CI["external_calls"]==25246,"explicit original metadata error and corrected value")
 need(correction["exact_edit"]==dict(offset_utf8=raw_index.find(a),before_utf8=a.decode(),after_utf8=z.decode())and dict(CI,external_calls=25249)==I,"complete JSON field inverse and unchanged110 records")
 need(I["full_SOURCE_admission"]is None and I["actual_native"]is None and I["qualification"]is None,"no full SOURCE or behavior qualification inherited")
 root_code=read(q["build_controller"])
 need(pin(root_code)==dict(bytes=12167,sha256="ec49530edc2d74aef48c05ffb945539b4cc57aee7fa04c7162dc5fb0d6e21d60"),"actual root build controller")
 braw=read(q["build_request"]);bq=parse(braw)
 need(pin(braw)==dict(bytes=7260,sha256="9b7e5876c2c93a3185f5e9c6d7fd38ed854f64c4d644ccc4b62e45759c7aed52"),"actual root build request")
 need(bq["schema"]=="r47.complex-format-ingress-fresh65-diagnostic-request.v1"and bq["full_SOURCE_admission"]is None and bq["qualification"]is None,"diagnostic build request scope")
 OP=module(read,"_e09_original_operator_records",q["operator_records"])
 need(pin(read(q["operator_records"]))==dict(bytes=17730,sha256="78583a7b3e1002dfb5aaea21d083fd55814fab0b93a2e258109053f27ee29206"),"unchanged original operator verifier")
 actual_fact=OP.verify(read,q["cold_authority"],q["cold_expected"])
 need(parse(read(q["record_verification"]))==actual_fact,"entire recorded original operator verification")
 receipt=parse(read(q["cold_authority"]["receipt"]));decl=parse(read(receipt["request"]))
 need(read(receipt["stdin"])==braw and decl["controller"]==q["build_controller"],"actual original root code and input")
 need(decl["command"]==[q["cold_expected"]["interpreter_invocation_path"],"-I","-S","-B","-c",root_code.decode()],"complete actual controller command")
 stdout=read(receipt["stdout"]);need(read(receipt["stderr"])==b"","original whole stderr")
 lines=stdout.splitlines();need(len(lines)==2,"complete original builder and controller stdout")
 J=parse(read(q["build"]));CR=parse(read(q["cold_report"]));PR=parse(read(q["product_readback"]))
 need(CR["status"]=="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"and CR["error"]is None,"new65 actual build succeeded")
 need(CR["source_index"]==q["source_index"]and CR["build"]==q["build"]and CR["product_readback"]==q["product_readback"]and CR["native"]==q["native"],"new65 full endpoint linkage")
 need(CR["full_SOURCE_admission"]is None and CR["qualification"]is None and CR["native_execution"]is False and CR["torch_execution"]is False and CR["whole_machine_readback"]is False,"original diagnostic scope retained")
 need(all(CR[k]is True for k in("all65_products_fully_read","all65_children_completed","all28_clients_bound"))and CR["changed_client_files"]==2 and CR["unchanged_client_files"]==26,"all original65/28 inputs")
 first=parse(lines[0]);last=parse(lines[-1])
 need(first==dict(status="PASS_NATIVE_BUILD_ONLY",source_sha256=J["source_sha256"],functions=4460,units_planned=64,native_sha256=q["native"]["sha256"],runtime_qualified=False),"complete original builder summary")
 need(last==dict(elapsed_seconds=CR["elapsed_seconds"],error=None,native=q["native"],report=q["cold_report"],status=CR["status"]),"complete original final summary")
 groups,relation=reconstruct_source(read,bq,I)
 need(CR["composition"]==I["composition"]and bq["limits"]==I["limits"]==q["limits"],"composition and unchanged original fourteen limits")
 builder=I["source82"]["tools/current_runtime/build.py"]
 need(builder==q["builder"]and ident(builder)==bq["builder"]==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"whole original builder")
 M=module(read,"_e09_original_builder",builder)
 need(M.LIMITS==q["limits"]and len(M.LIMITS)==14,"original all14 limits")
 need(M.COMPILER==q["compiler"]["sha256"]and M.LINKER==q["linker"]["sha256"]and M.INSPECTOR==q["stack_inspector"]["sha256"],"exact original tools and inspector")
 need(q["compiler"]==bq["compiler"]and q["linker"]==bq["linker"],"actual compiler/linker inputs")
 source=groups["source82"];mr="tools/current_runtime/source/manifest.json";runtime="tools/current_runtime/source/runtime.hepta"
 by_path={e["path"]:e for e in I["source82"].values()}
 need(len(by_path)==82,"unique original physical source paths")
 def bind(path,expected=None):
  e=by_path[str(path)];need(expected is None or e["sha256"]==expected,"manifest exact source pin");return read(e)
 raw,units,summary=M.check_sources(parse(source[mr]),Path(I["source82"][mr]["path"]).parent,bind)
 need(raw==source[runtime]and len(units)==64,"whole physical source and64 units")
 external_calls=sum(target.decode("ascii")in parsed["imports"]for _,_,parsed in units for body in parsed["definitions"].values()for target in M.CALL.findall(body))
 need(external_calls==CI["external_calls"]==25246 and I["external_calls"]==25249,"all64 imported-call occurrences equal explicitly corrected index")
 need(all(J[k]==v for k,v in summary.items()),"complete original builder summary recomputed")
 need(J["limits"]==M.LIMITS and J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]is True and J["objects_reused"]is False,"actual original cold product scope")
 need(all(J[k]is False for k in("historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete")),"no inherited behavior/source qualification")
 need(J["compiler_sha256"]==M.COMPILER and J["linker_sha256"]==M.LINKER and J["stack_inspector_sha256"]==M.INSPECTOR,"recorded unchanged tools")
 need(J["manifest_sha256"]==pin(source[mr])["sha256"]and J["link_exit"]==0 and J["native_basename"]=="heptatorch","actual complete native identity")
 need(len(J["units"])==len(units)==64 and len(J["processes"])==len(CR["children"])==65,"full64 compile plus one link population")
 need(PR["all65_original_records"]==J["processes"]and PR["children"]==CR["children"]and PR["native"]==q["native"]and len(PR["units"])==64,"entire original65 product record equality")
 cold=Path(q["build"]["path"]).parent;need(cold==Path(bq["output"])/"cold","one original fresh cold directory")
 for k,((entry,unit_raw,parsed),row,proc,child)in enumerate(zip(units,J["units"],J["processes"][:64],CR["children"][:64])):
  name=entry["name"];need(row["name"]==proc["name"]==name,"original64 ordered unit names")
  need(row["source_sha256"]==pin(unit_raw)["sha256"]and all(row[f]==parsed[f]for f in("functions","blocks","instructions")),"all original per-unit source counts")
  need(row["compiler_exit"]==0 and row["compiler_stderr_bytes"]==0,"original unit terminal summary")
  tool=str(cold/"toolchain"/"stack-module-compiler")
  need(child==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""}),"exact64 compiler audit records")
 tool=str(cold/"toolchain"/"stack-linker-session")
 need(CR["children"][-1]==dict(executable=tool,argv=[tool],cwd=str(cold),env={"PATH":""}),"exact one linker audit record")
 need([p["name"]for p in J["processes"]]==[u[0]["name"]for u in units]+["link"],"exact65 ordered process names")
 need(all(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and not p.get("timed_out",False)and p["stderr_bytes"]==0 for p in J["processes"]),"all65 original terminal/EOF/error predicates")
 need(ident(q["native"])==dict(bytes=J["native_bytes"],sha256=J["native_sha256"])==dict(bytes=16748544,sha256="e09e853ccff08313f807ab7ebd8f4716091876accdcccdbe38d219e9d6b5acce"),"whole new e09 image identity")
 for path,e in J["inputs"].items():read(dict(path=path,**e))
 for path,e in CR["watched_inputs"].items():need(e["path"]==path,"original watched key");read(e)
 fact=dict(status="PASS_RECORDED_DIAGNOSTIC_CURRENT65_ONLY",native=q["native"],source_index=q["source_index"],corrected_source_index=q["corrected_source_index"],source_index_correction=q["source_index_correction"],original_index_external_calls=I["external_calls"],corrected_external_calls=external_calls,build=q["build"],product_readback=q["product_readback"],original_operator=actual_fact,composition=I["composition"],all110_full_bytes_and_inverse=True,unchanged_source_files=77,unchanged_client_files=26,whole_function_replacements=8,original64_structure_recomputed=True,original_all14_limits=True,full_SOURCE_admission=None,native_behavior_qualification=None,compiler_executed=False,native_executed=False,HIA_model_executed=False)
 return M,CI,fact
