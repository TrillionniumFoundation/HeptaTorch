#!/usr/bin/env python3
"""Independently check the final cold controller source and actual SOURCE facts."""
from pathlib import Path
import ast,hashlib,json
D=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
r=json.loads((D/"review.json").read_bytes())
before=(D/"original-controller.py").read_bytes();after=(D/"controller-final.py").read_bytes()
need(sha(before)=="ea2788c3d3e883b25114ce99004cfb2fbb1068bf3e6adaf455f68c55412fc584","actual14d54 original body")
need(sha(after)=="2b7599e0e121c233a59f18be535037ecfcd604d66342afe2907a9cf06eca6e96","exact final20557 controller")
def parse(raw):
 text=raw.decode();tree=ast.parse(text);compile(tree,"<review-only>","exec",dont_inherit=True,optimize=0)
 lines=text.splitlines(keepends=True)
 bodies={n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
 literals={n.targets[0].id:ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and isinstance(n.value,ast.Constant)}
 return tree,bodies,literals
oldtree,old,_=parse(before);tree,new,literals=parse(after)
helpers=["need","sha","js","read","write","mod","bound_source","verify_source_authority"]
need(set(new)==set(helpers)|{"source_configuration","main"},"exact10 functions")
need(all(old[k]==new[k]for k in helpers),"all8 complete original helper bodies unchanged")
files=r["complete_files"]
def fact(tail):
 candidates=[v for k,v in files.items()if k.startswith("actual-SOURCE/")and k.endswith(tail)]
 need(len(candidates)==1,"one actual complete fact "+tail)
 return json.loads(candidates[0]["text"])
report=fact("/report.json");contract=fact("/source-contract.json");build=fact("/source-build-contract.json")
partition=fact("/partition/partition.json");proof=fact("/source-proof.json")
cfg=json.loads(files["configuration"]["text"])
need(literals["CONFIG_SHA"]==sha(files["configuration"]["text"].encode()),"final configuration binding")
need(literals["SOURCE"]==cfg["candidate"]["sha256"]==report["source_sha256"]==contract["source_sha256"]==proof["source_sha256"],"one source identity")
need(literals["SOURCE_CONTRACT"]==build["source_contract_sha256"]==report["source_contract_sha256"],"one source contract identity")
need(literals["BUILD_CONTRACT"]==sha(files["actual-SOURCE/source-build-contract.json"]["text"].encode())==report["source_build_contract_sha256"],"one build contract identity")
need((report["functions"],report["source_files"],report["source_local_inputs"],report["source_variants"],report["source_identity_refusals"],report["complete_typed_parser_diagnostic_roundtrips"],report["partition_units"])==(1524,96,95,97,194,71,29),"all actual source counts")
need(report["partition_summary"]==partition["summary"]and report["fixed_limits"]==partition["limits"]==build["limits"],"all complete partition and fixed limits")
need(contract["units_planned"]==build["own_fresh_object_count"]==29 and build["own_tool_processes"]==30,"own29 objects plus link")
need(set(partition["summary"]["module_dependencies"])=={"owners","rng03"}|{"leaf_where1524_%02d"%i for i in range(27)},"complete29 expected dependency names")
need(proof["AD_view_cases_unimplemented"]==report["AD_view_cases_unimplemented"]==contract["AD_view_cases_unimplemented"]==[36,37,38,39],"original unimplemented scope retained")
for key in ("native_qualification_transferred","native_executed","compiler_executed","reference_executed","HIA_interpreted","full_upstream_contract_qualified"):
 need(contract[key]is False and proof[key]is False,"complete dynamic flag read exists and remains false "+key)
bindings={"report":report,"contract":contract,"build_contract":build,"partition_record":partition,"partition":partition["summary"],"own_proof":proof}
reads=set()
for node in ast.walk(tree):
 if isinstance(node,ast.Subscript)and isinstance(node.value,ast.Name)and node.value.id in bindings and isinstance(node.slice,ast.Constant)and isinstance(node.slice.value,str):
  need(node.slice.value in bindings[node.value.id],"all actual literal field reads")
  reads.add((node.value.id,node.slice.value))
resources=dict(cpu_quota_percent=100,each_native_tool_timeout_seconds=120,memory_max_bytes=17179869184,minimum_free_bytes=17179869184,session_timeout_seconds=120,timeout_seconds=3600)
need(build["cold_request_resources"]==resources,"original actual build resources")
need(cfg["limits"]==dict(expected_objects=29,expected_processes=30,**resources),"exact current configuration limits")
request=r["exact_request"]
need(request["args"][:3]==["-I","-S","-B"]and len(request["args"])==4 and request["env"]=={},"exact isolated file entry")
need(request["cpu_quota_percent"]==100 and request["memory_max_bytes"]==17179869184 and request["timeout_seconds"]==3600,"unchanged exact process budget")
for filename,row in files.items():
 if filename.endswith(".py")or filename=="controller":
  compile(ast.parse(row["text"]),filename,"exec",dont_inherit=True,optimize=0)
result=dict(schema="heptatorch.root.unified1524.cold-static-review.v1",status="PASS_FINAL20557_SOURCE_AST_ACTUAL_FACTS_AND8_UNCHANGED_HELPERS",old_bytes=len(before),final_bytes=len(after),functions=len(new),unchanged_helpers=helpers,complete_literal_field_reads=len(reads),actual_dynamic_flags=6,source_counts=[1524,96,95,97,194,71,29],planned_objects=29,planned_native_tools=30,resources=resources,controller_or_compiler_or_HIA_or_Torch_executed=False,remote_execution_approved=False,independent_SOURCE14_infos_and_two_lists_pending=True)
data=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
with(D/"root-static-report.json").open("xb")as f:f.write(data)
print(json.dumps(dict(status=result["status"],report_bytes=len(data),report_sha256=sha(data)),sort_keys=True))
