#!/usr/bin/env python3
"""One isolated fixed-wheel child; complete diagnostics precede every status."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C


def source_inputs(contract_sha256):
    env = C.sources(contract_sha256, reference=not bool(sys.flags.no_site))
    modules = C.modules(env)
    C.need(C.ROOT / env["declaration"]["entry_points"]["worker"] == Path(__file__).resolve(),
           "the derived worker binds its own complete source")
    return env, modules


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    C.environment(torch=True)
    env, modules = source_inputs(args.contract_sha256)
    output = args.output.absolute()
    C.need(output.resolve() == output and not output.exists(),
           "fresh complete isolated reference output")
    output.mkdir(parents=True)
    retained = {}
    report = dict(schema="heptatorch.f64-binary-deep-saved.reference-worker.v1",
                  status="FAIL", contract=env["contract"], complete_observation=retained,
                  complete_secondary_failures=[], actual_Torch_executed=False,
                  native_executed=False, HIA_qualification_granted=False,
                  complete_inputs={})
    reference = None
    primary = None
    finish_entered = False
    try:
        reference = modules["private"].begin(env, output, Path(__file__))
        torch = reference["torch"]
        report["complete_private_binding"] = reference["binding"]
        report["oracle_provenance"] = reference["provenance"]
        C.need(str(torch.__version__) == "2.15.0+cpu" and
               torch.version.git_version == env["declaration"]["fixed_torch_git"] and
               torch.backends.cpu.get_cpu_capability() == torch._C._get_cpu_capability() == "AVX2" and
               torch.get_num_threads() == 1, "actual exact fixed-wheel dispatch and thread profile")
        report["actual_Torch_executed"] = True
        complete = modules["observer"].collect_reference(torch, reference["provenance"], retained)
        C.need(complete is retained and
               complete["status"] == "COMPLETE_FIXED_TORCH_DIAGNOSTIC_ONLY" and
               complete["case_count"] == 2 and complete["observation_count"] == 4 and
               complete["trace_companion_count"] == 2 and complete["defaults_restored"] is True and
               complete["native_executed"] is False and complete["numerical_qualification"] is False,
               "entire original observer result and restoration")
        raw = C.encode(complete)
        report["complete_observation_identity"] = C.identity(raw)
        C.F.write(output / "complete-observation.json", raw)
        saved = env["inputs"].bind(output / "complete-observation.json", C.identity(raw))
        C.decode(saved)
        C.need(saved == C.encode(complete), "full original encoded return, including any tuples")
        report["observation_saved_and_read_back"] = True
    except BaseException as exc:
        primary = exc
        report["complete_primary_failure"] = C.error(exc)
    finally:
        if reference is not None and not finish_entered:
            finish_entered = True
            try:
                modules["private"].finish(reference)
                report["original_private_finish_completed"] = True
            except BaseException as exc:
                report["complete_secondary_failures"].append(
                    dict(stage="original-private-finish", error=C.error(exc)))
                if primary is None:
                    primary = exc
                    report["complete_primary_failure"] = C.error(exc)
        try:
            report["complete_inputs_after"] = env["inputs"].recheck()
        except BaseException as exc:
            report["complete_secondary_failures"].append(
                dict(stage="whole-input-recheck", error=C.error(exc)))
            if primary is None:
                primary = exc
                report["complete_primary_failure"] = C.error(exc)
        report["complete_inputs"] = env["inputs"].rows
        if primary is None:
            report["status"] = "OBSERVED_COMPLETE_FIXED_TORCH_REFERENCE_ONLY"
        try:
            C.save_exact(output / "report.json", report)
        except BaseException as exc:
            if primary is not None:
                primary.add_note("complete worker report persistence also failed: " + repr(C.error(exc)))
                print(C.encode(report).decode("utf-8"), file=sys.stderr, flush=True)
            else:
                primary = exc
        if primary is not None:
            raise primary.with_traceback(primary.__traceback__)
    print(report["status"], flush=True)


if __name__ == "__main__":
    main()
