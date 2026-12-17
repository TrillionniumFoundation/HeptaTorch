#!/usr/bin/env python3
"""Reassemble the original fixed344 archive from complete Git text parts and run its original byte/mode restore."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1
        raise RuntimeError('restore starts no process')
    if event=='import' and args and (args[0]=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['Torch_import_attempts']+=1
        raise RuntimeError('restore imports no Torch')
sys.addaudithook(audit)
import argparse,base64,hashlib,json,stat,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    m=json.loads((HERE/'parts-manifest.json').read_bytes());need(m['original_files']==57 and m['original_bytes']==36994010,'original fixed57 census')
    a.output.mkdir(parents=True,exist_ok=False);archive=a.output/'fixed344-original-complete.tar.xz';total=0;whole=hashlib.sha256();rows=[]
    with archive.open('xb') as out:
        for index,row in enumerate(m['parts']):
            need(row['index']==index and not Path(row['path']).is_absolute() and '..' not in Path(row['path']).parts,'exact bounded ordered Git part')
            path=HERE/row['path'];st=path.lstat();need(stat.S_ISREG(st.st_mode) and not path.is_symlink() and st.st_nlink==1,'ordinary part')
            h=hashlib.sha256();git=hashlib.sha1(('blob %d\0'%row['bytes']).encode());decoded=hashlib.sha256();n=d=0
            with path.open('rb') as f:
                while chunk:=f.read(65536):
                    need(len(chunk)%4==0,'base64 chunk quantum')
                    data=base64.b64decode(chunk,validate=True);need(base64.b64encode(data)==chunk,'canonical complete base64 chunk')
                    h.update(chunk);git.update(chunk);n+=len(chunk);decoded.update(data);d+=len(data);whole.update(data);total+=len(data);out.write(data)
            need(n==row['bytes'] and h.hexdigest()==row['sha256'] and git.hexdigest()==row['blob'],'full original Git text identity')
            need(d==row['decoded_bytes'] and decoded.hexdigest()==row['decoded_sha256'],'full decoded part bytes')
            z=path.lstat();need(all(getattr(st,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole part read')
            rows.append(dict(index=index,bytes=n,decoded_bytes=d,sha256=h.hexdigest(),blob=git.hexdigest()))
    need(dict(bytes=total,sha256=whole.hexdigest())==m['archive'],'entire original compressed archive bytes')
    with tarfile.open(archive,'r:xz') as t:
        raw=t.extractfile('manifest.json').read();need(pin(raw)==m['original_manifest'],'whole original file/mode manifest')
        original=json.loads(raw);source=t.extractfile('capture.py').read()
        need(pin(source)=={k:m['original_capture'][k] for k in ('bytes','sha256')} and source==(HERE/'original-capture.py').read_bytes(),'whole original capture/restore implementation')
        need(len(original['files'])==57 and sum(x['bytes'] for x in original['files'])==36994010,'whole original file population')
    ns={'__name__':'original_fixed344_restore'};exec(compile(source,'original-fixed344-capture.py','exec'),ns)
    proof=ns['restore'](archive,a.output/'restored',original)
    need(proof['status']=='PASS_ALL_ORIGINAL_FILES_BYTES_MODES_AND_INDEPENDENT_RESTORE' and proof['files']==57 and proof['bytes']==36994010 and proof['original_open_attempts']==[],'all original57 bytes/modes without original paths')
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'zero process/Torch')
    result=dict(schema='heptatorch.fixed344.Git-only-full57-restore.v1',status='PASS_ALL57_FIXED344_ORIGINALS_FROM_COMPLETE_GIT_PARTS',parts=rows,archive=m['archive'],original_restore=proof,audit=AUDIT,new_reference_executed=False)
    (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
