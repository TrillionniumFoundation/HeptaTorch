#!/usr/bin/env python3
"""Complete original reference predicates over explicit archive namespaces.

Recorded paths are only labels. Source/records remain in the extracted tree;
no historical directory or inode is created. Original readers retain their code
objects and all globals except HERE/ROOT, which receive ArchivePath locators.
"""
import argparse,base64,copy,csv,gzip,hashlib,importlib.util,io,json,os,posixpath,stat
from pathlib import Path,PurePosixPath
import sys,time,types,zlib
from REPLAY975 import need,pin,enc,parse,lines,load,single_gzip
from NUMERIC_REFERENCE_CHECKS import numeric_check
HEAD='782ac5c3f5d5b5f9b42c038feceb9129a165d19e';RUN='52883855869'
RECORDED=Path('/home/runner/work/_temp/heptatorch-original975-references-'+RUN+'-1')

class ArchivePath:
    """Dual explicit archive locator, never a claim of a live recorded pathname."""
    def __init__(self,local,recorded):self.local=Path(local);self.recorded=Path(recorded)
    def __truediv__(self,name):return ArchivePath(self.local/name,self.recorded/name)
    @property
    def parent(self):return ArchivePath(self.local.parent,self.recorded.parent)
    @property
    def name(self):return self.recorded.name
    def __str__(self):return str(self.recorded)
    def __fspath__(self):return str(self.local)
    def absolute(self):return self
    def read_bytes(self):return self.local.read_bytes()
    def read_text(self):return self.local.read_text()


def replay_reader(reader,here,repository,directory):
    old=reader.read_reference;g=dict(old.__globals__)
    g.update(HERE=here,ROOT=repository)
    fn=types.FunctionType(old.__code__,g,old.__name__,old.__defaults__,old.__closure__)
    need(fn.__code__ is old.__code__ and all(g[k] is v for k,v in old.__globals__.items() if k not in ('HERE','ROOT')),
         'whole original reader code object and all nonlocator globals identical')
    result=fn(directory)
    need(fn(directory)==result,'second complete unchanged original reader')
    return result


def strict_zlib(raw,limit):
    d=zlib.decompressobj();out=d.decompress(raw,limit+1)
    need(len(out)<=limit and d.eof and not d.unused_data and not d.unconsumed_tail,'single complete bounded zlib stream')
    need(d.flush()==b'','complete zlib output');out.decode('utf-8');return out


def environment(f):
    report=parse((f/'environment/REPORT.json').read_bytes());row=report['complete_proof']
    packed=(f/'environment/COMPLETE_ENVIRONMENT_PROOF.json.zlib').read_bytes()
    need(pin(packed)=={k:row[k]for k in ('bytes','sha256')},'whole current environment proof')
    raw=strict_zlib(packed,80<<20);need(pin(raw)==row['decoded'],'whole decoded current environment proof')
    j=parse(raw)
    need(j['source_before']==j['source_after'],'every recorded official prefix member and identity unchanged')
    need(j['complete_prefix_before']==j['complete_prefix_after'],'every recorded installed prefix member unchanged')
    need(j['immutable_torch_before']==j['immutable_torch_after'],'all recorded12567 immutable Torch entities unchanged')
    need(j['source_before']['entries']==report['original_runtime_entries']==4160
         and j['source_before']['bytes']==report['original_runtime_bytes']==74766890,'complete original copied runtime')
    before=j['immutable_torch_before'];need(before['files']==len(before['members'])==12567 and before['bytes']==751277549,'all immutable Torch files and bytes')
    anchor=parse((f/'environment/fixed-inputs/wheel_anchor.json').read_bytes())
    expected={n:r for n,r in anchor['members'].items() if r['kind']=='file' and n!=anchor['captured_core_members']['original-wheel-RECORD']}
    need(set(expected)==set(before['members']),'exact full independent official member census')
    for n,wanted in expected.items():
        actual=before['members'][n]
        need(actual['content']=={k:wanted[k]for k in ('bytes','sha256')} and stat.S_IMODE(actual['physical']['mode'])==wanted['mode']&~0o022,
             ('full official member pin and mode',n))
    need(sum(x['content']['bytes'] for x in before['members'].values())==751277549,'entire official immutable byte sum')
    need(j['fresh_pip_report']==parse((f/'environment/fresh-pip-install.json').read_bytes()),'whole actual fresh pip report equals proof')
    need(len(j['downloads'])==len(j['fresh_pip_report']['install'])==len(j['complete_installed_RECORDs'])==11,'complete fixed11 independent installation')
    need(set(j['installed_distribution_metadata'])==set(j['complete_installed_RECORDs'])|{'pip'},'only fixed11 plus standalone pip')
    prefixes=j['complete_prefix_before']['files'];record_count=0;recorded_files=set();record_details={}
    prefix=Path(j['complete_prefix_before']['root']);site=Path(report['site_packages'])
    wheels={str(w['name']).lower().replace('_','-'):w for w in j['downloads']}
    need(len(wheels)==11,'unique exact original wheel names')
    for dist,r in j['complete_installed_RECORDs'].items():
        need(r['installer']['content']==pin(b"pip\n"),'every installer marker is exactly pip LF')
        need(type(r['entries'])is list,'whole original RECORD entries')
        names=[];rows=[];self_count=0
        for entry in r['entries']:
            relative=entry['relative'];names.append(relative);record_count+=1
            need(relative and not PurePosixPath(relative).is_absolute() and '\\'not in relative,'canonical RECORD spelling')
            actual=Path(entry['actual_path']);inside=actual.relative_to(prefix).as_posix()
            need(str(actual)==posixpath.normpath(str(site/relative)),'whole RECORD resolves inside recorded isolated prefix')
            wanted=dict(kind='regular',content=entry['content'],physical=entry['physical'])
            need(prefixes[inside]==wanted,'every original RECORD full content/entity matches complete prefix census')
            recorded_files.add(inside)
            if str(actual)==r['record']['path']:
                rows.append([relative,'','']);self_count+=1
            else:
                rows.append([relative,'sha256='+base64.urlsafe_b64encode(bytes.fromhex(entry['content']['sha256'])).rstrip(b'=').decode(),str(entry['content']['bytes'])])
        need(len(names)==len(set(names)) and self_count==1,'each original RECORD row unique with one self entry')
        stream=io.StringIO(newline='');csv.writer(stream).writerows(rows);whole=stream.getvalue().encode()
        need(pin(whole)==r['record']['content'],'all original RECORD CSV bytes reconstructed including exact order and line endings')
        wheel=wheels[dist]
        need(r['direct_url_value']['url']==wheel['requested_url'] and r['direct_url_value']['archive_info']['hashes']['sha256']==wheel['archive']['sha256'],
             'actual direct installation origin equals complete fixed original download')
        record_details[dist]=dict(rows=len(rows),whole_csv=pin(whole),exact_original_csv_reconstructed=True)
    source=j['source_before']['files'];copied=j['copied_runtime']['files']
    def project(files):
        answer={}
        for name,row in files.items():
            answer[name]={k:v for k,v in row.items() if k!='physical'}
        return answer
    need(project(source)==project(copied),'complete original runtime content copied without modifications')
    installed_content=project(prefixes)
    for name,row in project(source).items():need(installed_content[name]==row,'unchanged every source runtime content')
    new_files={n for n,r in prefixes.items() if r['kind']=='regular' and n not in source}
    need(new_files==recorded_files-set(source),'all and only new installed regular files covered by the complete11 RECORDs')
    smoke=parse((f/'environment/stdlib-smoke/REPORT.json').read_bytes())
    need(smoke['prefix']==smoke['base_prefix']==str(prefix) and len(smoke['imported_original37_module_names'])==37 and smoke['Torch_imported'] is False,
         'actual complete37 standard library imports and standalone prefix')
    for name,r in j['actual_processes'].items():
        label='pip_install' if name=='pip' else 'stdlib_smoke'
        need(r==parse((f/'environment'/(label+'.PROCESS.json')).read_bytes()),'whole actual process record')
        need(r['exit_code']==0 and r['failure'] is None and r['child_wait_complete'] is True,'real installation/smoke terminal')
        for which in ('stdout','stderr'):
            b=(f/'environment'/(label+'.'+which)).read_bytes()
            need(pin(b)=={k:r[which][k]for k in ('bytes','sha256')},'whole real environment stream')
            if which=='stderr':need(b==b'','zero environment stderr')
    need(report['Torch_imported'] is False and report['Torch_operations_executed']==0 and report['actual_reference_qualification'] is None,
         'environment preparation alone has no numerical qualification')
    return dict(report=pin((f/'environment/REPORT.json').read_bytes()),compressed=pin(packed),decoded=pin(raw),
        exact_source_prefix_records=j['source_before']['entries'],exact_installed_prefix_records=j['complete_prefix_before']['entries'],
        immutable_files=12567,immutable_bytes=751277549,complete_RECORDs=11,record_entries=record_count,whole_record_reconstructions=record_details,
        before_after_complete_equality=True,raw_installed_files_not_present_in_archive=True,
        recorded_inodes_only_not_live_files=True)


def audit(root):
    root=Path(root);f=root/'reference';refs=f/'references';binding=refs/'reference-binding';repo=binding/'reference-inputs/repository'
    pipeline=parse((f/'REPORT.json').read_bytes());refpipe=parse((refs/'REPORT.json').read_bytes())
    for p in (pipeline,refpipe):need(p['head']==HEAD and str(p['run_id'])==RUN and str(p['attempt'])=='1','same actual CI head/run/attempt')
    need(pipeline['status']=='PASS_INDEPENDENT_PREFIX_AND_FIXED11_ENVIRONMENT_ONLY'
         and refpipe['status']=='PASS_COMPLETE975_GENUINE_INDEPENDENT_TORCH_REFERENCES'
         and refpipe['cases']==refpipe['calls']==975 and refpipe['error_calls']==0,'actual same-run environment then975 reference')
    plan=parse((binding/'SOURCE_PLAN.json').read_bytes())
    need(len(plan['files'])==92,'all92 exact reference producer inputs')
    complete_inputs={}
    for name,row in plan['files'].items():
        path=binding/'reference-inputs'/name
        need(row['path']==str(RECORDED/'reference-binding/reference-inputs'/name),'recorded whole producer locator')
        need(pin(path.read_bytes())=={k:row[k]for k in ('bytes','sha256')},'whole original producer pin')
        complete_inputs[name]=pin(path.read_bytes())
    gzip_rows=[]
    for p in sorted(f.rglob('*.gz')):
        b=p.read_bytes();raw=single_gzip(b,80<<20)
        gzip_rows.append(dict(name=str(p.relative_to(f)),compressed=pin(b),decoded=pin(raw)))
        if p.name.endswith('.json.gz'):parse(raw)
        elif p.name.endswith('.jsonl.gz'):lines(raw)
    roles={}
    for role,folder,count in [('original731','rankn_logical_not_v2',731),('additional244','r54_logical_not_smallint_v1',244)]:
        directory=binding/('actual-'+role)
        filename='run.py' if role=='original731' else 'reference_readback.py'
        reader=load(repo/'tests'/folder/filename,'archive975_original_reader_'+role)
        mapped_repo=ArchivePath(repo,RECORDED/'reference-binding/reference-inputs/repository')
        mapped_dir=ArchivePath(directory,RECORDED/'reference-binding'/('actual-'+role))
        samples,observations,report=replay_reader(reader,mapped_repo/'tests'/folder,mapped_repo,mapped_dir)
        need(len(samples)==len(observations)==count,'entire original reference population')
        complete=enc(dict(samples=samples,references=observations,report=report))
        saved=parse((refs/('stage-'+role)/'COMPLETE_REFERENCE_READBACK.json').read_bytes())
        need(pin(complete)==saved['lossless_complete_python_result'],'entire Python reader result exactly equals live stage')
        install=load(repo/'tests'/folder/'installation_readback.py','archive975_installation_'+role).read(directory,report)
        need(install==saved['full_immutable_installation'],'unchanged whole original installation reader result')
        numeric=numeric_check(samples,observations)
        roles[role]=dict(original_complete_reader_source=pin((repo/'tests'/folder/filename).read_bytes()),
                        original_reader_body_code_unchanged=True,only_HERE_ROOT_archive_locators=True,
                        complete_python_return=pin(complete),installation=install,numeric=numeric,
                        gradient_cases=sum('gradient'in s for s in samples),read_twice=True)
    need(sum(r['numeric']['cases'] for r in roles.values())==975
         and sum(r['numeric']['logical_values'] for r in roles.values())==170396,'all975 actual reference values independently rebuilt')
    env=environment(f)
    return dict(schema='heptatorch.native975.complete-same-job-reference-archive-audit.v1',
       status='PASS_SAME_JOB975_ORIGINAL_REFERENCE_READERS_AND170396_VALUES',head=HEAD,run_id=RUN,
       source_inputs=complete_inputs,strict_full_gzip_streams=gzip_rows,roles=roles,environment=env,
       archive_only=True,historical_paths_created=False,historical_inodes_recreated=False,
       live_reference_environment_claim=False,Torch_executed=False,native_executed=False,
       full_SOURCE_admission=None,full3043_admission=None)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
    sys.dont_write_bytecode=True;active=[True];blocked=[];started=time.monotonic()
    def guard(e,a):
        if not active[0]:return
        bad=e in ('subprocess.Popen','os.fork','os.system','os.posix_spawn','os.posix_spawnp') or e.startswith('os.exec') or e.startswith('socket.connect')
        if e=='open':
            _,m,f=a;bad|=isinstance(f,int) and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND));bad|=isinstance(m,str) and any(x in m for x in 'wax+')
        bad|=e=='import' and (a[0]=='torch' or str(a[0]).startswith('torch.'))
        bad|=e in ('os.mkdir','os.remove','os.rmdir','os.rename','os.link','os.symlink','os.chmod','os.utime')
        if bad:blocked.append(e);raise PermissionError(('archive forbidden effect',e))
    sys.addaudithook(guard)
    try:r=audit(args.root)
    finally:active[0]=False
    need(not blocked,'no forbidden effects');r.update(elapsed_seconds=time.monotonic()-started,forbidden_effect_attempts=blocked)
    Path(args.output).write_bytes(enc(r));print(json.dumps({'status':r['status'],'elapsed_seconds':r['elapsed_seconds']}))
if __name__=='__main__':main()
