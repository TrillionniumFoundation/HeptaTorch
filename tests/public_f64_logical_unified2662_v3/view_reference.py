"""Read the complete actual original188 reference in its own actual-parent module namespace."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
def need(ok,message):
    if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--admission-config',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True)
    p.add_argument('--execution',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original188 reader')
    here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
    import port,join
    port.configure(here)
    attempts=[]
    def audit(event,args):
        if event in ('subprocess.Popen','os.system','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn')):
            attempts.append(event);raise ValueError('original188/1124 pure reader cannot launch a process')
        if event=='import' and str(args[0]).split('.')[0]=='torch':
            attempts.append('Torch import');raise ValueError('original188/1124 reader cannot import Torch')
    sys.addaudithook(audit)
    need(a.admission_config==join.CONFIG and identity(a.admission_config.read_bytes())['sha256']==join.CONFIG_SHA,'exact common2662 shared reference config')
    cfg=json.loads(a.admission_config.read_bytes())
    package=Path(cfg['repository'])/'tests/f64_view_unified2662_v1'
    path=package/'entry.py';spec=importlib.util.spec_from_file_location('strict_actual_parent_entry',path)
    entry=importlib.util.module_from_spec(spec);spec.loader.exec_module(entry)
    profile,driver,proof=entry.install(a.admission_config)
    inputs=driver.Inputs();profile.bind_producers(inputs.bind)
    inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve())
    for path in (Path(join.__file__),Path(join.view_saved_replay.__file__),Path(port.__file__)):inputs.bind(path.resolve(strict=True))
    mandatory=join.mandatory(profile,driver,inputs)
    from f64_view.evidence import read_reference
    reference=read_reference(a.reference,a.execution,inputs)
    need(reference['strict_reference_qualified'] is True and reference['report_sha256']==join.REFERENCE_SHA
        and reference['report']['cases']==len(reference['report']['rows'])==188,'complete exact shared188 strict reader accepted')
    need(inputs.recheck() is None and not attempts,'all complete common188/1124 inputs unchanged and no process/Torch attempt')
    value=dict(schema='heptatorch.public192.actual-parent-reference-read.v1',
        status='PASS_COMPLETE_ORIGINAL188_ACTUAL_PARENT_READ',
        report=reference['report'],report_sha256=reference['report_sha256'],custody=reference['custody'],
        strict_reference_qualified=True,root=str(reference['root']),execution=str(reference['execution']),
        inputs=inputs.records,actual_parent_profile=str(a.admission_config.resolve()),
        whole_source_inverse=proof,all_inputs_unchanged=True,same_common2662_actual188_join=mandatory,
        native_executed=False,Torch_executed=False)
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(raw)
    print(json.dumps(dict(status=value['status'],reference_cases=188,complete_files=len(inputs.records),output=identity(raw))))
if __name__=='__main__':main()
