#!/usr/bin/env python3
"""Execute unchanged original96 native and complete pure gates on fresh desktop2831."""
import hashlib,importlib.util,json,os,shutil,sys,time,traceback
from pathlib import Path
BASE=Path("/data/heptatorch-view2831-c10d");ROOT=BASE/"HeptaTorch"
FIXED=ROOT/"tests/fixed_torch_ci_v2"
ACTUAL=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/actual-reference96")
ENVIRONMENT=Path("/data/heptatorch-view2776-c10d/fresh-directview96-v2/execution-v1/complete-environment/environment/environment.json")
BASIS=Path("/data/heptatorch-view2776-c10d/normal4-complete-restored-v1")
NAMESPACE=ROOT/"tests/typed_clone_view2831_v1"
OUTPUT=BASE/"execution-original96-v1"
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name,sha256=None):
    before=pin(path)
    if sha256 is not None:need(before["sha256"]==sha256,"whole original module before import")
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"whole loaded source unchanged");return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized full original gate")
    need(shutil.disk_usage(BASE).free>=25*(1<<30),"original25 GiB free-space floor")
    OUTPUT.mkdir(exist_ok=False)
    common=load(FIXED/"common.py","original96_complete_process_common","a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471")
    inputs=common.source_manifest(FIXED,"39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46")
    for path in [Path(__file__).resolve(),BASE/"native96-source-and-build-preflight.json",
                 NAMESPACE/"binding.py",*(NAMESPACE/"bounded_reader_v5").glob("*.py")]:
        inputs[str(path)]=common.identity(path)
    custody=load(FIXED/"custody.py","original96_complete17467_custody","80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189")
    supervisor=load(FIXED/"basis-process.py","original96_complete_process_supervisor")
    binding=load(NAMESPACE/"binding.py","original96_full_new2831_build",
                 "f6f9e7a05b2792e7c026f7031093cbc33ba0bb5bf8496f39cbe6970df53e5393")
    preflight=json.loads(common.read(BASE/"native96-source-and-build-preflight.json"))
    need(preflight["status"]=="PASS_COMPLETE_2831_ORIGINAL96_ADAPTER_SOURCE_AND_BUILD_ONLY",
         "complete original case loop and new full reader source preparation")
    report=dict(schema="heptatorch.typed-view2831.original96-full-execution.v1",
        status="FAIL_COMPLETE_SAME_PHYSICAL_REFERENCE_AND_2831_NATIVE96_AND_PURE",
        source_sha256=SOURCE,native_sha256=NATIVE,prior_native_PASS_transferred=False,
        original_physical_reference_reused_only_after_complete_current_custody_check=True,
        original_reference_actual_Torch_execution_repeated=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,processes={})
    started=time.monotonic()
    try:
        environment_pin=pin(ENVIRONMENT)
        need(environment_pin==dict(bytes=1856,sha256="3dc1bc7a817c64bdb3a56b096745f8c68c559d6ae537fff193133d6ce1895153"),
             "entire original physical reference environment manifest")
        expected=json.loads(common.read(ACTUAL/"complete-private-before.json"))
        before=custody.verify(ENVIRONMENT,environment_pin["sha256"])
        need(before==expected,"all17467 current physical files and original12567 official members")
        common.save(OUTPUT/"complete-private-before.json",before)
        report["complete_private_before"]=common.identity(OUTPUT/"complete-private-before.json")
        del before,expected
        build=binding.bind(BASE/"cold-desktop-v1/native/build.json",BASE/"cold-desktop-v1/native/heptatorch")
        common.save(OUTPUT/"complete-build-before.json",build)
        report["complete_build_before"]=common.identity(OUTPUT/"complete-build-before.json")
        entry=NAMESPACE/"bounded_reader_v5/native96_run.py"
        shared=[str(Path(sys.executable).resolve(strict=True)),"-I","-S","-B",str(entry),
          "--repository",str(ROOT),"--binary",str(BASE/"cold-desktop-v1/native/heptatorch"),
          "--build-report",str(BASE/"cold-desktop-v1/native/build.json"),"--basis-restored",str(BASIS)]
        def run(name,extra,expected_status):
            directory=OUTPUT/(name+"-process");directory.mkdir()
            argv=shared+extra
            common.save(directory/"request-intent.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=3600))
            receipt=supervisor.execute(argv,directory,3600,cwd=ROOT)
            report["processes"][name]=receipt
            need(common.complete_receipt(receipt,argv)
                 and json.loads(common.read(directory/"runner.json"))==receipt,
                 "complete original process receipt and both EOF: "+name)
            for channel in ("stdout","stderr"):
                need(common.simple(common.identity(directory/("runner."+channel)))==
                     dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),
                     "whole original process stream: "+name+"/"+channel)
            result_path=OUTPUT/name/"coordinator-report.json"
            result=json.loads(common.read(result_path))
            need(result["status"]==expected_status,"actual complete original native/pure outcome")
            need(result["source"]==SOURCE and result["native"]==NATIVE
                 and result["frames"]==5232 and result["owners"]==7152
                 and result["complete_logical_owner_bytes"]==4999419648,
                 "every predeclared original frame and complete physical Owner observation")
            report[name]=dict(path=str(result_path),**pin(result_path),result=result)
            print(json.dumps(dict(stage=name,status=result["status"],frames=result["frames"],owners=result["owners"]),sort_keys=True),flush=True)
            return result
        native=run("native96",["--mode","native","--actual",str(ACTUAL),"--output",str(OUTPUT/"native96"),
            "--build-binding",str(NAMESPACE/"binding.py")],"PASS_COMPLETE_2831_ORIGINAL_DIRECTVIEW96_NATIVE")
        need(native["actual_native_executed"] is True
             and native["counters"]==dict(cases=96,view_calls=96,clone_calls=192,backward_calls=384,
                                        retention_calls=384,early_public_view_releases=48),
             "all original96 numerical operations actually executed on2831")
        pure=run("pure96",["--mode","replay","--native-root",str(OUTPUT/"native96"),
            "--output",str(OUTPUT/"pure96")],"PASS_COMPLETE_2831_ORIGINAL_DIRECTVIEW96_RAW_REPLAY")
        need(pure["cases"]==96 and pure["children_started_by_pure_reader"]==0
             and pure["complete_original_raw_replay"] is True
             and pure["original_owner_consumption_sets_preserved_after_cache_release"] is True,
             "all96 complete original pure loops and no child")
        after=custody.verify(ENVIRONMENT,environment_pin["sha256"])
        need(after==json.loads(common.read(ACTUAL/"complete-private-before.json"))
             ==json.loads(common.read(OUTPUT/"complete-private-before.json")),
             "all complete original reference custody retained after native and pure")
        common.save(OUTPUT/"complete-private-after.json",after)
        report["complete_private_after"]=common.identity(OUTPUT/"complete-private-after.json")
        del after
        need(binding.bind(BASE/"cold-desktop-v1/native/build.json",BASE/"cold-desktop-v1/native/heptatorch")==build,
             "all14 production inputs and every54-object complete cold artifact unchanged")
        common.save(OUTPUT/"complete-build-after.json",build)
        common.unchanged(inputs)
        report.update(status="PASS_COMPLETE_SAME_PHYSICAL_REFERENCE_AND_2831_NATIVE96_AND_PURE",
            cases=96,frames=5232,owners=7152,complete_logical_owner_bytes=4999419648,
            original_reference_files=17467,official_wheel_members=12567,
            complete_physical_reference_before_after_equal=True,
            all_original_eleven_and96_reference_predicates_rechecked_by_original_admission=True,
            native96_qualified=True,pure96_qualified=True,
            original96_full_build_before_after_equal=True,source_inputs=inputs,
            elapsed_seconds=time.monotonic()-started)
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        common.save(OUTPUT/"execution-report.json",report)
        raise
    common.save(OUTPUT/"execution-report.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","frames","owners","complete_logical_owner_bytes","elapsed_seconds")},sort_keys=True),flush=True)
if __name__=="__main__":main()
