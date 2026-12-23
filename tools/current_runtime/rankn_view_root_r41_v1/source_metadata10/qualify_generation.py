#!/usr/bin/env python3
"""Rebind historical input paths to one exact-content recovered consumer generation."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

ORIGINAL = (6437, "c0a234e62978658649dbda5a448650b23ca9951a70383a62a5cc960c1e8d2534")
PARAMETER = (13310, "e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1")
BASELINE = (324825, "5c67b3a3211dd6e9161621f017b2bb0448ef2be7234ddf811ab6f02cc0d23fa1")


def module(path, name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("consumer","native","baseline","restoration","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert all(x.is_absolute() for x in vars(a).values())
    assert not a.output.exists()
    a.output.mkdir(parents=True)
    here=Path(__file__).absolute().parent
    qpath=here.parent/"source_parameter125127/qualify.py"
    raw=qpath.read_bytes()
    import hashlib
    assert len(raw)==PARAMETER[0] and hashlib.sha256(raw).hexdigest()==PARAMETER[1]
    Q=module(qpath,"_metadata_generation_original_inputs")
    inputs=Q.Inputs()
    inputs.bind(Path(__file__).absolute())
    inputs.bind(qpath,PARAMETER[1])
    old=inputs.bind(here/"qualify.py",ORIGINAL[1])
    assert len(old)==ORIGINAL[0]
    restored=json.loads(inputs.bind(a.restoration/"report.json"))
    assert restored["status"]=="PASS_EXACT_CONTENT_NEW_IDENTITIES"
    assert restored["new_consumer"]==str(a.consumer)
    assert restored["original_accepted_inputs"]==979
    assert restored["historical_identity_continuity_claimed"] is False
    assert restored["old_consumer_written"] is False
    mapping=json.loads(inputs.bind(a.restoration/"input-path-mapping.json"))
    current=json.loads(inputs.bind(a.restoration/"current-accepted-inputs.json"))
    assert len(mapping)==len(current)==979
    old_consumer=Path(restored["old_consumer"])
    for old_path,row in mapping.items():
        path=Path(row["path"])
        expected=a.consumer/Path(old_path).relative_to(old_consumer) if Path(old_path).is_relative_to(old_consumer) else Path(old_path)
        assert path==expected and str(path) in current
        for key in ("bytes","sha256","mode"):
            assert current[str(path)][key]==row["expected_bytes_sha_mode"][key]
        inputs.pinned(path,current[str(path)])
        assert inputs.records[str(path)]==current[str(path)]
    baseline_raw=inputs.bind(a.baseline,BASELINE[1])
    assert len(baseline_raw)==BASELINE[0]
    baseline=json.loads(baseline_raw)
    calls=[]
    def remap(path,pin):
        row=mapping[str(path)]
        assert all(row["expected_bytes_sha_mode"][k]==pin[k] for k in ("bytes","sha256","mode"))
        actual=Path(row["path"])
        inputs.pinned(actual,current[str(actual)])
        calls.append(dict(original=str(path),physical=str(actual),bytes=pin["bytes"],sha256=pin["sha256"]))
        return actual
    before=b"        inputs.pinned(Path(path), row)"
    after=b"        inputs.pinned(RESTORED_PRIOR_INPUT(Path(path), row), row)"
    assert old.count(before)==1 and after not in old
    derived=old.replace(before,after,1)
    assert derived.replace(after,before,1)==old
    source_before=a.output/"original-qualify.py"
    source_after=a.output/"generation-qualify.py"
    for path,raw in ((source_before,old),(source_after,derived)):
        with path.open("xb") as stream:stream.write(raw)
        inputs.bind(path)
    active=Q.module(here/"qualify.py",derived,"_metadata10_generation_full33",source_after)
    active.RESTORED_PRIOR_INPUT=remap
    saved=list(sys.argv)
    try:
        sys.argv=[str(source_after),"--consumer",str(a.consumer),"--native",str(a.native),
                  "--baseline",str(a.baseline),"--output",str(a.output/"actual-source33")]
        code=active.main()
    finally:
        sys.argv[:]=saved
    result=json.loads(inputs.bind(a.output/"actual-source33/report.json"))
    assert code==1 and result["status"]=="PASS_METADATA10_SOURCE_BINDING_OTHER17_HELD"
    assert result["after"]["passed"]==16 and result["after"]["failed"]==17
    assert len(calls)==len(baseline["inputs"])
    assert set(r["original"] for r in calls)==set(baseline["inputs"])
    inputs.recheck()
    Q.save(a.output/"path-binding.json",dict(schema="heptatorch.source33.metadata-generation.path-binding.v1",
        before=before.decode(),after=after.decode(),
        original=dict(bytes=len(old),sha256=Q.sha(old)),
        derived=dict(bytes=len(derived),sha256=Q.sha(derived)),
        whole_original_inverse_exact=True,all_original_predicates_unchanged=True,
        baseline_inputs_mapped=calls,old_consumer=str(old_consumer),new_consumer=str(a.consumer),
        historical_physical_identity_continuity_claimed=False))
    Q.save(a.output/"inputs-after.json",inputs.records)
    report=dict(schema="heptatorch.source33.metadata10.recovered-generation.qualification.v1",
        status="PASS_REBOUND_METADATA_SOURCE16_OTHER17_HELD",source_gate_exit_code=code,
        passed=16,held=17,original_stages=33,original_groups=35,original_cases=16365,
        mandatory_f64_cases=1124,mandatory_f64_sessions=1175,
        physical_consumer=str(a.consumer),baseline_report_sha256=Q.sha(baseline_raw),
        whole_original_qualifier_inverse_exact=True,only_historical_input_paths_rebound=True,
        original_observers_reference_and_compare_unchanged=True,
        historical_physical_identity_continuity_claimed=False,
        new_input_generation_unchanged=True,numerical_qualification=False,default_promotion_qualified=False,
        result=result,path_binding=dict(bytes=(a.output/"path-binding.json").stat().st_size,
                                       sha256=Q.sha((a.output/"path-binding.json").read_bytes())))
    Q.save(a.output/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","passed","held","new_input_generation_unchanged")}),flush=True)
    return code


if __name__=="__main__":
    raise SystemExit(main())
