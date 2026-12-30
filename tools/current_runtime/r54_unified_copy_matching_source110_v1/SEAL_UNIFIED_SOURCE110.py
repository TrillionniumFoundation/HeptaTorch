"""Seal the source-only delivery with complete local evidence and no execution qualification."""
import ast,hashlib,json,pathlib,types
P=pathlib.Path(__file__).resolve().parent;D=P/"source110-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b
def row(p,name=None):
 b=p.read_bytes();b.decode("utf-8")
 return dict(name=name or p.relative_to(P).as_posix(),local_path=str(p),**pin(b),git_sha=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
source=(D/"MATERIALIZE_UNIFIED_SOURCE110.v1.py").read_bytes();m=types.ModuleType("_sealed_source");exec(compile(source,"unified_materializer","exec"),m.__dict__)
for name,before,after in (
 ("LOCAL_GENERATOR_COUNT_SHAPE_WHOLE_INVERSE.json",P/"local-failures/PREPARE_UNIFIED_SOURCE110.before_external_count_shape.py",P/"PREPARE_UNIFIED_SOURCE110.py"),
 ("LOCAL_FILESYSTEM_ADAPTER_WHOLE_INVERSE.json",P/"local-failures/CHECK_UNIFIED_SOURCE110.path_adapter_v1.py",P/"CHECK_UNIFIED_SOURCE110.py")):
 a=before.read_bytes();b=after.read_bytes()
 inverse=dict(schema="r54.unified-source110.local-harness-whole-inverse.v1",before=dict(**pin(a),whole_utf8=a.decode()),after=dict(**pin(b),whole_utf8=b.decode()),edits=[dict(before=a.decode(),after=b.decode(),offset=0,whole_before=pin(a),whole_after=pin(b))],production_controller_modified=False,whole_forward_equal=True,whole_reverse_equal=True)
 assert m.inverse(inverse,b)==dict(before=pin(a),after=pin(b),edits=1);put(D/name,enc(inverse))
q=json.loads((D/"REQUEST.json").read_bytes());proof=json.loads((D/"DERIVATION_PROOF.local.json").read_bytes());local=json.loads((D/"LOCAL_MATERIALIZATION_VERIFICATION.json").read_bytes());expected=json.loads((D/"EXPECTED_OUTPUTS.json").read_bytes())
old=pathlib.Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1/integration/MATERIALIZE_SOURCE110.v2.py")
O=old.parent.parent
helper_names=json.loads((D/"LOCAL_PREPARATION_REPORT.json").read_bytes())["unchanged_functions_and_classes"]
a={n.name:ast.get_source_segment(old.read_text(),n)for n in ast.parse(old.read_bytes()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
b={n.name:ast.get_source_segment(source.decode(),n)for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
assert len(helper_names)==17 and all(a[k]==b[k]for k in helper_names)
contract=dict(schema="r54.unified-matching-copy-phase64.source110-producer-contract.v1",status="PREPARED_COMPLETE_SOURCE_ONLY_UNQUALIFIED",
 current_endpoint={k:proof[k]for k in("source_index","origin_index","member_path_map")},source_candidate=q["output"]+"/candidate",source_root=q["output"],
 SOURCE=dict(name="r54-unified-matching-copy-phase64-source-v1",unit="heptatorch-r47-c188-r54-unified-matching-copy-phase64-source-v1-followupv2.service",stage=q["parent"]+"/r54-unified-matching-copy-phase64-source-controls-v1",proposal=q["parent"]+"/r54-unified-matching-copy-phase64-source-proposal-v1",actual=q["parent"]+"/r54-unified-matching-copy-phase64-source-actual-v1",Query=q["parent"]+"/r54-unified-matching-copy-phase64-query-source-controls-v1"),
 original_numeric_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},parent_actual_materialization=q["parent_materialization"],parent_source_relation=q["parent_source_relation"],
 complete_fixed_inputs=proof["whole_input_rows"],whole_fixed_input_count=115,whole_fixed_input_bytes=33766890,complete_pure_read_count=230,expected_runtime_read_count=345,
 exact_source_population=110,source_group_counts=dict(source82=82,client14=14,canonical_client14=14),unchanged_from_numeric_parent=109,only_changed_member="client14/heptatorch/_tensor.py",
 original_index_field_count=16,complete_output_rows={n:dict(path=q["output"]+"/"+n,**p)for n,p in expected.items()},complete_payload_count=120,expected_atomic_publication_count=123,
 client_manifest=dict(path=q["output"]+"/MATCHING_CLIENT_CANDIDATE.json",**pin((D/"CLIENT_MANIFEST.json").read_bytes())),
 complete_client_inverse=proof["client_inverse"],complete_client_commutation_manifest=row(P/"client-bridge-v1/COMPLETE_CLIENT_COMMUTATION_AND110_MANIFEST.json"),
 physical_counts=q["counts"],original14_limits=q["limits"],candidate_tensor=q["candidate_tensor"],prior_native_reference=q["native"],prior_native_reference_whole_read=False,prior_native_qualification_inherited=False,
 controller=row(D/"MATERIALIZE_UNIFIED_SOURCE110.v1.py"),packet=row(D/"PACKET.json"),launch=row(D/"MATERIALIZATION_EXECUTION_ARGS.json"),controller_inverse=row(D/"SOURCE_CONTROLLER_WHOLE_INVERSE.json"),
 full_unmodified_helpers={k:pin(a[k].encode())for k in helper_names},unchanged_helper_count=17,AST=43,
 local_filesystem_check=row(D/"LOCAL_MATERIALIZATION_VERIFICATION.json"),local_production_main_calls=5,local_payload_refusals=17,local_production_main_positive=dict(exit_code=0,elapsed_seconds=local["filesystem_cases"][0]["elapsed_seconds"],complete_payloads=120,complete_published_files=123,complete_runtime_reads=345,stable_input_versions=115),
 original_install_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456,nice=19),
 original_SOURCE_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),original_SOURCE_outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),
 original32_resource=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),original3043=q["original3043"],
 H_operations=0,actual_install_report=None,HIA_effects_gate=None,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,original3043_qualification=None)
put(D/"PRODUCER_CONTRACT.json",enc(contract))
readme="""# Unified matching + copy/phase64 complete110 preparation

This package derives a new complete110 endpoint from the actual numeric copy/phase64 source index, whole source relation, and original materialization report. It changes only matching client14/heptatorch/_tensor.py from196379 to199374; all82 HIA files, canonical14, and the other13 matching client modules retain their exact numeric-parent bytes. Both independent five-step client merge orders and their whole inverses converge to the root-published199374 file. The old58 production/lifetime checks and23 new actual Tensor.to method controls passed locally.

The original source110 materializer retains17 complete helper functions/classes unchanged, including all filesystem/reader/write/closure/fsync/atomic no-replace algorithms. A six-edit whole controller inverse binds the explicit numeric-parent derivation and immutable data. All115 inputs are read twice by pure derive and once again by actual Reader.finish;120 exact payloads plus3 audit files are published atomically. The original15CPU/30alarm/35outer/256MiB/nice19 boundary is unchanged.

The exact production main ran locally under its own limits through full atomic publication:123 files,345 reads and115 unchanged version records. Test-only filesystem aliases map logical H paths to an isolated local directory at Path.__fspath__ and os.open string boundaries. No production function was replaced. Further actual main calls reject an existing destination, input changes, extra source membership, and a changed final reread; the latter retains all120 staged files and a failure report. The actual Linux RENAME_NOREPLACE primitive also refused a preexisting target. All17 pure refusal controls preserve original predicates. Two local preparation/fixture failures and their complete before/after source inverses are retained; the production source was not weakened to pass them.

The launch is ready for root review and sole H execution. No H process, main/ref mutation, native run, SOURCE run, or qualification is claimed by this prepared package. The native row is an explicitly unread prior reference only. Full SOURCE, the current cold binding, original32, and all original3043 populations must be freshly admitted for this exact new endpoint. The SOURCE Core/Owner134/Adjoint and Query integrations are separate prepared work and are not implied by source materialization.
"""
put(D/"README.md",readme.encode())
names=[]
for p in sorted(D.rglob("*")):
 if p.is_file()and p.name!="DELIVERY_LEDGER.local.json":names.append(p)
for name in("PREPARE_CLIENT_BRIDGE.py","PREPARE_UNIFIED_SOURCE110.py","CHECK_UNIFIED_SOURCE110.py","SEAL_UNIFIED_SOURCE110.py"):
 p=P/name
 if p.exists():names.append(p)
for p in sorted((P/"local-failures").iterdir()):
 if p.is_file():names.append(p)
for p in sorted((P/"client-bridge-v1").iterdir()):
 if p.is_file():names.append(p)
for name in("ORIGINAL_NO_EFFECTS.py","CHECK_GRAPH_INSPECTION_CLIENT.v2.final.py","LOCAL_CLIENT_CHECKS.v2.final.json","CHECK_PRODUCTION_TO_SELECTOR.py","PRODUCTION_TO_SELECTOR_CHECKS.json"):
 names.append(P/"client-bridge-v1/fixture"/name)
names.append(P/"inputs/_tensor.unified199374.py")
for case in("positive","input-change-before-create","extra-input-member","postwrite-reread-change"):
 root=P/"filesystem-tests-v2"/case
 for p in sorted(root.glob("*.log")):names.append(p)
 if case=="positive":names.append(root/"fs"/q["output"].lstrip("/")/"REPORT.json")
 if case=="postwrite-reread-change":names.append(root/"fs"/q["staging"].lstrip("/")/"FAILURE.json")
names += [P/"filesystem-tests/positive/stdout.log",P/"filesystem-tests/positive/stderr.log"]
unique={}
for p in names:unique[str(p)]=p
entries=[row(p)for p in unique.values()]
ledger=dict(schema="r54.unified-source110.local-delivery-ledger.v1",status="PREPARED_PENDING_WHOLE_GIT_FREEZE",files=entries,file_count=len(entries),whole_bytes=sum(e["bytes"]for e in entries),all_local_whole_readback=True,Git_publication_claimed=False,H_operations=0,main_ref_changed=False)
put(D/"DELIVERY_LEDGER.local.json",enc(ledger))
print(json.dumps(dict(files=len(entries),bytes=ledger["whole_bytes"],contract=row(D/"PRODUCER_CONTRACT.json"),local_ledger=row(D/"DELIVERY_LEDGER.local.json")),sort_keys=True))

