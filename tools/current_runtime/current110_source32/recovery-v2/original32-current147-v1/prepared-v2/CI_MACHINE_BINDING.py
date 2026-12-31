"""Full recorded CI65/machine recheck for the original32 current SOURCE binder.

The preserved CI machine body runs before the complete archived machine proof is
read.  This preserves the original29 missing-object and original30 late-stack
mutation boundaries.  The unchanged common CI admission then rechecks its whole
authority and every computational predicate.  No process or output is created.
"""
import ast,hashlib,json,struct,sys,types,zlib
from pathlib import Path

def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {key:row[key]for key in("bytes","sha256")}
def unique(items):
 value={}
 for key,item in items:
  need(key not in value,"unique JSON key");value[key]=item
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def full(row):
 need(type(row)is dict and set(row)=={"path","bytes","sha256"}
      and type(row["path"])is str and Path(row["path"]).is_absolute()
      and ".."not in Path(row["path"]).parts and str(Path(row["path"]))==row["path"]
      and type(row["bytes"])is int and row["bytes"]>=0
      and type(row["sha256"])is str and len(row["sha256"])==64
      and all(c in"0123456789abcdef"for c in row["sha256"]),"entire normalized file row")
 return row

ADMISSION_PIN={"bytes":34307,"sha256":"350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0"}
MACHINE_PIN={"bytes":42267,"sha256":"0301168f3872e660b241867c6f79d4e309f122bd44947ebe9a696e10d61bdb97"}
NATIVE_PIN={"bytes":16756736,"sha256":"8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d"}
SOURCE_INDEX_PIN={"bytes":42712,"sha256":"b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c"}
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
# COMPLETE_COMPUTATION_PINS is appended by the deterministic whole-source producer.

def validate_request(request):
 need(type(request)is dict and set(request)=={"schema","ready","admission","controller",
      "machine_request","source_index","source_lock","actual_lock","native","actual_proof",
      "full_SOURCE_admission"},"closed complete current CI machine request")
 need(request["schema"]=="heptatorch.current110.source147.original32-ci-machine.v1"
      and request["ready"]is True and request["full_SOURCE_admission"]is None,
      "actual current CI machine binding required before reads")
 for name in("admission","controller","machine_request","source_index","native"):full(request[name])
 need(ident(request["admission"])==ADMISSION_PIN and ident(request["controller"])==MACHINE_PIN
      and ident(request["source_index"])==SOURCE_INDEX_PIN and ident(request["native"])==NATIVE_PIN,
      "whole fixed current SOURCE and CI code/image domain")
 actual=request["actual_lock"]
 need(type(actual)is dict and request["native"]==actual.get("native")
      and request["actual_proof"]==actual.get("machine_proof")
      and request["controller"]==actual.get("machine",{}).get("controller"),
      "exact current native and complete original machine proof declaration")
 return request

def admission_module(complete,row):
 raw=complete(row);need(pin(raw)==ADMISSION_PIN,"whole unchanged common CI admission")
 namespace={"__name__":"_source147_original32_ci_admission","__file__":row["path"],
            "need":need,"pin":pin,"parse":parse,"enc":encode,"Path":Path}
 ast.parse(raw);exec(compile(raw,row["path"],"exec",dont_inherit=True,optimize=0),namespace)
 return types.SimpleNamespace(**namespace)

def replay_complete_machine(complete,request,A):
 """Run every original full CI source/object/stack/link/startup computation."""
 lock=request["source_lock"];actual=request["actual_lock"]
 A.api_actual_declaration(actual)
 need(all(lock[k]==v for k,v in A.CI_FIXED_COMMON.items()),"complete fixed current CI source domain")
 I=parse(complete(actual["source_index"]));profile=parse(complete(lock["canonical_profile"]))
 need(pin(complete(lock["canonical_profile"]))==A.CI_PROFILE_PIN
      and I["canonical_profile"]==lock["canonical_profile"]
      and I["source_origin_index"]==lock["source_origin_index"]==SOURCE_INDEX_PIN,
      "whole canonical source origin before machine replay")
 groups={g:{n:complete(r)for n,r in I[g].items()}for g,count in GROUPS}
 need(all(len(groups[g])==count for g,count in GROUPS),"all110 machine source inputs")
 S=parse(complete(actual["cold_report"]));J=parse(complete(actual["build"]))
 product=parse(complete(actual["products"]));binding=parse(complete(actual["source_report"]))
 machine=parse(complete(actual["machine_report"]))
 cq,cs,cold_authority=A.api_execution(complete,actual["cold"],"cold")
 # The machine outer inventory includes the archived proof itself.  Its full
 # unchanged authority check belongs after all64 replay and the late proof read.
 # api_verify_ci_endpoint below performs that entire check, without omissions.
 need(cold_authority["result"]==S and cq["package"]==lock["package"]
      and cold_authority["head"]==actual["machine"]["head"],
      "same declared CI checkout before the complete machine authority recheck")
 source=complete(request["controller"]);need(pin(source)==MACHINE_PIN,"whole actual machine controller")
 prefix=source[:COMPLETE_COMPUTATION_PINS["prefix"]["bytes"]]
 need(pin(prefix)==COMPLETE_COMPUTATION_PINS["prefix"]
      and source[len(prefix):].startswith(b"need(sys.flags.isolated and sys.flags.no_site"),
      "entire original machine definition prefix")
 namespace={"__name__":"_source147_original32_ci_machine","__file__":request["controller"]["path"]}
 exec(compile(prefix,request["controller"]["path"],"exec",dont_inherit=True,optimize=0),namespace)
 watched={}
 def read(row):
  raw=complete(row);watched[row["path"]]=dict(row);return raw
 def metadata(row,path):
  full(row);need(row["path"]==str(path),"exact actual CI metadata path")
  raw=read(row);return parse(raw),raw
 outputs={row["path"]:row for row in(machine["complete_current_image_startup_stack"],machine["complete_ci65_binding"])}
 need(len(outputs)==2,"two whole existing CI machine relationship outputs")
 puts=[]
 def readonly_put(name,raw):
  path=str(Path(actual["machine_report"]["path"]).parent/name)
  need(path in outputs and path not in puts,"only each existing declared machine relationship output")
  expected=outputs[path];need(type(raw)is bytes and pin(raw)==ident(expected)
       and read(expected)==raw,"whole reconstructed machine relationship equals recorded bytes")
  puts.append(path);return dict(expected)
 namespace.update(read=read,metadata=metadata,put=readonly_put)
 M=namespace["module"]("_source147_ci_original_builder",I["source82"]["tools/current_runtime/build.py"],lock["builder"])
 inspector_row=I["source82"]["tools/stack_budget/inspect_stack.py"]
 inspector=namespace["module"]("_source147_ci_original_inspector",inspector_row,lock["inspector"])
 need(M.LIMITS==lock["limits"]==I["original_limits"] and len(M.LIMITS)==14,"all original14 machine limits")
 PACKAGE=Path(lock["package"]);BUILD_ROOT=Path(actual["cold_report"]["path"]).parent
 Q=dict(source_index=actual["source_index"],native=actual["native"],build=actual["build"],
        expected_source_counts=lock["counts"],limits=lock["limits"])
 for role in("compiler","linker"):
  Q[role]=dict(path=cq[role],**profile["toolchain"][role]);read(Q[role])
 tool_root=Path(Q["linker"]["path"]).parent
 need(Path(Q["compiler"]["path"])==tool_root/"inputs"/"stack-module-compiler","exact original four-process tool layout")
 builder_row=dict(path=str(PACKAGE/profile["builder"]["path"]),**ident(profile["builder"]))
 original_builder=groups["source82"]["tools/current_runtime/build.py"]
 derived_builder=read(builder_row)
 before=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
 after=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
 need(original_builder.count(before)==derived_builder.count(after)==1
      and original_builder.replace(before,after,1)==derived_builder
      and derived_builder.replace(after,before,1)==original_builder,"whole exact executed-builder inverse")
 fixed_header={
  "header_parent_source":dict(path=str(tool_root/"sources"/"parent-linker.hepta"),bytes=307129,sha256="cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"),
  "header_candidate_source":dict(path=str(tool_root/"sources"/"candidate-linker.hepta"),bytes=309879,sha256="0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"),
  "header_source_derivation":dict(path=str(tool_root/"sources"/"page_stack_source.py"),bytes=7824,sha256="d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"),
  "header_model":dict(path=str(Path(cq["controller"]["path"]).with_name("CHECK_COMPLETE_ORIGINAL_HEADER.py")),bytes=24974,sha256="039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c")}
 Q.update(fixed_header)
 supervisor_raw=read(cq["controller"]);SUPERVISOR=Path(cq["controller"]["path"])
 need(pin(supervisor_raw)==namespace["EXPECTED_SUPERVISOR"],"whole exact executed original65 supervisor")
 namespace["successful_ci65"](S);namespace["checked_build"](J,S,lock["limits"],lock["counts"])
 children=namespace["checked_children"](S["children"],Path(actual["build"]["path"]).parent)
 need(len(S["watched_inputs"])==120 and len(J["inputs"])==70,"complete original70/120 populations")
 namespace.update(I=I,Q=Q,S=S,J=J,M=M,groups=groups,inspector=inspector,inspector_row=inspector_row,
  expected_counts=lock["counts"],product=product,binding=binding,supervisor_raw=supervisor_raw,
  SUPERVISOR=SUPERVISOR,fixed_header=fixed_header,BUILD_ROOT=BUILD_ROOT,
  report_row=actual["cold_report"],request_row=actual["cold"]["request"],builder_row=builder_row,
  children=children,expected_watch=S["watched_inputs"],expected_build_inputs=J["inputs"],
  context=dict(versions=binding["versions_before"]),R=dict(units_decoded=0))
 span=COMPLETE_COMPUTATION_PINS["complete_body"]
 block=source[span["start"]:span["end"]]
 need(pin(block)==ident(span),"entire original complete machine computation body")
 body=b"def replay_complete_machine():\n"+block+b"    return I, M, proof, raw, source_summary, stack\n"
 exec(compile(body,request["controller"]["path"]+"#complete-readonly-body","exec",dont_inherit=True,optimize=0),namespace)
 index,builder,proof,raw,summary,stack=namespace["replay_complete_machine"]()
 need(namespace["R"]["units_decoded"]==64 and set(puts)==set(outputs)
      and len(puts)==2,"all64 real computations and both whole relationship outputs")
 return index,builder,proof,raw,summary,stack,namespace,watched

def verify_machine_only(read,request):
 validate_request(request)
 watched={}
 def complete(row):
  full(row);raw=read(row)
  need(type(raw)is bytes and pin(raw)==ident(row),"whole current read "+row["path"])
  old=watched.get(row["path"]);need(old is None or old==row,"one complete current machine input identity")
  watched[row["path"]]=dict(row);return raw
 A=admission_module(complete,request["admission"])
 actual=request["actual_lock"];lock=request["source_lock"]
 mq=parse(complete(request["machine_request"]))
 need(mq==dict(schema="heptatorch.current110.source147.original32-ci-machine-inputs.v1",
      build=actual["build"],native=actual["native"],original_request=actual["machine"]["request"],
      controller=request["controller"],source_index=actual["source_index"],
      actual_proof=request["actual_proof"]),"complete exact original32 CI machine role declaration")
 index,builder,proof,raw,summary,stack,namespace,replay_reads=replay_complete_machine(complete,request,A)
 need(namespace["R"]["units_decoded"]==64,"all64 recomputed before the late archived proof read")
 expected=request["actual_proof"];packed=complete(expected["compressed"]);d=zlib.decompressobj()
 need(type(expected["decoded"]["bytes"])is int and 0<expected["decoded"]["bytes"]<=64<<20,"complete bounded machine proof")
 archived=d.decompress(packed,expected["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""
      and pin(archived)==expected["decoded"] and archived==raw,
      "entire freshly recomputed machine proof equals the original actual proof")
 admission=A.api_verify_ci_endpoint(complete,lock,actual)
 need(admission["units_decoded"]==64 and admission["processes"]==65
      and admission["all64_views_and_whole_stack_recomputed"]is True
      and admission["whole_link_request_equal"]is True,"complete unchanged common CI admission returned")
 canonical=parse(complete(request["source_index"]));relations=[]
 for group,count in GROUPS:
  need(set(canonical[group])==set(index[group]) and len(index[group])==count,"all110 current SOURCE/CI members")
  for name,row in canonical[group].items():
   ci_row=index[group][name]
   need(ident(row)==ident(ci_row) and complete(row)==complete(ci_row),"all110 whole SOURCE/CI file bytes equal")
   relations.append(dict(group=group,name=name,source=row,CI=ci_row,whole_bytes_equal=True))
 need(len(relations)==110,"entire SOURCE-to-CI path relation")
 for row in list(watched.values()):complete(row)
 fact=dict(schema="heptatorch.current110.source147.original32-ci-machine-fact.v1",
  status="PASS_CURRENT_READONLY_ORIGINAL65_MACHINE_REBIND_ONLY",source_index=request["source_index"],
  actual_ci_source_index=actual["source_index"],native=actual["native"],cold_report=actual["cold_report"],
  original_build=actual["build"],controller=request["controller"],
  complete_original_cold_authority=admission["cold"],complete_CI_admission=admission,
  all110_whole_files_checked=True,all65_record_bytes_checked=True,
  all64_machine_frames_redecoded=True,all_stack_paths_recomputed=True,
  original_computational_spans=COMPLETE_COMPUTATION_PINS,
  original_actual_proof=expected,exact_recomputed_proof=pin(raw),stack=stack,source_summary=summary,
  complete_source_to_CI_member_relation=relations,source_and_CI_locations_not_identical=True,
  actual_CI_execution_origin="new-independent-CI-execution",historical_H_cold_authority=None,
  historical_H_job_completion_claimed=False,input_count=len(watched),watched_inputs=watched,
  full_SOURCE_admission=None,numerical_qualification=None,native_executed=False,
  compiler_executed=False,linker_executed=False,resource_wrapper_reexecuted=False)
 return canonical,fact

COMPLETE_COMPUTATION_PINS={'prefix': {'bytes': 11021, 'sha256': '44fb8f125bf62400b0481034c533f1eb1dfe2513a2b8b836bb3d00784ad7ce25'}, 'complete_body': {'start': 28633, 'end': 39182, 'bytes': 10549, 'sha256': '2f0ffc38756036f68cac409ad4b42a86ca1e9d3c69bfc47adb64e4d54aff5b60'}}
