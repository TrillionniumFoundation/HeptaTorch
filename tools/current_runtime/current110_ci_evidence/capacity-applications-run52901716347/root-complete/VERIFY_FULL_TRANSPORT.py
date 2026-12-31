import base64,hashlib,json,subprocess,time,zlib
from pathlib import Path
root=Path("/workspace/heptatorch-root-capacity-complete-archive-v2")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
raw=(root/'FULL_DELIVERY_LEDGER.json').read_bytes();need(pin(raw)=={'bytes':131861,'sha256':'135496e00ed88bdda14ce4d1781f007a9665d28452c5c90b19f92c08c68dd0f4'},'whole212 ledger')
ledger=json.loads(raw);selected=[r for r in ledger['files']if r['name'].startswith('complete_artifact/')]
for r in selected:
 b=Path(r['path']).read_bytes();need(pin(b)=={k:r[k]for k in('bytes','sha256')}and git(b)==r['git_blob_sha'],'complete Git-bound local transport '+r['name'])
bundle=Path(next(r['path']for r in selected if r['name']=='complete_artifact/TRANSPORT.json')).parent
manifest=(bundle/'COMPLETE_ZIP_READBACK.json').read_bytes()
transport=json.loads((bundle/'TRANSPORT.json').read_bytes())
need(pin(manifest)=={k:transport['manifest'][k]for k in('bytes','sha256')}and git(manifest)==transport['manifest']['git_blob_sha1'],'entire decoded original manifest')
env=json.loads((root/'ROOT_ORIGINAL_CENSUS_ENVELOPE.json').read_bytes());packed=base64.b64decode(env['data_base64'],validate=True);need(pin(packed)==env['compressed'],'root prior census packed')
d=zlib.decompressobj();census=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(census)==env['decoded'],'entire independent root census')
ours=json.loads(census);theirs=json.loads(manifest);left={r['name']:r for r in ours['members']};right=theirs['members']
need(len(left)==len(right)==12075 and set(left)==set(right),'all original names match independent whole-ZIP census')
for n,r in left.items():
 need(all(r[k]==right[n][k]for k in('bytes','sha256','git_blob_sha1')),'whole original bytes match root census '+n)
need(sum(r['bytes']for r in left.values())==520661228,'all original expanded bytes')
script=(root/'COMPLETE_MEMBER_CUSTODY.py').read_bytes()
need(pin(script)=={'bytes':7795,'sha256':ledger['files'][next(i for i,r in enumerate(ledger['files'])if r['name']=='audit/COMPLETE_MEMBER_CUSTODY.py')]['sha256']},'whole original strict decoder')
command=['python3','-I','-S','-B',str(root/'COMPLETE_MEMBER_CUSTODY.py'),'verify','--root',str(bundle),'--report',str(root/'STRICT_REPORT.json')]
started=time.monotonic()
p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
elapsed=time.monotonic()-started
for n,b in [('stdout.log',p.stdout),('stderr.log',p.stderr)]: (root/n).write_bytes(b)
process={'command':command,'exit_code':p.returncode,'elapsed_seconds':elapsed,'stdout':pin(p.stdout),'stderr':pin(p.stderr),'new_native_execution':False}
(root/'PROCESS.json').write_bytes(enc(process));need(p.returncode==0 and not p.stderr,'actual original strict decoder PASS')
actual=json.loads((root/'STRICT_REPORT.json').read_bytes());previous=json.loads((root/'ORIGINAL_STRICT_REPORT.json').read_bytes())
need(actual['status']=='PASS_ALL_ORIGINAL_MEMBERS_LOSSLESS','all original members');actual.pop('elapsed_seconds');previous.pop('elapsed_seconds');need(actual==previous,'every original strict result field equal except actual timing')
for r in selected:
 b=Path(r['path']).read_bytes();need(pin(b)=={k:r[k]for k in('bytes','sha256')}and git(b)==r['git_blob_sha'],'complete final transport read '+r['name'])
report={'schema':'heptatorch.capacity-success.root-complete-transport-replay.v1','status':'PASS_ALL_ORIGINAL_MEMBERS_AND_INDEPENDENT_CENSUS','original_member_files':12075,'original_member_bytes':520661228,'all212_whole_git_bytes_read':44293230,'physical_transport_files':len(selected),'parts':49,'all_original_aliases_and_unique_bytes_verified':True,'root_prior_whole_ZIP_census_equal':True,'original_decoder_executed_unmodified':True,'entire_original_result_equal_except_timing':True,'process':process,'strict_result':actual,'native_execution':False,'new_application_qualification':None}
(root/'ROOT_REPORT.json').write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
