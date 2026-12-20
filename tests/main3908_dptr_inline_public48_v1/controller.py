#!/usr/bin/env python3
"""Run the original32 F64-parameter and original16 F32-parameter cases on both current3908 images."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"
    value=importlib.util.module_from_spec(importlib.util.spec_from_file_location("step3884_complete_application_controller",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    assert path.read_bytes()==raw
    return value
G=common()
def main():
    G.environment();p=argparse.ArgumentParser(allow_abbrev=False)
    for key in ("producer-root","gate-root","base","upstream","historical-root","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True);a=p.parse_args()
    producer=a.producer_root.absolute();gate=a.gate_root.absolute();base=a.base.absolute()
    upstream=a.upstream.absolute();historical=a.historical_root.absolute();output=a.output.absolute()
    G.need(all(x.resolve(strict=True)==x and x.is_dir() for x in (producer,gate,base,upstream,historical)),
           "canonical existing distinct workspace roots")
    G.need(len({producer,gate,base,upstream,historical})==5
           and base==producer/".toolchain/object-stream-baseline"
           and upstream==producer/".toolchain/hepta"
           and historical==producer/".toolchain/step3884-historical-reference",
           "exact original sibling toolchain checkouts and separate fixed historical checkout")
    G.need(not gate.is_relative_to(producer) and not producer.is_relative_to(gate),
           "gate output separate from the current producer and its fixed checkout children")
    G.need(HERE==producer/"tests/main3908_dptr_inline_public48_v1" and
           output==gate/"applications/step16x2" and not output.exists(),
           "one fresh application directory included in original complete native archive")
    output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.main3908.dptr-inline.actual-double-cold-original48.v1",
        status="FAIL_OR_INCOMPLETE",source=G.SOURCE,images=None,profiles={},phases=[],
        expected_populations=None,actual_total_native_case_processes=None,actual_cycles=None,
        actual_snapshots=None,actual_public_fields=None,actual_frames=None,
        historical_reference_reexecuted=False,Torch_executed=False,
        compiler_or_linker_executed_here=False,original_Adam16_gate_unchanged=True,
        old_image_qualification_inherited=False,original14_qualified=False,qualification="HOLD")
    inputs=G.Inputs();serial=0;code=1
    def checkpoint():
        nonlocal serial
        G.save(output/"progress"/f"{serial:03d}.json",report);serial+=1
    try:
        contract_raw=inputs.read(HERE/"contract.json")
        G.need(G.identity(contract_raw)["sha256"]==a.contract_sha256,"complete externally pinned application contract")
        c=G.decode(contract_raw)
        G.need(c["schema"]=="heptatorch.main3908.dptr-inline.original48.application-contract.v1"
               and c["source"]==G.SOURCE and c["execution_enabled"] is True,
               "explicit current application activation")
        for name,pin in c["local_inputs"].items():inputs.read(G.relative(HERE,name),pin)
        n=c["native_producer"];where=G.relative(producer,n["namespace"])
        native_raw=inputs.read(where/"contract.json",n["contract"]);native=G.decode(native_raw)
        G.need(native["native_execution_enabled"] is True and native["candidate"]==G.SOURCE,
               "current independent native contract is active")
        C=G.module(where/"common.py","step3884_outer_native_helpers",native["local_inputs"]["common.py"])
        fixed=C.bind_inputs(base,native)
        S=fixed.module(where/"source.py","step3884_original_outer_receipts",native["local_inputs"]["source.py"])
        original,P=S.originals(fixed,base,native)
        G.need(G.identity(inputs.read(HERE/"basis-supervisor.py"))==c["basis_supervisor"],
               "complete original PID/incarnation/EOF supervisor retained")
        outer=G.context()
        G.need(set(outer)==set(c["context_keys"]) and outer["GITHUB_REPOSITORY"]=="TrillionniumFoundation/HeptaTorch",
               "complete current official outer context")
        G.save(output/"outer-context.json",dict(schema="heptatorch.step3884.application-outer-context.v1",context=outer))
        report["actual_outer_context"]=outer
        report["expected_original_step32_populations"]=c["expected_populations"]
        report["expected_populations"]=c["combined_expected_populations"]
        report["contract"]=G.identity(contract_raw)
        checkpoint()
        def command(label,argv):
            directory=output/"processes"/label;directory.mkdir(parents=True,exist_ok=False)
            row=dict(label=label,status="STARTED",argv=argv,cwd=str(producer),timeout_seconds=1800,
                     terminal=None,complete_failure=None)
            report["phases"].append(row);checkpoint()
            passed=False
            try:
                receipt=P.execute(argv,directory,1800,cwd=producer)
                row["terminal"]=receipt
                G.need(receipt["argv"]==argv and receipt["timeout_seconds"]==1800,
                       "actual original complete child invocation")
                original.check_receipt(receipt,directory)
                row["status"]="PASS";passed=True
            except BaseException:
                row["status"]="FAIL";row["complete_failure"]=traceback.format_exc()
                if (directory/"runner.json").is_file():
                    row["terminal"]=G.decode(G.read(directory/"runner.json")[0])
                G.save(directory/"controller-failure.json",dict(complete_traceback=row["complete_failure"]))
            finally:
                if row["terminal"] is not None:
                    for stream in ("stdout","stderr"):
                        path=directory/("runner."+stream)
                        if path.is_file():
                            data,_=G.read(path)
                            G.need(G.identity(data)==dict(bytes=row["terminal"][stream+"_bytes"],
                                   sha256=row["terminal"][stream+"_sha256"]),"whole actual child stream")
                checkpoint()
            return passed
        source_out=output/"source-admission"
        G.need(command("source",[sys.executable,"-I","-S","-B",str(HERE/"check_source.py"),
                   "--historical-root",str(historical),"--output",str(source_out)]),"complete current application source admission")
        reference_out=output/"historical-reference"
        G.need(command("reference-restoration",[sys.executable,"-I","-S","-B",str(HERE/"reference.py"),
                   "--historical-root",str(historical),"--output",str(reference_out)]),
                   "every original historical archive member verified before any native use")
        reference_raw=inputs.read(reference_out/"report.json");reference=G.decode(reference_raw)
        G.need(reference["status"]=="PASS_COMPLETE_HISTORICAL_REFERENCE_BYTES_AND_SOURCE_ONLY"
               and reference["Torch_executed"] is False and reference["current_native_executed"] is False,
               "complete original reference is preserved historical observation only")
        binding_out=output/"image-admission"
        G.need(command("image-admission",[sys.executable,"-I","-S","-B",str(HERE/"build_admission.py"),
                   "--producer-root",str(producer),"--gate-root",str(gate),"--base",str(base),
                   "--upstream",str(upstream),"--context",str(output/"outer-context.json"),"--output",str(binding_out)]),
                   "same current double-cold source/toolchain and complete image evidence")
        binding_path=binding_out/"report.json"
        binding_raw=inputs.read(binding_path);binding=G.decode(binding_raw);binding_pin=G.identity(binding_raw)
        G.need(binding["status"]=="PASS_CURRENT3908_DPTR_INLINE_COMPLETE_SOURCE_TOOL_ELF_AND_DOUBLE_COLD_BINDING_ONLY"
               and binding["source"]==G.SOURCE and binding["native_producer_contract"]==n["contract"],
               "entire current actual image admission")
        report.update(images=binding["images"],complete_image_binding=binding_pin,
                      complete_reference_restoration=G.identity(reference_raw))
        for side in ("a","b"):
            report["profiles"][side]={}
            for profile in ("f32step16","f64step16"):
                wanted=c["profiles"][profile];target=output/side/profile;target.mkdir(parents=True)
                result=dict(status="FAIL_OR_INCOMPLETE",image_side=side,profile=profile,
                    native_wrapper_attempted=False,pure_comparison_attempted=False,
                    native_resource_report=None,complete_native_report=None,
                    complete_comparison=None,actual_counts=None,qualification="HOLD")
                report["profiles"][side][profile]=result;checkpoint()
                try:
                    native_out=target/"observed"
                    result["native_wrapper_attempted"]=True
                    native_ok=command(side+"/"+profile+"/native",[
                        sys.executable,"-I","-S","-B",str(HERE/"observe_resource.py"),
                        "--binding",str(binding_path),"--binding-sha256",binding_pin["sha256"],
                        "--profile",profile,"--side",side,"--repository",str(producer),"--output",str(native_out)])
                    if (native_out/"report.json").is_file():
                        nr=inputs.read(native_out/"report.json");observed=G.decode(nr)
                        result["native_resource_report"]=G.identity(nr)
                        result["actual_native_resource_status"]=observed["status"]
                    else:observed=None
                    raw_native_path=native_out/"native/report.json"
                    if raw_native_path.is_file():
                        actual_raw=inputs.read(raw_native_path);actual=G.decode(actual_raw)
                        result["complete_native_report"]=G.identity(actual_raw)
                        result["actual_native_status"]=actual["status"]
                        result["actual_native_failed_cases"]=actual.get("failed_cases")
                        result["actual_native_case_processes"]=actual.get("native_case_processes_actual")
                        qualification=target/"qualification"
                        ref=reference["complete_references"][profile]
                        G.need(ref["identity"]==wanted["reference"],"entire original fixed reference for exact comparison")
                        inputs.read(Path(ref["path"]),wanted["reference"])
                        result["pure_comparison_attempted"]=True
                        pure_ok=command(side+"/"+profile+"/pure",[
                            sys.executable,"-I","-S","-B",str(HERE/profile/"compare_component.py"),
                            "--native",str(native_out/"native"),"--reference",ref["path"],"--output",str(qualification)])
                        if (qualification/"report.json").is_file():
                            qr=inputs.read(qualification/"report.json");q=G.decode(qr)
                            result["complete_comparison"]=G.identity(qr)
                            result["actual_comparison_status"]=q["status"]
                            result["actual_differences"]=q["differences"]
                            if native_ok and pure_ok:
                                G.need(observed is not None and observed["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY",
                                       "complete original sampled resource predicates")
                                G.need(q["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS" and q["difference_count"]==0
                                       and q["differences"]==[] and q["all_inputs_unchanged"] is True
                                       and q["reference"]==wanted["reference"]
                                       and q["native"]==G.identity(actual_raw)
                                       and q["audit"]==dict(process_attempts=0,Torch_import_attempts=0),
                                       "all original exact public fields and pure replay")
                                G.need((q["cases"],q["cycles"],q["snapshots"],q["fields"],q["frames"])==
                                       (wanted["case_count"],wanted["cycle_count"],wanted["snapshot_count"],
                                        wanted["snapshot_count"]*12,wanted["frame_count"])
                                       and q["negative_controls"]==c["original_comparator_negative_controls"]
                                       and q["is_view_and_storage_hex_qualification"] is False
                                       and q["original14_qualified"] is False,
                                       "complete original population, controls and twelve-field scope")
                                result.update(status="PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE",
                                    actual_counts={k:q[k] for k in ("cases","cycles","snapshots","fields","frames")},
                                    qualification="EXACT_ORIGINAL_PUBLIC12_FIELDS_WITH_ARCHIVED14")
                        else:result["comparison_report_state"]="MISSING_AFTER_ACTUAL_ATTEMPT"
                    else:result["pure_comparison_state"]="NOT_ATTEMPTED_NO_NATIVE_REPORT"
                except BaseException:
                    result["complete_failure"]=traceback.format_exc()
                finally:
                    G.save(target/"result.json",result);checkpoint()

        # The original Adam16 controller keeps its original four supervised phases.
        # Calling it in this process preserves the complete outer workflow context.
        original16=output/"original-adam16"
        original16_archive=output/"original-adam16-archive"
        extension=dict(status="FAIL_OR_INCOMPLETE",controller_returncode=None,
            complete_run=None,complete_archive=None,actual_counts=None,
            actual_Torch_reexecuted=False,original_failure_conclusions_changed=False)
        report["original_adam16"]=extension
        try:
            E=G.module(HERE/"original16/controller.py","step3884_original_adam16_controller",
                       c["local_inputs"]["original16/controller.py"])
            previous_argv=sys.argv
            try:
                sys.argv=[str(HERE/"original16/controller.py"),
                    "--producer-root",str(producer),"--gate-root",str(gate),
                    "--base",str(base),"--upstream",str(upstream),"--output",str(original16),
                    "--contract-sha256",c["local_inputs"]["original16/contract.json"]["sha256"]]
                extension["controller_returncode"]=E.main()
            finally:sys.argv=previous_argv
            original_raw=inputs.read(original16/"run.json");original_result=G.decode(original_raw)
            extension["complete_run"]=G.identity(original_raw)
            extension["reported_original_status"]=original_result["status"]
            G.need(extension["controller_returncode"]==0
                and original_result["status"]=="PASS_ORIGINAL_ADAM16_ON_BOTH_CURRENT_COLD_IMAGES"
                and original_result["source"]==G.SOURCE
                and original_result["actual_native"]==binding["images"]["a"]["identity"]==binding["images"]["b"]["identity"]
                and original_result["original_fixed_reference"]==c["original_adam16_replay"]["fixed_reference"]
                and original_result["historical_reference_reexecuted"] is False
                and original_result["runtime_image_inherited"] is False
                and original_result["all_complete_source_inputs_unchanged"] is True
                and original_result["qualification"]=="ORIGINAL_ADAM16_PUBLIC_SCOPE_ONLY",
                "all original16 cases on exactly these two complete current images")
            G.need(set(original_result["sides"])=={"a","b"}
                and (original_result["native_case_processes_actual"],original_result["cycles_actual"],
                     original_result["snapshots_actual"],original_result["frames_actual"])==(32,256,6208,25024),
                "original16 full two-image counts retain original case and observer populations")
            for side in ("a","b"):
                side_result=original_result["sides"][side]
                G.need(side_result["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_IMAGE"
                    and side_result["comparison_executed"] is True
                    and side_result["counters"]["snapshots"]==side_result["counters"]["replayed_snapshots"]==3104
                    and side_result["counters"]["field_comparisons"]==37248
                    and side_result["counters"]["replayed_frames"]==12512,
                    "all complete original16 numeric and independent saved-frame comparisons "+side)
            extension["actual_counts"]=dict(cases=32,cycles=256,snapshots=6208,fields=74496,frames=25024)
            extension["status"]="PASS_ORIGINAL_ADAM16_CURRENT_PAIR"
        except BaseException:
            extension["complete_failure"]=traceback.format_exc()
        finally:
            if (original16/"run.json").is_file():
                try:
                    A=G.module(HERE/"original16/archive.py","step3884_original_adam16_archive",
                               c["local_inputs"]["original16/archive.py"])
                    previous_argv=sys.argv
                    try:
                        sys.argv=[str(HERE/"original16/archive.py"),"--producer-root",str(producer),
                            "--root",str(original16),"--output",str(original16_archive),
                            "--contract-sha256",c["local_inputs"]["original16/contract.json"]["sha256"]]
                        A.main()
                    finally:sys.argv=previous_argv
                    archive_raw=inputs.read(original16_archive/"complete-archive.json")
                    archived=G.decode(archive_raw)
                    extension["complete_archive"]=G.identity(archive_raw)
                    G.need(archived["status"]=="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"
                        and archived["independent_every_payload_readback"] is True
                        and archived["all_original_payloads_unchanged"] is True
                        and archived["earlier_failure_conclusions_changed"] is False
                        and archived["actual_Torch_reexecuted"] is False
                        and archived["qualification"]=="TRANSPORT_ONLY",
                        "entire original16 archive preserves all attempted bytes without reclassification")
                    extension["archive_status"]=archived["status"]
                except BaseException:
                    extension["archive_failure"]=traceback.format_exc()
                    extension["status"]="FAIL_RETAINED"
            else:
                extension["archive_state"]="NOT_ATTEMPTED_NO_ORIGINAL_RUN_REPORT"
                extension["status"]="FAIL_RETAINED"
            if (original16/"run.json").is_file():
                original_raw=inputs.read(original16/"run.json")
                extension["complete_run"]=G.identity(original_raw)
                extension["reported_original_status"]=G.decode(original_raw)["status"]
            G.save(output/"original-adam16-extension.json",extension);checkpoint()
        B=G.module(HERE/"build_admission.py","step3884_final_whole_cold_rebind",c["local_inputs"]["build_admission.py"])
        final_binding=B.admit(producer,gate,base,upstream,outer,c)
        initial_binding=dict(binding);initial_binding.pop("outer_context_input")
        G.need(final_binding==initial_binding,"all complete current build inputs/custody unchanged through all applications")
        report["complete_final_source_inputs"]=fixed.finish()
        report["complete_application_inputs"]=inputs.finish()
        successes=[x for side in report["profiles"].values() for x in side.values()]
        complete=(len(successes)==4 and all(x["status"]=="PASS_COMPLETE_CURRENT_IMAGE_PUBLIC_SCOPE" for x in successes)
                  and report["original_adam16"]["status"]=="PASS_ORIGINAL_ADAM16_CURRENT_PAIR")
        if complete:
            totals={k:sum(x["actual_counts"][k] for x in successes) for k in ("cases","cycles","snapshots","fields","frames")}
            G.need(totals==c["expected_populations"]["both_images"],"actual complete populations equal both frozen plans")
            report["actual_original_step32_populations"]=dict(totals)
            original16_counts=report["original_adam16"]["actual_counts"]
            totals={key:totals[key]+original16_counts[key] for key in totals}
            G.need(totals==c["combined_expected_populations"]["both_images"],"all original48 cases on both current images")
            report.update(status="PASS_CURRENT3908_DPTR_INLINE_ORIGINAL32_AND_ORIGINAL_ADAM16_ON_BOTH_COLD_IMAGES",
                actual_total_native_case_processes=totals["cases"],actual_cycles=totals["cycles"],
                actual_snapshots=totals["snapshots"],actual_public_fields=totals["fields"],
                actual_frames=totals["frames"],all_inputs_unchanged=True,
                qualification="EXACT_ORIGINAL_PUBLIC12_FIELDS_WITH_ARCHIVED14")
            code=0
    except BaseException:
        report["complete_failure"]=traceback.format_exc()
    finally:
        G.save(output/"report.json",report)
        print(json.dumps({k:report.get(k) for k in ("schema","status","source","actual_total_native_case_processes",
              "actual_cycles","actual_snapshots","actual_public_fields","actual_frames","qualification","complete_failure")},sort_keys=True),flush=True)
    return code
if __name__=="__main__":raise SystemExit(main())
