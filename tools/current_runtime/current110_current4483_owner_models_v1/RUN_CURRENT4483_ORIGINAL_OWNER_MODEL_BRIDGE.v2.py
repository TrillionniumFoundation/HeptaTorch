#!/usr/bin/env python3
"""Run the unchanged original Owner cut-model populations on current4483.

The prior actual current64 component and every one of its observed inputs are
rebound first. The original model is changed only at its complete runtime pin and
the independently measured aggregate function population. No cut is removed.
Finite cut-model success does not grant arbitrary-input Owner equivalence, Core
authorization, native qualification, or full SOURCE admission.
"""
import argparse,contextlib,copy,gc,hashlib,io,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path

GATE={"bytes":48582,"sha256":"cf23441e0aa4ded43ea7093165988fc37cb432190d38ec4bc4b53e6f517951f4","git_blob_sha":"6b6b27cae814524d9ae1a6306364d39ecc55a92f"}
MODEL={"bytes":16195,"sha256":"bffdf1b35005ba5ba3700384f5338da6983a166a2e9c3cf226061dbbc30e317c","git_blob_sha":"8b2e4546efdf2e35bb7c1683973cb55493a34b1b"}
PARSER={"bytes":17779,"sha256":"415be9332c611e32b6580c03dfad05c0c5be592b37f635939174bc40488a6569","git_blob_sha":"ed2abac76f6d00aa3b990126db14300d5d867f38"}
RELATION={"bytes":109754,"sha256":"2e55e3839201fa3a673ac8e9eed9abd047e558e2a3f54f1acb228f9312367b5b","git_blob_sha":"9c5ac940f99ec3aec61347bad12de83c825b9554"}
DERIVATION={"bytes":35030,"sha256":"b4a03497ccefc1b37d7b3c02d1c0d4da94fe1d9c8b23924974e3df1e49bedb9a","git_blob_sha":"aab179d61c89d8a6465e0267c4a19ae4d37c27e3"}
CANONICAL_RUNTIME={"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"}
WORDS=("getw","getr","putw","so_uget","so_uput","object_address","dptr")
ROOT_CUTS=("native_f32_graph_external_owner_r46_v1","rankn_previous_public_node",
           "native_half_complex_owned_graph_type_admit_r47_v1","to_view_base_node")
EXPECTED_EDITS=(
 ("RUNTIME=dict(bytes=15697409,sha256='38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6')",
  "RUNTIME=dict(bytes=15674964,sha256='917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2')"),
 ("need(len(F)==4470 and len(NF)==len(OF)+2,'original4470 and exactly two private helpers')",
  "need(len(F)==4483 and len(NF)==len(OF)+2,'current4483 and exactly two private helpers')"))

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def initial_read(path,want):
    path=Path(path)
    need(path.is_absolute() and str(path)==os.path.normpath(str(path)),"absolute initial control")
    handles=[];fd=None
    try:
        parent=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);handles.append(parent)
        for name in path.parts[1:-1]:
            parent=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);handles.append(parent)
        fd=os.open(path.name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=parent)
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode),"regular initial control")
        pieces=[]
        while True:
            piece=os.read(fd,65536)
            if not piece:break
            pieces.append(piece)
        raw=b"".join(pieces);after=os.fstat(fd)
        fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
        need(fields(before)==fields(after)==fields(os.stat(path.name,dir_fd=parent,follow_symlinks=False))
             and len(raw)==before.st_size and pin(raw)=={k:want[k]for k in ("bytes","sha256")},"complete initial gate bytes/entity")
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==want["git_blob_sha"],"initial gate Git source")
        return raw
    finally:
        if fd is not None:os.close(fd)
        for f in reversed(handles):os.close(f)

def load(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path)
    exec(compile(raw,str(path),"exec"),m.__dict__)
    return m

def source_model_derivation(G, original, model, derivation):
    need(derivation["before"]["whole_utf8"].encode()==original
         and derivation["after"]["whole_utf8"].encode()==model,"both entire original/current model bodies")
    need(G.git_id(original)=="0262b2bef57303ad656412ddc00413683753168b"
         and G.pin(model)=={k:MODEL[k]for k in ("bytes","sha256")},"complete original/current model identities")
    raw=original;steps=[]
    for before,after in EXPECTED_EDITS:
        a,b=before.encode(),after.encode();need(raw.count(a)==1,"one exact admitted model edit")
        offset=raw.index(a);steps.append(dict(offset=offset,before_utf8=before,after_utf8=after))
        raw=raw[:offset]+b+raw[offset+len(a):]
    need(raw==model and steps==derivation["exact_edits"],"only the runtime pin and measured population change")
    for s in reversed(steps):
        a,b=s["before_utf8"].encode(),s["after_utf8"].encode();at=s["offset"]
        need(raw[at:at+len(b)]==b,"complete inverse model span")
        raw=raw[:at]+a+raw[at+len(b):]
    need(raw==original,"entire original model exact inverse")
    return dict(before=pin(original),after=pin(model),exact_edits=steps,
                all_other_bytes_identical=True,all_original_cases_and_mutants_unchanged=True,
                complete_forward_inverse_equal=True)

def reconstruct_original(G,current,inverses):
    def reverse(raw,steps):
        for s in reversed(steps):
            need(pin(raw)==s["after_file"],"complete current inverse endpoint")
            a,b=s["before_utf8"].encode(),s["after_utf8"].encode();offset=s["offset"]
            need(type(offset)is int and offset>=0 and raw[offset:offset+len(b)]==b,"exact whole reverse span")
            raw=raw[:offset]+a+raw[offset+len(b):]
            need(pin(raw)==s["before_file"],"complete original inverse endpoint")
        return raw
    need(inverses["all_full_byte_inverses_checked"] is True
         and inverses["final_runtime"]==G.RUNTIME,"actual complete current-runtime inverse")
    parent=reverse(current,inverses["parent_to_final_runtime_steps"])
    need(pin(parent)==inverses["parent_runtime"],"entire original parent4482 source")
    original=reverse(parent,inverses["canonical_to_parent_steps"])
    need(pin(original)==CANONICAL_RUNTIME==inverses["canonical_runtime"],"entire canonical4470 source")
    return original

def complete_parser_binding(B,M,runtime,old_owner,new_owner):
    full=B.parse_source(runtime)
    parsed=M.parse(runtime.decode())
    need(len(full["definitions"])==len(parsed)==4483 and set(full["definitions"])==set(parsed),
         "all4483 current declarations independently parsed")
    for name,body in full["definitions"].items():
        need(parsed[name]["text"].encode()==body
             and parsed[name]["calls"]==[x.decode()for x in B.CALL.findall(body)],
             "every full function and ordered call accepted by original model parser")
    current=dict(full["definitions"]);old_owners={}
    for raw,expected in ((old_owner,10),(new_owner,12)):
        native=B.parse_source(raw,unit=True);abstract=M.parse(raw.decode())
        need(len(native["definitions"])==len(abstract)==expected
             and set(native["definitions"])==set(abstract),"entire original/current Owner parser population")
        for name,body in native["definitions"].items():
            need(abstract[name]["text"].encode()==body
                 and abstract[name]["calls"]==[x.decode()for x in B.CALL.findall(body)],
                 "complete Owner model source and ordered calls")
        if expected==10:old_owners=dict(native["definitions"])
        else:current.update(native["definitions"])
    need(len(current)==4495,"current core4483 plus12 Owner definitions with no shadowing")
    return current,old_owners,dict(aggregate_functions=4483,old_Owner_definitions=10,
        current_Owner_definitions=12,all_complete_bodies_and_ordered_calls_equal=True)

def complete_static_frontier(union,model_pins,current_bodies):
    need(union["schema"]=="heptatorch.current64.complete-source-body-ABI-effect-call-union.v1"
         and union["physical"]["function_instances"]==4513
         and union["physical"]["calls"]==51476 and union["physical"]["external_calls"]==26550
         and len(union["full_function_bodies"])==4513,"complete actual current64 body union")
    nodes={}
    for row in union["full_function_bodies"]:
        key=(row["unit"],row["function"])
        need(key not in nodes and pin(row["whole_utf8"].encode())==row["source"],"all4513 complete actual body identities")
        nodes[key]=row
    root=("owners","step_impl")
    need(root in nodes,"actual original Owner root")
    queue=[root];seen=set();edges=[]
    while queue:
        key=queue.pop()
        if key in seen:continue
        seen.add(key);row=nodes[key]
        for call in row["calls"]:
            target=(call["provider_unit"],call["target"])
            need(target in nodes and nodes[target]["source"]==call["provider_body"]
                 and nodes[target]["ABI_effects"]==call["ABI_effects"],"actual complete static call-edge body/ABI")
            edges.append(dict(caller=list(key),line=call["line"],target=list(target),
                              external=call["external"],source=call["provider_body"]))
            queue.append(target)
    executed=[];cuts=[];uncovered=[]
    for key in sorted(seen):
        row=nodes[key];name=row["function"]
        common=dict(unit=key[0],function=name,source=row["source"],ABI_effects=row["ABI_effects"])
        if name in WORDS or name in ROOT_CUTS:
            cuts.append(dict(**common,model_kind="word_primitive" if name in WORDS else "Query_root_cut",
                             actual_body_interpreted_by_original_VM=False))
        elif name in model_pins and name in current_bodies and model_pins[name]==row["source"]==pin(current_bodies[name]):
            executed.append(dict(**common,finite_fixture_body_interpreted=True,
                all_inputs_or_branches_proven=False))
        else:
            uncovered.append(dict(**common,covered_by_this_finite_model=False))
    return dict(schema="heptatorch.current4483.Owner.complete-static-dependency-and-model-cut-frontier.v1",
        root=list(root),static_reachable_functions=len(seen),all_reachable_call_occurrences=edges,
        entire_static_reachable_nodes=[dict(unit=k[0],function=k[1],source=nodes[k]["source"],
                                             ABI_effects=nodes[k]["ABI_effects"])for k in sorted(seen)],
        finite_fixture_interpreted_bodies=executed,explicit_modeled_cuts=cuts,
        static_reachable_bodies_outside_this_finite_fixture=uncovered,
        four_adversarial_fixtures_use_an_additional_whole_entry_cut=True,
        full_Owner_behavioral_equivalence=None,Core_gate_grant_issued=False,
        scope="Exact source dependency union and finite-model coverage map. Reachability is syntactic; it does not establish feasibility or arbitrary-input semantics.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","gate","physical-report","origin-inverse","builder","runtime",
                 "old-new-owner-relation","new-owner","model","original-model","derivation","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--head",required=True)
    ap.add_argument("--physical-report-bytes",type=int,required=True)
    ap.add_argument("--physical-report-sha256",required=True)
    a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError("original Owner source model wall120")))
    signal.alarm(120)
    started=time.monotonic_ns()
    gate_raw=initial_read(a.gate,GATE);G=load(gate_raw,"_actual_current64_fixed_gate_IO_only",a.gate)
    for name in ("repo","gate","physical_report","origin_inverse","builder","runtime",
                 "old_new_owner_relation","new_owner","model","original_model","derivation","output"):
        setattr(a,name,G.absolute(getattr(a,name)))
    need(all(a.output!=x and x not in a.output.parents for x in (a.repo,a.runtime.parent,a.new_owner.parent)),
         "new owned model result outside original source")
    a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.current4483.original-Owner-cut-model-bridge.v1",
       status="RUNNING",head=a.head,model_invocation_in_same_process=True,
       limits=dict(CPU_seconds=90,wall_seconds=120,address_space_bytes=2147483648,
                   aggregate_memory_max_bytes=2147483648),
       SOURCE_executed=False,native_executed=False,Torch_executed=False,Core_models_started=False,
       Core_gate_grant_issued=False,full_SOURCE_admission=None,original32_admission=None,
       Owner_semantic_union_admission=None,full_pytorch_rewrite_complete=False)
    stdout=io.StringIO();stderr=io.StringIO();code=1
    try:
        report["controller"]={**pin(G.whole(Path(__file__).absolute())),
                              "path":str(Path(__file__).absolute())}
        G.whole(a.gate,GATE)
        G.same_head(a.repo,a.head)
        report["initial_cgroup"]=G.cgroup()
        physical_raw=G.whole(a.physical_report,dict(bytes=a.physical_report_bytes,
                                                  sha256=a.physical_report_sha256))
        physical=G.document(physical_raw)
        need(physical["status"]=="PASS_CURRENT64_ORIGINAL_SSA_DECLARATIONS_CFG_AND_SOURCE_UNION"
             and physical["head"]==a.head and physical["SOURCE_executed"] is False
             and physical["Core_gate_grant_issued"] is False
             and physical["Owner_semantic_union_admission"] is None
             and physical["all113_active_input_entities_unchanged"] is True
             and physical["all4483_aggregate_and4513_physical_functions_checked"] is True
             and physical["all_original14_limits_unchanged"] is True
             and physical["all_original_guard_source_bytes_unchanged"] is True,
             "actual complete original current64 source predicates and honest authority boundary")
        need(physical["controller"]["path"]==str(a.gate)
             and {k:physical["controller"][k]for k in GATE}==GATE
             and physical["actual_guard_statuses"]==dict(SSA="PASS_ORIGINAL_NATIVE_SSA_CAPACITY",
                declarations="PASS_COMPLETE_DECLARATION_UNIQUENESS",CFG="PASS_ALL_NATIVE_CFG_REACHABILITY"),
             "entire actual known gate controller and all three successful original predicates")
        prior=physical["complete_observed_inputs"]
        need(len({r["path"]for r in prior})==len(prior),"all unique original gate readbacks")
        for row in prior:
            G.whole(Path(row["path"]),row)
            need(G.WATCH[row["path"]]["entity"]==row["entity"],"same actual current64 prerequisite entity")
        prior_paths={r["path"]for r in prior}
        for path in (a.gate,a.runtime,a.new_owner,a.builder,a.origin_inverse):
            need(str(path) in prior_paths,"fixed actual component input role "+str(path))
        need(physical["initial_cgroup"]["path"]==physical["final_cgroup"]["path"]
             and physical["initial_cgroup"]["memory_max_bytes"]==
                 physical["final_cgroup"]["memory_max_bytes"]==2147483648
             and 0<=physical["total_CPU_seconds"]<=180 and 0<=physical["elapsed_ns"]<420000000000,
             "actual original source component resource facts")
        outputs={}
        for key in ("builder_full_inverses","owner_complete_source_relation","complete_source_body_union",
                    "original_SSA","original_declarations","original_CFG","original_negative_controls",
                    "full_SSA_overflow_control"):
            row=physical[key];raw=G.whole(Path(row["path"]),row)
            need(G.WATCH[row["path"]]["entity"]==row["entity"],"entire actual original guard output entity")
            outputs[key]=dict(path=row["path"],**pin(raw))
            del raw
        runtime=G.whole(a.runtime,G.RUNTIME)
        new_owner=G.whole(a.new_owner,G.NEW_OWNER)
        owner_relation_raw=G.whole(a.old_new_owner_relation,RELATION)
        owner_relation=G.document(owner_relation_raw)
        old_owner=owner_relation["before"]["whole_utf8"].encode()
        need(pin(old_owner)==G.OLD_OWNER and owner_relation["after"]["whole_utf8"].encode()==new_owner,
             "fixed complete actual canonical/current Owner relation")
        old_copy=a.output/"CANONICAL_OWNER_CONTROLLED_COPY.hepta"
        with old_copy.open("xb")as f:f.write(old_owner);f.flush();os.fsync(f.fileno())
        need(G.whole(old_copy,G.OLD_OWNER)==old_owner,"new controlled complete original-byte copy")
        report["new_canonical_owner_copy"]=dict(path=str(old_copy),**pin(old_owner),
            original_historical_entity_claimed=False,source=RELATION,
            current_entity=G.WATCH[str(old_copy)]["entity"])
        builder_raw=G.whole(a.builder,G.CONTROL_PINS["ACTIVE_BUILDER.py"])
        B=G.module(builder_raw,"_Owner_current_original_builder",a.builder)
        need(B.LIMITS==G.LIMITS,"all fourteen original source limits")
        model_raw=G.whole(a.model,MODEL)
        original_model=G.whole(a.original_model)
        derivation=G.document(G.whole(a.derivation,DERIVATION))
        report["complete_model_derivation"]=source_model_derivation(G,original_model,model_raw,derivation)
        helper_path=a.model.with_name("VERIFY_QUERY_JOURNAL_WRITESET.py")
        helper_raw=G.whole(helper_path,PARSER)
        M=G.module(helper_raw,"_fixed_original_Owner_model_parser",helper_path)
        current_bodies,old_owner_bodies,parser_binding=complete_parser_binding(B,M,runtime,old_owner,new_owner)
        report["complete_current_parser_binding"]=parser_binding
        inverses=G.document(G.whole(a.origin_inverse))
        canonical_runtime=reconstruct_original(G,runtime,inverses)
        original_bodies=B.parse_source(canonical_runtime)["definitions"]
        need(len(original_bodies)==4470,"all4470 recovered original core bodies")
        original_bodies.update(old_owner_bodies)
        del canonical_runtime,old_owner_bodies,inverses
        gc.collect()
        model_module=G.module(model_raw,"_unchanged_owner_model_current4483",a.model)
        argv=[str(a.model),"--runtime",str(a.runtime),"--old-owner",str(old_copy),
              "--new-owner",str(a.new_owner),"--output",str(a.output/"model")]
        report["model_argv"]=argv
        saved_argv=sys.argv
        try:
            sys.argv=argv
            with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
                model_module.main()
        finally:
            sys.argv=saved_argv
        model_report_raw=G.whole(a.output/"model/REPORT.json")
        result=G.document(model_report_raw)
        need(result["status"]=="PASS_EXPLICIT_SOURCE_AND_CUT_MODELS"
             and result["entry_cases"]==52 and result["whole_wrapper_cases"]==48
             and result["adversarial_scratch_cases"]==4
             and result["header_admitted_edge_cases"]==7
             and result["truncated_prefixes"]==96 and result["actual_mutants_rejected"]==2
             and result["native_execution"] is None and result["original3043_qualification"] is None,
             "all unchanged original Owner model cases and scope")
        packed=G.whole(a.output/"model/COMPLETE_PROOF.json.zlib",result["proof"]["compressed"])
        d=zlib.decompressobj();decoded=d.decompress(packed,134217729)
        need(len(decoded)<=134217728 and d.eof and not d.unused_data and not d.unconsumed_tail,
             "bounded single complete model stream before flush")
        tail=d.flush();need(not tail,"no decoder tail after complete EOF")
        need(pin(decoded)==result["proof"]["decoded"],"strict complete original model proof inverse")
        proof=G.document(decoded)
        need(proof["inputs"]==dict(runtime=G.RUNTIME,old=G.OLD_OWNER,new=G.NEW_OWNER)
             and proof["modeled_word_primitives"]==list(WORDS)
             and proof["explicit_query_root_cuts"]==list(ROOT_CUTS)
             and proof["native_qualification"] is None,"all explicit primitive and Query-root cuts retained")
        need(len(proof["entry_cases"])==52 and len(proof["header_cases"])==7
             and proof["truncated_prefixes"]==list(range(96))
             and len(proof["mutants"])==2 and all(r["detected"] is True for r in proof["mutants"]),
             "whole proof carries all original positive and refusal populations")
        need(proof["maximum"]["descriptor_words"]==65535 and proof["maximum"]["pages"]==256
             and proof["maximum"]["journal_bytes"]==529472
             and proof["maximum"]["all_three_buffers_restore_exactly"] is True,
             "entire original maximum-alias restoration case")
        reported=proof["complete_executed_body_pins"]
        rows=[]
        for name,row in sorted(reported.items()):
            need(name in current_bodies and pin(current_bodies[name])==row,"every recorded actual model body belongs to current source")
            before=original_bodies.get(name)
            is_cut=name in WORDS or name in ROOT_CUTS
            rows.append(dict(function=name,current=dict(**row,whole_utf8=current_bodies[name].decode()),
                canonical=None if before is None else dict(**pin(before),whole_utf8=before.decode()),
                same_complete_body=before==current_bodies[name],
                original_field_called_complete_executed_body_pins=True,
                actual_HIA_body_interpreted_in_normal_fixtures=not is_cut,
                model_cut=("word_primitive"if name in WORDS else"Query_root")if is_cut else None))
        body_map=dict(schema="heptatorch.current4483.Owner.complete-canonical-current-model-body-bindings.v1",
            all_recorded_body_rows=rows,recorded_body_count=len(rows),
            explicit_word_primitive_names=list(WORDS),explicit_query_root_names=list(ROOT_CUTS),
            entry_interpreted_in48_normal_fixtures_and_cut_in4_adversarial_fixtures=True,
            full_Owner_semantic_equivalence=None,Core_gate_grant_issued=False)
        report["complete_model_body_bindings"]=G.emit_json(a.output/"COMPLETE_MODEL_BODY_BINDINGS.json",body_map)
        union=G.document(G.whole(Path(outputs["complete_source_body_union"]["path"]),outputs["complete_source_body_union"]))
        frontier=complete_static_frontier(union,reported,current_bodies)
        report["complete_static_dependency_frontier"]=G.emit_json(a.output/"COMPLETE_STATIC_DEPENDENCY_FRONTIER.json",frontier)
        report["static_reachable_functions"]=frontier["static_reachable_functions"]
        report["finite_fixture_interpreted_functions"]=len(frontier["finite_fixture_interpreted_bodies"])
        report["explicit_cut_nodes"]=len(frontier["explicit_modeled_cuts"])
        report["static_bodies_outside_finite_fixture"]=len(frontier["static_reachable_bodies_outside_this_finite_fixture"])
        del union,frontier,body_map,rows,current_bodies,original_bodies,proof,decoded,packed
        gc.collect()
        for row in list(G.WATCH.values()):G.whole(Path(row["path"]),row)
        G.same_head(a.repo,a.head)
        final=G.cgroup()
        need(final["path"]==report["initial_cgroup"]["path"],"same actual2GiB Owner-model cgroup")
        own=resource.getrusage(resource.RUSAGE_SELF);children=resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu=own.ru_utime+own.ru_stime+children.ru_utime+children.ru_stime
        need(cpu<=90 and time.monotonic_ns()-started<120000000000,"original totalCPU90/wall120 model budget")
        report.update(status="PASS_ORIGINAL_OWNER_FINITE_MODELS_ON_CURRENT4483_WITH_COMPLETE_SOURCE_CUT_FRONTIER",
            actual_current64_report=dict(path=str(a.physical_report),**pin(physical_raw)),
            all_complete_original_guard_outputs=outputs,original_model_result=dict(path=str(a.output/"model/REPORT.json"),**pin(model_report_raw)),
            complete_proof=result["proof"],original52_entry_cases_passed=True,original7_header_cases_passed=True,
            original96_truncations_and2_real_mutants_passed=True,
            same_actual_source_entities_before_and_after=True,whole_original_runtime_reconstructed=CANONICAL_RUNTIME,
            total_CPU_seconds=cpu,maximum_RSS_KiB=own.ru_maxrss,final_cgroup=final,
            remaining_full_SOURCE_obligations=["Compose independent actual proofs for all7 modeled word providers and4 Query root cuts.",
              "The finite52 comparison fixtures do not establish all arbitrary Owner inputs or all syntactically reachable branches.",
              "Bind original32/Core35/Query163/root12 and all original rejection controls to this exact current source union.",
              "Retain full original SOURCE one-time actual gate, total180/420/2GiB, permissions/same-UID bus/six observations/EOF/reaping."])
        code=0
    except BaseException as e:
        report.update(status="FAIL_CURRENT4483_ORIGINAL_OWNER_MODEL_BRIDGE",
                      error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    finally:
        out=stdout.getvalue().encode();err=stderr.getvalue().encode()
        with (a.output/"MODEL.stdout").open("xb")as f:f.write(out)
        with (a.output/"MODEL.stderr").open("xb")as f:f.write(err)
        need((a.output/"MODEL.stdout").read_bytes()==out and (a.output/"MODEL.stderr").read_bytes()==err,
             "complete same-process model stdout/stderr capture")
        report["model_stdout"]=pin(out);report["model_stderr"]=pin(err)
        report["elapsed_ns"]=time.monotonic_ns()-started
        report["complete_observed_inputs"]=list(G.WATCH.values())
        final_row=G.emit_json(a.output/"REPORT.json",report)
        signal.alarm(0)
        print(json.dumps(dict(status=report["status"],report={k:final_row[k]for k in ("bytes","sha256")},
            SOURCE_executed=False,Core_gate_grant_issued=False,full_SOURCE_admission=None),sort_keys=True))
    return code

if __name__=="__main__":
    raise SystemExit(main())
