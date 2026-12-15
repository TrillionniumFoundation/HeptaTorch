#!/usr/bin/env python3
"""Package every frozen source, full inverse and original source-only result as bounded immutable text carriers."""
from pathlib import Path
import argparse, base64, difflib, hashlib, json, stat, zlib

def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())

def need(ok,message):
    if not ok:raise AssertionError(message)

def jt(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--parent-assembler',type=Path,required=True);a=p.parse_args()
    root=a.root.resolve(strict=True);out=root/'complete-package-v2';need(not out.exists(),'fresh immutable carrier directory');out.mkdir()
    files={}
    def add(name,path):
        s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink(),'whole ordinary source')
        raw=path.read_bytes();t=path.lstat();fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw)==s.st_size and all(getattr(t,k)==getattr(s,k)for k in fields),'whole byte/identity metadata unchanged; atime is an ordinary read effect')
        need(name not in files,'unique complete member');files[name]=dict(text=raw.decode(),pin=pin(raw),mode=0o644)
    for path in sorted((root/'repository').rglob('*')):
        if path.is_file():add('repository/'+path.relative_to(root/'repository').as_posix(),path)
    for name in ('generate_integration.py','generate_checker.py','check_integration.py','restore_repository.py','pack_complete.py','pack_complete_v2.py','pack-whole-inverse.json','pack-original-failure.json','checker-whole-inverse.json'):
        add('support/'+name,root/name)
    for name in ('original-inputs.json','old-artifacts.json','scope-pure.py','scope-comparison.py','scope-pure-inverse.json','scope-comparison-inverse.json','comparison-template.py'):
        add('support/inputs/'+name,root/'inputs'/name)
    for directory in ('generated-v1','static-check-v1','source-census-v1','repository-restoration-v1','evidence'):
        for path in sorted((root/directory).rglob('*')):
            if path.is_file():add('support/'+path.relative_to(root).as_posix(),path)
    total=sum(r['pin']['bytes']for r in files.values())
    payload=jt(dict(schema='heptatorch.main2296.native20.complete-review-recovery.v1',
        original_physical_records_are_historical_and_not_rebound_by_restore=True,files=files)).encode()
    compressed=zlib.compress(payload,9);encoded=base64.b64encode(compressed)
    parts=[]
    for offset in range(0,len(encoded),700000):
        body=encoded[offset:offset+700000];name='part-'+format(len(parts),'03d')+'.b64'
        with (out/name).open('xb')as f:f.write(body)
        parts.append(dict(path=name,offset=offset,**pin(body)))
    index=dict(schema='heptatorch.main2296.native20.complete-source-carriers.v1',codec='base64-of-zlib',
        file_count=len(files),file_payload_bytes=total,files={n:{k:r[k]for k in ('pin','mode')}for n,r in files.items()},
        parts=parts,payload=pin(payload),compressed=pin(compressed),encoded=pin(encoded))
    index_text=jt(index)
    with (out/'index.json').open('x')as f:f.write(index_text)
    parent=a.parent_assembler.read_text();current=parent
    line=next(x for x in parent.splitlines()if x.startswith('INDEX_PIN='))
    current=current.replace(line,'INDEX_PIN='+json.dumps(pin(index_text),sort_keys=True,separators=(',',':')))
    current=current.replace('heptatorch.main2296.complete-source-carriers.v1','heptatorch.main2296.native20.complete-source-carriers.v1')
    current=current.replace('heptatorch.main2296.complete-review-recovery.v1','heptatorch.main2296.native20.complete-review-recovery.v1')
    current=current.replace('heptatorch.main2296.complete-source-assembly-result.v1','heptatorch.main2296.native20.complete-source-assembly-result.v1')
    current=current.replace("index['file_count']==147","index['file_count']=="+str(len(files))).replace("len(obj['files'])==147","len(obj['files'])=="+str(len(files)))
    current=current.replace('PASS_ALL147_COMPLETE_ORIGINAL_BODIES','PASS_ALL'+str(len(files))+'_COMPLETE_ORIGINAL_BODIES').replace('restored_files=147','restored_files='+str(len(files))).replace('files=147,','files='+str(len(files))+',')
    compile(current,'assemble_complete.py','exec',dont_inherit=True,optimize=0)
    with (root/'assemble_complete.py').open('x')as f:f.write(current)
    aa,bb=parent.splitlines(keepends=True),current.splitlines(keepends=True);edits=[]
    for tag,i,j,k,l in difflib.SequenceMatcher(a=aa,b=bb,autojunk=False).get_opcodes():
        if tag!='equal':edits.append(dict(before_start=i,before_end=j,after_start=k,after_end=l,before=''.join(aa[i:j]),after=''.join(bb[k:l])))
    forward,reverse=aa[:],bb[:]
    for e in reversed(edits):
        forward[e['before_start']:e['before_end']]=e['after'].splitlines(keepends=True);reverse[e['after_start']:e['after_end']]=e['before'].splitlines(keepends=True)
    need(''.join(forward)==current and ''.join(reverse)==parent,'entire assembly inverse')
    (root/'assembler-whole-inverse.json').write_text(jt(dict(before=parent,after=current,before_pin=pin(parent),after_pin=pin(current),line_edits=edits,whole_forward_inverse=True)))
    result=dict(status='PASS_COMPLETE_SOURCE_TEXT_CARRIERS_ONLY',files=len(files),file_payload_bytes=total,
        index=pin(index_text),payload=pin(payload),compressed=pin(compressed),encoded=pin(encoded),parts=len(parts),assembler=pin(current),
        native_executed=False,Torch_executed=False,cold_executed=False)
    (root/'complete-package-result.json').write_text(jt(result));print(jt(result),end='')

if __name__=='__main__':main()
