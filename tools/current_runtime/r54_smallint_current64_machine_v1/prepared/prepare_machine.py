"""Prepare explicit smallint adapters without running any machine or native task."""
import ast,copy,hashlib,json,pathlib

ROOT=pathlib.Path(__file__).resolve().parent
INPUT=ROOT/'inputs';OUT=ROOT/'prepared-final'
OUT.mkdir(exist_ok=True)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def get(n):return(INPUT/n).read_bytes()
def put(n,b):
 b=b if type(b)is bytes else enc(b)
 p=OUT/n
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b)
 return dict(name=n,**pin(b))
def one(s,a,b):
 assert a!=b and s.count(a)==1,(a[:100],s.count(a))
 return s.replace(a,b,1)
def edit(raw,a,b,label):
 assert a!=b and raw.count(a)==1,(label,raw.count(a))
 at=raw.index(a);out=raw[:at]+b+raw[at+len(a):]
 return out,dict(label=label,offset=at,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(raw),output=pin(out))
def inverse(before,after,steps,schema):
 f=before
 for e in steps:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(f)==e['input']and f[e['offset']:e['offset']+len(a)]==a
  f=f[:e['offset']]+b+f[e['offset']+len(a):];assert pin(f)==e['output']
 assert f==after
 for e in reversed(steps):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();assert pin(f)==e['output']and f[e['offset']:e['offset']+len(b)]==b
  f=f[:e['offset']]+a+f[e['offset']+len(b):];assert pin(f)==e['input']
 assert f==before
 return dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=steps,whole_forward_and_reverse=True)

old=get('CURRENT_MACHINE_READBACK.original.py');previous=json.loads(get('MACHINE_ADAPTATION.original.json'));legacy=get('ORIGINAL_MACHINE_READBACK.py')
assert pin(old)==dict(bytes=54055,sha256='bfceb4035d81ea981c6e611e22bea8d07fb12fbd9908d7e3dcf7b69ea0bb8cfc')
f=legacy
for e in previous['replacements']:f=one(f,e['before_utf8'].encode(),e['after_utf8'].encode())
assert f==old and len(previous['replacements'])==30
for e in reversed(previous['replacements']):f=one(f,e['after_utf8'].encode(),e['before_utf8'].encode())
assert f==legacy
q=json.loads(get('COLD_REQUEST.ready.json'));launch=json.loads(get('COLD_LAUNCH.ready.json'))
assert launch['stdin'].encode()==get('COLD_REQUEST.ready.json')
assert q['expected_source_counts']==dict(functions=4470,blocks=44363,instructions=211358,external_calls=26480,unit_count=64)
assert len(q['limits'])==14 and q['limits']['image_bytes']==16777216
old_text=old.decode();begin=old_text.index('def verify_h_cold(Q, CR, J, I, M):\n');end=old_text.index('\nneed(sys.flags.isolated',begin)
old_authority=old_text[begin:end]
generic=old_authority[old_authority.index('    execution = Q["cold_execution"]\n'):old_authority.index('    need(request["schema"]')]
generic=one(generic,'{"bytes": 16558, "sha256": "7c15a02bf859dcadec9a8fb93cb40aca2f3fd9e985e4d4a4271f37e2ed5457ce"}',repr({k:q['controller'][k]for k in('bytes','sha256')}))
generic=one(generic,'"r54-c8fd-canonical110-supervised-original65-v2"',repr(launch['idempotency_key']))
products=old_authority[old_authority.index('    product = parse(read(Q["product_readback"]))\n'):old_authority.index('    need(pin(request_raw) == {"bytes": 7210')]
head='''def verify_h_cold(Q, CR, J, I, M):
    need(CURRENT_NATIVE is not None and Q["native"] == CURRENT_NATIVE,
         "actual smallint original65 native must first bind this template")
    need(Q["source_index"] == SMALLINT_COLD_REQUEST["source_index"]
         and Q["expected_source_counts"] == SMALLINT_COLD_REQUEST["expected_source_counts"],
         "exact actual smallint source endpoint and complete population")
    need(CR["schema"] == "r54.smallint-classify.supervised-original65-build.v1"
         and CR["status"] == "PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"
         and CR["error"] is None, "successful current smallint original65 diagnostic record")
    need(CR["source_index"] == Q["source_index"] and CR["build"] == Q["build"]
         and CR["native"] == Q["native"] and CR["product_readback"] == Q["product_readback"]
         and CR["composition"] == Q["composition"] == SMALLINT_COLD_REQUEST["composition_index"],
         "current source, build, product, composition and native bindings")
    need(CR["native_execution"] is False and CR["torch_execution"] is False
         and CR["whole_machine_readback"] is False and CR["full_SOURCE_admission"] is None
         and CR["qualification"] is None, "cold build claims no prior native or numerical qualification")
    for key in ("all110_source_pins_verified", "all14_limits_unchanged", "all28_clients_bound",
                "all64_original_source_checks", "all65_children_completed", "all65_products_fully_read",
                "all4_source_changes_and106_unchanged_checked", "all2_function_changes_replayed",
                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed"):
        need(CR[key] is True, "complete original smallint cold property: " + key)
    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28
         and CR["all64_imported_call_occurrences"] == 26480
         and CR["source_counts"] == Q["expected_source_counts"]
         and CR["previous_native_identity_inherited"] is False,
         "exact smallint cold population without prior native identity transfer")
'''
request_checks='''    need(request == SMALLINT_COLD_REQUEST and pin(request_raw) == SMALLINT_COLD_REQUEST_PIN,
         "whole frozen actual smallint supervised65 request retained without data substitution")
    need(request["schema"] == "r54.smallint-classify.complete110.supervised-original65-request.v1"
         and request["ready"] is True and request["controller"] == execution["controller"]
         and request["resource"] == {"timeout_seconds": 600, "memory_max_bytes": 4294967296}
         and request["source_index"] == Q["source_index"]
         and request["origin_index"] == I["original_index"]
         and request["complete_source_custody"] == I["composition"]
         and request["composition_index"] == Q["composition"]
         and request["limits"] == Q["limits"] == M.LIMITS
         and request["compiler"] == Q["compiler"] and request["linker"] == Q["linker"]
         and request["output"] == str(Path(Q["build"]["path"]).parent.parent),
         "entire original request bound to this physical110 and original toolchain")
    need(request["full_SOURCE_admission"] is None and request["qualification"] is None,
         "cold request is diagnostic only")
'''
source_checks='''    adaptation = parse(read(request["controller_adaptation"]))
    original = read(request["original_controller"])
    need(pin(original) == {"bytes": 19396, "sha256": "fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"}
         and adaptation["before"] == pin(original) and adaptation["after"] == pin(controller)
         and adaptation["schema"] == "r54.smallint-classify.original65.whole-controller-inverse.v1"
         and len(adaptation["edits"]) == 9, "entire original supervised65 and nine exact adaptations")
    transformed = original
    for edit in adaptation["edits"]:
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        need(transformed.count(before) == 1 and transformed.index(before) == edit["offset"]
             and pin(transformed) == edit["input"], "whole supervised65 adaptation input")
        transformed = transformed.replace(before, after, 1)
        need(pin(transformed) == edit["output"], "whole supervised65 adaptation output")
    need(transformed == controller, "complete supervised65 forward reconstruction")
    for edit in reversed(adaptation["edits"]):
        before, after = edit["before_utf8"].encode(), edit["after_utf8"].encode()
        at = edit["offset"]
        need(pin(transformed) == edit["output"] and transformed[at:at + len(after)] == after,
             "whole supervised65 inverse input")
        transformed = transformed[:at] + before + transformed[at + len(after):]
        need(pin(transformed) == edit["input"], "whole supervised65 inverse output")
    need(transformed == original, "every original supervised65 controller byte recovered")
    for preserved in adaptation["preserved_blocks"]:
        block = preserved["whole_utf8"].encode()
        need(original.count(block) == controller.count(block) == 1 and pin(block) == preserved["identity"],
             "whole original read/audit/build/product algorithm retained")
    need(len(adaptation["preserved_blocks"]) == 3, "all three complete supervised65 computational blocks")
    SB = module("_smallint_complete_source_binding", request["source_binding"],
                {"bytes": 10170, "sha256": "127a295ffd378da3fb7cd2e304432ee68592102e6d9ae48a0a30db06c4338939"})
    prepared = SB.verify(read, request)
    need(prepared["index"] == I and prepared["origin"] == parse(read(request["origin_index"]))
         and parse(read(request["composition_index"])) == parse(read(Q["composition"])),
         "all current sixteen fields and complete source preparation freshly recomputed")
    current_source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent
    def source_bind(path, expected):
        name = "tools/current_runtime/source/" + Path(path).relative_to(current_source_root).as_posix()
        raw = prepared["groups"]["source82"][name]
        need(pin(raw)["sha256"] == expected, "complete current manifest body binding")
        return raw
    checked_runtime, checked_units, checked_summary = M.check_sources(prepared["manifest"], current_source_root, source_bind)
    need(all(J[key] == value for key, value in checked_summary.items()), "whole supervised build source and ABI summary")
    need(prepared["source_relation"]["current_summary"] == checked_summary
         and len(checked_units) == 64, "whole4470 and all64 source relation rechecked")
    source_root = Path(request["output"])
    expected_relation = {"path": str(source_root / "COMPLETE110_SOURCE_RELATION.json"), **pin(encode(prepared["source_relation"]))}
    expected_preparation = {"path": str(source_root / "COMPLETE_ACTUAL_SOURCE_PREPARATION.json"), **pin(encode(prepared["actual_preparation"]))}
    need(CR["complete_source_relation"] == expected_relation
         and read(expected_relation) == encode(prepared["source_relation"]),
         "every current source relation byte freshly reconstructed")
    need(CR["actual_source_preparation"] == expected_preparation
         and read(expected_preparation) == encode(prepared["actual_preparation"]),
         "every complete original preparation byte freshly reconstructed")
    input_binding = dict(schema="r54.smallint-classify.supervised65.complete-input-binding.v1",
         source_index=request["source_index"], origin_index=request["origin_index"],
         member_path_map=request["member_path_map"], composition_index=request["composition_index"],
         source_relation=expected_relation, actual_source_preparation=expected_preparation,
         whole_input_rows=prepared["watched_inputs"], ordered_readback=prepared["ordered_readback"],
         source_only=True, full_SOURCE_admission=None, qualification=None)
    input_binding_raw = encode(input_binding)
    need(CR["complete_input_binding"] == {"path": str(source_root / "COMPLETE110_SOURCE_READBACK.json"), **pin(input_binding_raw)}
         and read(CR["complete_input_binding"]) == input_binding_raw,
         "all238 whole inputs and589 ordered binding reads equal original65 actual bytes")
    need(len(prepared["watched_inputs"]) == 238 and len(prepared["ordered_readback"]) == 589,
         "complete current source binding input population")
    source_inverse = {"complete_source_relation": expected_relation, "source_binding": request["source_binding"],
         "actual_source_preparation": expected_preparation, "complete_input_binding": CR["complete_input_binding"],
         "all110_current_and_parent_bytes_checked": True, "all4470_functions_and64_units_recomputed": True,
         "all2_changed_functions_and4_changed_files_recomputed": True, "all106_unchanged_files_checked": True,
         "all28_unchanged_clients_checked": True, "all113_original_preparation_inputs_rechecked": True,
         "all339_original_preparation_reads_checked": True, "all120_original_derived_outputs_rechecked": True,
         "whole_source_relation_bytes_equal": True, "whole_source_preparation_bytes_equal": True,
         "whole_ordered_source_binding_bytes_equal": True, "prior_native_or_SOURCE_qualification_inherited": False}
    del prepared, checked_runtime, checked_units, input_binding, input_binding_raw
    for row in CR["watched_inputs"].values():
        read(row)
    return {"status": "PASS_ACTUAL_H_ORIGINAL65_COMPLETE_RECORDS_AND_SOURCE110_INVERSE",
            "job_id": job_id, "actual_exit_code": 0, "elapsed_seconds": CR["elapsed_seconds"],
            "controller": execution["controller"], "launch": execution["launch"],
            "complete_stdout": pin(complete_streams["stdout"]), "complete_stderr": pin(complete_streams["stderr"]),
            "all_original65_process_records_present": True,
            "original65_child_argv_cwd_env_basis": "actual_cold_controller_subprocess_audit_and_pinned_builder_source",
            "original65_child_argv_cwd_env_runtime_observed": True,
            "all110_current_inputs_bound": True, "all110_parent_and_current_bytes_read": True,
            "changed_files": 4, "unchanged_files": 106, "changed_client_files": 0,
            "unchanged_client_files": 28, "full_source_inverse": source_inverse,
            "current_endpoint": {key: request[key] for key in ("source_index", "origin_index", "member_path_map", "composition_index")},
            "previous_native_identity_inherited": False,
            "resource_profile": {"kind": "H_DURABLE_ORIGINAL65_REQUEST_AND_TERMINAL",
                "requested_memory_max_bytes": 4294967296, "requested_wall_limit_seconds": 600,
                "actual_cold_elapsed_seconds": CR["elapsed_seconds"],
                "actual_job_elapsed_ms": status["at_unix_ms"] - job["created_unix_ms"],
                "child_getrlimit_observed": False, "cgroup_limit_runtime_observed": False,
                "cgroup_qualification": None},
            "full_SOURCE_admission": None, "numerical_qualification": None}
'''
constants='CURRENT_NATIVE = None\nSMALLINT_COLD_REQUEST = parse('+repr(json.dumps(q,sort_keys=True,separators=(',',':')))+')\nSMALLINT_COLD_REQUEST_PIN = '+repr(pin(get('COLD_REQUEST.ready.json')))+'\n\n\n'
new_authority=constants+head+generic+request_checks+products+source_checks
ast.parse(new_authority)
out,steps=old,[]
def change(a,b,label):
 global out
 out,e=edit(out,a.encode()if type(a)is str else a,b.encode()if type(b)is str else b,label);steps.append(e)
change(old_authority,new_authority,'explicit smallint current source and genuine original65 authority; original machine core remains unchanged')
change('Read all current c8fd canonical110 source/object bytes and decode all64 machine frames.','Read all smallint complete110 source/object bytes and decode all64 machine frames.','explicit target scope')
change('Q = parse(request_raw)\n','Q = parse(request_raw)\nneed(Q.get("ready") is True and CURRENT_NATIVE is not None and Q.get("native") == CURRENT_NATIVE,\n     "genuine smallint original65 must first bind this machine request")\n','unbound request rejected before output creation')
for a,b in [('r54.c8fd.h-original65-all64-diagnostic-machine-readback.v1','r54.smallint-classify.h-original65-all64-diagnostic-machine-readback.v1'),('r54.c8fd.h-original65-all64-diagnostic-machine-request.v1','r54.smallint-classify.h-original65-all64-diagnostic-machine-request.v1'),('r54.c8fd.h-original65-complete64-decoded-machine-stack.v1','r54.smallint-classify.h-original65-complete64-decoded-machine-stack.v1')]:change(a,b,'explicit current '+a.rsplit('.',1)[0])
change('    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28\n','    need(CR["source_binding"] == SMALLINT_COLD_REQUEST["source_binding"],\n         "actual original65 report binds the complete reviewed source verifier")\n    need(CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28\n','explicit actual source-binding identity retained')
ast.parse(out)
direct=inverse(old,out,steps,'r54.smallint-classify.machine-reader.complete-target-adaptation.v1')
cumulative=copy.deepcopy(previous)
cumulative['after']=pin(out);cumulative['replacements'] +=[{k:e[k]for k in('before_utf8','after_utf8')}for e in steps]
f=legacy
for e in cumulative['replacements']:f=one(f,e['before_utf8'].encode(),e['after_utf8'].encode())
assert f==out
for e in reversed(cumulative['replacements']):f=one(f,e['after_utf8'].encode(),e['before_utf8'].encode())
assert f==legacy
preserved=[]
for x in cumulative['preserved_blocks']:
 a,b=x['start_utf8'].encode(),x['end_utf8'].encode();p=legacy[legacy.index(a):legacy.index(b)];n=out[out.index(a):out.index(b)]
 assert p==n and pin(p)==x['identity'];preserved.append(dict(name=x['name'],**pin(p)))
assert len(preserved)==4
rows=[]
rows.append(put('CURRENT_MACHINE_READBACK.unbound.py',out))
rows.append(put('MACHINE_DIRECT_INVERSE.unbound.json',direct))
rows.append(put('MACHINE_ADAPTATION.unbound.json',cumulative))
rows.append(put('SMALLINT_AUTHORITY.py.txt',new_authority.encode()))
rows.append(put('PRESERVED_MACHINE_BLOCKS.json',dict(original=pin(legacy),previous=pin(old),candidate=pin(out),blocks=preserved,original_four_blocks_retained=True,whole_inverse_steps=len(cumulative['replacements']),machine_executed=False,ready=False)))
print(json.dumps(dict(files=rows,steps=len(steps),cumulative=len(cumulative['replacements']),ready=False),sort_keys=True))
