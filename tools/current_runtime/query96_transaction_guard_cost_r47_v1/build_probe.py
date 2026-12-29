"""Build a cost-only read guard probe; original cloning still executes."""
import argparse, hashlib, json, os, resource, shutil, subprocess, sys, time
from pathlib import Path

OLD_OWNERS='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'
OLD_BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
OLD_RUNTIME='399b8323c3473cc7abab79a7ddb3405c37d954993975787b196b6a04d1cfda71'
COMPILER='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
LINKER='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def write_json(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def inventory(root):
    result={}
    for group,n in [('source82',82),('client14',14),('canonical-client14',14)]:
        files=[p for p in sorted((root/group).rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
        assert len(files)==n,(group,len(files))
        for p in files:
            assert not p.is_symlink()
            result[str(p.relative_to(root))]=pin(p.read_bytes())
    return result

def main():
    ap=argparse.ArgumentParser()
    for name in ['parent-candidate','compiler','linker','output']:ap.add_argument('--'+name,required=True,type=Path)
    a=ap.parse_args();a.output.mkdir(exist_ok=False)
    resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296))
    parents=inventory(a.parent_candidate);candidate=a.output/'candidate';candidate.mkdir()
    for name,identity in parents.items():
        src=a.parent_candidate/name;dst=candidate/name;dst.parent.mkdir(parents=True,exist_ok=True)
        assert pin(src.read_bytes())==identity;shutil.copy2(src,dst)
    source=candidate/'source82/tools/current_runtime/source'
    owners=source/'units/owners.hepta';old=owners.read_text();assert pin(old.encode())['sha256']==OLD_OWNERS
    guard=Path(__file__).with_name('QUERY_GUARD.hepta').read_text()
    anchor='  pool6:u64 = call(m6,pool_at6) {"function":"so_uget"}\n  _ = loan.end(m6)'
    replacement='  pool6:u64 = call(m6,pool_at6) {"function":"so_uget"}\n  query_guard_probe:u64 = call(s6,m6,slots6,pool6) {"function":"query96_undo_guard_r47_v1"}\n  _ = loan.end(m6)'
    assert old.count(anchor)==1 and 'query96_undo_guard_r47_v1' not in old
    changed=old.replace(anchor,replacement,1)+guard
    assert changed.removesuffix(guard).replace(replacement,anchor,1)==old
    owners.write_text(changed);new_owners=pin(changed.encode())['sha256']
    builder=candidate/'source82/tools/current_runtime/build.py';builder_old=builder.read_text()
    assert pin(builder_old.encode())['sha256']==OLD_BUILDER and builder_old.count(OLD_OWNERS)==1
    builder_new=builder_old.replace(OLD_OWNERS,new_owners,1)
    assert builder_new.replace(new_owners,OLD_OWNERS,1)==builder_old
    builder.write_text(builder_new)
    manifest_path=source/'manifest.json';manifest=json.loads(manifest_path.read_text())
    assert manifest['runtime']['sha256']==OLD_RUNTIME and pin((source/'runtime.hepta').read_bytes())['sha256']==OLD_RUNTIME
    selected=[u for u in manifest['units'] if u['name']=='owners'];assert len(selected)==1 and selected[0]['sha256']==OLD_OWNERS
    selected[0]['sha256']=new_owners;manifest['name']='query96_read_guard_cost_probe_r47_v1';write_json(manifest_path,manifest)
    after=inventory(candidate);changes=[k for k in parents if parents[k]!=after[k]]
    assert set(changes)=={'source82/tools/current_runtime/build.py','source82/tools/current_runtime/source/manifest.json','source82/tools/current_runtime/source/units/owners.hepta'}
    assert pin(a.compiler.read_bytes())['sha256']==COMPILER and pin(a.linker.read_bytes())['sha256']==LINKER
    cold=a.output/'cold'
    argv=['/usr/bin/python3','-I','-S','-B',str(builder),'--source-root',str(source),'--manifest',str(manifest_path),
          '--compiler',str(a.compiler),'--linker',str(a.linker),'--output',str(cold)]
    report={'schema':'r47.query96.guard-cost-probe-build.v1','scope':'Cost-only guard call; original make_trial, clone_state, execute, commit and rollback remain active.',
            'harness':pin(Path(__file__).read_bytes()),
            'parent_candidate':str(a.parent_candidate),'parent_files':parents,'candidate_files':after,'changed_files':changes,
            'guard':pin(guard.encode()),'original_builder':pin(builder_old.encode()),'changed_builder':pin(builder_new.encode()),
            'builder_change':'Only owners support SHA-256; all14 limits and all executable builder logic unchanged.',
            'observed_rlimit_as':list(resource.getrlimit(resource.RLIMIT_AS)),'cwd':str(a.output),'env':{},'argv':argv,
            'full_SOURCE_qualified':False,'original3043_qualified':False,'optimization_qualified':False,'status':'RUNNING'}
    write_json(a.output/'SOURCE_INDEX.json',{'schema':'r47.query96.guard-cost-probe-source.v1','files':after,'parent_files':parents,'changed_files':changes})
    write_json(a.output/'REPORT.json',report)
    start=time.monotonic()
    with (a.output/'build.stdout').open('wb') as out,(a.output/'build.stderr').open('wb') as err:
        try:
            result=subprocess.run(argv,cwd=a.output,env={},stdout=out,stderr=err,timeout=600)
            report['exit_code']=result.returncode
        except subprocess.TimeoutExpired:
            report['status']='TIMEOUT';report['elapsed_seconds']=time.monotonic()-start;write_json(a.output/'REPORT.json',report);raise
    report['elapsed_seconds']=time.monotonic()-start
    assert inventory(a.parent_candidate)==parents and inventory(candidate)==after
    report['all110_parent_inputs_unchanged']=True;report['all110_candidate_inputs_unchanged']=True
    if result.returncode==0:
        built=json.loads((cold/'build.json').read_text());report['cold_build']=pin((cold/'build.json').read_bytes())
        report['native']={'path':str(cold/'heptatorch'),**pin((cold/'heptatorch').read_bytes())}
        report['limits']=built['limits'];report['status']='PASS_COLD_COST_PROBE_ONLY'
    else:report['status']='FAIL'
    write_json(a.output/'REPORT.json',report);print(json.dumps({k:report.get(k) for k in ['status','elapsed_seconds','native','exit_code']}),flush=True)
    return result.returncode

if __name__=='__main__':raise SystemExit(main())
