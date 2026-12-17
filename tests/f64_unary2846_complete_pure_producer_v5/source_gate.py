#!/usr/bin/env python3
"""Complete code and source-lineage reader; caller installs its earliest audit."""
import ast,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink==1,'ordinary complete input '+str(path))
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'unchanged whole input '+str(path))
    return raw
def same_pin(raw,row):return pin(raw)=={k:row[k] for k in ('bytes','sha256')}
def inverse(base,derived,edits):
    current=base
    for e in edits:
        need(current.count(e['before'])==e.get('count',1),'whole forward exact occurrence')
        current=current.replace(e['before'],e['after'])
    need(current==derived,'every derived source byte explained')
    for e in reversed(edits):
        need(current.count(e['after'])==e.get('count',1),'whole reverse exact occurrence')
        current=current.replace(e['after'],e['before'])
    need(current==base,'every original source byte restored')
def nonmain(raw):
    return [ast.get_source_segment(raw,n) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and getattr(n,'name','')!='main']
def verify(expected):
    index_raw=read(HERE/'source-index.json');need(pin(index_raw)['sha256']==expected,'caller-fixed entire source index')
    index=json.loads(index_raw);paths=set()
    for p in HERE.rglob('*'):
        need(not p.is_symlink(),'no source symlink')
        if p.is_file():paths.add(p.relative_to(HERE).as_posix())
    need(paths==set(index['files'])|{'source-index.json'},'all and only frozen complete source population')
    raws={}
    for name,wanted in index['files'].items():
        raw=read(HERE/name);need(same_pin(raw,wanted),'whole source '+name)
        need(stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'original source mode '+name)
        raws[name]=raw.decode()
        if name.endswith('.py'):compile(raw,str(HERE/name),'exec',dont_inherit=True)
    memory=json.loads(raws['lineage/complete-memory-release-inverse.json'])
    inverse(raws['lineage/pure54-v1.py'],raws['lineage/pure54-memory-v2.py'],memory['edits'])
    need(same_pin(raws['lineage/pure54-v1.py'].encode(),memory['basis']) and same_pin(raws['lineage/pure54-memory-v2.py'].encode(),memory['derived']),'whole memory lineage pins')
    need(raws['templates/clone54.py']==raws['lineage/pure54-memory-v2.py'],'exact completed-case memory successor')
    scope=json.loads(raws['complete-unary-scope-inverse.json'])
    inverse(raws[scope['basis']],raws[scope['derived']],scope['edits'])
    need(same_pin(raws[scope['basis']].encode(),scope['basis_pin']) and same_pin(raws[scope['derived']].encode(),scope['derived_pin']),'whole216 template lineage pins')
    need(nonmain(raws['lineage/pure54-v1.py'])==nonmain(raws['templates/clone54.py'])==nonmain(raws['templates/unary216.py']),'all complete Replay/functions unchanged')
    maps=json.loads(raws['native-source-maps.json'])['variants']
    for name,prefix,count in [('clone54','native54/',19),('unary216','native216/',21)]:
        need(set(maps[name])=={p[len(prefix):] for p in paths if p.startswith(prefix)} and len(maps[name])==count,'entire native source population')
        for filename,wanted in maps[name].items():
            raw=raws[prefix+filename].encode()
            need(same_pin(raw,wanted) and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==wanted['blob'],'full native source identity '+filename)
    native_inverse=json.loads(raws['native216/unary-input216-inverse.json'])
    inverse(raws['native216/basis-unary-input-clone54.py'],raws['native216/native48.py'],native_inverse['changes'])
    need(raws['native216/basis-unary-input-clone54.py']==raws['native54/native48.py'],'whole original54 producer is explicit216 basis')
    need(same_pin(raws['native216/basis-unary-input-clone54.py'].encode(),native_inverse['base']) and same_pin(raws['native216/native48.py'].encode(),native_inverse['derived']),'native216 complete before after pins')
    need(len(native_inverse['unchanged_files'])==18,'all original unchanged18 helpers')
    for filename,wanted in native_inverse['unchanged_files'].items():
        need(raws['native54/'+filename]==raws['native216/'+filename] and same_pin(raws['native216/'+filename].encode(),wanted),'complete unchanged native helper '+filename)
    mode_lineage=json.loads(raws['complete-durable-mode-source-inverse.json'])
    for record in mode_lineage['inverses']:
        old=raws[record['basis']];prior={'derive.py':'lineage/producer-v4-derive.py','source_gate.py':'lineage/producer-v4-source_gate.py'}[record['derived']];new=raws[prior]
        need(same_pin(old.encode(),record['basis_pin']) and same_pin(new.encode(),record['derived_pin']),'whole source mode-lineage pins')
        inverse(old,new,record['edits'])
    alias_lineage=json.loads(raws['complete-original-alias-producer-inverse.json'])
    for record in alias_lineage['inverses']:
        old=raws[record['basis']];new=raws[record['derived']]
        need(same_pin(old.encode(),record['basis_pin']) and same_pin(new.encode(),record['derived_pin']),'whole original alias-successor lineage pins')
        inverse(old,new,record['edits'])
    need(same_pin(raws['lineage/original-manifest-alias-diagnostic-report.json'].encode(),dict(bytes=33993,sha256='b51e823be1b00de96cdbee1e2f64585a7095ab57ffbd11318ab9eafc464c6f1d')),'complete independent actual original-manifest diagnostic')
    need(raws['templates/clone54.py']==raws['lineage/pure54-memory-v2.py'],'every original54 replay predicate unchanged in alias successor')
    contract=json.loads(raws['durable-observer-contract.json'])
    need(contract['manifest']==dict(path='/data/heptatorch-root-f64-unary2846-persistent-v1-complete-originals-v1/manifest.json',bytes=8943796,sha256='d077198a481b3c03bc4e194846f50d93d982c5b1519c9bb3ecb0c083f9b86302'),'original externally fixed whole archive manifest')
    need(raws['templates/clone54.py']==raws['lineage/pure54-memory-v2.py'],'all replay predicates remain unchanged')
    for name,wanted in index['files'].items():need(same_pin(read(HERE/name),wanted),'every source unchanged')
    return dict(status='PASS_COMPLETE2846_PURE54_216_PRODUCER_SOURCE_AND_INVERSES',files=len(paths),source_index=pin(index_raw),native54_source_files=19,native216_source_files=21,native216_whole_edits=len(native_inverse['changes']),all_nonmain_functions_unchanged=True,native_or_Torch_executed=False,actual_pure_qualification=False),raws
