import ast,hashlib,importlib.util,json,os,stat,sys,types
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-add-ci-configure-source-v2");root.mkdir(exist_ok=False);os.umask(0o077)
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw);(root/"prepare-inputs.json").write_bytes(payload_raw)
for name,text in payload.items():
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)
 if name.endswith(".py"):ast.parse(p.read_bytes())
def module(p,n):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
C=module(root/"helpers/configure.py","complete_add_ci_configure")
repo=root/"repository"
C.copytree(Path("/home/qian-qi/heptatorch-1b03-cross-add224-gc-source-v1/source"),repo)
C.copytree(Path("/home/qian-qi/heptatorch-1b03-cross-add2281-gate-source-v1/source"),repo/"tests/cross_family_add_v2")
C.copytree(Path("/home/qian-qi/heptatorch-1b03-cross-add2281-inherited88-source-v1/source"),repo/"tests/cross_family_add_inherited88_v2")
population=C.verify_population(repo)
# Reconstruct exactly the source-only parent88 gate; no native or reference process is executed.
parent_original=root/"parent-original"
C.copytree(repo/"tests/cross_family_add_inherited88_v2",parent_original)
for name,old in (("build_binding.py","original2230_build_binding.py"),("execution_adapter.py","original2230_execution_adapter.py"),("execution_support.py","original2230_execution_support.py")):
 p=parent_original/name;p.chmod(0o600);p.write_bytes(C.read(parent_original/"frozen"/old))
parent_gate=root/"parent-gate";copied=C.copytree(parent_original,parent_gate)
P=module(root/"parent-helper/configure.py","original_parent_ci_configure")
for n,h in P.PINS.items():assert C.identity(parent_gate/n)["sha256"]==h
inventory=Path("/data/heptatorch-1b03-unified2191-build-v1/fresh-build-inventory.json")
manifest=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json")
prefix=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
source=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-src-v3/repository")
rows=json.loads(C.read(manifest));count=len(rows)+1;copied_count=count-12567-1
PB=module(root/"parent-helper/build.py","whole_parent_ci_builder")
_,_,_,parent_build_proof=PB.derive(repo,inventory)
parent_context=dict(schema="heptatorch.cross2230.ci.custody-context.v1",original_source_commit="da191c69699db2c4160474cdc623c57910b630bf",
 actual_parent_inventory=C.identity(inventory),build_adapter=parent_build_proof,prefix=str(prefix),manifest=str(manifest),
 manifest_identity=C.identity(manifest),private_files=count,copied_dependency_and_python_files=copied_count,
 checker=str(source/"tests/common2019_base270_v1/reference.py"),supervisor=str(source/"tests/current_runtime_process.py"),
 all_original88_cases_unchanged=True,native_image_sha256="528f61f9257ead7ee460830d3176485453d6fd1e7fe51947cad20ff9db62eb76")
C.dump(parent_gate/"ci-context.json",parent_context)
original_collector=C.read(repo/"tests/cross_family_add_v2/collect_exact.py").decode()
tree=ast.parse(original_collector);assignment=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="_adaptation"for t in n.targets))
adaptation=json.loads(ast.literal_eval(assignment.value.args[0]))
body=original_collector.split("\n# EXACT_REFERENCE_BODY\n",1)[1]
for before,after,n in reversed(adaptation["changes"]):
 assert body.count(after)==n;body=body.replace(after,before)
assert len(body.encode())==6445 and C.sha(body.encode())=="b1b28f07e27c4efffc4fd90d612d0b35d2c9f5c5a86aee1634d6e82594c63089"
frozen=root/"parent-helper/frozen/reference_producer.py";frozen.parent.mkdir();frozen.write_text(body)
a=types.SimpleNamespace(reference_output=root/"never-executed-reference88",evidence=root/"parent-evidence")
P.adapt_gate(repo,source,prefix,manifest,C.read(manifest),count,copied_count,parent_gate,a,parent_context,copied)
old_build=module(root/"helpers/build.py","source_only_ci_old_build");_,_,_,old_proof=old_build.derive(repo,inventory)
new_build=module(root/"helpers/build_gc.py","source_only_ci_gc_build");_,_,_,new_proof=new_build.derive(repo,inventory)
old=dict(build_adapter=old_proof,first_native="/home/qian-qi/heptatorch-1b03-cross-add2280-build-v2/cold-a/native",
 second_native="/home/qian-qi/heptatorch-1b03-cross-add2280-build-v3/cold-a/native",
 actual_parent_inventory=C.identity(inventory),parent_binary="/home/qian-qi/heptatorch-1b03-cross217220-depth2230-v3/cold-a/native/heptatorch",parent_context=parent_context)
context=dict(schema="heptatorch.cross-family-add.ci.complete-context.v1",source_commit=C.SOURCE_COMMIT,source_population=population,
 build_adapter=new_proof,first_native="/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native",
 second_native="/home/qian-qi/heptatorch-1b03-cross-add2281-build-b-v1/cold-a/native",actual_parent_inventory=C.identity(inventory),
 failed_parent_context=old,prefix=str(prefix),manifest=str(manifest),manifest_identity=C.identity(manifest),
 private_files=count,copied_dependency_and_python_files=copied_count,recovered_source=str(source),
 source_sha256=C.SOURCE_SHA,native_sha256=C.NATIVE_SHA,
 full_original92_numerical_owner_rollback_release_predicates_unchanged=True)
gate=root/"gate92";originals=C.copytree(repo/"tests/cross_family_add_v2",gate);proofs={}
C.adapt_build_readers(gate,parent_gate,context,proofs);C.adapt_reference(gate,context,proofs,root/"never-executed-reference92")
extra=C.extend_producers(gate,proofs);C.dump(gate/"ci-context.json",context)
C.dump(gate/"ci-derivation.json",dict(adapters=proofs,original_files=originals,all_whole_original_source_inverses=True))
inherit=C.inherited_source(repo,root/"gate88",gate,parent_gate,context,proofs,population)
sys.path.insert(0,str(gate))
G=module(gate/"build_binding.py","full_nested_gc_source_preflight");old,prior,path,derived,proof=G.derive()
ast.parse(derived);C.need(proof["complete_original2280_reader_inverse"],"complete final build-reader source inverse")
R=module(gate/"reference_binding.py","full_actual92_reference_source_preflight");_,reference,ref_proof=R.derive();ast.parse(reference)
script=C.read(gate/"collect_exact.py").decode();saved=sys.argv;sys.argv=[str(gate/"collect_exact.py"),script]
try:exec(compile(script.split("\n# EXACT_REFERENCE_BODY\n",1)[0],str(gate/"collect_exact.py")+":source-only","exec",dont_inherit=True,optimize=0),{"__file__":str(gate/"collect_exact.py")})
finally:sys.argv=saved
E=module(gate/"execution_support.py","full_add92_producer_source_preflight")
actual_inventory=E.producer_inventory();assert len(actual_inventory)==len(set(E.PRODUCERS))==33+len(extra)
assert len(E.cases.rows())==92
before=C.identity(gate/"build_binding.py")
report=dict(status="PASS_COMPLETE_CI_SOURCE_ADAPTATION_ONLY",fixed_source_commit=C.SOURCE_COMMIT,source_population_files=len(population["files"]),
 original92_sources=len(originals),inherited88_sources=inherit["original_files"],gate92_producers=len(E.PRODUCERS),
 all_whole_original_source_inverses=True,nested_build_reader=proof,reference_reader=ref_proof,
 actual_collector_original6445_byte_inverse_verified=True,private_files=count,
 source_sha256=C.SOURCE_SHA,native_sha256=C.NATIVE_SHA,native_executed=False,Torch_executed=False,
 actual_CI_cold_builds_verified=False,actual_CI_native_cases_qualified=0,full_pytorch_rewrite_complete=False)
C.dump(root/"source-validation.json",report);(root/"prepare.py").write_text(sys.argv[1])
print(json.dumps({k:report[k]for k in("status","source_population_files","original92_sources","inherited88_sources","gate92_producers","private_files","native_executed","Torch_executed")}))
