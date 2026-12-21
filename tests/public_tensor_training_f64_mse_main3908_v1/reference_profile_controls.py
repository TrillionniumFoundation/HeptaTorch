#!/usr/bin/env python3
"""NON_NATIVE controls for the exact profile wrapper and original environment.
Only a declared fake Torch object and synthetic observer return are executed.
"""
import argparse
import json
import os
from pathlib import Path
from types import SimpleNamespace

KEYS=("python_matches","platform_matches","version_backend_matches",
      "git_matches_oracle_build_pin","distribution_version_matches","direct_url_matches",
      "direct_url_archive_sha256_matches","pip_report_url_matches",
      "pip_report_archive_sha256_matches","pip_report_version_matches","pip_report_requested")


class FakeTorch:
    def __init__(self):
        self.float32=object()
        self.float64=object()
        self.dtype=self.float64
        self.threads=7
        self.capability="AVX2"
        self.private_capability="AVX2"
        self.version=SimpleNamespace(git_version="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e")
        self.backends=SimpleNamespace(cpu=SimpleNamespace(get_cpu_capability=lambda:self.capability))
        self._C=SimpleNamespace(_get_cpu_capability=lambda:self.private_capability)
        self.__config__=SimpleNamespace(show=lambda:"NON_NATIVE_DECLARED_FAKE_TORCH")
        self.fail_restore=False
        self.changes=[]

    def get_default_dtype(self):
        return self.dtype

    def get_num_threads(self):
        return self.threads

    def set_default_dtype(self,value):
        self.changes.append(("dtype",value is self.float32))
        if self.fail_restore and value is self.float64:
            raise RuntimeError("NON_NATIVE_RESTORE_DTYPE_FAILURE")
        self.dtype=value

    def set_num_threads(self,value):
        self.changes.append(("threads",value))
        if self.fail_restore and value==7:
            raise RuntimeError("NON_NATIVE_RESTORE_THREAD_FAILURE")
        self.threads=value


def load(raw):
    scope={"__name__":"mse_profile_non_native_controls"}
    exec(compile(raw,"<exact-profile-source>","exec",dont_inherit=True),scope,scope)
    return scope["collect_profiled_reference"]


def run(before_raw,after_raw):
    before,after=load(before_raw),load(after_raw)
    rows=[]
    def trial(name,implementation,environment,configure,expected,observer_error=False,bad_count=False):
        torch=FakeTorch()
        provenance=dict(status="PASS",checks={key:True for key in KEYS})
        configure(torch,provenance)
        retained={}
        sentinel=RuntimeError("NON_NATIVE_EXACT_ORIGINAL_OBSERVER_THROW")
        def observe(t,population,p):
            if observer_error:
                raise sentinel
            return dict(complete=True,complete_observations=[{"ordinal":i} for i in range(20 if bad_count else 21)],
                num_threads=t.get_num_threads(),torch_git_version=t.version.git_version,
                complete_population=population,complete_parent_environment_provenance=p)
        present="ATEN_CPU_CAPABILITY" in os.environ
        old=os.environ.get("ATEN_CPU_CAPABILITY")
        primary=None
        result=None
        try:
            if environment is None:
                os.environ.pop("ATEN_CPU_CAPABILITY",None)
            else:
                os.environ["ATEN_CPU_CAPABILITY"]=environment
            try:
                result=implementation(torch,{"NON_NATIVE_POPULATION":True},provenance,observe,retained)
            except BaseException as error:
                primary=error
        finally:
            if present:
                os.environ["ATEN_CPU_CAPABILITY"]=old
            else:
                os.environ.pop("ATEN_CPU_CAPABILITY",None)
        if expected=="PASS":
            passed=(primary is None and result["complete"] is True
                and retained["status"]=="COMPLETE_PROFILED_REFERENCE_OBSERVATIONS_ONLY"
                and retained["defaults_restored"] is True
                and torch.dtype is torch.float64 and torch.threads==7)
        elif expected=="ORIGINAL_THROW":
            passed=(primary is sentinel and retained["primary_present"] is True
                    and retained["complete_primary"]["message"]==str(sentinel))
        else:
            passed=(primary is not None and retained["primary_present"] is True
                    and result is None)
        if bad_count:
            passed=passed and len(retained["complete_observer_return"]["complete_observations"])==20
        if torch.fail_restore:
            passed=passed and len(retained["secondary"])==2
        row=dict(name=name,classification="NON_NATIVE_EXACT_PROFILE_WITH_FAKE_TORCH",
                 expected=expected,passed=passed,original_throw_identity_preserved=primary is sentinel,
                 complete_retained=retained,complete_return=result,
                 complete_changes=torch.changes,
                 complete_exception=None if primary is None else dict(type=type(primary).__qualname__,message=str(primary)))
        rows.append(row)
        if not passed:
            raise AssertionError(json.dumps(row,sort_keys=True))
    none=lambda t,p:None
    trial("old-wrapper-rejects-original-custody-avx2",before,"avx2",none,"REFUSE")
    trial("new-wrapper-accepts-exact-original-custody-avx2",after,"avx2",none,"PASS")
    trial("missing-original-environment",after,None,none,"REFUSE")
    trial("other-capability-override",after,"avx512",none,"REFUSE")
    trial("original-provenance-failed",after,"avx2",lambda t,p:p.update(status="FAIL"),"REFUSE")
    trial("missing-one-original-check",after,"avx2",lambda t,p:p["checks"].pop(KEYS[0]),"REFUSE")
    trial("integer-check-not-bool",after,"avx2",lambda t,p:p["checks"].update({KEYS[0]:1}),"REFUSE")
    trial("public-capability-changed",after,"avx2",lambda t,p:setattr(t,"capability","AVX512"),"REFUSE")
    trial("private-capability-changed",after,"avx2",lambda t,p:setattr(t,"private_capability","DEFAULT"),"REFUSE")
    trial("wrong-fixed-git",after,"avx2",lambda t,p:setattr(t.version,"git_version","OTHER"),"REFUSE")
    trial("whole-incomplete-observer-return-retained",after,"avx2",none,"REFUSE",bad_count=True)
    trial("successful-observation-restoration-failure",after,"avx2",
          lambda t,p:setattr(t,"fail_restore",True),"REFUSE")
    trial("original-observer-throw-restores-defaults",after,"avx2",none,"ORIGINAL_THROW",observer_error=True)
    trial("original-throw-before-two-restoration-failures",after,"avx2",
          lambda t,p:setattr(t,"fail_restore",True),"ORIGINAL_THROW",observer_error=True)
    return dict(schema="heptatorch.f64-mse.profile-controls.v1",
                classification="NON_NATIVE_EXACT_WRAPPER_WITH_FAKE_TORCH",
                actual_Torch=False,actual_native=False,model_cases=len(rows),
                all_passed=True,complete_results=rows)


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--before",type=Path,required=True)
    parser.add_argument("--after",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=run(args.before.read_bytes(),args.after.read_bytes())
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n","utf-8")
    print(result["classification"],result["model_cases"],flush=True)


if __name__=="__main__":
    main()
