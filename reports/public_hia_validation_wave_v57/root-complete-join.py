from pathlib import Path
import json,hashlib,stat
R=Path('/run/heptatorch-root-workbench')
E=R/'wave49-evidence/checkout/tools/current_runtime/combined_core3700_adam_order_v1/evidence'
C=R/'adam-successor-complete-root-readback'
S=R/'adam-successor-source-root-readback'
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):return json.loads(p.read_bytes())
for a,b in [(C/'report.json',E/'complete-physical-preflight-v1/report.json'),(S/'report.json',E/'complete-source-proof-v1/report.json'),(S/'output-path-field-inventory.json',E/'complete-source-proof-v1/output-path-field-inventory.json'),(S/'actual-path-identity-dependencies.json',E/'complete-physical-preflight-v1/actual-path-identity-dependencies.json')]:
 assert a.read_bytes()==b.read_bytes(),str(a)
assert (S/'source-admission.json').read_bytes()==(C/'originals/actual-source/source-admission.json').read_bytes()
a=E/'actual-H-native-preflight-v1';authority=read(a/'authority-sdk.json');streams=read(a/'streams-sdk.json')
assert authority['job_id']==streams['job_id']=='1a28c5e57bf-774e-72d1'
assert authority['exit_code']==0 and authority['state']=='succeeded'
assert not authority['cancelled'] and not authority['timed_out']
assert authority['output_complete'] and authority['output_durable'] and authority['terminal_publication_confirmed']
stream_pins={}
for name,size in [('stdout',830),('stderr',0)]:
 d=streams[name];b=(a/(name+'.txt')).read_bytes()
 assert b==bytes.fromhex(d['bytes_hex'])==d['text'].encode()
 assert len(b)==d['next_offset']==d['size']==size and d['offset']==0 and d['eof']
 assert authority['log_bytes'][name]=={'seen':size,'stored':size}
 assert authority['log_synced'][name] and not authority['log_truncated'][name] and authority['log_errors'][name] is None
 stream_pins[name]=pin(b)
assert read(a/'stdout.txt')==read(a/'report.json')==read(C/'originals/actual-native-preflight/report.json')
g=(E/'complete-physical-preflight-v1/complete-originals.json.gz').read_bytes()
t=read(E/'complete-physical-preflight-v1/single-version-transfer.json')
assert t['whole_gzip']==pin(g)
off=0;versions=set()
for p in t['files']:
 assert p['offset']==off and p['size']==len(g)
 assert pin(g[off:off+p['bytes']])=={k:p[k] for k in ['bytes','sha256']}
 off+=p['bytes'];versions.add(p['version']);assert p['eof']==(off==len(g))
assert off==len(g) and len(versions)==1 and len(t['files'])==9
source=read(S/'source-admission.json')
counts={'source_inputs':5,'common_native_inputs':16,'original_basis_native_inputs':364,'Adam_source_inputs':12,'MSE_source_inputs':25,'patch_source_inputs':9}
for name,n in counts.items():assert len(source[name])==n
for name,want in source['source_inputs'].items():assert pin((E.parent/'source-package'/name).read_bytes())==want
assert source['original_SSA_ceiling']==2047 and source['original_max_block_arguments']==16
out={'schema':'heptatorch.root-adam-complete-source-preflight-join.v1','status':'PASS_COMPLETE_RAW_ORIGINALS_AND_ACTUAL72D1_RECEIPT','three_full_readers_executed':True,'reader_change':'one literal root relocation each; all original check bodies unchanged','complete_original_members':6,'source_proof':pin((S/'source-admission.json').read_bytes()),'physical':pin((C/'originals/actual-native-preflight/complete-physical-admission.json').read_bytes()),'verifier':pin((C/'originals/actual-native-preflight/verify.stdout').read_bytes()),'source_population':counts,'actual_job':authority['job_id'],'streams':stream_pins,'single_version_chunks':9,'native_or_numerical_qualification':False,'original35':'OPEN'}
(C/'root-join-review.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,sort_keys=True))
