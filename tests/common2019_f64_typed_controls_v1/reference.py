#!/usr/bin/env python3
"""Observe the two literal typed views through the unchanged strict original custody."""
import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import runpy
import sys
import traceback

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tests"))
from f64_view import reference as original
from numeric_predicates.reference import identity
import pinned_reference_custody as custody

OBSERVE_SHA = "399b812669e22cf6283a1375d695e73de68b50b5dcbe424b90e8a414b388440c"
MANIFEST_SHA = "14c206c984e3c69da8ac72603bed8b80dfd25bb785c356dd5fbc0da903267d55"
RUNNER_SHA = "8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5"
sha = lambda raw: hashlib.sha256(raw).hexdigest()

def specifications():
    return [dict(native_dtype=code, spec=dict(base=dict(dtype=name, shape=[1]), operations=[
        dict(operation="view", name="view", source="root", shape=[1], strides=[1], offset=0),
        dict(operation="release", name="root"),
        dict(operation="release", name="view"),
    ])) for code, name in ((5, "float16"), (6, "bfloat16"))]

def typed_setup(torch, spec):
    assert set(spec) == {"dtype", "shape"} and spec["dtype"] in ("float16", "bfloat16") and spec["shape"] == [1]
    return torch.frombuffer(bytearray(b"\0\0"), dtype=getattr(torch, spec["dtype"])).clone()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);(out/"blobs").mkdir()
    assert Path.cwd().resolve()==ROOT and not sys.flags.optimize
    manifest_path=ROOT/"tools/current_runtime/f64_view_common2019_v1/original-file-manifest.json"
    manifest_raw=manifest_path.read_bytes();assert sha(manifest_raw)==MANIFEST_SHA
    manifest=json.loads(manifest_raw);assert len(manifest)==35
    for name,pin in manifest.items():
        data=(ROOT/name).read_bytes()
        if name=="tests/f64_view/run.py":
            assert sha(data)==RUNNER_SHA
        else:
            assert sha(data)==pin["sha256"] and len(data)==pin["bytes"] and (ROOT/name).stat().st_mode&511==pin["mode"]
    files=[ROOT/name for name in manifest]+[manifest_path,Path(sys.executable).resolve(),
        ROOT/"build/pytorch-install.json",ROOT/"build/pytorch-reference-support-install.json"]
    files+=list(sorted(HERE.glob("*.py")))+custody.source_files(ROOT)
    inputs={str(p.resolve()):identity(p) for p in files}
    body=inspect.getsource(original.observe_case)
    assert sha(body.encode())==OBSERVE_SHA
    context=dict(original.__dict__,setup=typed_setup)
    exec(compile(body,"<whole original view/lifetime collector with literal typed constructor>","exec"),context)
    observe=context["observe_case"]
    capture=None
    report=dict(schema="heptatorch.common2019.f64-typed-control.reference.v1",status="FAIL",
        expected_cases=2,rows=[],inputs=inputs,Torch_executed=False,native_executed=False,
        host_expected_values_computed=False,allow_unverified_local=False,production_oracle_qualified=False,
        original_observe_case_body_sha256=OBSERVE_SHA,whole_original_observe_case_body_unchanged=True,
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),python=identity(sys.executable)),
        no_AD_only=True,original1124_reference_replaced=False)
    try:
        capture=custody.begin(ROOT,out,__file__,False)
        previous=sys.argv
        try:
            sys.argv=[str(ROOT/"tests/pytorch_oracle.py"),str(out/"NO_NATIVE_EXECUTION"),
                      str(out/"oracle-provenance.json"),str(ROOT/"compatibility/pytorch-oracle-lock.json")]
            ctx=runpy.run_path(str(ROOT/"tests/pytorch_oracle.py"),run_name="typed_control_reference_only")
        finally:
            sys.argv=previous
        torch,provenance=ctx["torch"],ctx["PROVENANCE"]
        assert provenance["status"]=="PASS" and len(provenance["checks"])==11 and all(provenance["checks"].values())
        (out/"oracle-provenance.json").write_text(json.dumps(provenance,sort_keys=True,indent=2,allow_nan=False)+"\n")
        assert torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1
        custody.finish_capture(capture)
        report["reference_custody"]=custody.capture(ROOT,out,__file__,torch,provenance,False,capture)
        report.update(Torch_executed=True,oracle_provenance=provenance,production_oracle_qualified=True)
        rng=bytes(torch.get_rng_state().tolist())
        for index,item in enumerate(specifications()):
            row=observe(torch,item["spec"],out,index)
            row["native_dtype"]=item["native_dtype"]
            assert row["accepted"] is True and len(row["stages"])==4 and row["all_Torch_Tensors_released"] is True
            assert bytes(torch.get_rng_state().tolist())==rng
            report["rows"].append(row)
            (out/("case-%d.json"%item["native_dtype"])).write_text(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n")
        custody.finish_reference(capture)
        assert all(identity(p)==inputs[str(p.resolve())] for p in files)
        report.update(status="OBSERVED_TWO_LITERAL_TYPED_VIEW_CONTROL_SUCCESSORS",cases=2,
            inputs_unchanged=True,rng_unchanged=True,rng_sha256=sha(rng),cpu_capability="AVX2",torch_threads=1)
    except BaseException as error:
        if capture is not None:
            custody.finish_capture(capture)
        report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k) for k in ("status","cases","error")},sort_keys=True),flush=True)
    return 0 if report["status"]=="OBSERVED_TWO_LITERAL_TYPED_VIEW_CONTROL_SUCCESSORS" else 1

if __name__=="__main__":
    raise SystemExit(main())
