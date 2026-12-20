#!/usr/bin/env python3
"""Actual pinned-Torch observations for bounded13 inputs and all original rank-N16 cases."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import runpy
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
COMMON_SHA="ef7a087b6be99351a40b5be7824b83afc45b2c404779be4acd82ac6820353c67"
def common():
    path=HERE/"common.py";raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=COMMON_SHA:raise ValueError("entire fixed reference common")
    obj=importlib.util.module_from_spec(importlib.util.spec_from_file_location("remaining13_reference_common",path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),obj.__dict__)
    if path.read_bytes()!=raw:raise ValueError("unchanged whole reference common")
    return obj

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();out=args.output.absolute()
    C=common();C.environment(reference=True)
    C.need(Path.cwd().resolve()==ROOT and not out.exists(),"fixed reference cwd and fresh output")
    env=C.load(ROOT,hashlib.sha256((HERE/"contract.json").read_bytes()).hexdigest(),active=True,reference=True)
    G=env["G"];inputs=env["inputs"];config=env["config"]
    out.mkdir(parents=True);(out/"blobs").mkdir()
    custody=G.module(ROOT/"tests/pinned_reference_custody.py","remaining13_original_reference_custody",
                     config["original_inputs"]["tests/pinned_reference_custody.py"])
    context=None
    report=dict(schema="heptatorch.main3908.exp.remaining13.actual-reference.v1",status="FAIL",
        source=C.SOURCE,fixture=C.identity(env["fixture_raw"]),rankn_fixture=C.identity(env["rankn_raw"]),
        lowrank_rows=[],rankn_rows=[],Torch_executed=False,native_executed=False,compiler_executed=False,
        host_expected_values_computed=False,production_oracle_qualified=False,
        original_complete_exhaustive_suites_qualified=False,all17site_qualification=False,
        failures=[],actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),
                                       python=custody.identity(sys.executable)))
    try:
        context=custody.begin(ROOT,out,__file__,False)
        inputs.bind(Path(sys.executable).resolve(strict=True))
        for path in custody.source_files(ROOT):
            inputs.bind(path)
        inputs.bind(ROOT/"build/pytorch-install.json")
        old=sys.argv
        try:
            sys.argv=[str(ROOT/"tests/pytorch_oracle.py"),str(out/"NO_NATIVE_EXECUTION"),
                      str(out/"oracle-provenance.json"),str(ROOT/"compatibility/pytorch-oracle-lock.json")]
            original=runpy.run_path(str(ROOT/"tests/pytorch_oracle.py"),run_name="remaining13_original_reference_only")
        finally:
            sys.argv=old
        torch,provenance=original["torch"],original["PROVENANCE"]
        C.need(provenance["status"]=="PASS" and set(provenance["checks"])==set(custody.CHECK_NAMES)
               and len(provenance["checks"])==11 and all(x is True for x in provenance["checks"].values())
               and original["ROWS"]==[],"all eleven original wheel predicates before independent cases")
        report.update(oracle_provenance=provenance,production_oracle_qualified=True)
        custody.finish_capture(context)
        report["reference_custody"]=custody.capture(ROOT,out,__file__,torch,provenance,False,context)
        observer=G.module(ROOT/"tests/forward_nograd/reference.py","remaining13_original_tensor_bytes",
                          config["original_inputs"]["tests/forward_nograd/reference.py"])
        rankn=G.module(HERE/"rankn-reference/driver.py","remaining13_original_rankn16_reference",
                       config["local_inputs"]["rankn-reference/driver.py"])
        torch.set_num_threads(1);torch.manual_seed(1729);torch.backends.mkldnn.enabled=False
        torch.use_deterministic_algorithms(True)
        C.need(torch.backends.cpu.get_cpu_capability()=="AVX2","original pinned AVX2 reference mode")
        report.update(Torch_executed=True,cpu_capability="AVX2",torch_threads=1)
        rng=bytes(torch.get_rng_state().tolist())
        for spec in env["M"].cases(env["fixture"]):
            source,base=env["M"].setup_reference(torch,spec)
            before=observer.tensor(torch,source,out)
            row=dict(index=spec["index"],spec=spec,input=before,accepted=False)
            try:
                value=env["M"].apply_reference(torch,spec,source)
                row.update(accepted=True,result=observer.tensor(torch,value,out),
                    fresh_tensor=value._cdata!=source._cdata,
                    fresh_storage=value.untyped_storage()._cdata!=source.untyped_storage()._cdata)
                C.need(row["fresh_tensor"] and row["fresh_storage"],"actual independent result ownership")
                if spec["source"]["requires_grad"]:
                    raw=bytes.fromhex(spec["seed_hex"])
                    seed=(torch.frombuffer(bytearray(raw),dtype=torch.float32).clone().reshape(value.shape)
                          .clone(memory_format=torch.contiguous_format)) if raw else torch.empty_like(value)
                    row["seed"]=observer.tensor(torch,seed,out)
                    value.backward(seed)
                    C.need(base.grad is not None,"actual complete original first-order leaf gradient")
                    row["gradient"]=observer.tensor(torch,base.grad,out)
                    C.need(observer.tensor(torch,seed,out)==row["seed"],"actual literal seed unchanged")
                C.need(observer.tensor(torch,source,out)==before,"actual complete source unchanged")
                C.need(bytes(torch.get_rng_state().tolist())==rng,"actual full reference RNG unchanged")
                row.update(inputs_unchanged=True,rng_unchanged=True)
            except BaseException as error:
                row.update(accepted=False,error=dict(type=type(error).__name__,message=str(error),
                                                    traceback=traceback.format_exc()))
                report["failures"].append(spec["name"])
            report["lowrank_rows"].append(row)
            C.save(G,out/("lowrank-%03d.json"%spec["index"]),row)
        for index,spec in enumerate(env["rankn"]["cases"]):
            row=rankn.execute(torch,spec)
            C.need(row["spec"]==spec and bytes(torch.get_rng_state().tolist())==rng,
                   "entire original rank-N case and RNG")
            report["rankn_rows"].append(row)
            C.save(G,out/("rankn-%03d.json"%index),row)
        inputs.finish()
        for row in report["lowrank_rows"]:
            for field in ("input","result","seed","gradient"):
                if field in row:
                    for role in ("logical","storage"):
                        item=row[field][role]
                        G.read(G.relative(out,item["path"]),item)
        custody.finish_reference(context)
        C.need(not report["failures"] and len(report["lowrank_rows"])==108
               and len(report["rankn_rows"])==16,"all actual reference cases required")
        report.update(status="OBSERVED_ALL_BOUNDED108_AND_ORIGINAL_RANKN16_FIXED_TORCH",
                      lowrank_cases=108,rankn_cases=16,inputs_unchanged=True,rng_unchanged=True,
                      all_observed_blobs_unchanged=True,rng_sha256=hashlib.sha256(rng).hexdigest())
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        if context is not None:
            try: custody.finish_capture(context)
            except BaseException:
                report["capture_finish_error"]=traceback.format_exc()
    report["complete_source_and_runtime_inputs"]=inputs.rows
    C.save(G,out/"report.json",report)
    print(json.dumps({key:report.get(key) for key in ("status","lowrank_cases","rankn_cases","failures","error")},
                     sort_keys=True),flush=True)
    return int(report["status"]!="OBSERVED_ALL_BOUNDED108_AND_ORIGINAL_RANKN16_FIXED_TORCH")

if __name__=="__main__":
    raise SystemExit(main())
