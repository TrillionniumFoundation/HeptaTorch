#!/usr/bin/env python3
"""Reconstruct the complete fixed parent, add Storage serialization, and run all source gates."""
import argparse,ast,importlib.util,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
G=module(HERE/'graft.py','storage_whole_graft')

def closed(root,expected,mode):
    root=Path(root).resolve(strict=True);paths=list(root.rglob('*'))
    G.need(all(not p.is_symlink()for p in paths)and {p.relative_to(root).as_posix()for p in paths if p.is_file()}==set(expected),
           'complete independent basis directory')
    records={}
    for name,wanted in expected.items():
        rel=Path(name);G.need(not rel.is_absolute()and'..'not in rel.parts and rel.as_posix()==name,'canonical complete input name')
        p=root/rel;b=G.read(p);G.need(G.pin(b)==wanted and stat.S_IMODE(p.stat().st_mode)==mode,'whole input bytes and exact mode '+name)
        records[str(p)]={'bytes':len(b),'sha256':G.pin(b)['sha256'],'mode':mode}
    return records

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('parent','basis-package','basis-inputs','output'):ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                            'isolated complete source producer with assertions')
    sources=G.package(HERE);basis=json.loads(sources['basis-inputs-lock.json']);package=a.basis_package.resolve(strict=True)
    inherited=a.basis_inputs.resolve(strict=True);parent_path=a.parent.resolve(strict=True);parent=G.read(parent_path)
    G.need(G.pin(parent)==G.PARENT and basis['complete_package_count']==87 and len(basis['files'])==87 and
           len(basis['input_sources'])==3,'whole final3748 parent and all87 production sources')
    records=closed(package,basis['files'],basis['source_mode']);records.update(closed(inherited,basis['input_sources'],basis['source_mode']))
    records[str(parent_path)]={**G.pin(parent),'mode':stat.S_IMODE(parent_path.stat().st_mode)}
    out=a.output.absolute();G.need(out.resolve()==out and not out.exists(),'fresh complete source output')
    out.mkdir(parents=True);phases=[]
    report={'schema':'heptatorch.public-tensor-storage.complete-source.v1','status':'RUNNING','phases':phases,
            'native_executed':False,'Torch_executed':False,'Owner_capture_executed':False,'original14_qualified':False,
            'original35_qualified':False,'Storage_serialization_qualified':False}
    def save(name,value):
        p=out/name;raw=G.encode(value);p.write_bytes(raw);p.chmod(0o644);return G.pin(raw)
    def phase(name,args):
        start=time.monotonic();p=subprocess.run([sys.executable,'-I','-S','-B',*map(str,args)],capture_output=True,timeout=1200,env={'PATH':''})
        for key,b in [('stdout',p.stdout),('stderr',p.stderr)]:
            q=out/(name+'.'+key);q.write_bytes(b);q.chmod(0o644)
        row={'name':name,'argv':list(map(str,args)),'timeout_seconds':1200,'exit_code':p.returncode,
             'elapsed_seconds':time.monotonic()-start,'stdout':G.pin(p.stdout),'stderr':G.pin(p.stderr),
             'stdout_EOF':True,'stderr_EOF':True}
        phases.append(row);save('phases.json',phases)
        print(json.dumps({'phase':name,'exit_code':p.returncode,'elapsed_seconds':row['elapsed_seconds']}),flush=True)
        G.need(p.returncode==0 and not p.stderr,'complete original source phase '+name)
    code=1
    try:
        phase('parent-compose',[package/'compose.py','--parent',inherited/'parent.hepta','--scalar64',inherited/'scalar64.hepta',
                                '--f64',inherited/'f64.hepta','--inspection-package',package/'inspection-source',
                                '--checkers',package/'checkers','--output',out/'parent-composed'])
        phase('parent-lifetime',[package/'fix_typed_view_lifetime.py','--source',out/'parent-composed/aggregate.hepta',
                                 '--checkers',package/'checkers','--output',out/'parent-fixed'])
        G.need(G.read(out/'parent-fixed/aggregate.hepta')==parent,'entire actual parent independently reproduced')
        candidate,proof=G.apply(parent,sources);q=out/'aggregate.hepta';q.write_bytes(candidate);q.chmod(0o644)
        B=module(package/'checkers/basis-dense-builder.py','storage_original_dense')
        C=module(package/'checkers/basis-source-checker.py','storage_original_function_checker')
        S=module(package/'checkers/basis-ssa-slot-checker.py','storage_original_ssa_checker')
        A=module(HERE/'basis-call-checker.py','storage_original_call_checker')
        previous=B.parse_source(parent);current=B.parse_source(candidate)
        for n,b in current['definitions'].items():C.check_function(n,b)
        slots=S.inspect_source(candidate,B)
        calls=A.check_calls({n:b.decode()for n,b in previous['definitions'].items()},
                            {n:b.decode()for n,b in current['definitions'].items()})
        packet=module(HERE/'check_source.py','storage_full_header_gate').check(sources)
        gate=module(HERE/'source_audit.py','storage_complete_allocation_gate').audit(parent,candidate,sources)
        before=sources['packet-interpreter-inverse.json'];inverse=json.loads(before)
        old_interpreter=G.read(package/'inspection-source/check_source.py')
        G.need(G.pin(old_interpreter)==inverse['source_pin'] and old_interpreter.count(inverse['full_original_function'].encode())==1,
               'complete original header interpreter from the frozen original source')
        old=inverse['full_original_function'];new=inverse['derived_function'];left=inverse['before'];right=inverse['after']
        G.need(old.count(left)==1 and old.replace(left,right,1)==new and new.count(right)==1 and new.replace(right,left,1)==old and
               sources['packet_interpreter.py'].count(new.encode())==1,'whole pure interpreter single-edit inverse')
        for name,b in sources.items():
            if name.endswith('.py'):compile(b,str(HERE/name),'exec',dont_inherit=True,optimize=0)
        report['header_check']=save('header-check.json',packet);report['allocation_audit']=save('storage-source-audit.json',gate)
        report['composition']=save('composition.json',proof)
        report.update(source=G.pin(candidate),parent=G.pin(parent),functions=len(current['definitions']),
                      highest_ssa_slot=max(x['highest_ssa_slot']for x in slots),blocks=current['blocks'],
                      instructions=current['instructions'],external_calls=calls,full_call_ABI_and_DAG=True,
                      whole_original_parent_reproduced=True,complete_old_lifetime_fixes_retained=True)
        frozen=package/'capacity/frozen-builder/tools/current_runtime'
        phase('projection',[package/'project.py','--source',q,'--source-sha256',G.pin(candidate)['sha256'],
                            '--builder',frozen/'integrated_is_set_to1317_v1/build_portable.py','--output',out/'reachable'])
        phase('partition',[package/'capacity/partition.py','--runtime',out/'reachable/aggregate.hepta',
                           '--rng',frozen/'integrated_is_set_to1317_v1/rng03.hepta',
                           '--owners',frozen/'integrated_is_set_to1317_v1/owners.hepta',
                           '--name','public-storage3759','--prefix','publicstorage3759','--output',out/'partition'])
        partition=json.loads(G.read(out/'partition/partition.json'));capacity=partition['partition_capacity']
        G.need(capacity['global_patch_capacity']==32768 and capacity['external_call_sites']<=32768 and
               capacity['all_original_unit_limits_preserved']and capacity['complete_original_partition_source_inverse'],
               'original complete partition and linker patch capacity retained')
        report['capacity']=capacity;report['projected_source']=G.pin(G.read(out/'reachable/aggregate.hepta'))
        report['projection']=G.pin(G.read(out/'reachable/report.json'));report['partition']=G.pin(G.read(out/'partition/partition.json'))
        G.need(closed(package,basis['files'],basis['source_mode'])|closed(inherited,basis['input_sources'],basis['source_mode'])==
               {p:v for p,v in records.items()if p!=str(parent_path)},'all complete physical basis inputs reread')
        G.need(G.read(parent_path)==parent and stat.S_IMODE(parent_path.stat().st_mode)==records[str(parent_path)]['mode'],
               'complete supplied parent and mode unchanged')
        G.need(G.package(HERE)==sources,'entire closed producer source and mode unchanged')
        report.update(status='PASS_COMPLETE_PUBLIC_STORAGE_SOURCE_ONLY',all_inputs_unchanged=True,source_inputs={n:G.pin(b)for n,b in sources.items()},physical_inputs=records)
        code=0
    except BaseException:
        report.update(status='FAIL_COMPLETE_PUBLIC_STORAGE_SOURCE_ONLY',error=traceback.format_exc())
    save('source-admission.json',report)
    print(json.dumps({k:report.get(k)for k in ('status','source','functions','highest_ssa_slot','error')},sort_keys=True),flush=True)
    return code
if __name__=='__main__':raise SystemExit(main())
