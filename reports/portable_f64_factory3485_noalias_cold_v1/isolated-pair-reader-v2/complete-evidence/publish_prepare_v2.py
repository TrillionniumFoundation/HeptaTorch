"""Preserve finite controls and explicit reader sources, without re-executing gates."""
import base64,difflib,hashlib,json,os,stat,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;OUT=HERE/'publication-v2';OUT.mkdir()
PKG='tools/current_runtime/portable_f64_factory3485_noalias_pair_v2'
REP='reports/portable_f64_factory3485_noalias_cold_v1/isolated-pair-reader-v2'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(name,raw):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644);assert p.read_bytes()==raw;return p
files={}
package=HERE/'candidate-v2/repository'/PKG
for p in sorted(package.iterdir()):files[PKG+'/'+p.name]=p.read_bytes()
for name in ('freeze.py','freeze-v2.py','controls.py','controls-v2.py','stage-controls.py',
    'source-freeze.json','source-freeze-v2.json','controls.stdout','controls.stderr',
    'controls-v2.stdout','controls-v2.stderr','stage-controls.stdout','stage-controls.stderr'):
    files[REP+'/source-and-controls/'+name]=(HERE/name).read_bytes()
for name in ('controls-v1','controls-v2','stage-controls-v1'):
    files[REP+'/source-and-controls/'+name+'-report.json']=(HERE/name/'report.json').read_bytes()
old=(HERE/'repository'/PKG/'isolation.py').read_bytes();new=(package/'isolation.py').read_bytes()
matcher=difflib.SequenceMatcher(a=old,b=new,autojunk=False);edits=[]
for tag,a,b,c,d in matcher.get_opcodes():
    if tag!='equal':edits.append(dict(offset=a,before=old[a:b].decode(),after=new[c:d].decode()))
rebuilt=old
for e in reversed(edits):rebuilt=rebuilt[:e['offset']]+e['after'].encode()+rebuilt[e['offset']+len(e['before'].encode()):]
assert rebuilt==new
restored=new
shift=0;inverse=[]
for e in edits:
    inverse.append(dict(offset=e['offset']+shift,before=e['before'],after=e['after']))
    shift+=len(e['after'].encode())-len(e['before'].encode())
for e in reversed(inverse):
    assert restored[e['offset']:e['offset']+len(e['after'].encode())]==e['after'].encode()
    restored=restored[:e['offset']]+e['before'].encode()+restored[e['offset']+len(e['after'].encode()):]
assert restored==old
files[REP+'/source-and-controls/plan-budget-inverse.json']=dump(dict(original=pin(old),derived=pin(new),
    exact_forward_edits=edits,exact_inverse_edits=inverse,whole_forward_and_inverse_verified=True,
    old_actual_controls_retained=True,new_actual_controls_executed=True))
review=Path('/dev/shm/heptatorch-noalias-cold-A-binding-readback-c10d-v2/pair-reader-review-v2.json')
if review.is_file():
    raw=review.read_bytes();git=hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()
    assert git=='6def481f2468d4f332cf21318eed1de970de0591'
    files[REP+'/independent-source-review-v2.json']=raw
members={}
for name in ('controls-v1','controls-v2','stage-controls-v1'):
    for p in sorted((HERE/name).rglob('*')):
        if p.is_file():
            before=p.stat();raw=p.read_bytes();assert all(getattr(p.stat(),k)==getattr(before,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')) and before.st_nlink==1
            members[p.relative_to(HERE).as_posix()]=(raw,stat.S_IMODE(before.st_mode))
for p in sorted((HERE/'repository'/PKG).iterdir()):members['retained-runtime-v1/'+p.name]=(p.read_bytes(),0o644)
manifest={name:dict(**pin(raw),mode=mode) for name,(raw,mode) in members.items()}
archive=OUT/'complete-finite-controls.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name,(raw,mode) in members.items():
        info=zipfile.ZipInfo(name);info.compress_type=zipfile.ZIP_DEFLATED
        info.external_attr=(stat.S_IFREG|mode)<<16;info.create_system=3
        z.writestr(info,raw)
raw=archive.read_bytes()
with zipfile.ZipFile(archive) as z:
    assert len(z.infolist())==len(manifest) and {i.filename for i in z.infolist()}==set(manifest)
    for i in z.infolist():
        row=manifest[i.filename];body=z.read(i)
        assert pin(body)=={k:row[k] for k in ('bytes','sha256')}
        assert stat.S_IMODE(i.external_attr>>16)==row['mode']
    assert z.testzip() is None
assert raw[-22:-18]==b'PK\x05\x06' and raw[-2:]==b'\0\0'
files[REP+'/complete-finite-controls.zip']=raw
files[REP+'/complete-finite-controls-manifest.json']=dump(dict(schema='heptatorch.noalias3485.complete-finite-controls-originals.v2',
    archive=pin(raw),files=manifest,complete_files=len(manifest),complete_original_bytes=sum(r['bytes'] for r in manifest.values()),
    all_member_crc_sha256_modes_and_eof_verified=True,scope='SOURCE_ONLY_FINITE_CONTROLS_NOT_PRODUCTION_PAIR_QUALIFICATION'))
files[REP+'/execution-observations.json']=dump(dict(scope='actual local source and finite controls only',
    original_source_freeze=dict(chunk_id='827a99',exit_code=0),new_source_freeze=dict(chunk_id='9bcdad',exit_code=0),
    original_controls=dict(initial_chunk_id='2732d2',session_id=40275,terminal_chunk_id='ed1ebf',exit_code=0),
    final_controls=dict(initial_chunk_id='d444a9',session_id=82803,terminal_chunk_id='d993ea',exit_code=0),
    process_metadata_controls=dict(chunk_id='981498',exit_code=0),
    raw_streams_preserved_in_full=True,full_original_source_binding_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False))
files[REP+'/README.md']=('''# Explicit isolated full-pair reader

This new package preserves the complete original binding source and invokes its
single-binding CLI four times in separate ordinary Python processes, in the
original first/second/96-artifact/first/second order. It does not edit the old
consumer or cold receipts. The original pair605d timeout remains a failure.

The aggregate deadline is 1200 seconds, with the original 15-second cleanup
reserve. Parent soft address-space plus active child hard address-space ceilings
sum to the original 4 GiB; both run on one CPU. Original source audit hooks remain
inside each finished child. No compiler, application native or Torch is executed
by this reader. All four complete reports and original process streams are kept.

The main JSON retains every original pair field. It is generated and verified
through exact canonical JSON byte rendering, including both complete original
reports; JSON bool/int, int/float and signed-zero distinctions are preserved.
Pure verify_execution reads all four reports without caching them in Inputs,
checks complete source/sidecar records and actual96 result, and reconstructs
every main-result byte. No source replay or permanent hook runs in this API.

Actual finite results: 55 positive / 22 rejected serialization, custody and
ordinary-process controls; 2 positive / 32 rejected process/plan metadata controls.
Three benign Python children exercise success, failure and timeout preservation.
These are source controls, not four production binding executions or pair PASS.
Original and corrected plan-budget consumer files and reports remain preserved.

The existing unchanged single-binding cProfile job6178 is independently tracked;
its SSH transport errors do not establish its terminal state or pair qualification.
''').encode()
index=[]
for path,body in sorted(files.items()):
    write('files/'+path,body)
    index.append(dict(path=path,mode='100644',**pin(body),git_sha=hashlib.sha1(('blob '+str(len(body))+'\0').encode()+body).hexdigest(),
        encoding='base64',content=base64.b64encode(body).decode()))
write('upload.json',dump(index))
write('manifest.json',dump([dict((k,v) for k,v in row.items() if k not in ('content','encoding')) for row in index]))
print(json.dumps(dict(files=len(index),whole_bytes=sum(r['bytes'] for r in index),archive=pin(raw),members=len(manifest))),flush=True)
