#!/usr/bin/env python3
import argparse,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(p):
    h=hashlib.sha256();n=0
    with p.open('rb') as f:
        while b:=f.read(65536):h.update(b);n+=len(b)
    return dict(bytes=n,sha256=h.hexdigest())
def stable(st):return dict(device=st.st_dev,inode=st.st_ino,mode=stat.S_IMODE(st.st_mode),nlink=st.st_nlink,bytes=st.st_size,mtime_ns=st.st_mtime_ns,ctime_ns=st.st_ctime_ns)
def compact(d):return (json.dumps(d,sort_keys=True,indent=2)+'\n').encode()
def restore(archive,out,expected):
    need(not out.exists(),'fresh independent restore');out.mkdir()
    banned=tuple(expected['roots'].values());attempts=[]
    def audit(event,args):
        if event=='open':
            try:p=os.fspath(args[0])
            except TypeError:return
            if isinstance(p,bytes):p=os.fsdecode(p)
            if isinstance(p,str) and any(p==x or p.startswith(x+'/') for x in banned):
                attempts.append(p);raise PermissionError('original source reads forbidden')
    sys.addaudithook(audit)
    wanted={x['member']:x for x in expected['files']};seen=set();metadata=set()
    with tarfile.open(archive,'r|xz') as t:
        iterator=iter(t);first=next(iterator,None);need(first is not None and first.name=='manifest.json' and first.isfile(),'manifest first')
        raw=t.extractfile(first).read();need(raw==compact(expected),'complete exact manifest')
        for m in iterator:
            need(m.isfile() and m.name not in seen and m.name not in metadata,'regular unique member')
            if m.name in ('capture.py','restore.py'):
                raw=t.extractfile(m).read();need(len(raw)==expected['tools'][m.name]['bytes'] and hashlib.sha256(raw).hexdigest()==expected['tools'][m.name]['sha256'],'complete tool body')
                metadata.add(m.name);continue
            need(m.name in wanted and m.size==wanted[m.name]['bytes'] and m.mode==wanted[m.name]['mode'],'exact selected member/size/mode')
            row=wanted[m.name];p=out/m.name;need(p.is_relative_to(out),'bounded member')
            p.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
            with t.extractfile(m) as r,p.open('xb') as w:
                while b:=r.read(65536):w.write(b);h.update(b);n+=len(b)
            os.chmod(p,row['mode'])
            need(n==row['bytes'] and h.hexdigest()==row['sha256'],'whole extracted member');seen.add(m.name)
    need(seen==set(wanted) and metadata=={'capture.py','restore.py'},'complete archive census')
    actual={str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()}
    need(actual==set(wanted),'complete restored file census')
    for n,row in wanted.items():
        p=out/n;need(not p.is_symlink() and stat.S_IMODE(p.stat().st_mode)==row['mode'] and pin(p)=={k:row[k] for k in ('bytes','sha256')},'full independent rehash and original mode')
    need(not attempts,'zero original reads')
    return dict(status='PASS_ALL_ORIGINAL_FILES_BYTES_MODES_AND_INDEPENDENT_RESTORE',files=len(seen),bytes=sum(x['bytes'] for x in wanted.values()),original_open_attempts=attempts,archive=pin(archive),manifest=dict(bytes=len(compact(expected)),sha256=hashlib.sha256(compact(expected)).hexdigest()),destination=str(out))
def main():
    p=argparse.ArgumentParser();p.add_argument('--selection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output
    need(not out.exists(),'fresh capsule directory');out.mkdir()
    roots=json.loads(a.selection.read_bytes());rows=[]
    for label,path in roots.items():
        r=Path(path);need((r.is_dir() or r.is_file()) and not r.is_symlink(),'regular selected root or fixed file')
        for q in ([r] if r.is_file() else sorted(r.rglob('*'))):
            need(not q.is_symlink(),'no symlink')
            if q.is_dir():continue
            st=q.stat();need(stat.S_ISREG(st.st_mode),'regular selected file')
            v=pin(q);need(stable(st)==stable(q.stat()),'stable complete source read')
            rows.append(dict(member='payload/'+label+'/'+(q.name if q==r else str(q.relative_to(r))),original_path=str(q),mode=stat.S_IMODE(st.st_mode),identity=stable(st),**v))
    code=Path(__file__).read_bytes()
    restore_code=b"import sys,json,tarfile\nfrom pathlib import Path\narchive=Path(sys.argv[1]);out=Path(sys.argv[2])\nwith tarfile.open(archive,'r:xz') as t:\n manifest=json.load(t.extractfile('manifest.json'));source=t.extractfile('capture.py').read()\nns={'__name__':'independent_restore'};exec(compile(source,'captured-whole-capture.py','exec'),ns)\nprint(json.dumps(ns['restore'](archive,out,manifest),sort_keys=True))\n"
    manifest=dict(schema='heptatorch.complete-physical-frozen-originals.v1',roots=roots,files=rows,tools={n:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for n,b in [('capture.py',code),('restore.py',restore_code)]},scope='whole original actual344 reference and actual complete source inputs; no native qualification or new Torch execution')
    archive=out/'fixed344-original-complete.tar.xz'
    class Stream:
        def __init__(self,f):self.f=f;self.h=hashlib.sha256();self.n=0
        def read(self,n=-1):
            b=self.f.read(n);self.h.update(b);self.n+=len(b);return b
    with tarfile.open(archive,'w:xz',preset=3) as t:
        for name,b in [('manifest.json',compact(manifest)),('capture.py',code),('restore.py',restore_code)]:
            m=tarfile.TarInfo(name);m.size=len(b);m.mode=0o644;t.addfile(m,io.BytesIO(b))
        for row in rows:
            q=Path(row['original_path']);need(stable(q.stat())==row['identity'],'stable source before tar')
            m=tarfile.TarInfo(row['member']);m.size=row['bytes'];m.mode=row['mode']
            with q.open('rb') as f:
                s=Stream(f);t.addfile(m,s);need(s.n==row['bytes'] and s.h.hexdigest()==row['sha256'],'whole streamed input')
            need(stable(q.stat())==row['identity'],'stable source after tar')
    (out/'manifest.json').write_bytes(compact(manifest));(out/'restore.py').write_bytes(restore_code)
    proof=restore(archive,out/'independent-restored',manifest)
    (out/'restore-report.json').write_bytes(compact(proof));print(json.dumps(proof,sort_keys=True))
if __name__=='__main__':
    selection=Path('/data/heptatorch-rankn-fixed344-fullcapture-r3-v1.selection.json')
    need(not selection.exists(),'fresh selection')
    selection.write_text("{\"actual344\":\"/data/heptatorch-rankn-floating344-fixed-reference-v1\",\"fixed_sources\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2\",\"controller\":\"/data/heptatorch-rankn-floating344-fixed-reference-v1.controller.py\",\"packet\":\"/data/heptatorch-rankn-floating344-fixed-reference-v1.packet.json\",\"fixed_input_00\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json\",\"fixed_input_01\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private/bin/python3.12\",\"fixed_input_02\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository/build/pytorch-install.json\",\"fixed_input_03\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository/compatibility/pytorch-oracle-lock.json\",\"fixed_input_04\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository/compatibility/upstream-lock.json\",\"fixed_input_05\":\"/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository/tests/pytorch_oracle.py\"}"+'\n')
    sys.argv=[sys.argv[0],'--selection',str(selection),'--output','/data/heptatorch-rankn-fixed344-fullcapture-r3-v1']
    main()
