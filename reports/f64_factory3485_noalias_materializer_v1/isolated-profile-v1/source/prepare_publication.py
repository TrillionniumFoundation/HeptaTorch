import gzip,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'publication'
OUT.mkdir()
PREFIX='reports/f64_factory3485_noalias_materializer_v1/isolated-profile-v1/'
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def save(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
rows=[]
def add(local,remote,status='added'):
    b=local.read_bytes()
    rows.append(dict(path=remote,local_path=str(local),mode='100644',expected_change=status,**pin(b)))
pkg='tools/current_runtime/f64_factory3485_noalias_materializer_v1/'
for name in ['profile_origin.py','prepare_execution.py','derive.py','generator_bridge.py']:
    add(ROOT/'repository'/pkg/name,pkg+name,'modified')
for p in sorted((ROOT/'repository'/pkg/'basis/isolated-profile-ae240').iterdir()):
    add(p,pkg+'basis/isolated-profile-ae240/'+p.name)
test='tests/f64_factory3485_isolated_profile_origin_v1/controls.py'
add(ROOT/'repository'/test,test)
for path,remote in [
    ('README.md','README.md'),('verify_layer.py','source/verify_layer.py'),
    ('generate-v2.py','source/generate-v2.py'),('run_actual_generator.py','source/run_actual_generator.py'),
    ('preserve.py','source/preserve.py'),('prepare_publication.py','source/prepare_publication.py'),
    ('tool-observations.json','tool-observations.json'),
    ('archive-tool-observation.json','custody/tool-observation.json'),
    ('whole-layer-v2/source-files.json','source-files.json'),
    ('whole-layer-v2/report.json','whole-layer-v2/report.json'),
    ('whole-layer-v1/report.json','failed-readback-v1/report.json'),
    ('failed-readback-v1/executed.py','failed-readback-v1/executed.py'),
    ('failed-readback-v1/correction.json','failed-readback-v1/correction.json'),
    ('controls-v1/report.json','controls-v1/report.json'),
    ('actual-generator-functions-v1/report.json','actual-generator-functions-v1/report.json'),
    ('source-generation-v2/inverse.json','source-generation-v2/inverse.json'),
    ('custody/report.json','custody/report.json'),
    ('historical/ae240-source-files.json','basis/ae240-source-files.json'),
    ('historical/ae240-controls-report.json','basis/ae240-controls-report.json'),
    ('historical/isolated-profile-derivation.json','basis/a09-profile-derivation.json'),
]:
    add(ROOT/path,PREFIX+remote)
manifest=(ROOT/'custody/complete-file-manifest.json').read_bytes()
save(OUT/'complete-file-manifest.json.gz',gzip.compress(manifest,mtime=0))
assert gzip.decompress((OUT/'complete-file-manifest.json.gz').read_bytes())==manifest
add(OUT/'complete-file-manifest.json.gz',PREFIX+'custody/complete-file-manifest.json.gz')
archive=(ROOT/'custody/complete-source-and-controls.zip').read_bytes()
parts=[]
for index,offset in enumerate(range(0,len(archive),524288)):
    raw=archive[offset:offset+524288];name='part-%04d.bin'%index;p=OUT/'parts'/name;save(p,raw)
    item=dict(name=name,offset=offset,**pin(raw));parts.append(item)
    add(p,PREFIX+'custody/archive/'+name)
assert b''.join((OUT/'parts'/r['name']).read_bytes() for r in parts)==archive
join=dict(schema='heptatorch.complete-byte-parts.v1',archive_name='complete-source-and-controls.zip',
          archive=pin(archive),part_bytes_max=524288,parts=parts,
          all_parts_exact_original_bytes=True,manifest=pin(manifest))
save(OUT/'archive-parts.json',(json.dumps(join,sort_keys=True,indent=2)+'\n').encode())
add(OUT/'archive-parts.json',PREFIX+'custody/archive-parts.json')
assert len({r['path'] for r in rows})==len(rows)
save(OUT/'plan.json',(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),modified=sum(r['expected_change']=='modified' for r in rows),
                      archive=pin(archive),parts=len(parts),plan=pin((OUT/'plan.json').read_bytes())),sort_keys=True),flush=True)
