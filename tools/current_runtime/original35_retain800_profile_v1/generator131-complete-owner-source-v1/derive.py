#!/usr/bin/env python3
"""Derive two complete source-proof adapters; execute no compiler or runtime."""
import hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=HERE/"candidate-tests/current_runtime_generator_owner_inverse.py"
    raw=p.read_bytes();s=importlib.util.spec_from_file_location("generator131_whole_owner_inverse",p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    records={}
    def bind(path,expected=None):
        path=Path(path);v=path.read_bytes();h=hashlib.sha256(v).hexdigest()
        assert expected is None or h==expected
        records[str(path)]=dict(bytes=len(v),sha256=h,mode=path.stat().st_mode&0o7777);return v
    bind(p);proof={}
    for name,fn in (("current_runtime_generator_binding.py",m.derive_binding),("current_runtime_generator_fixtures.py",m.derive_fixtures)):
        old=bind(m.BASIS/name);new,inv=fn(old,hashlib.sha256(raw).hexdigest())
        target=HERE/"candidate-tests"/name
        with target.open("xb")as f:f.write(new)
        target.chmod(0o644);assert target.read_bytes()==new;proof[name]=inv
    actual=bind(m.BASIS/"actual-owners.hepta")
    restored,proof["owners.hepta"]=m.restore_owner(actual,bind)
    assert restored==bind(m.BASIS/"canonical-owners.hepta")
    old,inv=m.restore_binding(bind(HERE/"candidate-tests/current_runtime_generator_binding.py"),bind)
    assert old==bind(m.BASIS/"current_runtime_generator_binding.py")and inv==proof["current_runtime_generator_binding.py"]
    report=dict(schema="heptatorch.original-generator131.complete-owner-source-adapter.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_ONLY",source_inverse=proof,inputs=records,
        original131_cases_modified=False,current31_objects_changed=False,native_or_Torch_executed=False,
        historical_application_substituted=False,whole35_status="OPEN",full_pytorch_rewrite_complete=False)
    with(HERE/"source-inverse.json").open("x")as f:f.write(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k]for k in("status","original131_cases_modified","current31_objects_changed","native_or_Torch_executed")}))
if __name__=="__main__":main()
