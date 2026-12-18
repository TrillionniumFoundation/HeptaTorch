"""Observe the frozen spatial192 matrix using public stdin/stdout and exposed metadata."""
import argparse,gzip,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'ordinary complete source')
    raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable source');return raw
def save(p,v):
    raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with Path(p).open('xb') as f:f.write(raw)
    need(read(p)==raw,'whole create-only report');return pin(raw)
def module(name):
    s=importlib.util.spec_from_file_location('weighted_public96_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('build-output','cases','output'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--cases-sha256',required=True);p.add_argument('--admission-only',action='store_true');a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated public observation')
    a.output.mkdir(parents=True,exist_ok=False)
    source=module('source_check').verify(HERE,a.output/'complete-public48-source.json')
    source_pin=save(a.output/'source-preflight.json',source)
    before={str(p):pin(read(p)) for p in sorted(HERE.rglob('*')) if p.is_file()}
    config=json.loads(read(HERE/'config.json'));plan_raw=read(a.cases);plan=json.loads(plan_raw)
    need(a.build_output==Path(config['build_output']) and a.cases==HERE/'cases.json' and pin(plan_raw)['sha256']==a.cases_sha256,'exact declared current image and original plan')
    I=module('image_admission');prior=I.admit(a.build_output);prior_pin=save(a.output/'paired-before.json',prior)
    need(prior['source']==config['source'] and prior['native']==config['native'] and prior['pair']==config['pair'],'current whole source/native/pair binding')
    if a.admission_only:
        report=dict(schema='heptatorch.class-index-spatial.public192-admission-only.v1',status='PASS_COMPLETE_SPATIAL192_IMAGE_ADMISSION_ONLY',
            source=config['source'],native=config['native'],pair=config['pair'],source_preflight=source_pin,image_admission=prior_pin,
            original_cases=192,original_cycles=384,original_snapshots=2850,cases=0,cycles=0,snapshots=0,frames=0,HIA_native_executed=False,Torch_executed=False,
            process_memory_accessed=False,numerical_qualification_granted=False,original_fourteen_field_qualification=False)
        save(a.output/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True);return 0
    D=module('driver');binary=a.build_output/'build/native-first/heptatorch';rows=[]
    need(pin(read(binary))==config['native'],'whole admitted public executable')
    for i,spec in enumerate(plan['cases']):
        row=D.observe(binary,a.output/('case-%03d'%i),spec,plan['fixtures'][spec['fixture']]);rows.append(row)
        print(json.dumps(dict(index=i,name=row['name'],status=row['status'],snapshots=row['snapshot_count'],frames=row['frames'],error=row.get('error')),sort_keys=True),flush=True)
    post=I.admit(a.build_output);post_pin=save(a.output/'paired-after.json',post);need(post==prior,'every source, product, input, process and resource identity unchanged')
    for path,want in before.items():need(pin(read(path))==want,'all original observation inputs unchanged')
    need(pin(read(binary))==config['native'],'whole actual public image unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    cycles=sum(len(r['cycles']) for r in rows);snapshots=sum(r['snapshot_count'] for r in rows)
    need(len(rows)==192,'all original spatial192 cases executed')
    if not failures:need(cycles==384 and snapshots==2850,'all original normal backward cycles and snapshots')
    report=dict(schema='heptatorch.class-index-spatial.public192-native-observation.v1',
        status='PASS_ALL_PUBLIC_SPATIAL192_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_SPATIAL192_NATIVE_OBSERVATIONS',
        cases=192,rejection_cases=0,rejections=[],cycles=cycles,backward_cycles=cycles,snapshots=snapshots,frames=sum(r['frames'] for r in rows),
        rows=rows,failed_cases=failures,failed_rejections=[],source=config['source'],native=config['native'],pair=config['pair'],cases_file=pin(plan_raw),
        paired_before=prior_pin,paired_after=post_pin,source_preflight=source_pin,complete_source_inputs=before,
        HIA_native_executed=True,Torch_executed=False,only_public_protocol_used=True,process_memory_accessed=False,
        independent_reference_join=False,complete_public_traffic_replay=False,host_expected_numeric_values_computed=False,
        original_fourteen_field_qualification=False,numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
    report_pin=save(a.output/'report.json',report);raw=read(a.output/'report.json');packed=gzip.compress(raw,compresslevel=9,mtime=0)
    need(gzip.decompress(packed)==raw,'complete deterministic native-report transport')
    with (a.output/'report.json.gz').open('xb') as f:f.write(packed)
    summary={k:report[k] for k in ('schema','status','cases','cycles','snapshots','frames','failed_cases','source','native','pair')}
    summary.update(report=report_pin,gzip=pin(packed),independent_reference_join=False,original_fourteen_field_qualification=False)
    save(a.output/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
    return int(bool(failures))
if __name__=='__main__':raise SystemExit(main())
