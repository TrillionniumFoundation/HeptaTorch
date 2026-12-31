"""Restore already-published complete bytes, with no model/native execution."""
from pathlib import Path,PurePosixPath
import base64,gzip,hashlib,io,json,sys,tarfile,zlib

def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
label=sys.argv[1];need(label in('model','original'),'fixed prior stage')
root=Path('/dev/shm/heptatorch-zero-flags-prior-delivery-recovery-v1');transport=root/'transport'
fixed={'model':dict(bytes=2765,sha256='90431cc5af831ad0dd94f0d3e4081f161e3dc6da65a6f1f97d8e4707c3fc8b6b'),'original':dict(bytes=4575,sha256='8fc920bc4332739085262392066c42855460283ce5e9d71cf52e4eb2efec878c')}
b=(transport/label/'COMPLETE_STAGE.envelope.json').read_bytes();need(pin(b)==fixed[label],'whole published prior envelope');env=json.loads(b);pieces=[];offset=0
for i,row in enumerate(env['parts']):
    b=(transport/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole original frozen transport part')
    part=json.loads(b);raw=base64.b64decode(part['data_base64'],validate=True);need(part['index']==i and part['offset']==offset and pin(raw)==part['raw'],'exact original contiguous part');pieces.append(raw);offset+=len(raw)
packed=b''.join(pieces);need(pin(packed)==env['compressed'],'whole original captured gzip');d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==env['decoded_tar'],'entire original gzip CRC and EOF')
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
    members=t.getmembers();need(len({m.name for m in members})==len(members)and all(m.isfile()and not m.sparse for m in members),'ordinary unique original tar members')
    mb=t.extractfile('MANIFEST.json').read();need(pin(mb)==env['complete_manifest'],'whole original manifest');manifest=json.loads(mb);need(len(manifest['files'])==env['logical_files']==manifest['files_count'],'all original logical files')
    need({m.name for m in members}=={'MANIFEST.json',*(r['member']for r in manifest['files'])},'complete closed original tar member set')
    out=root/'restored'/label;need(not out.exists(),'fresh whole prior restore');out.mkdir(parents=True)
    for row in manifest['files']:
        name=PurePosixPath(row['logical']);need(not name.is_absolute()and '..'not in name.parts,'ordinary original logical name')
        b=t.extractfile(row['member']).read();need(pin(b)=={k:row[k]for k in('bytes','sha256')},'every complete prior logical payload')
        p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(b)
        need(p.read_bytes()==b,'whole restored prior file')
if label=='model':
    packed=(out/'COMPLETE_PROOF.json.gz').read_bytes();need(pin(packed)==dict(bytes=1946590,sha256='77d449878b7d4b1d88db96fa47d8128712004feb1a420a2d2f277f4971075694'),'entire published original model proof gzip')
    d=zlib.decompressobj(31);proof=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole old proof gzip EOF')
    need(pin(proof)==dict(bytes=4499345,sha256='1adfa8d2bc42092713212ddfedac09621bf564a0454ae922f0a6e7d6eb101e87'),'entire old137-case source model proof')
    p=Path('/dev/shm/heptatorch-zero-flags-original-model-recovery-v1/COMPLETE_OLD_PROOF.json');p.parent.mkdir()
    with p.open('xb')as f:f.write(proof)
result=dict(schema='heptatorch.zero-flags.complete-published-stage-recovery.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_RECOVERED',label=label,compressed=env['compressed'],decoded_tar=env['decoded_tar'],logical_files=env['logical_files'],original_physical_bytes=env['physical_bytes'],all_whole_original_file_bytes_equal=True,model_or_native_execution_added=False,restored_path=str(out))
(Path('/workspace/heptatorch-root-capacity-souget-compact-zero-v2')/('RESTORED_'+label.upper()+'_RECOVERY.json')).write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
