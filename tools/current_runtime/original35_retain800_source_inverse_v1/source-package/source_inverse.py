"""Complete actual retained3632 -> full3836 -> common3700 -> original3395 -> canonical800."""
import hashlib, json, sys, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
POLICY_SHA="a61c28b8f9ac6fada7141d468b5ac08f749926d308f7d1b94978fe7b9da123b8"

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def need(value,message):
    if not value:
        raise ValueError("complete retained800 source inverse: "+message)

def verify(actual,bind):
    need(__debug__ and callable(bind),"original assertions and explicit complete physical binder")
    records={}
    def bound(path,expected=None):
        path=Path(path)
        raw=bind(path,expected)
        need(type(raw)is bytes,"complete physical input bytes")
        row=pin(raw)
        need(expected is None or row["sha256"]==expected,"whole expected source pin: "+str(path))
        need(str(path)not in records or records[str(path)]==row,"whole input unchanged after first binding")
        records[str(path)]=row
        return raw
    def exact(path,row):
        raw=bound(path,row["sha256"])
        need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete pinned byte count: "+str(path))
        return raw
    def module(path,row,name):
        raw=exact(path,row)
        result=types.ModuleType(name);result.__file__=str(path);sys.modules[name]=result
        exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
        return result
    bound(Path(__file__).resolve())
    policy_raw=bound(HERE/"policy.json",POLICY_SHA);policy=json.loads(policy_raw)
    need(policy["schema"]=="heptatorch.original35.retain800-complete-source-inverse-policy.v1"
         and policy["projected"]["functions"]==3632 and policy["full3836"]["functions"]==3836
         and policy["original_projection"]["functions"]==3630 and policy["common3700"]["functions"]==3700
         and policy["canonical"]["functions"]==800 and policy["old_numerical_bodies"]==68,
         "all complete frozen source populations")
    need(type(actual)is bytes and pin(actual)=={k:policy["projected"][k]for k in("bytes","sha256")},
         "complete actual retained3632 source")
    adapter_root=Path(policy["adapter"]["directory"])
    lock_raw=exact(adapter_root/"source-lock.json",policy["adapter"]["source_lock"])
    lock=json.loads(lock_raw);rows={row["path"]:row for row in lock["files"]}
    need(len(rows)==len(lock["files"])==13,"complete original14-source adapter package")
    for name,row in rows.items():
        exact(adapter_root/name,row)
    A=module(adapter_root/"project.py",rows["project.py"],"original35_unchanged_retain800_adapter")
    need(A.check_package(policy["adapter"]["source_lock"]["sha256"])==policy["adapter"]["source_lock"],
         "whole closed original adapter source gate")
    P=module(adapter_root/"basis-project.py",rows["basis-project.py"],"original35_unchanged_owner_project")
    B=module(Path(policy["builder"]["path"]),policy["builder"],"original35_unchanged_dense_envelope")
    builder_root=Path(policy["builder"]["path"]).parent
    adapter_policy=json.loads(exact(adapter_root/"policy.json",rows["policy.json"]))
    owners=exact(builder_root/"owners.hepta",adapter_policy["owners"])
    rng=exact(builder_root/"rng03.hepta",adapter_policy["rng03"])
    full=exact(Path(policy["full3836"]["path"]),policy["full3836"])
    canonical_input=exact(Path(policy["canonical"]["path"]),policy["canonical"])
    preflight_root=Path(policy["preflight"]["directory"])
    preflight_raw=exact(preflight_root/"report.json",policy["preflight"]["report"])
    preflight=json.loads(preflight_raw)
    need(preflight["status"]=="PASS_ORIGINAL800_PROJECTION_AND_ORIGINAL_CAPACITY_SOURCE_ONLY"
         and preflight["all_original800_in_actual_partition"] and preflight["complete_two_layer_inverse"],
         "complete actual source-only preflight")
    projection_root=preflight_root/"projection"
    current_on_disk=exact(projection_root/"aggregate.hepta",policy["projected"])
    need(current_on_disk==actual,"whole supplied cold source equals frozen retained projection")
    project_report_raw=exact(projection_root/"report.json",policy["preflight"]["projection_report"])
    project_report=json.loads(project_report_raw)
    inverse_raw=exact(projection_root/"inverse.json",policy["preflight"]["inverse"])
    inverse=json.loads(inverse_raw)
    base=exact(projection_root/"original-project/aggregate.hepta",policy["original_projection"])
    original_report_raw=exact(projection_root/"original-project/report.json",project_report["original_project_report"])
    original_report=json.loads(original_report_raw)
    need(original_report["negative_controls"]==adapter_policy["original_negative_controls"]
         and len(original_report["negative_controls"])==5 and len(project_report["adapter_negative_controls"])==6,
         "all original and additional actual refusal controls retained")
    removed={}
    for name,row in original_report["removed"].items():
        removed[name]=exact(projection_root/"original-project/removed"/(name+".hepta"),row)
    added={}
    for name,row in inverse["added"].items():
        body=exact(projection_root/"added"/(name+".hepta"),row)
        need(body.decode("ascii")==row["body"],"whole stored addition body and inverse text")
        added[name]=body
    projection_proof=A.verify(P,B,full,base,actual,owners,rng,removed,canonical_input,
                              adapter_policy["additional_roots"],added)
    need(projection_proof==project_report["proof"]==inverse["proof"],
         "complete two-layer proof independently replayed from actual cold source")
    new=B.parse_source(actual)["definitions"];old_projection=B.parse_source(base)["definitions"]
    whole=B.parse_source(full)["definitions"];header=full[:full.index(b"fn ")]
    recovered_base=header+b"".join(body for name,body in new.items()if name not in added)
    recovered_full=header+b"".join(old_projection[name]if name in old_projection else removed[name]for name in whole)
    need(recovered_base==base and recovered_full==full,"both entire projections physically restored")
    need(set(B.parse_source(canonical_input)["definitions"])<=set(new),
         "every original800 definition in actual retained candidate")

    callback_path=Path(policy["original_callback"]["path"])
    callback_raw=exact(callback_path,policy["original_callback"])
    need(bound(HERE/"basis-common3700-source_inverse.py",policy["original_callback"]["sha256"])==callback_raw,
         "complete old3700 callback preserved byte for byte")
    for local,key in(("basis3395-source_inverse.py","original_basis3395"),
                      ("basis-common3700-policy.json","original_policy")):
        old_raw=exact(Path(policy[key]["path"]),policy[key])
        need(bound(HERE/local,policy[key]["sha256"])==old_raw,"entire original callback dependency copy")
    C=module(callback_path,policy["original_callback"],"original35_unchanged_complete3700_source_inverse")
    common=exact(Path(policy["common3700"]["path"]),policy["common3700"])
    canonical,inherited=C.verify(common,bound)
    need(canonical==canonical_input,"complete recovered canonical800 equals entire original input")
    parser=module(Path(policy["parser"]["path"]),policy["parser"],"original35_unchanged_complete_body_parser")
    source_header,current=parser.functions(recovered_full,3836)
    common_header,old=parser.functions(common,3700)
    delta=json.loads(exact(Path(policy["delta"]["path"]),policy["delta"]))
    core=delta["unchanged_numerical_core"]
    need(len(core)==68 and all(current[name]==old[name]==new[name]
         and pin(new[name])["sha256"]==digest for name,digest in core.items()),
         "all68 complete original numerical bodies in actual retained projection")
    need(old.keys()<=current.keys(),"every original3700 function in whole reconstructed parent")
    changed={name:dict(before=pin(old[name]),after=pin(current[name]))for name in old if old[name]!=current[name]}
    additions={name:pin(body)for name,body in current.items()if name not in old}
    need(sorted(changed)==sorted(policy["expected_modified3700"])
         and len(additions)==policy["added_to3700"]==136,"complete exact3836 transition inventory")
    restored=common_header+b"".join(old[name]if name in changed else current[name]for name in old)
    forward=source_header+b"".join(current[name]if name in changed or name in additions else old[name]for name in current)
    need(restored==common and forward==recovered_full,"entire3836 to3700 inverse and full forward roundtrip")
    repeated,repeated_proof=C.verify(restored,bound)
    need(repeated==canonical and repeated_proof==inherited,"complete unchanged original3700 callback replayed")
    for path,row in list(records.items()):
        need(pin(bound(Path(path),row["sha256"]))==row,"all complete source-chain inputs reread unchanged")
    proof=dict(schema="heptatorch.original35.retained3632-through3836-3700-3395-to800-source-inverse.v1",
        source_sha256=pin(actual)["sha256"],source_bytes=len(actual),functions=3632,
        canonical_source_sha256=pin(canonical)["sha256"],canonical_bytes=len(canonical),canonical_functions=800,
        complete_two_layer_projection_inverse=projection_proof,
        original_project_report=pin(original_report_raw),explicit_projection_report=pin(project_report_raw),
        projection_inverse=pin(inverse_raw),source_preflight_report=pin(preflight_raw),
        actual_to_full3836=dict(source=pin(recovered_full),original_projection=pin(recovered_base),
            functions=3836,whole_actual_input_preserved=True,first_full_inverse=True,second_full_inverse=True),
        full3836_to_common3700=dict(source=pin(common),functions=3700,modified=changed,added=additions,
            unchanged_parent_functions=3700-len(changed),whole_parent_inverse=True,whole_forward_roundtrip_verified=True),
        complete_original3700_callback_proof=inherited,
        all_original800_definitions_in_actual_compiled_projection=True,
        all_68_original_numerical_bodies_byte_identical=True,
        whole_actual_to_original800_source_chain_verified=True,whole_forward_roundtrip_verified=True,
        original_projector_unreachable_reinsertion_refusal_retained=True,
        source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence=True,
        whole_current_source_and_cold_producer_admission_required_separately=True,
        same_image_f64_1124_1175_and_188_reference_and_11_provenance_still_required=True,
        original_206_221_2829_source_populations_still_required=True,
        original35_16365_and_original14_owner_gates_still_required=True,
        callback_inputs=records,compiler_executed=False,Torch_executed=False,native_execution_performed=False,
        process_memory_accessed=False,numerical_qualification_transferred=False,original35_numerically_qualified=False,
        original_fourteen_field_qualification=False,full_pytorch_rewrite_complete=False)
    return canonical,proof
