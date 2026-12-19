#!/usr/bin/env python3
"""Check the focused reversible pair; whole-runtime admission remains mandatory."""
import argparse, collections, hashlib, json, re, stat, sys
from pathlib import Path
NAMES=('owned_adam_element','owned_amsgrad_element4')
PARENT=dict(bytes=11900763,sha256='e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03')
EDITS=(
('  v45:u64 = call(v34,v44) {"function":"divf"}\n','  v45:u64 = call(v0,v5) {"function":"getw"}\n'),
('  v55:u64 = call(v0,v5) {"function":"getw"}\n','  v55:u64 = call(v45,v44) {"function":"divf"}\n'),
('  v56:u64 = call(v55,v45) {"function":"mulf"}\n','  v56:u64 = call(v55) {"function":"negf"}\n  parameter_scaled_average:u64 = call(v56,v34) {"function":"mulf"}\n'),
('  v57:u64 = call(v56,v54) {"function":"divf"}\n','  v57:u64 = call(parameter_scaled_average,v54) {"function":"divf"}\n'),
('  v59:u64 = call(v58,v57) {"function":"subf"}\n','  v59:u64 = call(v58,v57) {"function":"addf"}\n'))

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat();raw=path.read_bytes();after=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary patch member')
    need(stat.S_IMODE(before.st_mode)==0o644 and len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable full patch bytes and mode0644')
    return raw
def pair(name,before,changed,record):
    expected=before
    need([(r['before'],r['after']) for r in record['changes']]==list(EDITS) and all(r['count']==1 for r in record['changes']),'only five frozen tail edits')
    for old,new in EDITS:
        need(expected.count(old)==1,'one exact original instruction');expected=expected.replace(old,new,1)
    need(expected==changed,'entire candidate body equals only declared tail edits')
    inverse=changed
    for old,new in reversed(EDITS):
        need(inverse.count(new)==1,'one complete inverse instruction');inverse=inverse.replace(new,old,1)
    need(inverse==before and record['complete_original_file_inverse'] is True,'entire original body restored')
    for body in (before,changed):need(re.findall(r'(?m)^fn (\w+)\(',body)==[name] and body.endswith('end\n'),'one complete original ABI function')
    for key,body in (('original',before),('derived',changed)):
        need({k:record[key][k] for k in ('bytes','sha256')}==pin(body.encode()),'full recorded body pin')
    oldcalls=collections.Counter(re.findall(r'"function":"(\w+)"',before));newcalls=collections.Counter(re.findall(r'"function":"(\w+)"',changed))
    expected_calls=oldcalls.copy();expected_calls['negf']+=1;expected_calls['addf']+=1;expected_calls['subf']-=1
    need(newcalls==+expected_calls,'only one additional call and literal signed addcdiv tail')
    need(before.split('  v42:u64 =')[0]==changed.split('  v42:u64 =')[0],'complete gradient and moment prefix unchanged')
    return dict(name=name,original=pin(before.encode()),candidate=pin(changed.encode()),complete_original_file_inverse=True,added_call_sites=1)
def verify(root):
    lockraw=read(root/'source-lock.json');lock=json.loads(lockraw)
    need(lock['schema']=='heptatorch.adam-addcdiv-order3700.patch-lock.v1','exact lock schema')
    expected={**lock['files'],'source-lock.json':pin(lockraw)}
    actual=list(root.rglob('*'))
    need(len(expected)==9 and not any(p.is_symlink() for p in actual) and {p.relative_to(root).as_posix() for p in actual if p.is_file()}==set(expected),'complete closed nine-file patch package')
    inputs={}
    for name,want in expected.items():
        rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts and rel.as_posix()==name,'canonical member')
        raw=read(root/rel);need(pin(raw)==want,'complete immutable patch input');inputs[name]=raw
    contract=json.loads(inputs['contract.json']);records=json.loads(inputs['derivations.json'])
    need(contract['parent']==PARENT and contract['functions']==3700 and contract['changed_functions']==list(NAMES) and contract['added_functions']==[],'unchanged exact common3700 parent and focused two-body scope')
    results=[];controls=[]
    for name in NAMES:
        original=inputs['original/'+name+'.hepta'].decode();candidate=inputs['changed/'+name+'.hepta'].decode()
        results.append(pair(name,original,candidate,records[name]))
        for label,corrupt in [('restored_old_tail',original),('changed_denominator',candidate.replace('call(v46,v50)','call(v46,v49)',1))]:
            need(corrupt!=candidate,'actual mutated source control')
            try:pair(name,original,corrupt,records[name])
            except ValueError as error:controls.append(dict(name=name+'/'+label,status='REJECTED',error=str(error)))
            else:raise ValueError('corrupt patch admitted')
    for name,raw in inputs.items():need(read(root/name)==raw,'full package unchanged after checks')
    return dict(schema='heptatorch.adam-addcdiv-order3700.patch-source.v1',status='PASS_FOCUSED_REVERSIBLE_PATCH_ONLY',
        parent=PARENT,functions=3700,changed_functions=list(NAMES),added_functions=[],whole_function_inverses=results,
        negative_controls=controls,source_inputs={n:pin(b) for n,b in sorted(inputs.items())},all_inputs_unchanged=True,
        complete_common3700_source_producer_executed=False,complete_common3700_inverse_required=True,
        original_all17_ancestor_gates_required=True,original_global_patch_capacity=32768,expected_external_call_delta=2,
        original_powuf_moment_denominator_bodies_preserved_by_complete_inverse=True,
        Torch_executed=False,native_compilation_executed=False,numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'Python -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=verify(a.package);raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with a.output.open('xb') as out:out.write(raw)
    a.output.chmod(0o644);print(json.dumps(dict(status=report['status'],controls=len(report['negative_controls']),report=pin(raw))),flush=True)
if __name__=='__main__':main()
