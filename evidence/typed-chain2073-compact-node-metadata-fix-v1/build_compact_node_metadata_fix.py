#!/usr/bin/env python3
"""Accept only original supervisor-node link metadata in the extra artifact."""
import ast
import hashlib
import json
from pathlib import Path

BASE=Path('/workspace/scratch/96be4b2d4f31/runtime_v294')
ROOT=Path('/var/tmp/heptatorch_runtime_2075_v1')
OUT=ROOT/'baseline-compact-link-fix-v1'
WF='.github/workflows/typed-chain2073-native-baseline.yml'

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()

def write(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)

def main():
    before=(ROOT/'baseline-pair-fix-v1/files'/WF).read_text()
    assert pin(before.encode())==dict(bytes=54259,sha256='5ce42765fe0cc78ed5a186e3e3eb4955e4b9d6c02e3ff40534270ceab30ab01e',git_blob_sha1='c814a937c8067f970ba5a3a86db1fc098d05679b')
    old=(BASE/'integration-compact-v1/compact-inline-check.py').read_text()
    oldpart="assert all(row['kind'] in ('file','directory') for row in rows)\n"
    newpart="""assert all(row['kind'] in ('file','directory','symlink') for row in rows)
for row in rows:
    if row['kind'] == 'symlink':
        parts = row['path'].split('/')
        assert len(parts) == 6 and parts[:3] == ['runner-temp','combined-ci','stage-processes']
        assert parts[3] not in ('','.','..') and parts[4:] == ['runtime-bin','node']
        assert set(row) == {'gid','kind','mode','mtime_ns','path','target','target_sha256','uid'}
        assert row['mode'] == '0777' and row['target'] == '/usr/local/bin/node'
        assert row['target_sha256'] == hashlib.sha256(row['target'].encode('utf-8')).hexdigest()
"""
    assert old.count(oldpart)==1
    new=old.replace(oldpart,newpart)
    ast.parse(new);compile(new,'compact-check-node-link-metadata','exec',dont_inherit=True,optimize=0)
    oldblock=''.join('          '+line+'\n'for line in old.splitlines())
    newblock=''.join('          '+line+'\n'for line in new.splitlines())
    assert before.count(oldblock)==1
    after=before.replace(oldblock,newblock)
    assert after.count(newblock)==1 and after.replace(newblock,oldblock)==before
    write(OUT/'files'/WF,after.encode())
    write(OUT/'compact-inline-before.py',old.encode())
    write(OUT/'compact-inline-after.py',new.encode())
    manifest_raw=(ROOT/'baseline202/manifest.json').read_bytes()
    m=json.loads(manifest_raw)
    links=[r for r in m['members']if r['kind']=='symlink']
    assert len(links)==8
    review=dict(schema='heptatorch.original2073.compact-supervisor-node-metadata-fix.v1',
       original_run=49457128471,original_job=152244841309,original_step=18,
       original_failure='Original transport checker line14 rejected8 supervisor runtime-bin/node symlink metadata records; original reference completed and original compact ZIP uploaded.',
       only_changed_publication_path=WF,whole_workflow=dict(before=dict(text=before,**pin(before.encode())),after=dict(text=after,**pin(after.encode()))),
       complete_inline=dict(before=dict(text=old,**pin(old.encode())),after=dict(text=new,**pin(new.encode()))),
       edit=dict(before=oldpart,after=newpart),
       original_actual_manifest=dict(text=manifest_raw.decode(),**pin(manifest_raw)),
       original_link_records=links,
       link_semantics='Only these supervisor path-shape/target-text/target-text-SHA metadata are accepted. No link target is opened, followed, created or assigned product authority.',
       all_selections_unchanged=True,all_original_reference_requirements_unchanged=True,
       regular_file_content_checks_unchanged=True,hardlinks_still_rejected=True,
       original_full_archive_and_upload_unchanged=True,case_and_Owner_and_17field_predicates_changed=False,
       product_executed=False,new_CI=None)
    write(OUT/'review.json',enc(review))
    publication=[dict(path=WF,mode='100644',**pin(after.encode()))]
    write(OUT/'publication-manifest.json',enc(publication))
    write(OUT/'plain-tree.json',enc([dict(path=WF,mode='100644',type='blob',sha=publication[0]['git_blob_sha1'])]))
    print(json.dumps(dict(status='ONE_WORKFLOW_LINK_METADATA_FIX_GENERATED',workflow=publication[0],review=pin(enc(review))),sort_keys=True))

if __name__=='__main__':main()
