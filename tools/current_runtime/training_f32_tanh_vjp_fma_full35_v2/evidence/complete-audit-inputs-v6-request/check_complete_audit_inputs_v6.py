#!/usr/bin/env python3
"""Capture complete original800/audit bodies and compile the explicit preparation repair."""
import gzip,hashlib,json,os,re,shutil,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
OUT=Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v6")
ACTUAL=Path("/tmp/HeptaTorch-f32-tanh-vjp-fma-paired-v1/build/composed/aggregate.hepta")
CANONICAL=ROOT/"tools/current_runtime/source/runtime.hepta"
def need(value,message):
    if not value:raise ValueError("full original source repair: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None):
    need(path.is_absolute() and path.resolve(strict=True)==path and not path.is_symlink(),"real absolute input")
    a=path.stat();raw=path.read_bytes();z=path.stat()
    keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(a.st_nlink==1 and all(getattr(a,k)==getattr(z,k) for k in keys),"whole stable single-link file")
    if expected is not None:need((len(raw),sha(raw))==expected,"exact full bytes: "+str(path))
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),physical={k:getattr(z,k) for k in keys})
def functions(raw):
    rows=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    result={m[1].decode():m[0] for m in rows}
    need(len(result)==len(rows),"unique complete function names")
    return result
def record(raw):
    return dict(bytes=len(raw),sha256=sha(raw),body=raw.decode(),
                callees=sorted(set(x.decode() for x in re.findall(rb'call\([^\n]*\) \{"function":"([^"]+)"\}',raw))))
def main():
    started=time.monotonic();os.umask(0o022)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
         and sys.version_info[:2]==(3,12),"original isolated asserted CPython3.12")
    mem=[x.split() for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")]
    need(len(mem)==1 and mem[0][2]=="kB" and int(mem[0][1])*1024>=2<<30
         and shutil.disk_usage("/tmp").free>=2<<30,"complete original source reserves")
    prior_paths=(Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-source-v1"),
                 Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v1"))
    need(all(not p.exists() and not p.is_symlink() for p in prior_paths),
         "officially future-fenced old launch has no source/output effects before new identity")
    fence4909_raw,fence4909_input=read(HERE/"prior-4909-official-fence.json")
    fence4909=json.loads(fence4909_raw)
    need(fence4909["future_original_launch_fenced"] is True
         and fence4909["original_request_must_not_be_replayed"] is True
         and fence4909["historical_execution_outcome"]=="unknown"
         and fence4909["job_id"]=="1a2880b4676-774e-4909"
         and fence4909["request_digest"]=="94e1ae3955981bab21f410830002a011ea5561fca4f27258e7bb545f14f8e8c1",
         "exact official fence; original v5 history remains unknown")
    prior_v5_paths=(Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-source-v5"),
                    Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v5"))
    need(all(not p.exists() and not p.is_symlink() for p in prior_v5_paths),
         "v5 has no current source or output artifact before independent successor")
    matching_processes=[]
    for proc in Path("/proc").iterdir():
        if not proc.name.isdecimal() or int(proc.name)==os.getpid():continue
        try:cmdline=(proc/"cmdline").read_bytes()
        except (FileNotFoundError,ProcessLookupError):continue
        need(not any(str(p).encode() in cmdline for p in prior_v5_paths),
             "no active process mentions original v5 source/output")
    prior_v5_observation=dict(job_id=fence4909["job_id"],request_digest=fence4909["request_digest"],
        historical_execution_outcome="unknown",future_original_launch_fenced=True,
        source_and_output_absent=True,checked_paths=[str(p) for p in prior_v5_paths],
        current_proc_cmdline_matching_processes=matching_processes,own_pid_excluded=os.getpid(),
        business_effects_reverted=False,fence_input=fence4909_input)
    need(not OUT.exists(),"fresh evidence output");OUT.mkdir()
    report=dict(schema="heptatorch.fma3395.complete-original-and-audit-inputs.v1",status="RUNNING",
                native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False)
    inputs={};failed=False
    def bound(path,expected=None):
        raw,row=read(path,expected);inputs[str(path)]=row;return raw
    def save():(OUT/"report.json").write_bytes(enc(report))
    save()
    try:
        bound(HERE/"prior-4909-official-fence.json")
        report["prior_v5_unknown"]=prior_v5_observation
        v6_own=bound(Path(__file__).resolve())
        v6_inverse=json.loads(bound(HERE/"audit-v6-inverse.json"))
        v6_restored=v6_own
        for v6_edit in reversed(v6_inverse["edits"]):
            v6_before,v6_after=v6_edit["before"].encode(),v6_edit["after"].encode()
            need(v6_restored.count(v6_after)==v6_edit["count"],"v6 whole inverse anchor")
            v6_restored=v6_restored.replace(v6_after,v6_before,v6_edit["count"])
        v5_basis=bound(HERE/"basis-check_complete_audit_inputs_v5.py",
                      (14144,"bfa410a8161796f9993ff1783d737caff27fccfd63d870e9b5230fc76f66d64b"))
        need(v6_restored==v5_basis,"entire original v5 capture producer inverse")
        prior_fence_raw=bound(HERE/"prior-4811-official-fence.json")
        prior_fence=json.loads(prior_fence_raw)
        need(prior_fence["future_original_launch_fenced"] is True
             and prior_fence["original_request_must_not_be_replayed"] is True
             and prior_fence["historical_execution_outcome"]=="unknown"
             and prior_fence["job_id"]=="1a287ddc85f-774e-4811"
             and prior_fence["request_digest"]=="789831d9877e284833d663bc4439929e0c3eb5a3028984c7f0fd4b479868b1dd",
             "complete original official future-fence receipt, historical UNKNOWN preserved")
        report["prior_unknown"] = dict(job_id=prior_fence["job_id"],request_digest=prior_fence["request_digest"],
            historical_execution_outcome="unknown",future_original_launch_fenced=True,
            old_source_and_output_absent=True,old_paths=[str(p) for p in prior_paths],
            no_claim_of_reverted_business_effects=True)
        prior_failed_raw=bound(Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v2/report.json"),
            (4007,"dd6999ec2de6efa2a4e03eceaa18f20ae154ed1e1634b568a9dec0b69561a693"))
        prior_failed=json.loads(prior_failed_raw)
        need(prior_failed["status"]=="FAIL_COMPLETE_SOURCE_CAPTURE_RETAINED"
             and prior_failed["all_complete_inputs_unchanged"] is True,
             "complete actual prior overlap-assumption failure retained unchanged")
        report["prior_actual_failure"]=dict(job_id="1a287e5fa3d-774e-4849",
            path="/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v2/report.json",
            bytes=len(prior_failed_raw),sha256=sha(prior_failed_raw),old_failure_not_reclassified=True)
        prior_v3_raw=bound(Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v3/report.json"),
            (4859,"38ac43b55a295d097af3a7d7fefacec2b84d52a03d0b630ffa17f992a3e9fc4c"))
        need(json.loads(prior_v3_raw)["status"]=="FAIL_COMPLETE_SOURCE_CAPTURE_RETAINED",
             "the second actual diagnostic inventory-assumption failure is retained")
        report["prior_second_actual_failure"]=dict(job_id="1a287e8d24d-774e-4856",
            bytes=len(prior_v3_raw),sha256=sha(prior_v3_raw),old_failure_not_reclassified=True)
        own=bound(HERE/"basis-check_complete_audit_inputs_v5.py")
        derivation=json.loads(bound(HERE/"audit-v5-inverse.json"))
        restored=own
        for item in reversed(derivation["edits"]):
            before,after=item["before"].encode(),item["after"].encode()
            need(restored.count(after)==item["count"],"capture-only whole-source inverse anchor")
            restored=restored.replace(after,before,item["count"])
        basis=bound(HERE/"basis-failed48db-check.py",(11853,"737919ca9ac47a68434ceccdb13110f6e49fd3bb762eed7c9ac5570f6411691b"))
        need(restored==basis,"complete failed capture producer retained and exactly inverted")
        prior_v4=bound(Path("/tmp/HeptaTorch-fma3395-full35-complete-audit-inputs-v4/report.json"),
            (6460,"a2d727332f6c902216e0e2567f43d64f2c3338514c96f1f531d23bc90b3d935a"))
        need(json.loads(prior_v4)["status"]=="FAIL_COMPLETE_SOURCE_CAPTURE_RETAINED",
             "the actual shared-body assumption failure is retained unchanged")
        report["prior_third_actual_failure"]=dict(job_id="1a287f73720-774e-48db",
            bytes=len(prior_v4),sha256=sha(prior_v4),old_failure_not_reclassified=True)
        actual=bound(ACTUAL,(11117679,"b5a45c8d53ca2ea04921664b6dd9fc2b1338662ea25311f143753ee909f02dc9"))
        canonical=bound(CANONICAL)
        need(sha(canonical)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","entire original800")
        a,o=functions(actual),functions(canonical);need((len(a),len(o))==(3395,800),"whole populations")
        rng_path=ROOT/"tools/current_runtime/source/units/rng03.hepta"
        rng=bound(rng_path,(23515,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
        linked=functions(rng);need(len(linked)==18,"all original linked functions")
        shared=set(a)&set(linked)
        report["actual_linked_inventory"]=dict(complete_aggregate_functions=len(a),
            whole_linked_functions=sorted(linked),whole_shared_functions=sorted(shared),
            distinct_linked_functions=sorted(set(linked)-set(a)),
            inventory_derived_from_entire_fixed_source_bytes=True)
        same_shared=sorted(name for name in shared if a[name]==linked[name])
        different_shared=sorted(name for name in shared if a[name]!=linked[name])
        report["linked_source_relation"]=dict(whole_shared_functions=sorted(shared),
            distinct_linked_functions=sorted(set(linked)-set(a)),
            byte_exact_shared_functions=same_shared,different_shared_functions=different_shared,
            namespaces_kept_separate=True,no_link_resolution_equivalence_claimed=True)
        shared_variants={name:dict(aggregate=record(a[name]),linked=record(linked[name]),
                                   byte_identical=a[name]==linked[name]) for name in sorted(shared)}
        query_names=("rankn_clone_ad_command","ranknmmad3128_query_lookup","release_backward_saved_body")
        missing_query=[name for name in query_names if name not in a]
        query=enc(dict(source=inputs[str(ACTUAL)],bodies={name:record(a[name]) for name in query_names if name in a},
                       missing_requested_bodies=missing_query,
                       source_capture_only=True,native_qualification=False))
        (OUT/"requested-query-bodies.json").write_bytes(query)
        report["requested_query_bodies"]=dict(bytes=len(query),sha256=sha(query),names=list(query_names))
        roots=("dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","half_dtype_audit",
               "so_storage_live","typed_command","typed_fill","command_argument","scalar_previous_command_argument",
               "ranknmm_restore_v1_previous_argument","rankn_descriptor_valid","rankn_geometry_count",
               "rankn_views_geometry_valid","rankn_shape_base","rankn_stride_base")
        seen=set();todo=list(roots);linked_references=set();missing=set()
        while todo:
            name=todo.pop()
            if name in seen or name in linked_references or name in missing:continue
            if name in a:
                seen.add(name);todo.extend(record(a[name])["callees"])
            elif name in linked:
                linked_references.add(name)
            else:
                missing.add(name)
        report["capture_resolution"]=dict(aggregate_functions=len(seen),
            linked_references=sorted(linked_references),missing_names=sorted(missing),
            linked_whole_unit_captured_separately=True,
            no_overwrite_of_aggregate_same_name_bodies=True,
            no_semantic_equivalence_or_link_resolution_claimed=True)
        aliases={}
        for name in ("dtype_audit","f64_dtype_audit","scalar_previous_dtype_audit","half_dtype_audit",
                     "typed_command","typed_fill","command_argument","scalar_previous_command_argument"):
            if name not in a or name not in o:
                aliases[name]=dict(actual=record(a[name]) if name in a else None,
                    original=record(o[name]) if name in o else None,whole_header_only_aliases=[],
                    actual_present=name in a,original_present=name in o)
                continue
            old=o[name];same=[]
            for candidate,body in a.items():
                marker=("fn "+candidate+"(").encode();replacement=("fn "+name+"(").encode()
                need(body.startswith(marker),"whole actual declared header")
                if replacement+body[len(marker):]==old:same.append(candidate)
            aliases[name]=dict(actual=record(a[name]),original=record(old),whole_header_only_aliases=same)
        half_path=ROOT/"tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta"
        half=bound(half_path)
        draft=bound(HERE/"prepare_execution_generator_wheel_v1.py")
        inverse=json.loads(bound(HERE/"prepare_execution_generator_wheel_inverse_v1.json"))
        restored=draft
        for edit in reversed(inverse["edits"]):
            before,after=edit["before"].encode(),edit["after"].encode()
            need(restored.count(after)==edit["count"],"each exact full preparation inverse anchor")
            restored=restored.replace(after,before,edit["count"])
        need((len(restored),sha(restored))==(inverse["basis"]["bytes"],inverse["basis"]["sha256"]),"whole original preparation restored")
        compile(draft,str(HERE/"prepare_execution_generator_wheel_v1.py"),"exec",dont_inherit=True,optimize=0)
        complete=dict(schema="heptatorch.fma3395.complete-original800-audit-bodies.v1",
                      actual_source=inputs[str(ACTUAL)],canonical_source=inputs[str(CANONICAL)],
                      roots=list(roots),actual={n:record(a[n]) for n in sorted(seen) if n in a},
                      linked={n:record(linked[n]) for n in sorted(linked)},linked_source=inputs[str(rng_path)],
                      shared_variants=shared_variants,capture_resolution=report["capture_resolution"],
                      historical={n:record(o[n]) for n in sorted(o)},aliases=aliases,
                      original_half_audit_source=dict(**inputs[str(half_path)],content=half.decode()),
                      original_constructor_domain_still_required=True,native_qualification=False)
        raw=enc(complete);gz=gzip.compress(raw,mtime=0)
        (OUT/"complete-original-and-audit-bodies.json").write_bytes(raw)
        (OUT/"complete-original-and-audit-bodies.json.gz").write_bytes(gz)
        report.update(status="PASS_COMPLETE_BODY_CAPTURE_AND_PREPARATION_COMPILE_ONLY",
                      actual_callee_count=len(seen),complete_original_functions=len(o),
                      complete_proof=dict(bytes=len(raw),sha256=sha(raw),gzip=dict(bytes=len(gz),sha256=sha(gz))),
                      preparation_draft=dict(bytes=len(draft),sha256=sha(draft),whole_original_inverse=True,
                                             actual_python_compile=True,preparer_executed=False),
                      audit_whole_aliases={n:r["whole_header_only_aliases"] for n,r in aliases.items()})
    except BaseException:
        failed=True;report.update(status="FAIL_COMPLETE_SOURCE_CAPTURE_RETAINED",error=traceback.format_exc())
        print(report["error"],file=sys.stderr,flush=True)
    finally:
        try:
            for path,row in inputs.items():need(read(Path(path))[1]==row,"all complete physical inputs unchanged")
            report["all_complete_inputs_unchanged"]=True
        except BaseException:failed=True;report["readback_error"]=traceback.format_exc()
        report["inputs"]=inputs;report["elapsed_seconds"]=time.monotonic()-started;save()
        print(json.dumps({k:v for k,v in report.items() if k not in ("inputs","audit_whole_aliases")},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
