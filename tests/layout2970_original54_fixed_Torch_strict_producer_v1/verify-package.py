#!/usr/bin/env python3
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('complete source admission creates no process')
    if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
        AUDIT['torch_import_attempts']+=1;raise RuntimeError('complete source admission imports no Torch')
sys.addaudithook(audit)
import argparse,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1,'ordinary complete source')
    raw=path.read_bytes();z=path.lstat();need(len(raw)==s.st_size and all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable whole source');return raw
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true -I -S -B')
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    raw=read(HERE/'source-index.json');need(pin(raw)['sha256']==a.source_index_sha256,'external source index pin');index=json.loads(raw);paths=set()
    for path in HERE.rglob('*'):
        need(not path.is_symlink(),'no source symlink')
        if path.is_file():paths.add(path.relative_to(HERE).as_posix())
    need(paths==set(index['files'])|{'source-index.json'},'all and only complete source census');texts={}
    for name,w in index['files'].items():
        b=read(HERE/name);need(pin(b)==w and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'whole source and mode')
        texts[name]=b.decode()
        if name.endswith('.py'):compile(b,str(HERE/name),'exec',dont_inherit=True)
    prior=json.loads(texts['basis2846/source-index.json'])
    need({name[len('basis2846/'):] for name in paths if name.startswith('basis2846/')}==set(prior['files'])|{'source-index.json'},'entire original2846 producer source population')
    for name,w in prior['files'].items():need(pin(texts['basis2846/'+name].encode())==w,'entire prior producer source byte identity')
    for record in json.loads(texts['basis2846/complete-image-source-inverse.json'])['inverses']:
        before=texts['basis2846/'+record['basis']];after=texts['basis2846/'+record['derived']]
        need(pin(before.encode())=={k:record['basis_pin'][k] for k in ('bytes','sha256')} and pin(after.encode())=={k:record['derived_pin'][k] for k in ('bytes','sha256')},'whole prior source-lineage pins')
        current=before
        for e in record['edits']:need(current.count(e['before'])==e['count'],'unique prior source edit');current=current.replace(e['before'],e['after'])
        need(current==after,'whole original2846 producer lineage reproduced')
        for e in reversed(record['edits']):need(current.count(e['after'])==e['count'],'unique prior inverse');current=current.replace(e['after'],e['before'])
        need(current==before,'entire prior producer inverse')
    records=json.loads(texts['complete-image-source-inverse.json'])['inverses']
    for record in records:
        before=texts[record['basis']];after=texts[record['derived']]
        need(pin(before.encode())=={k:record['basis_pin'][k] for k in ('bytes','sha256')} and pin(after.encode())=={k:record['derived_pin'][k] for k in ('bytes','sha256')},'whole before after source pins')
        forward=before
        for e in record['edits']:need(forward.count(e['before'])==e['count'],'exact forward occurrence');forward=forward.replace(e['before'],e['after'])
        need(forward==after,'every derived source byte')
        reverse=after
        for e in reversed(record['edits']):need(reverse.count(e['after'])==e['count'],'exact reverse occurrence');reverse=reverse.replace(e['after'],e['before'])
        need(reverse==before,'entire original source inverse')
    for name in ('basis-tail48-compare.py','original-reference54-worker.py','original-reference-source-index.json','original-reference-cases.json','original-oracle/tests/pytorch_oracle.py','original-oracle/compatibility/pytorch-oracle-lock.json','original-oracle/compatibility/upstream-lock.json'):
        need(texts[name]==texts['basis-producer/'+name],'whole original reference and strict basis unchanged')
    for name,w in index['files'].items():need(pin(read(HERE/name))==w,'all source unchanged')
    need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'zero-process source audit')
    result=dict(status='PASS_COMPLETE_STRICT54_IMAGE2970_SOURCE_PACKAGE',files=len(paths),source_index=pin(raw),whole_inverses=len(records),all_original_reference_sources_unchanged=True,actual_strict_join_executed=False,audit=AUDIT)
    with a.output.open('x') as f:f.write(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result),flush=True)
if __name__=='__main__':main()
