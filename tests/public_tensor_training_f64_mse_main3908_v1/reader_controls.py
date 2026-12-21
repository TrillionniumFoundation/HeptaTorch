#!/usr/bin/env python3
"""Finite NON_NATIVE controls for the exact observation-reader source.
No Runtime, Torch, image, subprocess, network, or native tensor is used.
"""
import argparse
import copy
import json
from pathlib import Path

STATUSES={"observe_forward_no_backward":"OBSERVED_FORWARD_ONLY",
          "observe_forward_and_backward":"OBSERVED_FORWARD_AND_BACKWARD",
          "observe_saved_version_error":"OBSERVED_SAVED_VERSION_ERROR",
          "observe_two_complete_steps":"OBSERVED_TWO_COMPLETE_TRAINING_STEPS"}


def fixtures(population):
    observed=[]
    for case in population["cases"]:
        row=dict(ordinal=case["ordinal"],id=case["id"],
                 status=STATUSES[case["expected_outcome"]],
                 input_gradient=None,target_gradient=None,
                 diagnostic_model_value=dict(words=["0000000000000000"],
                                              logical_contiguous_raw_hex="0000000000000000"))
        if case["expected_outcome"]=="observe_saved_version_error":
            row["backward_error"]=dict(message="modified by an inplace operation")
        observed.append(row)
    original=dict(schema="heptatorch.f64-mean-mse.fixed-torch-observations.v1",
        status="COMPLETE_FIXED_TORCH_OBSERVATIONS_ONLY",complete=True,fatal_error=None,
        torch_git_version="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        complete_population=copy.deepcopy(population),complete_observations=observed)
    reference=dict(schema="heptatorch.f64-mse.profiled-reference.v1",
        complete=True,defaults_restored=True,
        profile=dict(profile_id="x86-avx2-f64-sum-ilp4-serial-v1",
                     effective_sum_lanes=4,num_threads=1,
                     scalar_step_default="torch.float32"),
        complete_observations=original)
    binding=dict(source={"NON_NATIVE_SOURCE_MODEL":True},
                 native={"NON_NATIVE_IMAGE_MODEL":True},
                 complete_population=copy.deepcopy(population))
    rows=[]
    for ordinal in list(range(5,19))+[20]:
        row=copy.deepcopy(observed[ordinal])
        row.update(native_default_before=dict(opcode=60081,dtype_code=0,payload_hex=""),
                   native_default_after=dict(opcode=60081,dtype_code=0,payload_hex=""),
                   complete_native_metadata={"NON_NATIVE_METADATA_MODEL":True})
        if population["cases"][ordinal]["expected_outcome"]=="observe_saved_version_error":
            row["backward_error"]={"native_status":6,"message":"original native Saved refusal"}
        rows.append(row)
    native=dict(schema="heptatorch.f64-mse.native-observations.v1",
        status="COMPLETE_NATIVE_OBSERVATIONS_ONLY",complete=True,fatal_error=None,
        native_source=copy.deepcopy(binding["source"]),native_image=copy.deepcopy(binding["native"]),
        complete_population=copy.deepcopy(population),complete_observations=rows,
        cleanup=[dict(ordinal=x["ordinal"],secondary=[]) for x in rows])
    return reference,native,copy.deepcopy(native),binding


def run(reader_raw,population):
    scope={"__name__":"mse_observation_reader_non_native_controls"}
    exec(compile(reader_raw,"<exact-observation-reader>","exec",dont_inherit=True),scope,scope)
    compare=scope["compare_mse_observations"]
    results=[]
    def check(name,mutate,expected):
        args=fixtures(population)
        mutate(*args)
        outcome=None
        try:
            value=compare(*args)
            outcome=dict(kind="return",complete_value=value)
            passed=(expected=="PASS" and value["passed"] is True) or (
                expected=="FAIL_RETURN" and value["passed"] is False)
        except BaseException as error:
            outcome=dict(kind="throw",type=type(error).__qualname__,message=str(error))
            passed=expected=="REFUSE"
        results.append(dict(name=name,classification="NON_NATIVE_READER_MODEL",
                            expected=expected,passed=passed,complete_outcome=outcome))
        if not passed:
            raise AssertionError(json.dumps(results[-1],sort_keys=True))
    check("whole15-per-cold-and21-reference",lambda *a:None,"PASS")
    check("missing-last-native",lambda r,a,b,k:b["complete_observations"].pop(),"REFUSE")
    check("missing-reference",lambda r,a,b,k:r["complete_observations"]["complete_observations"].pop(),"REFUSE")
    check("duplicate-native-ordinal",lambda r,a,b,k:a["complete_observations"][1].update(ordinal=5),"REFUSE")
    check("swapped-native-order",lambda r,a,b,k:a["complete_observations"].reverse(),"REFUSE")
    check("missing-cleanup",lambda r,a,b,k:b["cleanup"].pop(),"REFUSE")
    check("cleanup-secondary",lambda r,a,b,k:a["cleanup"][0]["secondary"].append({"model":"failure"}),"REFUSE")
    check("wrong-source",lambda r,a,b,k:a.update(native_source={"OTHER":True}),"REFUSE")
    check("wrong-image",lambda r,a,b,k:b.update(native_image={"OTHER":True}),"REFUSE")
    check("wrong-reference-population",lambda r,a,b,k:r["complete_observations"]["complete_population"]["cases"][5].update(id="changed"),"REFUSE")
    check("wrong-reference-terminal",lambda r,a,b,k:r["complete_observations"].update(status="FAILED_FIXED_TORCH_OBSERVATION"),"REFUSE")
    check("wrong-native-terminal",lambda r,a,b,k:a.update(status="FAILED_NATIVE_OBSERVATION"),"REFUSE")
    check("wrong-lane",lambda r,a,b,k:r["profile"].update(effective_sum_lanes=8),"REFUSE")
    check("wrong-threads",lambda r,a,b,k:r["profile"].update(num_threads=2),"REFUSE")
    check("defaults-not-restored",lambda r,a,b,k:r.update(defaults_restored=False),"REFUSE")
    check("changed-binary64-word",lambda r,a,b,k:a["complete_observations"][0]["diagnostic_model_value"].update(words=["3ff0000000000000"]),"FAIL_RETURN")
    check("signed-zero-preserved",lambda r,a,b,k:b["complete_observations"][0]["diagnostic_model_value"].update(words=["8000000000000000"],logical_contiguous_raw_hex="0000000000000080"),"FAIL_RETURN")
    check("extra-common-field",lambda r,a,b,k:a["complete_observations"][0].update(extra="must-not-be-dropped"),"FAIL_RETURN")
    check("native-step-default-changed",lambda r,a,b,k:a["complete_observations"][0]["native_default_after"].update(dtype_code=4),"REFUSE")
    check("saved-error-status-wrong",lambda r,a,b,k:a["complete_observations"][11]["backward_error"].update(native_status=5),"REFUSE")
    check("gradient-before-Saved-refusal",lambda r,a,b,k:a["complete_observations"][11].update(target_gradient={"word":"0000000000000000"}),"REFUSE")
    check("last-case-terminal-not-expected",lambda r,a,b,k:b["complete_observations"][-1].update(status="UNEXPECTED_BACKWARD_ERROR"),"REFUSE")
    return dict(schema="heptatorch.f64-mse.observation-reader-controls.v1",
                classification="NON_NATIVE_ACTUAL_READER_WITH_SYNTHETIC_OBSERVATIONS",
                actual_Torch=False,actual_native=False,all_passed=True,
                model_cases=len(results),complete_results=results)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--reader",type=Path,required=True)
    parser.add_argument("--population",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=run(args.reader.read_bytes(),json.loads(args.population.read_text("utf-8")))
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n","utf-8")
    print(result["classification"],result["model_cases"],flush=True)


if __name__=="__main__":
    main()
