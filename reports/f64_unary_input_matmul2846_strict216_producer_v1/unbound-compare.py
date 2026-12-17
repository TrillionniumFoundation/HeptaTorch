#!/usr/bin/env python3
"""Join all216 unary-input F64 matmul AD raw replays to original fixed Torch216, without processes."""
import sys
AUDIT={"process_attempts":0,"torch_import_attempts":0}
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
        AUDIT["process_attempts"]+=1
        raise RuntimeError("complete join launches no processes")
    if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
        AUDIT["torch_import_attempts"]+=1
        raise RuntimeError("complete join imports no Torch")
sys.addaudithook(audit)
import argparse,ast,base64,gzip,hashlib,json,stat,traceback
from pathlib import Path

def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link complete input "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole input")
    return b
def simple(v):return {k:v[k] for k in ("bytes","sha256")}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native-report","pure-report","build-directory","native-sources","reference","reference-relocations","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--variant",choices=("unaryinput2846",),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    cfg=json.loads('{"unaryinput2846":{"functions":2846,"source":"7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252","image":"c06f9f950bef9913295bb9e564fbfbc21fafe1a6743cadabacc7e5c774e58cf1","report":{"bytes":0,"sha256":"UNBOUND_SOURCE_ONLY"},"pure":{"bytes":0,"sha256":"UNBOUND_SOURCE_ONLY"}}}')[a.variant]
    relocation_raw=read(a.reference_relocations);relocations=json.loads(relocation_raw)
    need(isinstance(relocations,dict) and all(isinstance(k,str) and isinstance(v,str) for k,v in relocations.items()),"explicit full path relocation")
    report=dict(schema="heptatorch.f64unary-input2846-original216-fixed-Torch.complete-join.v1",status="FAIL",error=None,failures=[],inputs={},
        variant=a.variant,audit=AUDIT,processes_launched=False,Torch_imported=False,new_numerical_execution=False,
        original_raw_native_report_not_rewritten=True,current_private_environment_rechecked=False,
        reference_paths_relocated=True,relocation_uses={},full_pytorch_rewrite_complete=False)
    def bind(path,expected=None):
        original=str(path);path=relocations.get(original,original)
        if path!=original:report["relocation_uses"][original]=path
        b=read(path);q=pin(b)
        if expected is not None:
            need(q==simple(expected),"whole expected original "+str(path))
            if "mode" in expected:need(stat.S_IMODE(Path(path).lstat().st_mode)==expected["mode"],"whole expected original mode "+str(path))
        old=report["inputs"].setdefault(str(path),q);need(old==q,"complete bound input stable")
        return b
    try:
        bind(a.reference_relocations,pin(relocation_raw));bind(Path(__file__))
        native_raw=bind(a.native_report,cfg["report"]);n=json.loads(native_raw)
        need(n["status"]=="PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD" and n["cases"]==len(n["rows"])==n["full_scope_cases"]==216
             and n["failed"]==[] and n["frames"]==31976 and n["complete_Owner_endpoints"]==63952 and n["tail_clone_depth"]==2 and n["input_unary_DAGs"] is True
             and n["diagnostic_prefix"] is False and n["native_executed"] is True
             and n["actual_PyTorch_reference_executed"] is False,"whole completed native216 scope")
        need(n["source"]["sha256"]==cfg["source"] and n["native"]["sha256"]==cfg["image"],"same exact source and native image")
        index=json.loads(bind(Path(__file__).parent/"native-observer-index.json"))
        census={p.relative_to(a.native_sources).as_posix() for p in a.native_sources.rglob("*") if p.is_file()}
        need(census==set(index["files"]) and len(census)==21,"whole exact original unary-input native observer sources")
        need(set(n["sources"])=={str(a.native_sources/name) for name in census},"every original native source identity")
        for name,want in index["files"].items():
            need(simple(n["sources"][str(a.native_sources/name)])==simple(want),"same frozen native source")
            bind(a.native_sources/name,want)
        build_raw=bind(a.build_directory/"build.json",n["build"]);build=json.loads(build_raw)
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==cfg["functions"] and build["units_planned"]==55
             and not build["objects_reused"] and build["all_inputs_unchanged"] and build["source_sha256"]==cfg["source"]
             and build["native_sha256"]==cfg["image"],"whole actual cold source and image admission")
        bind(a.build_directory/"runtime.hepta",n["source"]);bind(a.build_directory/"heptatorch",n["native"])
        pure_raw=bind(a.pure_report,cfg["pure"]);pure=json.loads(pure_raw)
        need(pure["status"]=="PASS_ALL216_COMPLETE_F64_UNARY_INPUT_AD_RAW_NUMERICAL_METADATA_OWNER_REPLAY" and pure["cases"]==216
             and pure["frames"]==31976 and pure["Owner_endpoints"]==63952 and pure["physical_files"]==0
             and pure["logical_Owner_bytes"]==0 and pure["source"]==n["source"] and pure["native"]==n["native"]
             and pure["original_report"]==pin(native_raw) and pure["all_inputs_unchanged"] is True
             and pure["complete_original_case_reports_equal"] is True and pure["native_executed"] is False
             and pure["Torch_executed"] is False and pure["error"] is None
             and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),
             "same-image complete independent raw numerical and Owner replay")
        for path,want in pure["inputs"].items():bind(path,want)
        plan=json.loads(bind(a.native_report.parent/"literal-cases.json"))
        need(plan["full_scope"]==plan["selected_prefix"]==len(plan["cases"])==216,"entire original216 literal plan")
        suite_raw=bind(a.reference/"report.json",{'bytes': 0, 'sha256': 'UNBOUND_SOURCE_ONLY'})
        suite=json.loads(suite_raw)
        t_raw=bind(a.reference/"actual-provenance/matmul-report.json",suite["actual_matmul_report"]);t=json.loads(t_raw)
        prov_raw=bind(a.reference/"actual-provenance/report.json",suite["actual_eleven_report"]);prov=json.loads(prov_raw)
        receipt_raw=bind(a.reference/"process/runner.json");receipt=json.loads(receipt_raw)
        need(receipt==suite["process"] and receipt["exit_code"]==0 and receipt["started"] is True and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"]
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True,"complete original actual child success")
        for channel in ("stdout","stderr"):
            bind(a.reference/("process/runner."+channel),dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
        need(receipt["stderr_bytes"]==0,"empty actual child stderr")
        need(suite["status"]=="PASS_COMPLETE_FIXED_TORCH216_AND_FULL_CUSTODY" and suite["entire_before_after_custody_equal"] is True
             and suite["lock_released_before_join"] is True and suite["all_inputs_unchanged"] is True
             and suite["private_files"]==17467 and suite["official_members"]==12567,"complete original custody suite")
        before=bind(suite["before"]["path"],suite["before"])
        after=bind(suite["after"]["path"],suite["after"])
        need(before==after,"every original private and official member record before/after equal")
        custody=json.loads(before)
        need(custody["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX"
             and custody["files"]==len(custody["whole_private_installation"])==17467
             and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567
             and custody["logical_bytes"]==1143467578 and custody["original_file_modes_and_all_single_links_checked"] is True
             and custody["all_complete_inputs_unchanged"] is True and custody["processes_started"]==0,
             "full original17467 and official12567 custody records")
        need(sum(v["bytes"] for v in custody["whole_private_installation"].values())==custody["logical_bytes"],"all original private logical bytes")
        for name,v in custody["whole_private_installation"].items():
            need(v["nlink"]==1 and v["path"]==custody["private_prefix"]+"/"+name and stat.S_ISREG(v["identity"][3])
                 and stat.S_IMODE(v["identity"][3])==v["mode"],"all original ordinary single-link file identities and modes")
        for name,v in custody["whole_official_member_comparisons"].items():
            original=custody["whole_private_installation"]["lib/python3.12/site-packages/"+name]
            need(simple(original)==simple(v) and original["mode"]==v["installed_original_CI_mode"],"every official member and original installation record")
        del before,after
        for path,want in suite["inputs"].items():bind(path,want)
        for path,want in suite["fixed_sources"].items():bind(path,want)
        need(prov["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES"
             and len(prov["oracle_provenance"]["checks"])==11 and all(v is True for v in prov["oracle_provenance"]["checks"].values())
             and prov["actual_process"]["pid"]==receipt["pid"] and prov["actual_process"]["argv"]==receipt["argv"]
             and prov["actual_process"]["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0)
             and prov["audit"]==dict(process_attempts=0),"same child all11 actual provenance")
        need(t["status"]=="OBSERVED_ALL216_ACTUAL_FIXED_TORCH_MATMUL" and t["cases"]==len(t["rows"])==216
             and t["actual_process"]["pid"]==receipt["pid"] and t["actual_process"]["argv"]==receipt["argv"]
             and t["original_eleven_report"]==pin(prov_raw) and t["source_manifest"]==suite["source_manifest"]
             and t["rng_unchanged"] is True and t["rng_before_hex"]==t["rng_after_hex"] and t["all_inputs_unchanged"] is True
             and t["audit"]==t["original_audit"]==dict(process_attempts=0),"whole same-input actual reference")
        need(set(relocations)==set(suite["inputs"])|set(suite["fixed_sources"])|{suite["before"]["path"],suite["after"]["path"]},"exact original reference relocation census")
        intent=json.loads(bind(a.reference/"process/request-intent.json"))
        need(intent==suite["request_intent"] and intent["argv"]==receipt["argv"] and intent["timeout_seconds"]==receipt["timeout_seconds"],"complete original request and argv")
        need(prov["actual_process"]["cwd"]==t["actual_process"]["cwd"]==intent["cwd"],"original actual cwd unchanged")
        reference_source='/UNBOUND_SOURCE_ONLY/'
        reference_plan=json.loads(bind(reference_source+"cases.json"))
        source_index=json.loads(bind(reference_source+"source-index.json",suite["source_manifest"]))
        need(set(t["inputs"])=={reference_source+x for x in source_index["files"]}|{reference_source+"source-index.json"}
             and len(t["inputs"])==22,"entire original reference twenty-two-source census")
        for path,want in t["inputs"].items():bind(path,want)
        for name,want in source_index["files"].items():bind(reference_source+name,want)
        need(reference_plan["cases"]==plan["cases"] and [r["spec"] for r in t["rows"]]==plan["cases"]
             and len({x["name"] for x in t["rows"]})==216,"all original216 literal specs and order exactly equal")
        need(suite["error"] is None and suite["cases"]==216 and suite["native_supported_forward_domain_cases"]==216
             and suite["actual_Torch_shape_or_dtype_exceptions"]==suite["native_declared_unsupported_gradient_cases"]==0
             and t["error"] is None and t["observed_successes"]==216 and t["observed_exceptions"]==0
             and t["actual_process"]["flags"]==prov["actual_process"]["flags"]
             and t["actual_process"]["entry_argv"]==receipt["argv"][2:]
             and t["actual_cpu_capability"]==prov["actual_cpu_capability"]=="AVX2"
             and t["torch_threads"]==prov["torch_threads"]==1,"original complete actual216 and real process flags")
        fixedpins_path=next(k for k in suite["fixed_sources"] if k.endswith("/pins.json"))
        fixedpins=json.loads(bind(fixedpins_path,suite["fixed_sources"][fixedpins_path]))
        environment_path=prov["environment_path"];environment_raw=bind(environment_path,prov["environment"])
        environment=json.loads(environment_raw)
        need(pin(environment_raw)==suite["environment"] and custody["config_sha256"]==pin(environment_raw)["sha256"]
             and custody["config_path"]==environment_path
             and environment["private_prefix"]==custody["private_prefix"]==prov["actual_sys_prefix"]
             and environment["reference_repository"]==custody["reference_repository"]==intent["cwd"]
             and receipt["argv"][0]==environment["private_prefix"]+"/bin/python3.12",
             "same frozen actual environment, Python and source cwd")
        reference_repository=environment["reference_repository"]
        for path,want in prov["inputs"].items():
            if path in suite["inputs"] or path in suite["fixed_sources"]:
                bind(path,want)
            else:
                if path.startswith(environment["private_prefix"]+"/"):
                    original=custody["whole_private_installation"][path[len(environment["private_prefix"])+1:]]
                else:original=custody["whole_source_inputs"][path]
                need(simple(original)==simple(want) and original["mode"]==want["mode"] and original["nlink"]==want["nlink"]==1,
                     "actual provenance source/Python exactly bound by complete original custody")
        need(simple(prov["actual_process"]["python"])==simple(fixedpins["python"])
             and simple(prov["actual_process"]["python"])==simple(custody["whole_private_installation"]["bin/python3.12"]),
             "recorded actual complete Python executable")
        for name,want in fixedpins["reference_sources"].items():
            bind(Path(__file__).parent/"original-oracle"/name,want)
            need(simple(prov["inputs"][reference_repository+"/"+name])==simple(want),"exact original oracle source in actual process")
        oracle_raw=bind(Path(__file__).parent/"original-oracle/tests/pytorch_oracle.py")
        lock_raw=bind(Path(__file__).parent/"original-oracle/compatibility/pytorch-oracle-lock.json")
        lock=json.loads(lock_raw);inventory=json.loads(bind(Path(__file__).parent/"original-oracle/compatibility/upstream-lock.json"))
        provenance=prov["oracle_provenance"];upstream="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
        need(lock["format"]=="heptatorch.pytorch-oracle-lock.v1" and lock["inventory_commit"]==inventory["commit"]==upstream
             and lock["inventory_tag"]=="v2.15.0" and lock["release_source_equivalence"]["inventory_commit"]==upstream
             and lock["release_source_equivalence"]["wheel_build_commit"]==lock["oracle"]["git_commit"],
             "unchanged original lock and inventory/build binding")
        need(provenance["expected"]==lock["oracle"] and provenance["release_source_equivalence"]==lock["release_source_equivalence"]
             and provenance["lock_sha256"]==pin(lock_raw)["sha256"] and provenance["lock_path"]==reference_repository+"/compatibility/pytorch-oracle-lock.json"
             and provenance["metadata_error"] is None,"whole original expected oracle and lock")
        original=oracle_raw.decode("utf-8");begin=original.index("DIRECT = OBSERVED.get(");end=original.index("PROVENANCE = ",begin)
        original_checks=original[begin:end]
        tree=ast.parse(original_checks)
        need([x.targets[0].id for x in tree.body]==["DIRECT","DOWNLOAD","CHECKS"]
             and all(isinstance(x,ast.Assign) for x in tree.body),"exact original three-assignment eleven-predicate block")
        context=dict(OBSERVED=provenance["observed"],EXPECTED=lock["oracle"])
        exec(compile(original_checks,"unchanged-original-eleven-checks","exec"),context,context)
        need(context["CHECKS"]==provenance["checks"] and len(context["CHECKS"])==11
             and all(v is True for v in context["CHECKS"].values()),"independent evaluation of all eleven unchanged original predicates")
        fields=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
                "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
        rows=[];field_count=snapshot_count=absent_count=backwards=forward_values=0
        for index,(spec,nr,tr) in enumerate(zip(plan["cases"],n["rows"],t["rows"],strict=True)):
            need(nr["spec"]==tr["spec"]==spec and nr["name"]==tr["name"]==spec["name"] and tr["index"]==index,
                 "every original unary-input AD216 input, role and exact ordering")
            need(nr["status"]=="PASS_ACTUAL_NATIVE_EXACT_DYADIC_F64_UNARY_INPUT_MATMUL_AD" and nr["error"] is None
                 and nr["native_exit_code"]==0 and tr["actual_pid"]==receipt["pid"] and tr["exception"] is None
                 and tr["result"]==tr["output_before_retain"],"each native and actual Torch completion")
            need(len(nr["before"])==len(tr["before"])==2 and len(nr["cycles"])==len(tr["cycles"])==3,
                 "two complete inputs and all three backward cycles")
            comparisons=[]
            def compare_snapshot(role,left,right):
                nonlocal field_count,snapshot_count
                need(set(fields)<=set(left) and set(right)==set(fields),"all14 complete actual tensor fields")
                different=[]
                for field in fields:
                    field_count+=1
                    if left[field]!=right[field]:
                        item=dict(name=spec["name"],role=role,field=field,native=left[field],reference=right[field])
                        report["failures"].append(item);different.append(field)
                snapshot_count+=1
                comparisons.append(dict(role=role,fields=list(fields),all_equal=not different))
            for i in range(2):compare_snapshot("before/"+str(i),nr["before"][i],tr["before"][i])
            need(spec["input_clone_depth"]==2 and spec["clone_fork"] in ("none","leaf","clone") and spec["input_unary"] in (12,13,14,15),"exact original four-operation unary-input scope")
            if spec["shared"] and spec["clone_fork"]=="none":expected_input_names=["input_shared_0","input_shared_1"]
            elif spec["shared"] and spec["clone_fork"]=="clone":expected_input_names=["input_shared_0","input_a_0","input_b_0"]
            else:expected_input_names=["input_a_0","input_a_1","input_b_0","input_b_1"]
            need(len(nr["input_nodes"])==len(tr["input_nodes"])==len(expected_input_names),"complete original unary-input node census")
            for name,nc,tc in zip(expected_input_names,nr["input_nodes"],tr["input_nodes"],strict=True):
                need(set(nc)==set(tc)=={"name","snapshot"} and nc["name"]==tc["name"]==name,"each exact unary-input node role and ordering")
                compare_snapshot("input_nodes/"+name,nc["snapshot"],tc["snapshot"])
            need(spec["tail_clones"]==n["tail_clone_depth"]==2 and len(nr["tail_outputs"])==len(tr["tail_outputs"])==2,
                 "complete exact two-clone normal tail")
            compare_snapshot("matmul_before_tail",nr["matmul_before_tail"],tr["matmul_before_tail"])
            for i in range(2):compare_snapshot("tail_outputs/"+str(i),nr["tail_outputs"][i],tr["tail_outputs"][i])
            for role in ("output_before_retain","output_after_retain"):compare_snapshot(role,nr[role],tr[role])
            for cycle,(ng,tg) in enumerate(zip(nr["cycles"],tr["cycles"],strict=True)):
                backwards+=1
                need(len(ng)==len(tg),"complete backward target census")
                for nv,tv in zip(ng,tg,strict=True):
                    need(nv["name"]==tv["name"],"exact backward target order")
                    if "absent" in tv:
                        need(tv==dict(name=tv["name"],absent=True) and nv==tv,"exact non-required gradient absence")
                        absent_count+=1
                    else:
                        need(set(tv)=={"name","gradient"} and set(nv)=={"name","gradient","token"} and nv["token"]!=0,
                             "complete actual and native gradient bindings")
                        compare_snapshot("cycles/"+str(cycle)+"/"+nv["name"],nv["gradient"],tv["gradient"])
            need(tr["freed_backward_exception"] is not None and tr["freed_backward_exception"]["type"]=="RuntimeError"
                 and isinstance(tr["freed_backward_exception"]["message"],str) and tr["freed_backward_exception"]["message"],
                 "actual graph-freed refusal; unchanged native full replay separately checks atomic status5")
            need(nr["complete_Owner_endpoints"]==2*nr["frames"],"all native frames have both whole Owner endpoints")
            forward_values+=nr["output_before_retain"]["numel"]
            rows.append(dict(name=spec["name"],native_pid=nr["actual_pid"],Torch_pid=tr["actual_pid"],comparisons=comparisons,
                complete_backward_cycles=3,actual_freed_graph_refusal=tr["freed_backward_exception"],
                original_native_freed_graph_status5_replayed=True))
        need(field_count==78120 and snapshot_count==5580 and backwards==648 and forward_values==1116,"all78120 fields in5580 tensor snapshots,648 backward cycles,and1116 forward values")
        report.update(rows=rows,cases=216,compared_fields=field_count,tensor_snapshots=snapshot_count,backward_cycles=backwards,
            absent_gradient_observations=absent_count,forward_values=forward_values,actual_reference=pin(t_raw),
            original_provenance=pin(prov_raw),original_native=pin(native_raw),source=n["source"],native=n["native"],
            whole_report_native_frames=31976,whole_report_Owner_endpoints=63952,independent_pure_report=pin(pure_raw),
            all11_original_predicates=True,all11_original_predicates_independently_recomputed=True,
            original11_expression=pin(original_checks.encode("utf-8")),entire_before_after_custody_equal=True,
            complete_original_private_records=17467,complete_original_official_records=12567,
            all_native_pure_input_files_reread=True,observed_signed_zero_exact=True,observed_gradient_versions_exact=True,
            held_gradient_cleanup_and_atomic_refusal_replayed_by_unchanged_native_observer=True,
            actual_private_executable_currently_reexecuted_or_rehashed=False)
        need(not report["failures"],"all supported logical, physical and metadata comparisons")
        for path,want in report["inputs"].items():need(pin(read(path))==want,"every complete input unchanged at end")
        need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),"zero process/Torch in complete join")
        report["status"]="PASS_ALL216_F64_UNARY_INPUT78120_EXACT_FIELDS_FULL_OWNER_REPLAY_AND_ORIGINAL_FIXED_TORCH"
    except BaseException:report["error"]=traceback.format_exc()
    report["audit"]=dict(AUDIT)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","compared_fields","tensor_snapshots","backward_cycles","forward_values","audit","failures","error")}),flush=True)
    return int(report["status"]!="PASS_ALL216_F64_UNARY_INPUT78120_EXACT_FIELDS_FULL_OWNER_REPLAY_AND_ORIGINAL_FIXED_TORCH")
if __name__=="__main__":raise SystemExit(main())
