#!/usr/bin/env python3
"""Produce only the original2073 pair interface and its two dependent pins."""
import ast
import hashlib
import json
from pathlib import Path

BASE = Path('/workspace/scratch/96be4b2d4f31/runtime_v294')
OUT = Path('/var/tmp/heptatorch_runtime_2075_v1/baseline-pair-fix-v1')
CI = 'tools/ci/typed_chain2073_native_ci_v1/ci.py'
LOCK = 'tools/ci/typed_chain2073_native_ci_v1/source-lock.json'
WF = '.github/workflows/typed-chain2073-native-baseline.yml'

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def write(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream: stream.write(raw)

def textfile(path):
    return path.read_bytes().decode('utf-8')

def main():
    ci = textfile(BASE/'integration-v2/files'/CI)
    lock = textfile(BASE/'integration-v2/files'/LOCK)
    wf = textfile(BASE/'integration-compact-v1/files'/WF)
    expected = {
      CI:dict(bytes=19716,sha256='cb03b97704b7d99da81c32ae9bb50a29a859105c62d117938b8a9dbb9561bd9c',git_blob_sha1='d10b51ead4ea2e3ca2a5f639444031230a27f00d'),
      LOCK:dict(bytes=15993,sha256='4eb2499d7fd9ffff2d8b82d14f2c120de242eaf7b423052487bef3b79e7d2257',git_blob_sha1='61ff401f0183408dcc8dd393309cf0381c1ab509'),
      WF:dict(bytes=54259,sha256='7a633c56dfe8599b354359d94cc52e0e82b3e737781f4a250307dae1e4e0236c',git_blob_sha1='8b2caac2bfa112bb5743fbc7e47ce8dd9a9cc95c')}
    before = {CI:ci,LOCK:lock,WF:wf}
    assert all(pin(t.encode())==expected[n] for n,t in before.items())
    old = "and pair['native'] == ELF and pair['candidate_executed'] is False"
    new = "and pair['native'] == {k: ELF[k] for k in ('bytes','sha256')} and pair['candidate_executed'] is False"
    assert ci.count(old)==1
    ci2=ci.replace(old,new)
    old2="    return pair, row\n\ndef reference_read"
    new2="    _, actual_elf = read(root/'first/native/heptatorch', ELF)\n    need(actual_elf['identity'] == ELF\n         and pair['native'] == {k: actual_elf['identity'][k] for k in ('bytes','sha256')},\n         'whole actual ELF bytes/SHA/Git and exact two-field pair identity')\n    return pair, row\n\ndef reference_read"
    assert ci2.count(old2)==1
    ci2=ci2.replace(old2,new2)
    ast.parse(ci2); compile(ci2,CI,'exec',dont_inherit=True,optimize=0)
    lockobj=json.loads(lock)
    assert lockobj['files'][CI]==expected[CI]
    lockobj['files'][CI]=pin(ci2.encode())
    lock2=encoded(lockobj).decode()
    oldline=[s for s in wf.splitlines(True) if s.lstrip().startswith('fixed = ')]
    assert len(oldline)==1
    line=oldline[0]; indent=line[:len(line)-len(line.lstrip())]
    fixed=ast.literal_eval(line.strip()[len('fixed = '):])
    assert fixed=={CI:expected[CI],LOCK:expected[LOCK]}
    assert line==indent+'fixed = '+repr(fixed)+'\n'
    fixed[CI]=pin(ci2.encode());fixed[LOCK]=pin(lock2.encode())
    newline=indent+'fixed = '+repr(fixed)+'\n'
    assert wf.count(line)==1
    wf2=wf.replace(line,newline)
    edits={CI:[dict(before=old,after=new),dict(before=old2,after=new2)],
           LOCK:[dict(before=lock,after=lock2)],WF:[dict(before=line,after=newline)]}
    after={CI:ci2,LOCK:lock2,WF:wf2}
    files=[]
    for name in (CI,LOCK,WF):
        forward=before[name]
        for edit in edits[name]:
            assert forward.count(edit['before'])==1
            forward=forward.replace(edit['before'],edit['after'])
        assert forward==after[name]
        reverse=after[name]
        for edit in reversed(edits[name]):
            assert reverse.count(edit['after'])==1
            reverse=reverse.replace(edit['after'],edit['before'])
        assert reverse==before[name]
        files.append(dict(path=name,mode='100644',before=dict(text=before[name],**pin(before[name].encode())),
             after=dict(text=after[name],**pin(after[name].encode())),edits=edits[name]))
        write(OUT/'files'/name,after[name].encode())
    review=dict(schema='heptatorch.original2073.pair-field-interface-fix.v1',
       parent_commit='14b2efc1df80a4c3ae3e012ac1c9a9d8173de3a2',
       original_actual_failure=dict(run_id=49457128471,job_id=152244841309,
          stage='binding before native/replay',numerical_failure=False,
          log=dict(bytes=132726,sha256='0344238b8a01acd9f06b18abb848c76394cabc0f01424746a29ebf0f811d9242',git_blob_sha1='42a0ac15ac1aeec216b7a9ec6aecddd4d66e6634')),
       issue='Original complete pair reports exactly bytes/SHA256; the separate ELF pin also has Git blob SHA1.',
       changes='Strict two-field pair equality plus a complete stable physical ELF read checking all three fields; only dependent lock and bootstrap pins change.',
       files=files,publication=[dict(path=r['path'],mode=r['mode'],**{k:r['after'][k]for k in ('bytes','sha256','git_blob_sha1')})for r in files],
       untouched=['original pair.py','all26 gate sources','original30 recipes','all17-field numerical predicates','all Owner/refusal/release predicates','all CI steps and compact archive code except two bootstrap identities'],
       actual_validation=None,new_CI=None,product_execution=False)
    write(OUT/'review.json',encoded(review))
    write(OUT/'publication-manifest.json',encoded(review['publication']))
    write(OUT/'plain-tree.json',encoded([dict(path=r['path'],mode=r['mode'],type='blob',sha=r['git_blob_sha1'])for r in review['publication']]))
    print(json.dumps(dict(status='THREE_LEAF_PAIR_INTERFACE_FIX_GENERATED',review=pin(encoded(review)),publication=review['publication']),sort_keys=True))

if __name__=='__main__':main()
