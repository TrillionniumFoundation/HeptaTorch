"""Complete source/record replay, historical cold products and same-image 259.

The default performs no native, Torch, compiler, or linker execution.
Original process failures are data and remain in the restored capsule.
"""
import argparse, hashlib, importlib.util, io, json, os, stat, subprocess, sys, tarfile, time
from pathlib import Path


def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def identity(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def run(argv,control):
    control.mkdir(parents=True,exist_ok=False);save(control/'request.json',encode({'argv':argv,'cwd':str(control),'timeout_seconds':300}))
    t=time.monotonic();p=subprocess.run(argv,cwd=control,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
    save(control/'stdout.bin',p.stdout);save(control/'stderr.bin',p.stderr)
    row={'argv':argv,'exit_code':p.returncode,'elapsed_seconds':time.monotonic()-t,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'stdout_eof':True,'stderr_eof':True}
    save(control/'terminal.json',encode(row));assert p.returncode==0 and not p.stderr,row
    return row
def add(tar,name,raw,mode):
    i=tarfile.TarInfo(name);i.size=len(raw);i.mode=mode;i.mtime=0;tar.addfile(i,io.BytesIO(raw))


def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    package=Path(__file__).resolve().parent;out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    public=json.loads((package/'publication-manifest.json').read_bytes());before={}
    for r in public['files']:
        p=package/r['path'];b=p.read_bytes();assert pin(b)=={k:r[k] for k in ('bytes','sha256')};assert p.stat().st_mode&0o777==r['mode'];before[str(p)]=identity(p)
    spec=importlib.util.spec_from_file_location('complete_linear_recover',package/'recover.py');recover=importlib.util.module_from_spec(spec);spec.loader.exec_module(recover)
    recovered=recover.restore(package,out/'recovery');x=out/'recovery/originals'
    manifest=json.loads((out/'recovery/original-manifest.json').read_bytes())
    all_originals={str(x/r['path']):identity(x/r['path']) for r in manifest['files']}
    terms=[]
    terms.append(run([sys.executable,'-I','-S','-B',str(x/'compact-public/run.py'),'--output',str(out/'compact-entry')],out/'compact-entry-control'))
    terms.append(run([sys.executable,'-I','-S','-B',str(package/'product_adapter.py'),'--reader',str(x/'linear-evidence/review/product-reader-v5/after.py'),'--input-map',str(out/'recovery/input-map.json'),'--restored',str(x),'--native',str(x/'cold/fused-v5-success/cold-v1/native'),'--output',str(out/'final-cold-products')],out/'final-cold-products-control'))
    products=json.loads((out/'final-cold-products/report.json').read_bytes());assert products['product_count']==66 and products['process_count']==32 and products['entire_link_request_reconstructed']
    # Recreate all five original deterministic cold containers, including failure.
    containers=[];(out/'recreated-cold-archives').mkdir()
    for closed in manifest['closed_archives']:
        label=closed['label'];mr=(x/'archive-records'/label/'manifest.json').read_bytes();m=json.loads(mr)
        assert pin(mr)==closed['manifest'];target=out/'recreated-cold-archives'/(label+'.tar.xz')
        with tarfile.open(target,'x:xz',preset=1,format=tarfile.PAX_FORMAT) as tar:
            add(tar,'manifest.json',mr,0o644)
            for row in m['files']:
                raw=(x/'cold'/label/row['path']).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
                add(tar,'originals/'+row['path'],raw,row['mode'])
        actual=pin(target.read_bytes());assert actual==closed['original_archive'];containers.append({'label':label,**actual,'byte_exact':True})
    prefixes=[('/workspace/HeptaTorch-components-dag-linear-v5-review-v1',x/'component195'),('/workspace/HeptaTorch-numeric-dag64-mergedb35e-v1',x/'dag64'),('/workspace/HeptaTorch-components-dag-fusion-v1',x/'fusion-inputs'),('/tmp/HeptaTorch-linear-component-dag-native-v5',x/'cold/fused-v5-success')]
    def remap(value):
        for old,new in prefixes:
            if value==old or value.startswith(old+'/'):return str(new)+value[len(old):]
        if value.startswith('/'):raise AssertionError('unmapped original argument: '+value)
        return value
    original_profile=x/'component195/final-profile-v1.json';pr=original_profile.read_bytes();profile=json.loads(pr);new_profile=pr;replacements=[]
    values=[profile['bindings']]+[profile[k]['path'] for k in ('image','runtime','build')]
    for value in values:
        old=json.dumps(value).encode();new=json.dumps(remap(value)).encode();assert new_profile.count(old)==1
        new_profile=new_profile.replace(old,new);replacements.append((old,new))
    inverse=new_profile
    for old,new in reversed(replacements):assert inverse.count(new)==1;inverse=inverse.replace(new,old)
    assert inverse==pr
    mapped_profile=out/'component-profile.json';save(mapped_profile,new_profile);save(out/'profile-path-inverse.json',encode({'before':pin(pr),'after':pin(new_profile),'whole_inverse_equal':True,'only_explicit_four_paths_changed':True}))
    stages=json.loads((x/'component195/execution-plan.json').read_bytes());selected=[s for s in stages if 'replay' in s['label'] or 'comparison' in s['label']];assert len(selected)==7
    for stage in selected:
        argv=list(stage['after']['argv']);assert argv[1:4]==['-I','-S','-B'];argv[0]=sys.executable
        for i,value in enumerate(argv[4:],4):
            if value.startswith('/'):argv[i]=remap(value)
        where=argv.index('--output')+1;argv[where]=str(out/stage['label'])
        if '--profile' in argv:argv[argv.index('--profile')+1]=str(mapped_profile)
        terms.append(run(argv,out/(stage['label']+'-control')))
    terms.append(run([sys.executable,'-I','-S','-B',str(x/'dag64/source/replay_cases_v1.py'),'--root',str(x/'dag64'),'--output',str(out/'dag64-replay')],out/'dag64-replay-control'))
    counts=[]
    for label,cases,frames,report_file,count_field in [('component-public50-replay',50,2678,'report.json','cases'),('component-dag-boundary16-replay',16,1696,'report.json','cases'),('real64-replay',64,1605,'replay-proof.json','sessions'),('fill44-replay',44,1338,'report.json','cases'),('fill21-replay',21,481,'report.json','cases'),('dag64-replay',64,8363,'report.json','sessions')]:
        j=json.loads((out/label/report_file).read_bytes());assert j[count_field]==cases and j['frames']==frames
        counts.append({'label':label,'cases':cases,'frames':frames,'complete_byte_and_observation_replay':True})
    assert sum(z['cases'] for z in counts)==259 and sum(z['frames'] for z in counts)==16161
    assert all(identity(Path(p))==s for p,s in all_originals.items());assert all(identity(Path(p))==s for p,s in before.items())
    report={'schema':'heptatorch.nn-linear.full-public-entry.v1','status':'PASS_COMPLETE_SOURCE_COLD_HISTORY_AND_RECORD_REPLAY','recovery':recovered,'compact_entry':json.loads((out/'compact-entry/report.json').read_bytes()),'cold_products':66,'cold_tools':32,'recreated_cold_archives':containers,'same_final_image_regressions':counts,'same_final_image_sessions':259,'same_final_image_frames':16161,'terminals':terms,'all_restored_originals_and_public_files_physically_unchanged':True,'new_native_executed':False,'new_Torch_executed':False,'new_compiler_executed':False,'source33_qualified':False,'original35_qualified':False,'default_changed':False,'F64_Linear_supported':False}
    save(out/'report.json',encode(report));print(json.dumps({'status':report['status'],'originals':recovered['files'],'regressions':259,'regression_frames':16161,'cold_products':66,'old_cold_archives':5,'new_native_executed':False},sort_keys=True))


if __name__=='__main__':main()
