import base64,hashlib,json,struct,zlib
from pathlib import Path
ROOT=Path("/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1")
OUT=ROOT/'wire-custody-recovered-v1'
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(not OUT.exists(),'fresh build custody');OUT.mkdir()
actual=ROOT/'wire-recovered-actual-v1'
inputs=json.loads((actual/'INPUTS.json').read_bytes());samples=json.loads((actual/'COMPLETE_SAMPLES.json').read_bytes())
need(len(inputs)==112 and len(samples)==448,'complete original112 and two rounds both endpoints')
need(len({(s['round'],s['case'],s['endpoint'])for s in samples})==448,'all unique samples')
index={r['case']:r for r in inputs}
need(set((s['round'],s['case'],s['endpoint'])for s in samples)=={(n,r['case'],label)for n in range(2)for r in inputs for label in('baseline','candidate')},'complete product population')
for s in samples:
 r=index[s['case']];tag='%02d-%s-%s'%(s['round'],s['case'],s['endpoint'])
 need(json.loads((actual/'samples'/(tag+'.json')).read_bytes())==s,'whole original sample')
 need(pin((actual/'inputs'/(s['case']+'.requests.bin')).read_bytes())==r['request']==s['request'],'full input')
 need(pin((actual/'samples'/(tag+'.stdout')).read_bytes())==r['response']==s['stdout'],'full original response')
 need((actual/'samples'/(tag+'.stderr')).read_bytes()==b''and s['exit_code']==0 and s['whole_original_response_equal']is True and s['frames']==r['frames'],'complete success')
need(sum(s['frames']for s in samples)==215640,'all original frames')
names=sorted([str(p.relative_to(ROOT))for p in actual.rglob('*')if p.is_file()and not p.is_symlink()and 'images'not in p.relative_to(actual).parts]+['WIRE_RECOVERED_PROCESS.json','wire-recovered.stdout.log','wire-recovered.stderr.log','RUN_WIRE_RECOVERED.py','BENCHMARK_WIRE.py'])
need(sum(n.endswith('.stdout')for n in names)==448 and sum(n.endswith('.stderr')for n in names)==448,'all actual raw streams')
members=[];unique={}
for name in names:
 raw=(ROOT/name).read_bytes();row={'name':name,**pin(raw),'git_blob_sha1':git(raw)};members.append(row);unique.setdefault(row['sha256'],raw);need(unique[row['sha256']]==raw,'exact duplicate bytes')
order=sorted(unique);body=b'HTWIRE01'+struct.pack('<Q',len(order))+b''.join(struct.pack('<Q',len(unique[s]))+bytes.fromhex(s)+unique[s]for s in order)
packed=zlib.compress(body,9);parts=[]
for no,offset in enumerate(range(0,len(packed),524288)):
 raw=packed[offset:offset+524288];name='PART%03d.json'%no;data=enc({'schema':'heptatorch.exact-base64-part.v1','index':no,'offset':offset,**pin(raw),'data_base64':base64.b64encode(raw).decode()});(OUT/name).write_bytes(data);parts.append({'name':name,**pin(data),'git_blob_sha1':git(data),'decoded':pin(raw)})
manifest={'schema':'heptatorch.owner-journal.bulk-io.complete-wire-custody.v1','members':members,'members_count':len(members),'member_bytes':sum(r['bytes']for r in members),'unique_count':len(unique),'container':pin(body),'packed':pin(packed),'parts':parts,'native_execution_during_pack':False}
(OUT/'MANIFEST.json').write_bytes(enc(manifest))
actual=b''.join(base64.b64decode(json.loads((OUT/p['name']).read_bytes())['data_base64'],validate=True)for p in parts);need(actual==packed,'whole original compressed bytes')
d=zlib.decompressobj();decoded=d.decompress(actual)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==body,'single zlib and whole exact container')
need(decoded[:8]==b'HTWIRE01'and struct.unpack_from('<Q',decoded,8)[0]==len(unique),'full header');at=16;found={}
for s in order:
 n=struct.unpack_from('<Q',decoded,at)[0];at+=8;sha=decoded[at:at+32].hex();at+=32;raw=decoded[at:at+n];at+=n;need(sha==s and pin(raw)=={'bytes':n,'sha256':s}and raw==unique[s],'entire unique binary');found[s]=raw
need(at==len(decoded),'exact container EOF')
for row in members:
 raw=found[row['sha256']];need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and git(raw)==row['git_blob_sha1']and(ROOT/row['name']).read_bytes()==raw,'all complete original members')
report={'status':'PASS_ALL448_NATIVE_WIRE_STREAMS_AND_INPUT_BYTES','members':len(members),'member_bytes':sum(r['bytes']for r in members),'unique':len(unique),'parts':len(parts),'all_original_aliases_and_bytes_equal':True,'container':pin(body),'packed':pin(packed)}
(OUT/'VERIFY_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
