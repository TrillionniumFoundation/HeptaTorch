#!/usr/bin/env python3
"""Freeze a bounded exact-source materializer; no numerical producer runs here."""
from pathlib import Path
import ast,base64,gzip,hashlib,json,stat
ROOT=Path('/workspace/HeptaTorch-integration-common3675-public192-v1')
OLD=Path('/tmp/heptatorch-nd3618-public192-v2/package')
CORE=Path('/run/heptatorch-combined-core3675-v4/package')
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'whole ordinary source input')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input');return b
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(n,b):
 p=ROOT/n
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'whole transport output')
seed=json.loads(read(ROOT/'original-controller-seed.json'))
old={p.relative_to(OLD).as_posix():read(p).decode() for p in sorted(OLD.rglob('*')) if p.is_file()}
files=json.loads(read(ROOT/'source-capsule.json'))
common=json.loads(read(CORE/'native-source-manifest.json'));need(len(common['files'])==86,'entire common manifest')
baseline=dict(old)
for name in sorted(set(common['files'])|{'native-source-manifest.json'}):
 b=read(CORE/name)
 if name!='native-source-manifest.json':need(pin(b)==common['files'][name],'whole current common production source')
 need('common-core3675/'+name not in baseline,'fresh complete source namespace');baseline['common-core3675/'+name]=b.decode()
need(set(baseline)<=set(files),'all original files and common production sources retained')
overlay={}
for name,content in files.items():
 if name not in baseline or content!=baseline[name]:
  overlay[name]=dict(before=pin(baseline[name].encode()) if name in baseline else None,after=pin(content.encode()),content=content)
overlay_raw=js(overlay);packed_overlay=gzip.compress(overlay_raw,compresslevel=9,mtime=0)
need(len(overlay_raw)<4194304 and gzip.decompress(packed_overlay)==overlay_raw,'entire bounded exact overlay')
save('source-overlay.json',overlay_raw);save('source-overlay.json.gz',packed_overlay)
original=read(ROOT/'original-bootstrap.py');need(pin(original)==dict(bytes=6567,sha256='ed4b11f1b2afdc228760bb27889cec79c9cbe7e3fd19ac984affda28bb79252b'),'whole original controller')
before="""        packed=base64.b64decode(cfg['source_capsule_base64'],validate=True);need(pin(packed)==cfg['source_capsule'],'whole frozen source capsule')
        unpacked=gzip.decompress(packed);need(pin(unpacked)==cfg['source_capsule_plain'] and len(unpacked)<4194304,'entire exact source capsule decompressed')
        files=json.loads(unpacked);need(type(files) is dict and len(files)==268,'complete independent public source population')
"""
after="""        basis=Path(cfg['basis_capsule_path']);need(basis.is_absolute() and '..' not in basis.parts,'absolute original source capsule')
        packed=read(basis);need(pin(packed)==cfg['basis_source_capsule'],'whole original frozen source capsule')
        unpacked=gzip.decompress(packed);need(pin(unpacked)==cfg['basis_source_capsule_plain'] and len(unpacked)<4194304,'entire original source capsule and unchanged4MiB cap')
        files=json.loads(unpacked);need(type(files) is dict and len(files)==268,'complete original public source population')
        old_manifest=json.loads(files['source-manifest.json'])
        need(pin(files['source-manifest.json'].encode())==cfg['basis_source_manifest'] and set(files)==set(old_manifest['files'])|{'source-manifest.json'},'complete original capsule source membership')
        for name,want in old_manifest['files'].items():need(pin(files[name].encode())==want,'every original source byte before materialization')
        common_root=Path(cfg['common_package']);need(common_root.is_absolute() and '..' not in common_root.parts,'absolute complete current production package')
        common_raw=read(common_root/'native-source-manifest.json');need(pin(common_raw)==cfg['common_manifest'],'complete immutable common production manifest')
        common=json.loads(common_raw);need(len(common['files'])==86,'complete87-file common production population')
        common_bytes=0
        for name in sorted(set(common['files'])|{'native-source-manifest.json'}):
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary full common source path')
            raw=read(common_root/name);common_bytes+=len(raw)
            if name!='native-source-manifest.json':need(pin(raw)==common['files'][name],'whole frozen common production file')
            target='common-core3675/'+name;need(target not in files,'fresh independent complete source namespace');files[target]=raw.decode()
        need(common_bytes<4194304,'unchanged per-source-component4MiB bound')
        overlay_packed=base64.b64decode(cfg['source_overlay_base64'],validate=True);need(pin(overlay_packed)==cfg['source_overlay'],'whole exact overlay transport')
        overlay_raw=gzip.decompress(overlay_packed);need(pin(overlay_raw)==cfg['source_overlay_plain'] and len(overlay_raw)<4194304,'entire bounded overlay')
        overlay=json.loads(overlay_raw);need(len(overlay)==cfg['source_overlay_files'],'all and only declared adaptations')
        for name,row in overlay.items():
            p=Path(name);need(not p.is_absolute() and '..' not in p.parts and p.as_posix()==name,'ordinary exact overlay path')
            need((name not in files and row['before'] is None) or (name in files and pin(files[name].encode())==row['before']),'whole existing source predecessor')
            need(isinstance(row['content'],str) and pin(row['content'].encode())==row['after'],'entire frozen successor source')
            files[name]=row['content']
        need(len(files)==360,'complete independent common consumer population')
        unpacked=(json.dumps(files,sort_keys=True,separators=(',',':'))+'\\n').encode()
        need(pin(unpacked)==cfg['source_capsule_plain'],'exact predeclared complete materialized source bytes')
        packed=gzip.compress(unpacked,compresslevel=9,mtime=0)
        need(pin(packed)==cfg['source_capsule'] and gzip.decompress(packed)==unpacked,'whole deterministic materialized source capsule')
"""
need(original.decode().count(before)==1,'one complete original hydration block')
derived=original.decode().replace(before,after,1)
need(derived.count(after)==1 and derived.replace(after,before,1).encode()==original,'every original controller byte recovered')
ast.parse(derived);save('bootstrap.py',derived.encode())
save('bootstrap-inverse.json',js(dict(original=pin(original),derived=pin(derived.encode()),whole_original_inverse=True,
 edits=[dict(before=before,after=after,count=1)],original268_capsule_cap_bytes=4194304,common_component_cap_bytes=4194304,overlay_cap_bytes=4194304,
 materialized_source=pin(read(ROOT/'source-capsule.json')),whole_fixed360_source_bytes_bound=True,all_original_phase_resource_and_process_gates_unchanged=True,
 original_observer_and_mathematical_code_unchanged=True)))
I=json.loads(files['config.json'])
cfg={**seed,'admission_only':True,'build_output':I['build_output'],'source':I['source'],'native':I['native'],'pair':I['pair'],
 'repository':'/tmp/HeptaTorch-combined-core3675-native-H-v2/package','root':'/tmp/HeptaTorch-common3675-nd192-admission-H-v1',
 'basis_capsule_path':'/tmp/HeptaTorch-class-index-nd3618-public192-native-H-v3/complete-source-capsule.json.gz',
 'basis_source_capsule':seed['source_capsule'],'basis_source_capsule_plain':seed['source_capsule_plain'],'basis_source_manifest':seed['source_manifest'],
 'common_package':'/tmp/HeptaTorch-combined-core3675-native-H-v2/package','common_manifest':pin(read(CORE/'native-source-manifest.json')),
 'source_overlay':pin(packed_overlay),'source_overlay_plain':pin(overlay_raw),'source_overlay_files':len(overlay),'source_overlay_base64':base64.b64encode(packed_overlay).decode(),
 'source_capsule':pin(read(ROOT/'source-capsule.json.gz')),'source_capsule_plain':pin(read(ROOT/'source-capsule.json')),
 'source_manifest':pin(files['source-manifest.json'].encode()),'native_manifest':pin(files['native-source-manifest.json'].encode())}
save('admission-config.json',js(cfg))

# Independently materialize from complete local ancestors; no controller phase,
# current image or reference process runs during this transport proof.
matched=None
for indent in (None,2):
 for compact in (False,True):
  for newline in ('','\n'):
   opts=dict(sort_keys=True,indent=indent)
   if compact:opts['separators']=(',',':')
   candidate=(json.dumps(old,**opts)+newline).encode()
   if pin(candidate)==seed['source_capsule_plain']:matched=candidate
need(matched is not None,'exact original frozen capsule serialization recovered')
original_packed=gzip.compress(matched,compresslevel=9,mtime=0)
need(pin(original_packed)==seed['source_capsule'],'entire original compressed capsule bytes recovered')
save('local-original-capsule.json.gz',original_packed)
local={**cfg,'basis_capsule_path':str(ROOT/'local-original-capsule.json.gz'),'common_package':str(CORE)}
namespace=dict(base64=base64,gzip=gzip,json=json,Path=Path,pin=pin,read=read,need=need)
body='\n'.join(line[4:] for line in after.rstrip().splitlines())
exec(compile('def hydrate(cfg):\n'+body+'\n    return files,packed,unpacked\n','<exact-materializer-body>','exec'),namespace)
actual,repacked,replain=namespace['hydrate'](local)
need(actual==files and repacked==read(ROOT/'source-capsule.json.gz') and replain==read(ROOT/'source-capsule.json'),'complete independent exact materialization')
summary=dict(status='PASS_COMPLETE_FIXED360_SOURCE_MATERIALIZATION_ONLY',files=len(actual),overlay_files=len(overlay),configuration=pin(js(cfg)),
 entire_original_capsule=seed['source_capsule'],current_capsule=pin(repacked),current_plain=pin(replain),
 original_phase_budgets_unchanged=True,original_fourMiB_source_component_caps_preserved=True,
 native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification=False)
save('materialization-selfcheck.json',js(summary));print(json.dumps(summary,sort_keys=True))
