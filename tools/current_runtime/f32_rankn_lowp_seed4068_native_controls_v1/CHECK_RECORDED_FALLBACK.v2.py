#!/usr/bin/env python3
"""Read-only exact recorded metadata-fallback audit; no Tensor or HIA execution."""
import ast,base64,hashlib,io,json,os,resource,signal,struct,time,types,zipfile
from pathlib import Path
START=time.monotonic();CPU=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
os.nice(max(0,19-os.nice(0)));signal.alarm(15)
D=Path(__file__).resolve().parent
B=D.parent/'baseline-custody'/'PACKET.json'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    with p.open('xb')as f:need(f.write(b)==len(b),'whole exclusive result');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole result readback')
def function_body(s,n):
    fs=[x for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)and x.name==n]
    need(len(fs)==1,'one original function '+n);return ast.get_source_segment(s,fs[0])
old=(D/'ORIGINAL_BASELINE_WORKER.v1.py').read_bytes();new=(D/'CHECK_NATIVE_LOWP_SEED12.v2.py').read_bytes()
need(pin(old)['sha256']=='59e6100b0a4f752f9761ab0eecc3ee9260ccb704ec219fefcb66884c36e86824','whole original actual worker')
need(pin(new)['sha256']=='5126f0bb510f094b01a9d32cdd2184e93d718d440b0fecd03373db2800bf4dfd','whole new prepared worker')
relation=json.loads((D/'COMPLETE_WORKER_INVERSE.json').read_bytes());inverse=new.decode()
for e in reversed(relation['worker']['edits']):
    need(inverse.count(e['after'])==e['count'],'one complete reverse literal');inverse=inverse.replace(e['after'],e['before'])
need(inverse.encode()==old,'complete old worker reverse')
old_functions={x.name for x in ast.parse(old).body if isinstance(x,ast.FunctionDef)}
new_functions={x.name for x in ast.parse(new).body if isinstance(x,ast.FunctionDef)}
need(old_functions==new_functions,'all original function names')
for name in old_functions-{'_audit_exact_rankn_fallback'}:
    need(function_body(old.decode(),name)==function_body(new.decode(),name),'entire unchanged function '+name)
oldscope={'__name__':'readonly_original_worker'};newscope={'__name__':'readonly_candidate_worker'}
exec(compile(old,'original_worker','exec'),oldscope);exec(compile(new,'candidate_worker','exec'),newscope)
common=(D/'SUM_COMMON.py').read_bytes()
need(pin(common)['sha256']=='ead7bdb7bf5d8ee11104f7574c2673017cb607f3c46840222e200f323e10ca60','whole unchanged original common')
cs={'__name__':'readonly_common'};exec(compile(common,'common','exec'),cs);C=types.SimpleNamespace(**cs)
helper=(D/'PROC_EXIT_NATIVE_HELPERS.v2.py').read_bytes()
need(pin(helper)['sha256']=='1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13','whole original frames helper')
scope=dict(struct=struct,need=need);exec(function_body(helper.decode(),'frames'),scope);frames=scope['frames']
packet_raw=B.read_bytes();packet=json.loads(packet_raw);index_raw=packet['index_raw'].encode();idx=json.loads(index_raw)
archive=bytearray()
for p in packet['archive']:
    b=base64.b64decode(p['base64'],validate=True)
    need(p['offset']==len(archive)and len(b)==p['bytes']and hashlib.sha256(b).hexdigest()==p['sha256'],'whole exact chunk and order');archive.extend(b)
need(len(archive)==idx['zip']['bytes']and hashlib.sha256(archive).hexdigest()==idx['zip']['sha256'],'whole original archive')
observations=[];backward=[]
with zipfile.ZipFile(io.BytesIO(archive))as z:
    need(z.namelist()==[r['path']for r in idx['files']],'complete original ordered population')
    for r in idx['files']:
        need(pin(z.read(r['path']))=={k:r[k]for k in ('bytes','sha256','git_blob_sha')},'complete original member CRC/SHA/Git '+r['path'])
    report=json.loads(z.read('result/REPORT.json'));need(report['passed_cases']==0 and report['completed_cases']==12 and report['completed_stages']==12,'preserved actual original failure')
    for case in report['cases']:
        c=case['spec']['case'];trace='result/case-%02d/'%c
        qs=frames(z.read(trace+'requests.frames.bin'),b'HTOWNR01')
        rs=frames(z.read(trace+'responses.frames.bin'),b'HTOWNS01')
        need(len(qs)==len(rs),'exact all request response associations')
        for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
            if len(q)==96 and q[:8]==b'HTORCH03':
                op=struct.unpack_from('<Q',q,32)[0]
                if op==57:
                    need(r==struct.pack('<8s3Q',b'HTORSP03',3,0,2),'original actual first backward exact status2 unchanged')
                    backward.append(dict(case=c,frame=i+1,opcode=57,status=2,request=pin(q),response=pin(r)))
                if op in (13,41)and r==struct.pack('<8s3Q',b'HTORSP03',3,0,7):
                    old_result=None;old_error=None
                    try:old_result=oldscope['_audit_exact_rankn_fallback'](C,qs,rs,i,case,case['spec'])
                    except BaseException as e:old_error=dict(type=type(e).__name__,message=str(e))
                    new_result=newscope['_audit_exact_rankn_fallback'](C,qs,rs,i,case,case['spec'])
                    lowp=new_result.get('complete_geometry_words',[None,None])[1]in(5,6)
                    if lowp:
                        need(old_error==dict(type='KeyError',message="'seed_handle'"),'exact dormant old aliasing defect on original lawful lowp frames')
                        need(new_result['handle']==case['seed_handle'],'new original case handle relation')
                    else:need(old_error is None and enc(old_result)==enc(new_result),'whole original F32/release outcomes unchanged')
                    observations.append(dict(case=c,frame=i+1,lowp_metadata=lowp,old_error=old_error,evidence=new_result))
need(len(backward)==12,'all twelve original actual failures retained')
lowp_seen=any(x['lowp_metadata']for x in observations)
r=dict(schema='heptatorch.lowp-seed4068.readonly-original-fallback-audit.v1',status='PASS_EXACT_ORIGINAL_RECORDS_AND_STATIC_LOCAL_NAME_REPAIR',
       original_worker=pin(old),new_worker=pin(new),original_index=pin(index_raw),whole_original_archive=pin(bytes(archive)),
       original_members=len(idx['files']),all_members_full_CRC_SHA_Git=True,
       complete_unchanged_functions=sorted(old_functions-{'_audit_exact_rankn_fallback'}),
       exact_scope_only_two_local_name_edits=True,recorded_lowp_metadata_branch_executed=lowp_seen,
       new_lowp_branch_native_qualification=False,original_backward_failures=backward,recorded_fallbacks=observations,
       fallback_count=len(observations),lowp_metadata_count=sum(x['lowp_metadata']for x in observations),
       native_executed=False,HIA_executed=False,Torch_executed=False,modified_request_or_response_bytes=False,
       old_execution_result_reclassified=False,CPU_seconds=time.process_time()-CPU,wall_seconds=time.monotonic()-START,
       limits=dict(CPU_seconds=10,wall_seconds=15,AS_bytes=268435456,nice=19))
need(r['CPU_seconds']<=10 and r['wall_seconds']<=15,'original read-only preparation bounds')
put(D/'RECORDED_FALLBACK_REPORT.v2.json',enc(r));print(json.dumps({k:r[k]for k in ('status','fallback_count','lowp_metadata_count','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
