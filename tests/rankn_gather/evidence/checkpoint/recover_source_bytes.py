#!/usr/bin/env python3
"""Read existing source bytes and prove the recovered gather inverse; execute no HIA."""
from pathlib import Path
import tarfile, hashlib, json, importlib.util
BASE=Path('/workspace/scratch/d6378243294f/recovery')
REPO=BASE/'rankn-gather-v1/publication-checkpoint-v1/repository'
GDIR=REPO/'tools/current_runtime/rankn_gather_v1'
CDIR=BASE/'rankn-indexing1511-v1/frozen-v1/tools/current_runtime/rankn_indexing1511_v1'
ARCHIVE=BASE/'rankn-indexing1511-v1/indexing1511-cold-records-v1.tar.gz'
sha=lambda x:hashlib.sha256(x).hexdigest()
def module(p,n):
    spec=importlib.util.spec_from_file_location(n,p)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
G=module(GDIR/'compose.py','gather_byte_check')
C=module(CDIR/'compose.py','common_byte_check')
archive_raw=ARCHIVE.read_bytes()
assert sha(archive_raw)=='dbe423de41ec0fb699ec81eb7d17b6cced85a7b725d3d0119d22c8dd03414349'
with tarfile.open(ARCHIVE,'r:gz') as t:
    combined=t.extractfile('cold/composed/aggregate.hepta').read()
assert sha(combined)=='1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459'
tail=b''.join((CDIR/'added'/(n+'.hepta')).read_bytes() for n in C.ADDED)
assert combined.endswith(tail)
after=(CDIR/'after/command.hepta').read_bytes()
before=(CDIR/'before/command.hepta').read_bytes()
stem=combined[:-len(tail)]
assert stem.count(after)==1
gather=stem.replace(after,before,1)
assert sha(gather)=='26692fff33637c5adaf44337db73203de78fe0287d46ecbfd3bf6e17f919c264'
tail=b''.join((GDIR/'added'/(n+'.hepta')).read_bytes() for n in G.ADDED)
assert gather.endswith(tail)
after=(GDIR/'after/command.hepta').read_bytes()
before=(GDIR/'before/command.hepta').read_bytes()
stem=gather[:-len(tail)]
assert stem.count(after)==1
parent=stem.replace(after,before,1)
assert sha(parent)==G.PARENT_SOURCE=='7213ed7333b395dbe0eb6ee52214bb535cc5823ae95435423b4d632e27f05699'
old,new=G.functions(parent),G.functions(gather)
assert len(old)==1498 and len(new)==1505
assert [n for n in old if old[n]!=new[n]]==['command']
assert parent.replace(before,after,1)+tail==gather
for n in G.ADDED:
    assert new[n]==(GDIR/'added'/(n+'.hepta')).read_bytes()
report=dict(schema='heptatorch.gather1505-recovered-source-byte-inverse.v1',
    status='PASS_COMPLETE_RECOVERED_SOURCE_BYTE_INVERSE',
    verification_kind='new byte-only recovery audit; not the lost original QA report',
    archive_sha256=sha(archive_raw),archive_member='cold/composed/aggregate.hepta',
    common_source_sha256=sha(combined),source_sha256=sha(gather),source_bytes=len(gather),
    functions=len(new),parent_source_sha256=sha(parent),parent_functions=len(old),
    changed_parent_functions=['command'],unchanged_parent_functions=1497,
    complete_parent_inverse=True,native_executed=False,torch_executed=False,
    verification_source_sha256=sha(Path(__file__).read_bytes()),
    source_files={p.relative_to(REPO).as_posix():dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
                  for p in sorted(GDIR.rglob('*.hepta'))})
out=REPO/'tests/rankn_gather/evidence/checkpoint/recovered-source-byte-inverse.json'
out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='source_files'},sort_keys=True))
