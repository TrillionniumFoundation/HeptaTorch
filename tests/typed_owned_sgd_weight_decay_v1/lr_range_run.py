#!/usr/bin/env python3
"""Observe alpha overflow boundaries without hiding Torch error-state side effects."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE_SHA="7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42"
BRANCH_SHA="1ecc722f74226bdddf1dc1c5933816aeee8b17edd1138ba8a3b1f5cc88f51c58"
CAS_SHA="7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"

def need(ok,message):
    if not ok: raise AssertionError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(path):
    p=Path(path).absolute();raw=p.read_bytes()
    return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result
def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def words(raw):
    need(len(raw)%8==0,"complete word payload")
    return list(struct.unpack("<"+"Q"*(len(raw)//8),raw))
def packed(values): return struct.pack("<"+"Q"*len(values),*values)

def read_reference_ranges(directory,fixtures):
    ranges=load(HERE/"lr_range_reference.py","alpha_range_population")
    report=json.loads((directory/"report.json").read_text())
    need(report["status"]=="OBSERVED_ACTUAL_TORCH_LR_RANGE16" and report["cases"]==16
        and report["actual_torch_executed"] and not report["arithmetic_model_executed"],
        "complete fixed actual range reference")
    need(report["torch_version"]=="2.15.0+cpu" and report["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        and report["cpu_capability"]=="AVX2" and report["exact_official_wheel_and_installed_members_verified"]
        and report["immutable_members_before_after_equal"] and report["immutable_installed_members"]==12567,
        "exact official Torch process")
    need((directory/"installed-before.json").read_bytes()==(directory/"installed-after.json").read_bytes(),
        "all official members before/after identical")
    pins={Path(path).name:pin for path,pin in report["source_files"].items()}
    for p in (HERE/"lr_range_reference.py",HERE/"cases.py",HERE/"reference.py",ROOT/"tests/unified_owned_sgd_v1/gate_support.py"):
        need(identity(p)["sha256"]==pins[p.name],"exact actual producer "+p.name)
    proof=json.loads((directory/"streamed-recheck-admission.json").read_text())
    need(proof["status"]=="PASS_COMPLETE_STREAMED_INPUT_RECHECK" and proof["actual_torch_comparison_complete"]
        and proof["original_comparator_body_unchanged"] and proof["original_numerical_traversal_unchanged"]
        and proof["adapter"]=={k:identity(HERE/"lr_range_streamed.py")[k] for k in ("bytes","sha256")},
        "complete independently bound bounded-custody execution")
    need(len(proof["completed_rechecks"])==1 and proof["completed_rechecks"][0]["wheel_bytes"]==209530490,
        "the entire official wheel was actually rechecked after Torch")
    raw=(directory/"observations.jsonl.gz").read_bytes()
    need(dict(bytes=len(raw),sha256=sha(raw))==report["observations"],"unaltered actual observations")
    rows=[json.loads(line) for line in gzip.decompress(raw).splitlines()]
    samples=ranges.samples(fixtures)
    need(len(samples)==len(rows)==16 and fixtures.digest(samples)==ranges.FROZEN_SHA256==report["population_sha256"],
        "all independent exact range inputs")
    for sample,row in zip(samples,rows):
        need(row["input"]==sample and row["input_sha256"]==fixtures.digest(sample) and row["actual_torch_executed"],
            "exact original actual range observation")
    return samples,rows,dict(report=identity(directory/"report.json"),observations=identity(directory/"observations.jsonl.gz"),
        population_sha256=ranges.FROZEN_SHA256)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary",type=Path,required=True)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--repository",type=Path,default=ROOT)
    parser.add_argument("--functional",action="store_true",help="Use opcode229 for the eight mu0 observations.")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    root,binary,output=args.repository.absolute(),args.binary.absolute(),args.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.typed-owned-sgd-weight-decay.lr-range-native.v1",status="RUNNING",
        binary=identity(binary),cases=[],complete16=False,full_pytorch_rewrite_complete=False,
        actual_torch_executed_this_run=False,original_actual_reference_changed=False)
    current=None
    try:
        implementation=load(HERE/"run.py","wd_domain_implementation")
        fixtures=load(HERE/"cases.py","wd_domain_fixtures")
        samples,rows,binding=read_reference_ranges(args.reference,fixtures)
        if args.functional:
            selected=[(sample,row) for sample,row in zip(samples,rows) if sample["momentum_f32_bits"]==0]
            samples,rows=map(list,zip(*selected))
        need(len(samples)==(8 if args.functional else 16),"complete selected fixed scope")
        report["selected_scope"]="functional229-mu0-only" if args.functional else "owned72"
        report["selected_case_ids"]=[sample["id"] for sample in samples]
        domain=load(HERE/"domain_run.py","alpha_range_domain_runner")
        need(all(row["constructor"]["status"]=="succeeded" for row in rows),"all actual finite-F32 constructors admitted")
        report["actual_reference"]=binding
        base_path=root/"tests/typed_sgd_v1/run.py"
        branch_path=root/"tests/typed_backward_branching_v1/run.py"
        cas_path=root/"tests/rankn_views/owner_cas.py"
        for p,pin in ((base_path,BASE_SHA),(branch_path,BRANCH_SHA),(cas_path,CAS_SHA)):
            need(identity(p)["sha256"]==pin,"unchanged independent helper")
        base=load(base_path,"wd_domain_base")
        borrowed=load(branch_path,"wd_domain_reader")
        wire,observer,dependencies=borrowed.dependencies(root)
        casmodule=load(cas_path,"wd_domain_cas")
        cas=casmodule.Writer(output/"owner-cas")
        sources=[HERE/name for name in ("cases.py","reference.py","run.py","domain_run.py","lr_range_reference.py","lr_range_run.py","lr_range_streamed.py")]
        sources += [base_path,branch_path,cas_path,root/"tests/typed_backward_branching_v1/scenarios.py"]
        pins={str(p):identity(p) for p in sources}
        report.update(producer_files=pins,dependencies=dependencies)
        (output/"producer").mkdir()
        for index,p in enumerate(sources):
            (output/"producer"/f"{index:02d}-{p.name}").write_bytes(p.read_bytes())
        DomainCase=domain.make_domain_case(implementation,base)
        if args.functional:
            class FunctionalDomain(DomainCase):
                def sgd(self):
                    return (229,1,1,self.tokens["parameter"],self.sample["lr_f32_bits"],0,0,0)
                def none_step(self,label):
                    rows=self.call([self.sgd()],label,readonly=True)
                    need(all(row["value"]==0 and not row["payload"] for row in rows),"exact readonly functional None skip")
                    self.none_steps+=1
            DomainCase=FunctionalDomain
        for sample,reference in zip(samples,rows):
            need(sample==reference["input"] and fixtures.digest(sample)==reference["input_sha256"],"exact domain input")
            current=DomainCase(sample,reference,binary,output/sample["id"],wire,observer,borrowed,cas)
            result=current.execute();current=None
            report["cases"].append(result)
            dump(output/"report.json",report)
            print(json.dumps(result,sort_keys=True),flush=True)
        need(identity(binary)==report["binary"] and all(identity(p)==pin for p,pin in pins.items()),"all producer/image bytes unchanged")
        need(all(identity(pin["path"])==pin for pin in dependencies.values()),"all borrowed dependencies unchanged")
        need(read_reference_ranges(args.reference,fixtures)[2]==binding,"full actual reference unchanged")
        reader=casmodule.Reader(output/"owner-cas")
        observations=logical_bytes=0
        owner_inputs={}
        for case in report["cases"]:
            p=output/case["id"]/"owners.json"
            cpath=output/case["id"]/"calls.json"
            owner_inputs[str(p)]=identity(p);owner_inputs[str(cpath)]=identity(cpath)
            values=json.loads(p.read_text());calls=json.loads(cpath.read_text())
            expected=55 if case["observed_torch_step"]["status"]=="succeeded" else 57
            need(len(values)==case["owner_observations"]==expected,"all independently counted domain Owner observations")
            labels=[r["label"] for r in values]
            required=[event for event in ("initial","initial-none-step","bound-0","after-first-attempt","all-reclaimed")]
            for call in calls:
                if "whole_owner_unchanged" in call:
                    required += [call["label"]+"-before",call["label"]+"-after"]
            need(sorted(labels)==sorted(required),"every readonly/refusal before/after and whole checkpoint has a snapshot")
            previous=0
            for value in values:
                need(previous<=value["frame"]<=case["frames"],"ordered complete physical observations")
                raw=reader.get(value["sha256"],value["length"])
                need(len(raw)==value["length"] and sha(raw)==value["sha256"],"complete Owner SHA readback")
                previous=value["frame"];observations+=1;logical_bytes+=len(raw)
        owners=list((output/"owner-cas/owners").glob("*.json"))
        blocks=list((output/"owner-cas/blocks").glob("*.gz"))
        storage=cas.report()
        need({p.stem for p in owners}==reader.used_owners and {p.stem for p in blocks}==reader.used_blocks,"complete CAS member census")
        need(observations==storage["actual_observations"] and logical_bytes==storage["cumulative_raw_bytes"]
            and len(owners)==storage["unique_owners"] and len(blocks)==storage["unique_blocks"],"complete evidence denominators")
        need(all(identity(Path(p))==pin for p,pin in owner_inputs.items()),"all recorded Owners unchanged during readback")
        errors=sum(case["reference_mismatches"] for case in report["cases"])
        differences=sum(len(case["error_state_differences"]) for case in report["cases"])
        need(errors==0,"all original actual tensor images including raw NaN bits match")
        report.update(complete16=len(report["cases"])==16,complete_selected_scope=len(report["cases"])==len(samples),cases_executed=len(report["cases"]),
            successful_steps=sum(c["parameter_updates"] for c in report["cases"]),
            rejected_overflow_steps=sum(c["native_status"]==7 for c in report["cases"]),
            reference_image_mismatches=errors,torch_error_state_namespace_differences=differences,
            full_actual_state_differential_passed=differences==0,
            native_transactional_refusal_contract_preserved=True,
            frames=sum(c["frames"] for c in report["cases"]),
            exact_owner_refusals=sum(c["exact_owner_refusals"] for c in report["cases"]),
            all_raw_owner_observations_read_back=observations,owner_storage=storage,
            exact_manifest_and_block_census=True,all_inputs_unchanged=True)
        report["status"]="OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE" if differences else "PASS_ACTUAL_TORCH_AND_NATIVE_WEIGHT_DECAY_DOMAIN"
        report["scope"]="Tensor values, metadata, step admission and native rollback match their declared contracts; exception-side optimizer state namespace differences remain explicit."
    except BaseException as error:
        if current is not None: current.abort()
        report.update(status="FAIL_WEIGHT_DECAY_DOMAIN_OBSERVATION",error=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","complete16","cases_executed","successful_steps","rejected_overflow_steps","torch_error_state_namespace_differences","all_raw_owner_observations_read_back")},sort_keys=True))
    if not report["full_actual_state_differential_passed"]:
        raise SystemExit(2)

if __name__=="__main__": main()
