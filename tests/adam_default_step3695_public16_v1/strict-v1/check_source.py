#!/usr/bin/env python3
"""Admit the complete public16 join and execute finite pure packet rejection controls."""
import argparse,ast,contextlib,hashlib,importlib.util,io,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary full source input')
    raw=path.read_bytes();z=path.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable full source bytes')
    need(stat.S_IMODE(a.st_mode)==0o644,'unchanged whole source mode')
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked complete pure-source gate')
    index=read(HERE/'source-manifest.json');manifest=json.loads(index)
    expected={**manifest['files'],'source-manifest.json':pin(index)};paths=list(HERE.rglob('*'))
    need(all(not q.is_symlink() for q in paths) and {q.relative_to(HERE).as_posix() for q in paths if q.is_file()}==set(expected),'closed entire source tree')
    inputs={}
    for name,want in expected.items():
        part=Path(name);need(not part.is_absolute() and '..' not in part.parts,'ordinary complete relative source')
        raw=read(HERE/part);need(pin(raw)==want,'every whole immutable source pin '+name);inputs[name]=raw
        if name.endswith('.py'):ast.parse(raw,filename=name)
    N=module(HERE/'native/check_source.py','adam16_full_native_source_checker')
    inverse_reports=[]
    for stem in ('compare','reader_checks'):
        before=inputs['basis-'+stem+'.py'];after=inputs[stem+'.py'];record=json.loads(inputs[stem+'-inverse.json'])
        N.inverse(before,after,record)
        inverse_reports.append(dict(target=stem+'.py',original=record['original'],derived=record['derived'],changes=len(record['changes']),complete_original_file_inverse=True))
    before=ast.parse(inputs['basis-compare.py']);after=ast.parse(inputs['compare.py'])
    for name in ('FIELDS','FULL','BAD'):need(N.assignment(before,name)==N.assignment(after,name),'whole original pure-reader literal '+name)
    for name in ('audit','pin','wire_words','command_words','decode_saved_frames','literal_description','literal_factory_frame','tensor_frames','get','process_predicates','terminal','ledger','resources','tensor','state'):
        need(N.function(before,name)==N.function(after,name),'whole original numerical/protocol/custody predicate '+name)
    plan=json.loads(inputs['cases.json'])
    need(pin(inputs['cases.json'])==dict(bytes=50144,sha256='df2acae232d181da2bf6d40c51de05d15f662c472edfd8ec7fb3fb3910ec1e55'),'untouched complete16 mathematical matrix')
    need(inputs['cases.json']==inputs['native/cases.json']==inputs['reference/cases.json'],'same complete independent backend plans')
    need(inputs['binding.json']==inputs['native/production-binding.json'],'same complete actual production binding')
    config=json.loads(inputs['binding.json'])
    need(config['source']==manifest['source'] and config['native']==manifest['native'] and config['native_binding_pending'] is False,'actual built source/image binding')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    inherited=[]
    for part,worker,filename in (('native',N,'native-source-admission.json'),('reference',module(HERE/'reference/check_source.py','adam16_full_reference_source_checker'),'reference-source-admission.json')):
        saved=sys.argv;captured=io.StringIO();destination=a.output.parent/filename
        try:
            sys.argv=[str(HERE/part/'check_source.py'),'--output',str(destination)]
            with contextlib.redirect_stdout(captured):worker.main()
        finally:sys.argv=saved
        raw=destination.read_bytes();document=json.loads(raw)
        need(not document.get('native_executed',False) and not document.get('Torch_executed',False),'inherited gates execute no backend')
        inherited.append(dict(source=part,report=pin(raw),complete_original_source_gate_reexecuted=True,stdout=pin(captured.getvalue().encode()),status=document['status']))
    F=module(HERE/'reader_checks.py','adam16_complete_pure_saved_packet_fixtures')
    fixtures=F.run(HERE)
    need(fixtures['status']=='PASS_PURE_SAVED_PACKET_FIXTURES_AND_PLAN_CENSUS' and fixtures['checks_count']==64 and
         len(fixtures['checks'])==64 and all(row['status']=='PASS' for row in fixtures['checks']) and
         fixtures['cases']==16 and fixtures['cycles']==128 and fixtures['snapshots']==3104 and
         fixtures['audit']==dict(process_attempts=0,Torch_import_attempts=0) and
         not fixtures['native_executed'] and not fixtures['Torch_executed'],'all64 finite original and actual-width packet controls and full16 census')
    need(plan['comparison']==dict(policy='exact_complete_finite_words_and_all_public_metadata',f32_tolerance=0,f64_tolerance=0,signed_zero_exact=True),'whole unchanged original strict word policy')
    for name,raw in inputs.items():need(read(HERE/name)==raw,'every complete source and permission unchanged')
    report=dict(schema='heptatorch.adam3695.public16-complete-reader-source.v1',status='PASS_COMPLETE_PURE_READER_SOURCE_AND_PACKET_CONTROLS',
        source_files=len(inputs),complete_reader_inverses=inverse_reports,inherited_source_gates=inherited,fixtures=fixtures,
        original_twelve_public_and_fourteen_reference_fields_unchanged=True,original_zero_tolerance_and_signed_zero_policy_unchanged=True,
        original_complete_frame_literal_metadata_and_numeric_functions_unchanged=True,original_terminal_resource_and_input_predicates_unchanged=True,
        cases=16,cycles=128,snapshots=3104,inputs={n:pin(b) for n,b in inputs.items()},all_inputs_unchanged=True,
        native_executed=False,Torch_executed=False,numerical_qualification_granted=False,full_pytorch_rewrite_complete=False)
    with a.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:report[k] for k in ('status','source_files','cases','cycles','snapshots')}),flush=True)
if __name__=='__main__':main()
