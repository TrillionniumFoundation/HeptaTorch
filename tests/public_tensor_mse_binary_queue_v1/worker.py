#!/usr/bin/env python3
# SOURCE-recovery-v2: explicit successor; old interrupted freeze remains UNKNOWN.
"""One isolated actual backend for the independent exact-word mse-binary20 diagnostic."""
import argparse
import importlib
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

def source_inputs(diagnostic_sha,backend):
    """Only complete immutable bindings; never constructs a backend or starts a process."""
    C.need(backend in ("native","reference"),"two explicit pure loader contexts")
    env=C.sources(diagnostic_sha,reference=not bool(sys.flags.no_site))
    M=C.diagnostic_modules(env)
    plan=C.decode(env["inputs"].read(C.relative(C.ROOT,env["diagnostic"]["population_plan"]["path"]),
                                     env["diagnostic"]["population_plan"]))
    C.need(len(M["observer"].specifications(plan))==20,"complete independent population")
    return env,M,plan


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--diagnostic-sha256",required=True)
    for name in ("installation","build","dtype-runtime","repository","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--backend",choices=("native","reference"),required=True)
    p.add_argument("--side",choices=("a","b"),required=True)
    a=p.parse_args()
    C.environment(torch=a.backend=="reference")
    env,modules,plan=source_inputs(a.diagnostic_sha256,a.backend);inputs=env["inputs"]
    image=C.admit(env,modules,a.installation)
    C.need(a.repository.absolute().resolve(strict=True)==a.repository.absolute()
        ==image["native_source_repository"],"canonical exact installed active native repository")
    out=a.output.absolute()
    C.need(out.resolve()==out and not out.exists(),"fresh actual typed-cumsum worker output")
    out.mkdir(parents=True)
    report=dict(schema="heptatorch.mse-binary-queue.actual-worker.v1",status="FAIL",
        family="mse-binary20",backend=a.backend,side=a.side,cases=[],case_outputs=[],
        complete_Owner_journals=[],contract=env["contract"],
        diagnostic=env["diagnostic_identity"],
        image_binding=image["binding_identity"],source=image["candidate_source"],
        native=image["proof"]["native"],old_image_qualification_transferred=False,
        original224_qualification_transferred=False,actual_native_executed=False,
        actual_Torch_executed=False,complete_inputs={})
    backend=reference=None;primary=None;reference_finish_entered=False
    try:
        B=modules["backends"]
        if a.backend=="native":
            package=image["installed_package"]
            C.need(not any(n=="heptatorch" or n.startswith("heptatorch.") for n in sys.modules),
                   "fresh exact public package import")
            sys.path.insert(0,str(package))
            ht=importlib.import_module("heptatorch")
            C.need(Path(ht.__file__).resolve()==package/"heptatorch/__init__.py",
                   "only the newly admitted installed package entry")
            for name,module in list(sys.modules.items()):
                if name=="heptatorch" or name.startswith("heptatorch."):
                    path=Path(module.__file__).resolve(strict=True)
                    C.need(path.is_relative_to(package),"complete same-package import origin")
                    inputs.read(path,image["public"]["installed_package"][path.relative_to(package).as_posix()])
            backend=B.NativeBackend(ht,a.build,a.dtype_runtime,a.repository,a.side,out/"native",C)
            C.need(backend.runtime._spec["source"]==image["candidate_source"]
                and backend.runtime._spec["native"]==image["proof"]["native"],
                "actual Owner loads precisely the newly admitted image")
        else:
            reference=modules["private_reference"].begin(env,out,Path(__file__))
            torch=reference["torch"]
            C.need(str(torch.__version__)=="2.15.0+cpu"
                and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                and torch.backends.cpu.get_cpu_capability()==torch._C._get_cpu_capability()=="AVX2"
                and torch.get_num_threads()==1,"complete fixed Torch CPU version, commit and dispatch")
            backend=B.TorchBackend(torch)
            report["oracle_provenance"]=reference["provenance"]
            report["complete_private_binding"]=reference["binding"]
        def persist(ordinal,name,value):
            fact=C.write(out/"cases"/("%03d.json"%ordinal),value)
            report["cases"].append(value);report["case_outputs"].append(fact)
            return fact
        if a.backend=="reference":
            retained={}
            report["complete_reference_profile"]=retained
            def observe_reference(torch,population,provenance):
                complete=modules["observer"].observe(C,modules["actions"],backend,population,persist,report)
                return dict(complete=True,complete_observations=report["complete_population_progress"],
                    num_threads=torch.get_num_threads(),torch_git_version=torch.version.git_version,
                    complete_population_observation=complete)
            profiled=modules["reference_profile"].collect_profiled_binary(
                reference["torch"],plan,reference["provenance"],observe_reference,retained)
            report["complete_reference_profile_return"]=profiled
            complete=profiled["complete_observations"]["complete_population_observation"]
        else:
            complete=modules["observer"].observe(C,modules["actions"],backend,plan,persist,report)
        report["complete_population_observation"]=complete
        expected=20
        C.need(len(report["cases"])==len(report["case_outputs"])==expected
            and all(row["status"]=="COMPLETE_CASE_SAVED" for row in report["complete_population_progress"]),
            "all complete original/new case results were confirmed before their successors")
        backend.close()
        if a.backend=="native":
            for runtime,root in backend.runtimes:
                native=C.decode(inputs.read(root/"runtime.json"))
                terminal=C.decode(inputs.read(root/"runtime-state.json"))
                saved=C.decode(inputs.read(root/"request-events-readback.json"))
                J=image["journal"]
                fresh=J.read_event_log(root/"request-events.jsonl",saved["identity"],require_terminal=True)
                inputs.read(root/"request-events.jsonl",saved["identity"])
                C.need(native["status"]=="CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
                    and native["closed"] is True and native["broken_transport"] is False
                    and native["native_exit_code"]==0 and native["errors"]==[]
                    and native["native"]==image["proof"]["native"]
                    and native["source"]==image["candidate_source"]
                    and fresh==saved and fresh["complete_request_events"]==native["complete_request_events"]
                    and fresh["started"]==fresh["finished"]==native["native_frames"]
                    and fresh["open_ordinal"] is None,
                    "every original Owner has whole EOF/exit/events with no omitted failure")
                report["complete_Owner_journals"].append(dict(root=str(root),runtime=native,
                    terminal=terminal,complete_event_readback=fresh))
            expected_owners=1
            C.need(len(backend.runtimes)==expected_owners,
                   "all original Owners; binary regressions introduce no redundant foreign session")
        else:
            reference_finish_entered=True
            modules["private_reference"].finish(reference)
        modules["image"].recheck(C,env,image)
        report.update(status="OBSERVED_COMPLETE_MSE_BINARY20_WORKER",
            actual_native_executed=a.backend=="native",actual_Torch_executed=a.backend=="reference",
            complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary=error;report["failure"]=C.error(error)
        if backend is not None and hasattr(backend,"typed_cumsum_partial"):
            report["complete_failed_typed_case"]=backend.typed_cumsum_partial
        raise
    finally:
        if backend is not None:
            try:
                backend.close(primary)
            except BaseException as error:
                report["cleanup_failure"]=C.error(error);report["status"]="FAIL"
                if primary is None:
                    primary=error
                else:
                    primary.add_note("complete actual backend cleanup also failed: "+repr(error))
        if reference is not None and not reference_finish_entered:
            try:
                reference_finish_entered=True
                modules["private_reference"].finish(reference)
            except BaseException as error:
                report["reference_finish_failure"]=C.error(error)
                if primary is not None:
                    primary.add_note("original reference custody finish also failed: "+repr(error))
                else:
                    primary=error
        report["complete_inputs"]=inputs.rows
        try:
            C.write(out/"report.json",modules["records"].pack(C,report))
        except BaseException as error:
            if primary is not None:
                primary.add_note("whole worker report persistence also failed: "+repr(error))
            else:
                raise
        if primary is not None and sys.exception() is None:
            raise primary
    print(report["status"],flush=True)

if __name__=="__main__":
    main()
