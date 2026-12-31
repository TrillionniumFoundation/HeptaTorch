#!/usr/bin/env python3
"""A new finite Owner model component; no historical bridge or SOURCE admission."""
import argparse,contextlib,gc,hashlib,io,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
CONTROLS={
  "CHECK_CURRENT64_ORIGINAL_SOURCE_GATES.v3.py": {
    "bytes": 48582,
    "sha256": "cf23441e0aa4ded43ea7093165988fc37cb432190d38ec4bc4b53e6f517951f4",
    "git_blob_sha": "6b6b27cae814524d9ae1a6306364d39ecc55a92f"
  },
  "RUN_CURRENT4483_ORIGINAL_OWNER_MODEL_BRIDGE.v2.py": {
    "bytes": 26152,
    "sha256": "7d8895116c3efd3ad433e72d04a2a3c04892fbed6ff928b91a0baf535931f729",
    "git_blob_sha": "1c85b40ba835899f5f024ddc803ca5575352278b"
  },
  "CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py": {
    "bytes": 16195,
    "sha256": "bffdf1b35005ba5ba3700384f5338da6983a166a2e9c3cf226061dbbc30e317c",
    "git_blob_sha": "8b2e4546efdf2e35bb7c1683973cb55493a34b1b"
  },
  "ORIGINAL_QUERY_JOURNAL_BULK_IO.py": {
    "bytes": 16196,
    "sha256": "cd2d4ec0d7a99a6592d70e2fbc9a75565fa58624e8bf1fd76f02177925261b0f",
    "git_blob_sha": "0262b2bef57303ad656412ddc00413683753168b"
  },
  "VERIFY_QUERY_JOURNAL_WRITESET.py": {
    "bytes": 17779,
    "sha256": "415be9332c611e32b6580c03dfad05c0c5be592b37f635939174bc40488a6569",
    "git_blob_sha": "ed2abac76f6d00aa3b990126db14300d5d867f38"
  },
  "OWNER_FULL_RELATION.json": {
    "bytes": 109754,
    "sha256": "2e55e3839201fa3a673ac8e9eed9abd047e558e2a3f54f1acb228f9312367b5b",
    "git_blob_sha": "9c5ac940f99ec3aec61347bad12de83c825b9554"
  },
  "COMPLETE_CURRENT4483_OWNER_MODEL_DERIVATION.json": {
    "bytes": 35030,
    "sha256": "b4a03497ccefc1b37d7b3c02d1c0d4da94fe1d9c8b23924974e3df1e49bedb9a",
    "git_blob_sha": "aab179d61c89d8a6465e0267c4a19ae4d37c27e3"
  },
  "ACTIVE_BUILDER.py": {
    "bytes": 18797,
    "sha256": "e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c",
    "git_blob_sha": "bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"
  }
}
RUNTIME={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
OLD={"bytes":20509,"sha256":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"}
NEW={"bytes":47552,"sha256":"fa5a4ec0f4f5912ed5957544bc0ca0e3a4c2761458a5fce9ef0f61253327e3cb"}
WORDS=("getw","getr","putw","so_uget","so_uput","object_address","dptr")
ROOT_CUTS=("native_f32_graph_external_owner_r46_v1","rankn_previous_public_node","native_half_complex_owned_graph_type_admit_r47_v1","to_view_base_node")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def git_id(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def absolute(p):
    p=Path(p);need(p.is_absolute() and str(p)==os.path.normpath(str(p)),"normalized absolute path");return p
def first_read(path,want):
    path=absolute(path);handles=[];fd=None
    try:
        parent=os.open(path.anchor,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);handles.append(parent)
        for name in path.parts[1:-1]:
            parent=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);handles.append(parent)
        fd=os.open(path.name,os.O_RDONLY|os.O_NONBLOCK|os.O_NOFOLLOW,dir_fd=parent)
        before=os.fstat(fd);need(stat.S_ISREG(before.st_mode),"regular bootstrap control");pieces=[]
        while True:
            b=os.read(fd,65536)
            if not b:break
            pieces.append(b)
        raw=b"".join(pieces);after=os.fstat(fd)
        need(version(before)==version(after)==version(os.stat(path.name,dir_fd=parent,follow_symlinks=False)) and len(raw)==before.st_size,"bootstrap complete EOF/entity")
        need(pin(raw)=={k:want[k]for k in ("bytes","sha256")}and git_id(raw)==want["git_blob_sha"],"entire fixed bootstrap")
        return raw
    finally:
        if fd is not None:os.close(fd)
        for f in reversed(handles):os.close(f)
def load(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m
def timeout(signum,frame):raise TimeoutError("finite model wall limit 120 seconds")
def copy_exact(G,path,raw,want):
    with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(G.whole(path,want)==raw,"complete controlled copy readback");return dict(G.WATCH[str(path)])
def main():
    start=time.monotonic();resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
    signal.signal(signal.SIGALRM,timeout);signal.alarm(120);sys.dont_write_bytecode=True
    p=argparse.ArgumentParser();p.add_argument("--runtime",type=Path,required=True);p.add_argument("--controls",type=Path,required=True);p.add_argument("--output",type=Path,required=True);q=p.parse_args()
    q.runtime=absolute(q.runtime);q.controls=absolute(q.controls);q.output=absolute(q.output)
    need(not q.output.exists(),"new independent component output");q.output.mkdir(mode=0o700)
    outputs={};completed=False;G=None
    try:
        gate_name="CHECK_CURRENT64_ORIGINAL_SOURCE_GATES.v3.py"
        G=load(first_read(q.controls/gate_name,CONTROLS[gate_name]),"finite_current_source_helpers",q.controls/gate_name)
        controls={n:G.whole(q.controls/n,w)for n,w in CONTROLS.items()}
        controller=G.whole(Path(__file__).absolute())
        need(set(p.name for p in q.controls.iterdir())==set(CONTROLS),"exact eight fixed controls")
        bridge=load(controls["RUN_CURRENT4483_ORIGINAL_OWNER_MODEL_BRIDGE.v2.py"],"finite_owner_pure_helpers",q.controls/"RUN_CURRENT4483_ORIGINAL_OWNER_MODEL_BRIDGE.v2.py")
        B=load(controls["ACTIVE_BUILDER.py"],"finite_current_builder_parser",q.controls/"ACTIVE_BUILDER.py")
        M=load(controls["VERIFY_QUERY_JOURNAL_WRITESET.py"],"finite_original_model_parser",q.controls/"VERIFY_QUERY_JOURNAL_WRITESET.py")
        model=load(controls["CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py"],"finite_original_current_model",q.controls/"CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py")
        derived=bridge.source_model_derivation(G,controls["ORIGINAL_QUERY_JOURNAL_BULK_IO.py"],controls["CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py"],G.document(controls["COMPLETE_CURRENT4483_OWNER_MODEL_DERIVATION.json"]))
        runtime=G.whole(q.runtime,RUNTIME);relation=G.document(controls["OWNER_FULL_RELATION.json"])
        old=relation["before"]["whole_utf8"].encode();new=relation["after"]["whole_utf8"].encode()
        need(pin(old)==OLD and pin(new)==NEW and B.SUPPORT["owners"]==NEW["sha256"],"complete canonical/current Owner and builder")
        need(relation["source_only"]is True and relation["native_executed"]is False and relation["claims_no_semantic_equivalence_from_textual_comparison"]is True,"relation scope")
        inputs=q.output/"inputs";inputs.mkdir()
        copies={"old":copy_exact(G,inputs/"owners-canonical.hepta",old,OLD),"new":copy_exact(G,inputs/"owners-current.hepta",new,NEW)}
        current_bodies,old_bodies,parser_summary=bridge.complete_parser_binding(B,M,runtime,old,new)
        owner_names=set(B.parse_source(new,unit=True)["definitions"])
        source_rows=[{"function":n,"source":pin(b),"ordered_calls":[x.decode()for x in B.CALL.findall(b)],"scope":"current_Owner"if n in owner_names else"current_runtime"}for n,b in sorted(current_bodies.items())]
        need(len(source_rows)==4495 and len(owner_names)==12,"complete model body map")
        outputs["complete_source_binding"]=G.emit_json(q.output/"COMPLETE_MODEL_SOURCE_BINDING.json",{"schema":"heptatorch.current4483.finite-model.complete-source-parser-binding.v1","new_local_inputs":{"runtime":G.WATCH[str(q.runtime)],"canonical_Owner":copies["old"],"current_Owner":copies["new"]},"parser_summary":parser_summary,"full_model_derivation":derived,"all4495_bodies":source_rows,"original10_Owner_bodies":[{"function":n,"source":pin(b),"whole_utf8":b.decode()}for n,b in sorted(old_bodies.items())],"physical64_union_or_source_admission_proven":False})
        del source_rows,runtime;gc.collect()
        saved_argv=sys.argv;out=io.StringIO();err=io.StringIO()
        try:
            sys.argv=[str(q.controls/"CHECK_CURRENT4483_QUERY_JOURNAL_BULK.v1.py"),"--runtime",str(q.runtime),"--old-owner",str(inputs/"owners-canonical.hepta"),"--new-owner",str(inputs/"owners-current.hepta"),"--output",str(q.output/"model")]
            with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):model.main()
            completed=True
        finally:
            sys.argv=saved_argv
            for name,text in (("MODEL.stdout",out.getvalue()),("MODEL.stderr",err.getvalue())):
                raw=text.encode();outputs[name]=copy_exact(G,q.output/name,raw,pin(raw))
        mr_raw=G.whole(q.output/"model/REPORT.json");mr=G.document(mr_raw)
        need(err.getvalue()=="" and G.document(out.getvalue())==mr,"actual model stdout exactly joins whole report; stderr empty")
        packed=G.whole(q.output/"model/COMPLETE_PROOF.json.zlib",mr["proof"]["compressed"])
        d=zlib.decompressobj();decoded=d.decompress(packed,(128<<20)+1)
        need(len(decoded)<=128<<20 and d.eof and not d.unused_data and not d.unconsumed_tail,"complete original proof bounded EOF with no trailing stream")
        need(d.flush()==b"" and pin(decoded)==mr["proof"]["decoded"],"entire proof exact inverse")
        proof=G.document(decoded)
        need(mr["status"]=="PASS_EXPLICIT_SOURCE_AND_CUT_MODELS"and mr["header_admitted_edge_cases"]==7 and mr["entry_cases"]==52 and mr["whole_wrapper_cases"]==48 and mr["adversarial_scratch_cases"]==4 and mr["truncated_prefixes"]==96 and mr["actual_mutants_rejected"]==2,"all original model populations")
        need(proof["inputs"]=={"runtime":RUNTIME,"old":OLD,"new":NEW},"entire actual model source inputs")
        normal=[x for x in proof["entry_cases"]if x["kind"]=="complete-entry-with-explicit-root-cuts"]
        adversarial=[x for x in proof["entry_cases"]if x["kind"]=="adversarial-whole-entry-cut"]
        need(len(proof["entry_cases"])==52 and len(normal)==48 and len(adversarial)==4,"exact original case kinds")
        need({(x["action"],x["error"],x["family"],x["view"])for x in normal}=={(a,e,f,v)for a in (2,3)for e in (0,5,6,7)for f in (0,217,220)for v in (False,True)},"all48 original case tuples")
        need(all(x["all_three_buffers_equal"]is True for x in normal)and {x["error"]for x in adversarial}=={3,5,6,7}and all(x["complete_incoming_three_buffers_equal"]is True and x["original_entry_calls"]==1 and x["candidate_entry_calls"]==2 for x in adversarial),"whole-buffer equality and retry witnesses")
        headers=proof["header_cases"]
        need(len(headers)==7 and {x["name"]for x in headers}=={"ordinary","empty-first","partial-empty","duplicate-pages","max-all-empty","max-partial","max-duplicate-pages"}and all(x["header_accepted"]is True and x["early_entry_calls"]==0 and x["writes"]==0 and x["whole_three_buffers_unchanged"]is True for x in headers),"original complete header witnesses")
        need(proof["truncated_prefixes"]==list(range(96))and len(proof["mutants"])==2 and {x["name"]for x in proof["mutants"]}=={"omit-scratch","omit-reply"}and all(x["detected"]is True for x in proof["mutants"]),"all96 prefixes and both actual mutants")
        mx=proof["maximum"];need(mx["descriptor_words"]==65535 and mx["pages"]==256 and mx["journal_bytes"]==529472 and mx["all_three_buffers_restore_exactly"]is True and mx==mr["maximum"],"complete maximum restoration witness")
        need(tuple(proof["modeled_word_primitives"])==WORDS and tuple(proof["explicit_query_root_cuts"])==ROOT_CUTS and proof["native_qualification"]is None and mr["native_execution"]is None and mr["original3043_qualification"]is None,"original explicit cuts and qualification limits")
        rows=[]
        for name,want in sorted(proof["complete_executed_body_pins"].items()):
            need(name in current_bodies and pin(current_bodies[name])==want,"entire actual normal-entry body binding")
            cut=name in WORDS or name in ROOT_CUTS
            rows.append({"function":name,"source":want,"whole_utf8":current_bodies[name].decode(),"explicit_cut":cut,"cut_kind":"word_primitive"if name in WORDS else"Query_root"if name in ROOT_CUTS else None,"actual_body_interpreted_in_normal_finite_cases":not cut,"all_inputs_or_branches_proven":False})
        need(rows,"nonempty normal-entry body inventory")
        outputs["finite_body_scope"]=G.emit_json(q.output/"COMPLETE_FINITE_MODEL_BODY_SCOPE.json",{"schema":"heptatorch.current4483.finite-owner-normal-entry-body-scope.v1","inventory_scope":"Original allcalls inventory covers the48 normal entry cases only; not init/header/maximum/truncation trajectories.","complete_body_rows":rows,"modeled_word_primitives":list(WORDS),"explicit_query_root_cuts":list(ROOT_CUTS),"four_adversarial_cases_add_whole_entry_cut":True,"whole_Owner_semantic_equivalence":None,"full_SOURCE_admission":None,"Core_gate_grant_issued":False})
        outputs["original_model_report"]=dict(G.WATCH[str(q.output/"model/REPORT.json")])
        outputs["complete_original_model_proof"]=dict(G.WATCH[str(q.output/"model/COMPLETE_PROOF.json.zlib")])
        proof_pin=pin(decoded);del decoded,proof,rows,current_bodies,old_bodies;gc.collect()
        for path,before in list(G.WATCH.items()):G.whole(Path(path),before)
        need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2<<30,2<<30),"unchanged component resource limits")
        usage=resource.getrusage(resource.RUSAGE_SELF);elapsed=time.monotonic()-start;cpu=usage.ru_utime+usage.ru_stime
        need(elapsed<120 and cpu<90,"actual component wall and CPU bounds")
        report={"schema":"heptatorch.current4483.new-local-finite-owner-component.v1","status":"PASS_NEW_LOCAL_CURRENT4483_FINITE_OWNER_COMPONENT","controller":pin(controller),"elapsed_seconds":elapsed,"CPU_seconds":cpu,"max_RSS_KiB":usage.ru_maxrss,"limits":{"CPU_seconds":90,"wall_seconds":120,"address_space_bytes":2<<30,"actual_RLIMIT_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"actual_RLIMIT_AS":list(resource.getrlimit(resource.RLIMIT_AS))},"cgroup_mount_present":Path("/sys/fs/cgroup").exists(),"aggregate_cgroup_admission":False,"source_parser_binding":parser_summary,"original_model_derivation":derived,"original_model_report":mr,"complete_proof_inverse":proof_pin,"new_local_complete_inputs_and_outputs":list(G.WATCH.values()),"complete_outputs":outputs,"historical_current64_physical_identity_inherited":False,"missing_eight_historical_guard_outputs_used":False,"bridge_main_executed":False,"current64_guard_main_executed":False,"native_executed":False,"Torch_executed":False,"Core_models_started":False,"Core_gate_grant_issued":False,"full_SOURCE_admission":None,"whole_Owner_semantic_equivalence":None,"supervised65_gate_admission":False,"machine64_gate_admission":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
        rp=G.emit_json(q.output/"REPORT.json",report)
        need(time.monotonic()-start<120,"complete report within original wall bound");signal.alarm(0)
        print(json.dumps({"status":report["status"],"report":rp,"aggregate_cgroup_admission":False,"runtime_qualified":False},sort_keys=True))
        return 0
    except BaseException as exc:
        signal.alarm(0)
        failure={"schema":"heptatorch.current4483.new-local-finite-owner-component-failure.v1","status":"FAIL_NEW_LOCAL_CURRENT4483_FINITE_OWNER_COMPONENT","error":repr(exc),"traceback":traceback.format_exc(),"elapsed_seconds":time.monotonic()-start,"model_main_returned":completed,"complete_outputs_observed":outputs,"new_local_entities_observed":list(G.WATCH.values())if G is not None else[],"aggregate_cgroup_admission":False,"full_SOURCE_admission":None,"native_executed":False,"runtime_qualified":False}
        try:
            with(q.output/"FAILURE.json").open("x")as f:json.dump(failure,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n");f.flush();os.fsync(f.fileno())
        except BaseException:pass
        print(json.dumps({"status":failure["status"],"error":repr(exc)},sort_keys=True),file=sys.stderr);return 1
if __name__=="__main__":raise SystemExit(main())
