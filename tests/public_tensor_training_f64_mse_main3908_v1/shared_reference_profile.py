"""Apply the same strict profile to the separate shared-Parameter addendum."""
import os
import traceback

FIXED_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def _error(error):
    return dict(type=type(error).__qualname__, message=str(error),
                complete_traceback="".join(traceback.format_exception(
                    type(error), error, error.__traceback__)))


def collect_profiled_shared_reference(torch, population, provenance, observer, retained):
    """The parent first admits the private wheel and owns process/stream custody.

    retained is a fresh caller-owned dict retained and persisted even if this
    function raises. No native HIA execution or numeric qualification occurs here.
    """
    if type(retained) is not dict or retained:
        raise ValueError("fresh caller-owned complete reference retention required")
    retained.update(status="ENTERED",primary_present=False,secondary=[],
                    complete_observer_return=None,profile=None)
    before_dtype = before_threads = None
    primary = None
    try:
        before_dtype = torch.get_default_dtype()
        before_threads = torch.get_num_threads()
        if torch.version.git_version != FIXED_GIT:
            raise ValueError("exact fixed Torch source identity")
        checks=provenance.get("checks")
        if (provenance.get("status") != "PASS" or not isinstance(checks,dict)
                or len(checks) != 11
                or not all(type(value) is bool and value for value in checks.values())):
            raise ValueError("the complete original eleven fixed-wheel provenance requirements")
        if os.environ.get("ATEN_CPU_CAPABILITY") != "avx2":
            raise ValueError("the exact original custody avx2 environment initialization is required")
        capability = torch.backends.cpu.get_cpu_capability()
        if capability != torch._C._get_cpu_capability() or capability != "AVX2":
            raise ValueError("the original public/private AVX2 dispatch and four-lane sum are required")
        torch.set_num_threads(1)
        torch.set_default_dtype(torch.float32)
        if torch.get_num_threads() != 1 or torch.get_default_dtype() is not torch.float32:
            raise ValueError("exact serial reference and F32 scalar-step defaults")
        profile = dict(
            profile_id="x86-avx2-f64-sum-ilp4-serial-v1",
            reported_CPU_capability=capability,effective_sum_lanes=4,
            original_custody_ATEN_CPU_CAPABILITY="avx2",
            complete_original_provenance_requirements=11,
            ordinary_REGISTER_DISPATCH_AVX512_null_falls_back_to_AVX2=True,
            num_threads=1,scalar_step_default="torch.float32",
            complete_Torch_configuration=torch.__config__.show(),
            fixed_source_git=FIXED_GIT,
            actual_wheel_admission_owned_by_parent=True)
        retained["profile"] = profile
        result = observer(torch,population,provenance)
        retained["complete_observer_return"] = result
        if (result.get("complete") is not True
                or result.get("schema") != "heptatorch.f64-mse.shared-linear-observation.v1"
                or result.get("complete_population") != population
                or population.get("case_count") != 1
                or len(result.get("complete_observation",{}).get("complete_steps",())) != 2
                or result.get("original_fixed21_changed") is not False
                or torch.get_num_threads() != 1
                or torch.version.git_version != FIXED_GIT):
            raise ValueError("entire separate shared-Parameter reference observer failed")
        retained["status"]="COMPLETE_REFERENCE_OBSERVATIONS_PENDING_RESTORATION"
    except BaseException as error:
        primary=error
        retained.update(status="FAILED_REFERENCE_PROFILE",primary_present=True,
                        complete_primary=_error(error))
    finally:
        restores = []
        if before_dtype is not None:
            restores.append(("default-dtype",lambda:torch.set_default_dtype(before_dtype)))
        if before_threads is not None:
            restores.append(("threads",lambda:torch.set_num_threads(before_threads)))
        for stage,restore in restores:
            try:
                restore()
            except BaseException as error:
                retained["secondary"].append(dict(stage=stage,complete_error=_error(error)))
        retained["defaults_restored"] = False
        try:
            retained["defaults_restored"] = (
                not retained["secondary"]
                and (before_dtype is None or torch.get_default_dtype() is before_dtype)
                and (before_threads is None or torch.get_num_threads()==before_threads))
        except BaseException as error:
            retained["secondary"].append(dict(stage="verify-restoration",complete_error=_error(error)))
        if not retained["defaults_restored"]:
            retained["status"]="FAILED_REFERENCE_PROFILE_RESTORATION"
    if primary is not None:
        # The original exception object and traceback survive secondary failures.
        for secondary in retained["secondary"]:
            try:
                primary.add_note("reference restoration also failed: "+repr(secondary))
            except BaseException:
                pass
        retained["complete_primary"]=_error(primary)
        raise primary.with_traceback(primary.__traceback__)
    if not retained["defaults_restored"]:
        error=RuntimeError("reference profile restoration failed; complete retained result is required")
        retained.update(primary_present=True,complete_primary=_error(error))
        raise error
    retained["status"]="COMPLETE_PROFILED_REFERENCE_OBSERVATIONS_ONLY"
    return dict(schema="heptatorch.f64-mse.profiled-shared-reference.v1",
                complete=True,profile=retained["profile"],
                complete_observations=retained["complete_observer_return"],
                defaults_restored=True,native_executed=False,numeric_qualified=False)
