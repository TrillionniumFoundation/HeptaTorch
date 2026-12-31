"""Recover the original complete native capsule from verified frozen records.
The retained prefix is never called a complete gzip. Complete linker-input bytes
supply the changed object; all71 payloads must then match the original manifest.
"""
from pathlib import Path,PurePosixPath
import base64,gzip,hashlib,io,json,os,stat,struct,tarfile,time,zlib
ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent
TRANSPORT=Path('/tmp/heptatorch-u8-native-prefix-recovery-v2')
BASE=Path('/dev/shm/heptatorch-physical-cursor-u8-increments-v1')
PARENT=BASE/'parent';OUT=BASE/'native-build';CAPSULE=BASE/'native-capsule'
EXPECTED=json.loads("{\"CAPSULE.MANIFEST.json\":{\"bytes\":72718,\"sha256\":\"5e892d2924957d780f5a42a39ff2c38a95af4b15b06fe95ccc4db52905e219e0\",\"git_blob_sha\":\"cbb7d9c8a0d8722506c4993f6388072940b37413\"},\"CAPSULE.envelope.json\":{\"bytes\":5891,\"sha256\":\"8df6d7aa75fd7fe16c35c1064a7992a3217add5dda0640b02d7d9a80ed74e100\",\"git_blob_sha\":\"a518506d61c23313d8a7b98c20e92881dd88fa19\"},\"CAPTURE_REPORT.json\":{\"bytes\":502,\"sha256\":\"45e726ada44539241eaf33100cf6b68fdf96b7d7abe7157d01c0efd27c594fd6\",\"git_blob_sha\":\"c7f444200b76f04e20dff2aac3b669b838e5bcec\"}}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);need(p.read_bytes()==b,'whole recovered physical bytes')
def main():
 start=time.monotonic();need(not OUT.exists()and not CAPSULE.exists(),'fresh current recovered native and capsule roots')
 originals={}
 for name,e in EXPECTED.items():
  b=(TRANSPORT/name).read_bytes();need(pin(b)=={k:e[k]for k in('bytes','sha256')}and gitsha(b)==e['git_blob_sha'],'complete fixed capsule metadata')
  originals[name]=b
 envelope=json.loads(originals['CAPSULE.envelope.json']);manifest_raw=originals['CAPSULE.MANIFEST.json'];m=json.loads(manifest_raw)
 need(pin(manifest_raw)==envelope['complete_manifest']and len(m['files'])==m['files_count']==envelope['logical_files']==74 and envelope['unique_payloads']==71,'all original74 logical files and71 unique payloads')
 chunks=[];offset=0
 for i,row in enumerate(envelope['parts'][:21]):
  b=(TRANSPORT/row['name']).read_bytes();need(pin(b)=={k:row[k]for k in('bytes','sha256')}and gitsha(b)==row['git_blob_sha'],'whole retained Git prefix part')
  j=json.loads(b);need(j['index']==i and j['offset']==offset,'contiguous original compressed prefix')
  raw=base64.b64decode(j['data_base64'],validate=True);need(pin(raw)==j['raw'],'whole decoded original chunk');chunks.append(raw);offset+=len(raw)
 prefix=b''.join(chunks);need(len(prefix)==10080000 and len(envelope['parts'])==24,'exact original retained21-of24 prefix')
 d=zlib.decompressobj(31);partial=d.decompress(prefix)
 need(not d.eof and not d.unused_data and not d.unconsumed_tail,'this retained prefix is explicitly not a complete gzip')
 wanted={}
 for row in m['files']:
  need(row['version_before']==row['version_after']and row['member']=='content/'+row['sha256'],'every complete historical manifest record')
  old=wanted.setdefault(row['member'],{k:row[k]for k in('bytes','sha256')});need(old=={k:row[k]for k in('bytes','sha256')},'identical duplicate content identities')
 content={};methods={};position=0;partial_tail=None
 while position+512<=len(partial):
  header=partial[position:position+512]
  if not any(header):break
  checksum=int(header[148:156].rstrip(b'\0 ')or b'0',8)
  need(sum(header[:148])+8*32+sum(header[156:])==checksum,'complete original tar header checksum')
  name=header[:100].split(b'\0',1)[0].decode();prefix_name=header[345:500].split(b'\0',1)[0].decode()
  if prefix_name:name=prefix_name+'/'+name
  size=int(header[124:136].rstrip(b'\0 ')or b'0',8)
  need(header[156:157]in(b'0',b'\0'),'ordinary original tar member type')
  start_body=position+512
  if start_body+size>len(partial):
   partial_tail=dict(member=name,declared_bytes=size,available_payload_bytes=max(0,len(partial)-start_body));break
  b=partial[start_body:start_body+size]
  if name=='MANIFEST.json':need(b==manifest_raw,'whole original embedded manifest from partial stream')
  else:
   need(name in wanted and name not in content and pin(b)==wanted[name],'every retained complete tar payload is independently SHA-bound')
   content[name]=b;methods[name]='complete original tar member within verified Git prefix'
  position=start_body+((size+511)//512)*512
 retained_members=len(content)
 report_raw=(WORK/'NATIVE_BUILD_REPORT.json').read_bytes()
 need(pin(report_raw)==dict(bytes=389986,sha256='8c1dff815ba035ea949a33462c44ba12ff2edbd74aa1d884a8cc775f605b4c08'),'entire persistent actual new build report')
 report=json.loads(report_raw)
 link_pin=report['processes'][1]['input'];link_name='content/'+link_pin['sha256']
 need(link_name in content and pin(content[link_name])==link_pin,'complete original link input present in authenticated prefix')
 link=content[link_name];need(link[:8]==b'HIACGS01'and struct.unpack_from('<3Q',link,8)==(64,4,0)and link[32:36]==b'step','whole original link protocol header')
 cursor=36
 for row in report['complete64_objects']:
  length=struct.unpack_from('<Q',link,cursor)[0];cursor+=8;obj=link[cursor:cursor+length];cursor+=length
  need(pin(obj)==row['object'],'every original compiled or reused object from whole captured link input')
  key='content/'+row['object']['sha256'];need(key in wanted,'every linked object belongs to original capsule')
  if key in content:need(content[key]==obj,'full nested and outer original object equality')
  else:content[key]=obj;methods[key]='exact whole object slice of the original complete linker.input'
 need(cursor==len(link),'all64 original link objects and exact EOF')
 for tool in('compiler','linker'):
  b=(PARENT/'native'/tool).read_bytes();key='content/'+pin(b)['sha256']
  need(key in wanted and pin(b)==wanted[key],'unchanged complete fixed parent native tool')
  if key not in content:content[key]=b;methods[key]='complete unchanged frozen parent tool'
 key='content/'+pin(report_raw)['sha256'];need(key in wanted,'original complete build report in manifest')
 if key not in content:content[key]=report_raw;methods[key]='complete original persistent build report'
 relation=json.loads((WORK/'COMPLETE_CANDIDATE_RELATION.json').read_bytes());before=relation['before']['whole_utf8'].encode();after=relation['after']['whole_utf8'].encode()
 old_source=(PARENT/'source/package/source82/tools/current_runtime/source/units/scan3920v1_25.hepta').read_bytes()
 need(old_source.count(before)==1,'one complete fixed parent source body')
 source=old_source.replace(before,after);need(pin(source)==report['processes'][0]['input'],'entire exact original compiler input recovered from the frozen full source relation')
 key='content/'+pin(source)['sha256'];need(key in wanted,'original full compiler source belongs to capsule')
 if key not in content:content[key]=source;methods[key]='complete exact frozen whole-function source inverse, checked against original compiler input'
 empty='content/'+hashlib.sha256(b'').hexdigest()
 if empty in wanted and empty not in content:
  need(wanted[empty]['bytes']==0,'original empty complete stderr');content[empty]=b'';methods[empty]='original empty stderr identity'
 need(set(content)==set(wanted)and len(content)==71,'all original payload bytes completely recovered; no missing body is inferred')
 for name,b in content.items():need(pin(b)==wanted[name],'every complete recovered payload independently equals original identity')
 for row in m['files']:
  parts=PurePosixPath(row['logical']).parts;need(not PurePosixPath(row['logical']).is_absolute()and all(p not in('','.','..')for p in parts),'safe original logical filename')
  b=content[row['member']];need(gitsha(b)==row['git_blob_sha'],'every original full Git blob identity')
  put(OUT/row['logical'],b,stat.S_IMODE(row['version_after']['mode'])&0o777)
 capsule=ROOT/'RECOVERED_ORIGINAL_NATIVE_CAPSULE.tar.gz'
 with capsule.open('xb')as target,gzip.GzipFile(filename='',mode='wb',fileobj=target,compresslevel=6,mtime=0)as gz,tarfile.open(fileobj=gz,mode='w|',format=tarfile.USTAR_FORMAT)as tar:
  for name,b in [('MANIFEST.json',manifest_raw)]+sorted(content.items()):
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o444;info.mtime=0;info.uid=0;info.gid=0;tar.addfile(info,io.BytesIO(b))
 compressed=capsule.read_bytes()
 need(pin(compressed)==envelope['compressed']==dict(bytes=11107537,sha256='badd32d9f595f0b27f9730fd38c2a2f6d88c42c149f253ff4db383dde2343461'),'entire original gzip bytes exactly recovered')
 dd=zlib.decompressobj(31);tar_raw=dd.decompress(compressed,envelope['decoded_tar']['bytes']+1);need(not dd.unconsumed_tail,'entire exact decoded tar bound');tar_raw+=dd.flush()
 need(dd.eof and not dd.unused_data and not dd.unconsumed_tail and pin(tar_raw)==envelope['decoded_tar'],'complete original gzip CRC EOF and full tar identity')
 for i,row in enumerate(envelope['parts']):
  at=i*480000;part=compressed[at:at+480000];body=enc(dict(schema='heptatorch.complete-capsule-part.v1',index=i,offset=at,raw=pin(part),data_base64=base64.b64encode(part).decode()))
  need(pin(body)=={k:row[k]for k in('bytes','sha256')}and gitsha(body)==row['git_blob_sha'],'all24 original transport JSONs exactly recovered')
  if i<21:need(body==(TRANSPORT/row['name']).read_bytes(),'every retained whole original Git prefix representation equal')
  put(CAPSULE/row['name'],body)
 for name,b in originals.items():put(CAPSULE/name,b)
 put(CAPSULE/'COMPLETE.tar.gz',compressed)
 rr=dict(schema='heptatorch.physical-cursor.u8-increments.actual-native-complete-byte-recovery.v2',status='PASS_ALL_ORIGINAL74_FILES_AND_ORIGINAL_GZIP_BYTES_EXACTLY_RECOVERED',retained_parts=21,original_parts=24,retained_compressed_prefix=pin(prefix),retained_decoded_prefix=pin(partial),retained_prefix_was_not_complete_gzip=True,last_partial_original_member=partial_tail,complete_members_from_original_prefix=retained_members,all_original_unique_payloads=71,all_original_logical_files=74,original_manifest=pin(manifest_raw),original_compressed=envelope['compressed'],original_decoded_tar=envelope['decoded_tar'],exact_all24_transport_JSONs_verified=True,all_payload_recovery_methods=methods,historical_versions_preserved_as_original_observations=True,historical_inode_replacement_not_claimed=True,native_executed=False,source_preparation_executed=False,elapsed_seconds=time.monotonic()-start)
 (ROOT/'ACTUAL_NATIVE_BYTE_RECOVERY_REPORT.json').write_bytes(enc(rr));print(json.dumps(dict(status=rr['status'],retained_members=retained_members,compressed=envelope['compressed'],decoded_tar=envelope['decoded_tar'],elapsed_seconds=rr['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
