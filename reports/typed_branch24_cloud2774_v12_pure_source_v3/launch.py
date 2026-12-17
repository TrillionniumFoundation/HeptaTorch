#!/usr/bin/env python3
"""Supervise one pure child; the child itself forbids all subprocess and Torch use."""
import hashlib,importlib.util,inspect,json,sys
from pathlib import Path
SOURCE=Path("/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-pure-v2/source")
NATIVE_SOURCE=Path("/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-pure-pristine-v1/source")
ROOT=SOURCE.parent/'actual-pure-v3'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(p):
    b=Path(p).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
    with Path(p).open('x') as f:f.write(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real -I -S -B')
    supervisor=NATIVE_SOURCE/'process.py'
    need(pin(supervisor)['sha256']=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523','whole unchanged supervisor')
    spec=importlib.util.spec_from_file_location('branch24_original_pure_supervisor',supervisor);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
    command=[sys.executable,'-I','-S','-B',str(SOURCE/'reader.py'),'--source-manifest-sha256',"21ba8fd919e6719aa6be99ab6d60606aa1f0c40b0c24b32d942895ec79113ecc",'--native-source',str(NATIVE_SOURCE),'--native-run','/workspace/scratch/26f138161a0c/HeptaTorch-native-branch24-cloud-v12-v1/actual-native24-v2','--native-run-report-sha256',"6b93e5b481fc62261a3b8264db557fbb7031326821400cf6685596ea61bfe121",'--build','/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3','--output',str(ROOT/'pure24')]
    inspect.signature(process.execute).bind(command,ROOT/'process',1200,cwd=SOURCE,mirror_stderr=True)
    ROOT.mkdir(parents=True,exist_ok=False);(ROOT/'process').mkdir()
    save(ROOT/'launch.json',dict(actual_argv=sys.orig_argv,command=command,launcher=pin(__file__),supervisor=pin(supervisor),reader=pin(SOURCE/'reader.py')))
    receipt=process.execute(command,ROOT/'process',1200,cwd=SOURCE,mirror_stderr=True)
    passed=receipt.get('started') is True and receipt.get('exit_code')==0 and receipt.get('stdout_EOF') is True and receipt.get('stderr_EOF') is True and receipt.get('stderr_bytes')==0 and receipt.get('forced_cleanup') is False and not any(receipt.get(k) for k in ('timed_out','execution_error','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup'))
    report_path=ROOT/'pure24/report.json';pure=json.loads(report_path.read_bytes()) if report_path.exists() else None
    passed=bool(passed and pure and pure['status']=='PASS_COMPLETE_PURE_BRANCH24' and pure['cases_recomputed']==24 and pure['audit']==dict(process_events=0,torch_import_events=0))
    report=dict(status='PASS_SUPERVISED_COMPLETE_PURE_BRANCH24' if passed else 'FAIL_SUPERVISED_COMPLETE_PURE_BRANCH24',receipt=receipt,pure_report=pin(report_path) if report_path.exists() else None,supervisor_python_children=1,pure_child_created_processes=0 if passed else None,native_executed=False,Torch_executed=False)
    save(ROOT/'report.json',report)
    print(json.dumps(dict(status=report['status'],exit_code=receipt.get('exit_code'),output=str(ROOT)),sort_keys=True),flush=True)
    return 0 if passed else 1
if __name__=='__main__':raise SystemExit(main())
