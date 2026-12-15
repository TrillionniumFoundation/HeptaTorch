"""Actual fixed-Torch six-request successor observations; no host result model."""
import argparse,gc,hashlib,json,os,runpy,sys,traceback,weakref
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"tests"))
from common2019_half47_successors_v1.cases import CASES,CASE_SHA256,DTYPES,raw_input,source_contract
from typed_relu.reference import setup
from half_neg.cases import input_spec
from numeric_predicates.reference import tensor,identity
SUPPORT="ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"
LOCK="ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944"
PACKAGES=("common2019_half47_successors_v1","typed_relu","half_neg","numeric_predicates","half_logical")
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def source_paths():
    return sorted(set(p.resolve()for group in PACKAGES for p in(ROOT/"tests"/group).rglob("*.py"))|
        {ROOT/"tests/pytorch_oracle.py",ROOT/"compatibility/pytorch-oracle-lock.json",
         ROOT/"compatibility/upstream-lock.json",ROOT/"build/pytorch-install.json",Path(sys.executable).resolve()})
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);(out/"blobs").mkdir()
    assert Path.cwd().resolve()==ROOT and sys.dont_write_bytecode and not sys.flags.optimize
    files=source_paths();inputs={str(p):identity(p)for p in files}
    assert inputs[str(ROOT/"tests/pytorch_oracle.py")]["sha256"]==SUPPORT
    assert inputs[str(ROOT/"compatibility/pytorch-oracle-lock.json")]["sha256"]==LOCK
    inherited=os.environ.get("ATEN_CPU_CAPABILITY");os.environ["ATEN_CPU_CAPABILITY"]="avx2"
    report=dict(schema="heptatorch.half47.six-control.reference.v1",status="RUNNING",cases=0,expected_cases=6,
        case_sha256=CASE_SHA256,original_controls=source_contract(),rows=[],inputs=inputs,failures=[],
        Torch_executed=False,native_executed=False,host_expected_values_computed=False,
        actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),python=identity(sys.executable)),
        requested_cpu_capability="avx2",cpu_environment=os.environ["ATEN_CPU_CAPABILITY"],
        inherited_cpu_capability=inherited,original_shared4066_changed=False,original_Half47_reference_changed=False)
    try:
        saved=sys.argv
        try:
            sys.argv=[str(ROOT/"tests/pytorch_oracle.py"),str(out/"NO_NATIVE_EXECUTION"),
                str(out/"oracle-provenance.json"),str(ROOT/"compatibility/pytorch-oracle-lock.json")]
            ctx=runpy.run_path(str(ROOT/"tests/pytorch_oracle.py"),run_name="half47_successor_reference_only")
        finally:sys.argv=saved
        torch,provenance=ctx["torch"],ctx["PROVENANCE"]
        assert provenance["status"]=="PASS"and len(provenance["checks"])==11 and all(provenance["checks"].values())
        (out/"oracle-provenance.json").write_text(json.dumps(provenance,sort_keys=True,indent=2,allow_nan=False)+"\n")
        assert torch.backends.cpu.get_cpu_capability()=="AVX2"and torch.get_num_threads()==1
        report.update(Torch_executed=True,oracle_provenance=provenance,cpu_capability="AVX2",torch_threads=1)
        rng=bytes(torch.get_rng_state().tolist())
        for index,spec in enumerate(CASES):
            base=spec["base"];source=setup(torch,input_spec(base["dtype"],[2],words=base["words"]))
            before=tensor(torch,source,out);assert(out/before["logical"]["path"]).read_bytes()==raw_input(spec)
            source_ref=weakref.ref(source)
            if spec["kind"]=="sqrt":result=torch.sqrt(source)
            else:result=torch.as_strided(source,(2,),(1,),0)
            result_ref=weakref.ref(result);observed=tensor(torch,result,out)
            after=tensor(torch,source,out);assert after==before
            shared=result.untyped_storage()._cdata==source.untyped_storage()._cdata
            is_view=spec["kind"]!="sqrt"
            assert result._cdata!=source._cdata and shared is is_view
            assert(result._base is source)if is_view else(result._base is None)
            row=dict(index=index,spec=spec,input=before,result=observed,accepted=True,input_unchanged=True,
                fresh_tensor=True,shared_storage=shared,retained_true_root=is_view,
                stages=[dict(tensors={"root":before}),dict(tensors={"root":after,"view"if is_view else"result":observed})])
            del result;gc.collect();assert result_ref()is None and tensor(torch,source,out)==before
            row["source_after_result_release"]=tensor(torch,source,out)
            del source;gc.collect();assert source_ref()is None
            assert bytes(torch.get_rng_state().tolist())==rng
            row.update(all_Torch_Tensors_released=True,rng_unchanged=True);report["rows"].append(row)
            (out/("case-%03d.json"%index)).write_text(json.dumps(row,sort_keys=True,indent=2,allow_nan=False)+"\n")
        assert all(identity(p)==inputs[str(p)]for p in files)
        report.update(status="OBSERVED_COMPLETE_HALF47_SIX_SUCCESSORS",cases=6,inputs_unchanged=True,
            rng_unchanged=True,rng_sha256=sha(rng))
    except BaseException as e:
        report.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
    (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report.get(k)for k in("status","cases","expected_cases","error")}),flush=True)
    return 0 if report["status"]=="OBSERVED_COMPLETE_HALF47_SIX_SUCCESSORS"else 1
if __name__=="__main__":raise SystemExit(main())
