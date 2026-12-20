import base64,gzip,hashlib,io,json,lzma,stat,struct,tarfile
from pathlib import Path,PurePosixPath
if not __debug__:raise RuntimeError('assertion-enabled original input materialization required')
ROOT=Path('/var/tmp/HeptaTorch-original-generator131-source-read-summary-analysis-v3')
ORIGINAL=Path('/var/tmp/HeptaTorch-original-generator131-current3632-all131-v3/actual-v1')
OUT=Path('/var/tmp/HeptaTorch-generator131-six-original-input-domain-v1')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def stable(path):
 assert path.absolute()==path.resolve(strict=True)
 before=path.lstat();assert stat.S_ISREG(before.st_mode)
 raw=path.read_bytes();after=path.lstat();physical={k:getattr(after,k) for k in FIELDS}
 assert all(getattr(before,k)==physical[k] for k in FIELDS);return raw,physical
def relative(root,name):
 p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and p.as_posix()==name
 r=root/name;assert r.absolute()==r.resolve(strict=True);return r
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
OUT.mkdir(mode=0o700,exist_ok=False)
pins={'analysis.json':{'bytes':6152346,'sha256':'cb986e061052d8232da2f94a3d65bd4502f95ceaac47712fe4793b0374a19c6e'},'raw-readback.json':{'bytes':11859306,'sha256':'420db4d32fbc2ee90bd8487f9ecb8ce63b83a9bbb30e043851ae93cf85ae6f06'}}
reports={};stable_files={}
for name,pin in pins.items():
 path=ROOT/name;raw,physical=stable(path);assert identity(raw)==pin;reports[name]=json.loads(raw);stable_files[str(path)]=(pin,physical)
path=ORIGINAL/'independent-population.json';raw,physical=stable(path);index_pin={'bytes':12966734,'sha256':'c7871184f9995e835c87c1731096bed87349febb31c825ce9f16d28ff6782741'};assert identity(raw)==index_pin;index=json.loads(raw);stable_files[str(path)]=(index_pin,physical)
analysis=reports['analysis.json'];readback=reports['raw-readback.json'];bindings=readback['complete_input_reads'];assert len(analysis['records'])==4113 and len(bindings)==41729
unresolved=[r for r in analysis['records'] if r['analysis']['status']!='PROVED_NO_CORE_ENTRY']
selected={(r['pid'],r['frame']):r for r in unresolved};assert set(selected)=={(3431126,0),(3431126,2),(3431127,0),(3431127,2),(3431129,1),(3431129,2)}
members={};payloads={}
def admit(name,raw,mode,provenance):
 row={'path':name,**identity(raw),'mode':mode,'provenance':provenance}
 if name in members:assert row==members[name] and raw==payloads[name]
 else:members[name]=row;payloads[name]=raw
 return {k:row[k] for k in ['path','bytes','sha256']}
def original(path):
 raw,physical=stable(path);pin=bindings[str(path)];assert identity(raw)=={k:pin[k] for k in ['bytes','sha256']} and stat.S_IMODE(physical['st_mode'])==pin['mode'] and physical['st_nlink']==1
 stable_files[str(path)]=(identity(raw),physical);name='original/'+path.relative_to(ORIGINAL).as_posix()
 return raw,admit(name,raw,pin['mode'],{'original_path':str(path),'physical':physical,'original_readback_sha256':pins['raw-readback.json']['sha256']})
def blob(raw):
 pin=identity(raw);return admit('inputs/'+pin['sha256']+'.bin',raw,0o400,{'kind':'exact original request body or completely decompressed old owner'})
records=[]
for audit in index['audits']:
 origin=relative(ORIGINAL,audit['relative_directory'])
 for child in audit['rows']:
  for number,frame in enumerate(child['frames']):
   key=(child['pid'],number)
   if key not in selected:continue
   prior=selected[key];target=relative(origin,frame['directory'])
   raw,tr=original(target/'transport.json');assert json.loads(raw)==frame and frame['index']==number and frame['error'] is None and frame['original_call_returned'] is True
   request,qr=original(target/'request.bin');assert request[:8]==b'HTOWNR01' and struct.unpack_from('<Q',request,8)[0]==len(request)-16 and len(request)==frame['request_bytes'] and identity(request)['sha256']==frame['request_sha256']
   body=request[16:];assert identity(body)==prior['request']
   before=frame['owner_before'];assert before['passed'] is True and before['error'] is None
   compressed,orr=original(relative(origin,before['raw']['path']));owner=gzip.decompress(compressed);assert identity(owner)=={k:before['raw'][k] for k in ['bytes','sha256']}==prior['owner'] and len(owner)==before['length']
   control,cr=original(relative(origin,before['control_raw']['path']));assert identity(control)=={k:before['control_raw'][k] for k in ['bytes','sha256']} and len(control)==264 and struct.unpack_from('<2Q',control,32)==(before['pointer'],before['length']) and struct.unpack_from('<Q',control,192)[0]==1
   decoded,dr=original(relative(origin,before['decoded']['path']));assert identity(gzip.decompress(decoded))=={k:before['decoded'][k] for k in ['bytes','sha256']}
   records.append({**prior,'case':child['case'],'request_blob':blob(body),'owner_blob':blob(owner),'original_request':qr,'original_owner_gzip':orr,'original_owner_control':cr,'original_owner_decoded':dr,'original_frame_transport':tr,'response_used_for_expected_classification':False})
assert len(records)==6
domain={'schema':'heptatorch.generator131.six-original-classifier-input-domain.v1','status':'PASS_ALL_SIX_COMPLETE_ORIGINAL_REQUEST_AND_OWNER_INPUTS','original_analysis':pins['analysis.json'],'original_population_index':index_pin,'original_raw_readback':pins['raw-readback.json'],'full_reports_retained_at_original_H_paths_not_duplicated':True,'raw_readback_exact_duplicate_of_public_v1':True,'records':sorted(records,key=lambda r:(r['pid'],r['frame'])),'response_used_for_expected_classification':False,'classification_pending':True,'general_classifier_complete':False,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
domain_raw=(json.dumps(domain,sort_keys=True,indent=2)+'\n').encode();(OUT/'input-domain.json').write_bytes(domain_raw);admit('input-domain.json',domain_raw,0o600,{'kind':'new whole-byte input derivation'})
archive=OUT/'complete-six-input-domain.tar.xz'
with tarfile.open(archive,'w:xz',preset=6,format=tarfile.PAX_FORMAT) as tar:
 for name,row in sorted(members.items()):
  info=tarfile.TarInfo(name);info.size=row['bytes'];info.mode=row['mode'];info.mtime=0;tar.addfile(info,io.BytesIO(payloads[name]))
seen=set()
with tarfile.open(archive,'r|xz') as tar:
 for item in tar:
  assert item.isfile() and item.name in members and item.name not in seen
  row=members[item.name];assert item.size==row['bytes'] and item.mode==row['mode']
  with tar.extractfile(item) as f:raw=f.read()
  assert identity(raw)=={k:row[k] for k in ['bytes','sha256']};seen.add(item.name)
assert seen==set(members)
with lzma.open(archive,'rb') as f:
 while f.read(1024*1024):pass
for name,(pin,physical) in stable_files.items():
 raw,after=stable(Path(name));assert identity(raw)==pin and after==physical
raw=archive.read_bytes();encoded=base64.b64encode(raw);(OUT/'archive.b64').write_bytes(encoded);(OUT/'archive.b64').chmod(0o400)
actual,physical=stable(OUT/'archive.b64');assert actual==encoded
manifest={'schema':'heptatorch.generator131.six-original-input-domain.materialization.v1','status':'PASS_COMPLETE_SIX_INPUTS_WITH_ORIGINAL_PROVENANCE','archive':{'path':str(archive),**identity(raw)},'base64':{'path':str(OUT/'archive.b64'),**identity(encoded),'version':':'.join(str(physical[k]) for k in ['st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'])},'member_count':len(members),'original_bytes':sum(r['bytes'] for r in members.values()),'members':[members[k] for k in sorted(members)],'input_domain':identity(domain_raw),'all_originals_unchanged':True,'native_or_Torch_executed':False,'classification_pending':True,'whole35_qualified':False,'full_pytorch_rewrite_complete':False}
save(OUT/'manifest.json',manifest)
print(json.dumps({'status':manifest['status'],'archive':manifest['archive'],'base64':manifest['base64'],'manifest':identity((OUT/'manifest.json').read_bytes()),'members':len(members),'original_bytes':manifest['original_bytes'],'holds':[{'pid':r['pid'],'frame':r['frame'],'status':r['analysis']['status'],'steps':r['analysis']['steps'],'error':r['analysis']['error'],'read_summary_calls':r['analysis']['source_read_primitive_calls']} for r in records]},sort_keys=True),flush=True)

