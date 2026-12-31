import base64,hashlib,json,struct,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-root-owner-journal-page-cache-v12-recovery-v1")
OUT=ROOT/'build-custody'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(not OUT.exists(),'fresh build custody');OUT.mkdir()
names=sorted(['native-build/'+p.name for p in(ROOT/'native-build').iterdir()if p.is_file()]+['actual-model/COMPLETE_PROOF.json.zlib','v11-recomputed/COMPLETE_PROOF.json.zlib'])
members=[];unique={}
for name in names:
 raw=(ROOT/name).read_bytes();row={'name':name,**pin(raw),'git_blob_sha1':git(raw)};members.append(row);unique.setdefault(row['sha256'],raw);need(unique[row['sha256']]==raw,'exact duplicate bytes')
order=sorted(unique);body=b'HTBULK01'+struct.pack('<Q',len(order))+b''.join(struct.pack('<Q',len(unique[s]))+bytes.fromhex(s)+unique[s]for s in order)
packed=zlib.compress(body,9);parts=[]
for no,offset in enumerate(range(0,len(packed),524288)):
 raw=packed[offset:offset+524288];name='PART%03d.json'%no;data=enc({'schema':'heptatorch.exact-base64-part.v1','index':no,'offset':offset,**pin(raw),'data_base64':base64.b64encode(raw).decode()});(OUT/name).write_bytes(data);parts.append({'name':name,**pin(data),'git_blob_sha1':git(data),'decoded':pin(raw)})
manifest={'schema':'heptatorch.owner-journal.page-cache.complete-build-custody.v1','members':members,'members_count':len(members),'member_bytes':sum(r['bytes']for r in members),'unique_count':len(unique),'container':pin(body),'packed':pin(packed),'parts':parts,'native_execution_during_pack':False}
(OUT/'MANIFEST.json').write_bytes(enc(manifest))
actual=b''.join(base64.b64decode(json.loads((OUT/p['name']).read_bytes())['data_base64'],validate=True)for p in parts);need(actual==packed,'whole original compressed bytes')
d=zlib.decompressobj();decoded=d.decompress(actual)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==body,'single zlib and whole exact container')
need(decoded[:8]==b'HTBULK01'and struct.unpack_from('<Q',decoded,8)[0]==len(unique),'full header');at=16;found={}
for s in order:
 n=struct.unpack_from('<Q',decoded,at)[0];at+=8;sha=decoded[at:at+32].hex();at+=32;raw=decoded[at:at+n];at+=n;need(sha==s and pin(raw)=={'bytes':n,'sha256':s}and raw==unique[s],'entire unique binary');found[s]=raw
need(at==len(decoded),'exact container EOF')
for row in members:
 raw=found[row['sha256']];need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and git(raw)==row['git_blob_sha1']and(ROOT/row['name']).read_bytes()==raw,'all complete original members')
report={'status':'PASS_ALL_DIAGNOSTIC_BUILD_AND_MODEL_BYTES','members':len(members),'member_bytes':sum(r['bytes']for r in members),'unique':len(unique),'parts':len(parts),'all_original_aliases_and_bytes_equal':True,'container':pin(body),'packed':pin(packed)}
(OUT/'VERIFY_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
