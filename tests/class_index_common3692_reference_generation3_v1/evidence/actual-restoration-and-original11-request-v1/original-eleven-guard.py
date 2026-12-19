import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ARGV=['/usr/bin/python3.12', '-I', '-S', '-B', '/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/run.py', '--environment', '/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json', '--environment-sha256', 'b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241', '--output', '/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/original-eleven-v1']
ROOT=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1')
FIXED=Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'original ordinary single-link source')
    raw=path.read_bytes();b=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'whole stable source')
    return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original real isolated coordinator flags')
need(ROOT.resolve(strict=True)==ROOT and ROOT.is_dir() and not ROOT.is_symlink(),'same actual independent project generation')
need(not (ROOT/'original-eleven-v1').exists() and not (ROOT/'original-eleven-v1').is_symlink(),'unique new original eleven output')
need(pin(read(FIXED/'common.py'))==dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'),'complete original common')
spec=importlib.util.spec_from_file_location('ND192_generation3_original11_common',FIXED/'common.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
inputs=C.source_manifest(FIXED,'39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46')
need(len(inputs)==11,'all eleven complete original producer sources')
need(pin(read(FIXED/'run.py'))==dict(bytes=7674,sha256='3e9906ce56ac98d9c498fbefb3576663bf9745f8d387291e3905666189c3512c') and pin(read(FIXED/'observe.py'))==dict(bytes=7112,sha256='c16cdfffe3ac83bfc3bdc481b87d6af306f52044258b8ce99002e41efb648ddd'),'unchanged entire original coordinator and eleven observer')
environment_path=Path(ARGV[ARGV.index('--environment')+1]);raw=read(environment_path)
need(pin(raw)==dict(bytes=1837,sha256='b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241'),'complete actual new environment')
environment=json.loads(raw)
need(environment['root']==str(ROOT/'environment-v1') and environment['private_files']==17467 and environment['official_installed_members']==12567,'actual complete new population')
restore_path=ROOT/'environment-v1/restoration-report.json';restore_raw=read(restore_path)
need(pin(restore_raw)==environment['restoration_report'],'whole actual restoration report')
restore=json.loads(restore_raw)
need(restore['status']=='PASS_COMPLETE_ORIGINAL17467_AND_OFFICIAL12567_NEW_CI_PREFIX' and len(restore['complete_source_inputs'])==499 and restore['all_inputs_unchanged'] and restore['new_physical_environment'],'all499 actual restoration sources without census change')
inputs[str(environment_path)]=C.identity(environment_path);inputs[str(restore_path)]=C.identity(restore_path)
need(pin(read(ROOT/'environment-v1/initial-complete-custody.json'))==dict(bytes=13179663,sha256='e0cab6b08b685fad20f5fbef43b322cc75b05c579b08617daa087b80d468a8ea'),'complete initial independently executed custody')
C.unchanged(inputs)
C.save(ROOT/'original-eleven-request-intent.json',dict(schema='heptatorch.ND192.generation3.original-eleven-request.v1',argv=ARGV,source_inputs=inputs,restoration_job='1a28c44ea41-774e-7193',restoration_exit_code=0,original_worker_timeout_seconds=1200,original_outer_timeout_seconds=3600,mathematical_cases=0,old_ND192_reference_recollected=False,old_native_reexecuted=False))
os.execv(ARGV[0],ARGV)
