"""Archive complete exact2629 view originals without changing any gate result."""
import argparse,hashlib,io,json,lzma,stat,tarfile
from pathlib import Path,PurePosixPath
SOURCE='f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0'
IMAGE='2226d7758eb6f025c7513e53d03bbc211a85c9851cd1590bddfe1dfa0f6f0519'
ROOTS={v:Path('/data/heptatorch-26f138-f64-view-unified2629-'+v) for v in ('v1','v2')}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary original')
    b=p.read_bytes();z=p.lstat();f=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(f(a)==f(z) and len(b)==a.st_size,'stable complete original');return b,stat.S_IMODE(a.st_mode)
def verify(raw):
    read=lambda p:json.loads(raw[p]);ex='/preflight/f64_view/execution-v1/'
    old=read('v1'+ex+'native/report.json');new=read('v2'+ex+'native/report.json')
    failed=read('v2'+ex+'pure/report.json');pure=read('v2/environment-recovery-v1/pure/report.json')
    recovery=read('v2/environment-recovery-v1/report.json')
    need(old['status']=='FAIL' and old['failures']==['packet-controls'],'original packet-control failure retained')
    need(new['status']=='PASS_NATIVE_F64_VIEW' and new['failures']==[] and new['all_inputs_unchanged'],'whole successful native population')
    for v,n in [('v1',old),('v2',new)]:
        need(n['source_sha256']==SOURCE and n['native_sha256']==IMAGE,'exact2629 image')
        need(n['cases']==1124 and n['native_sessions']==len(n['results'])==1175,'all numerical and control cases')
        need(n['Torch_executed'] and n['native_executed'] and n['strict_reference_qualified'],'actual complete strict reference')
        need(pin(raw[v+ex+'native/reference/report.json'])['sha256']==n['reference_sha256'],'complete actual reference report')
        process=read(v+ex+'processes/native/process.json')
        need(process['started'] and process['exit_code']==(1 if v=='v1' else 0) and process['stdout_EOF'] and process['stderr_EOF'],'actual native terminal')
        for c in ('stdout','stderr'):
            need(pin(raw[v+ex+'processes/native/runner.'+c])==dict(bytes=process[c+'_bytes'],sha256=process[c+'_sha256']),'whole original native process stream')
        need(read(v+ex+'report.json')['status']=='FAIL','original enclosing suite failure retained')
    need((new['frames'],new['owner_reads'],new['checks'])==(55557,30188,391902),'whole native census')
    need(old['original_case_sha256']==new['original_case_sha256'] and old['original_case_input_sha256']==new['original_case_input_sha256'],'unchanged original numerical recipes')
    need(failed['status']=='FAIL' and failed['error']['type']=='OSError' and '[Errno 28]' in failed['error']['message'],'original ENOSPC retained')
    need(pure['status']=='PASS_COMPLETE_F64_VIEW1124_RAW_REPLAY' and pure['numerical_qualified'] and pure['complete_files_rechecked']==len(pure['inputs'])==34045,'whole independent original replay')
    need(not pure['native_executed'] and not pure['Torch_executed'],'replay did not rerun tensors')
    need(pure['native_report']==pin(raw['v2'+ex+'native/report.json']),'exact original native report binding')
    need(recovery['status']=='PASS_COMPLETE_ORIGINAL_VIEW1124_REPLAY_WITH_DATA_SCRATCH' and recovery['original_failures_unchanged'] and not recovery['original_outer_terminal_reconstructed'],'separate recovery, unchanged original terminal gap')
    need(recovery['pure_report']==pin(raw['v2/environment-recovery-v1/pure/report.json']),'entire original recovery binding')
    for p,expected in recovery['original_inputs'].items():need(pin(raw['v2/'+Path(p).relative_to(ROOTS['v2']).as_posix()])==expected,'all complete original recovery inputs')
    return dict(status='PASS_EXACT2629_VIEW1124_NATIVE_AND_SEPARATE_REPLAY',source_sha256=SOURCE,native_sha256=IMAGE,
        cases=1124,sessions=1175,frames=55557,owner_observations=30188,assertions=391902,complete_replay_files=34045,
        original_packet_failure_retained=True,original_ENOSPC_failure_retained=True,original_outer_terminal_reconstructed=False,
        all_native_raw_owner_files_embedded=False,common2662_qualified=False,full_pytorch_rewrite_complete=False)
def capture(output,extras):
    paths={}
    def add(v,r,rel):
        p=r/rel;need(p.is_file(),'required original '+str(p));paths[v+'/'+rel]=p
    def tree(v,r,rel):
        p=r/rel;need(p.is_dir(),'required directory '+str(p))
        for q in sorted(p.rglob('*')):
            if q.is_file():paths[v+'/'+q.relative_to(r).as_posix()]=q
    for v,r in ROOTS.items():
        pre='preflight/f64_view';ex=pre+'/execution-v1'
        for rel in [pre+'/source-preflight.json',pre+'/admission-config.json',ex+'/report.json',ex+'/native/report.json']:add(v,r,rel)
        for p in (r/ex/'native').iterdir():
            if p.is_file():paths[v+'/'+p.relative_to(r).as_posix()]=p
        for rel in ['repository/tests/f64_view_unified2629_'+v,ex+'/processes',ex+'/native/reference',ex+'/native/reference-execution']:tree(v,r,rel)
    for rel in ['preflight/f64_view/execution-v1/pure/report.json','environment-recovery-v1/report.json','environment-recovery-v1/request.json','environment-recovery-v1/pure/report.json']:add('v2',ROOTS['v2'],rel)
    tree('structural-diagnostic',Path('/data/heptatorch-26f138-root-view2629-current-controls-probe-v1'),'.')
    tree('root-originals',extras,'.')
    raw={};inventory={}
    for name,path in sorted(paths.items()):
        data,mode=whole(path);raw[name]=data;inventory[name]=dict(**pin(data),mode=mode,original_path=str(path))
    qualification=verify(raw);output.mkdir(parents=True,exist_ok=False)
    archive_path=output/'complete.tar.xz'
    with tarfile.open(archive_path,'w:xz',format=tarfile.PAX_FORMAT,preset=6) as archive:
        for name,data in raw.items():
            member=tarfile.TarInfo(name);member.size=len(data);member.mode=inventory[name]['mode'];member.uid=member.gid=member.mtime=0
            archive.addfile(member,io.BytesIO(data))
    need(all(whole(paths[n])==(data,inventory[n]['mode']) for n,data in raw.items()),'every original unchanged after capture')
    report=dict(schema='heptatorch.view2629.complete-primary-originals.v1',files=len(inventory),original_bytes=sum(x['bytes'] for x in inventory.values()),
        archive=pin(archive_path.read_bytes()),inventory=inventory,qualification=qualification,
        scope='All listed complete reports, sources, actual reference raw files and process streams. Per-case native Owner/transport bytes and external installed wheel/build inputs remain at original bound paths.')
    (output/'manifest.json').write_bytes(encoded(report));return report
def restore(package,output):
    manifest=json.loads((package/'manifest.json').read_bytes());packed=(package/'complete.tar.xz').read_bytes()
    need(pin(packed)==manifest['archive'],'whole archive identity');decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    data=decoder.decompress(packed,max_length=manifest['original_bytes']+(manifest['files']+2)*10240)
    need(decoder.eof and not decoder.unused_data,'one complete XZ stream');output.mkdir(parents=True,exist_ok=False);raw={}
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as archive:
        members=archive.getmembers();need([m.name for m in members]==sorted(manifest['inventory']),'whole ordered member census')
        for m in members:
            rel=PurePosixPath(m.name);need(m.isfile() and not rel.is_absolute() and '..' not in rel.parts,'bounded ordinary member')
            b=archive.extractfile(m).read();row=manifest['inventory'][m.name]
            need(pin(b)=={k:row[k] for k in ('bytes','sha256')} and len(b)==m.size and m.mode==row['mode'],'all original bytes and modes')
            p=output/m.name;p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f:f.write(b)
            p.chmod(m.mode);need(whole(p)==(b,m.mode),'whole restored original');raw[m.name]=b
    q=verify(raw);need(q==manifest['qualification'],'qualification joins rebuilt from original bytes')
    result=dict(status='PASS_COMPLETE_VIEW2629_PRIMARY_RESTORATION',files=len(raw),original_bytes=sum(len(b) for b in raw.values()),qualification=q,archive=manifest['archive'],native_executed=False,Torch_executed=False)
    (output/'restoration.json').write_bytes(encoded(result));return result
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('mode',choices=['capture','restore']);p.add_argument('--output',required=True,type=Path);p.add_argument('--package',type=Path);p.add_argument('--extras',type=Path);a=p.parse_args()
    r=capture(a.output,a.extras) if a.mode=='capture' else restore(a.package,a.output);print(json.dumps({k:r[k] for k in ('files','original_bytes','archive')}),flush=True)
if __name__=='__main__':main()
