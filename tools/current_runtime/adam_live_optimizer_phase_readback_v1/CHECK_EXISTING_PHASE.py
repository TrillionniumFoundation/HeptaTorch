"""Read existing complete source, Owners, requests and VM records; execute no HIA."""
import argparse, collections, gzip, hashlib, json, os, re, resource, signal, struct, time, traceback
from pathlib import Path

def need(v, why):
    if not v: raise AssertionError(why)
def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
    s=p.lstat()
    return {k:str(getattr(s,k)) for k in ('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def bodies(b):
    rows=list(re.finditer(rb'^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n',b,re.M))
    d={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(d),'unique complete function bodies')
    return d
def word(b,a):
    need(type(a)is int and 0<=a<=len(b)-8,'read complete existing u64')
    return struct.unpack_from('<Q',b,a)[0]
def address(b,p):
    if p < 1<<63: return p
    capacity=word(b,139264+16)
    return 139264+((552*capacity+144)&((1<<64)-1))+(p&((1<<63)-1))
def getw(b,p): return word(b,address(b,p))
def descriptor(b,n):
    p=getw(b,4096+8*(n>>8))+672*(n&255)
    a=address(b,p)
    need(a+672<=len(b),'complete descriptor bounds')
    return p,a,list(struct.unpack_from('<84Q',b,a))
def frames(b,magic):
    out=[];i=0
    while i<len(b):
        need(i+16<=len(b) and b[i:i+8]==magic,'original framing header')
        n=word(b,i+8);end=i+16+n
        need(end<=len(b),'original complete frame')
        out.append((b[i:end],b[i+16:end]));i=end
    need(i==len(b),'original framing exact EOF')
    return out

TARGETS=set('gradient_query_state_r53_v1 gradient_leaf_state_r53_v1 scanad3845_leaf_strict scanad3845_basic scanad3845_leaf scanad3845_chain ranknmmad3128_gradient ranknmmad3128_basic ranknmmad3128_dtype ranknmmad3128_audit_shape scanad3845_previous_ranknmmad3128_audit_shape gradient_shape_matches ua2019_gradient_shape_matches ua2019_dtype_original_gradient_audit gradient_audit'.split())
HELPER='adam_rankn_lowp_view_private_base_v1'
ROOTS=TARGETS|set(('dptr object_address getw so_uget so_data_base rankn_shape_base rankn_stride_base ranknmmad3128_shape_equal scanad3845_leaf_body tracked_gradient_value_r54_v1 scanad3845_previous_descriptor_valid adam_rankn_lowp_descriptor_fallback_v1 adam_rankn_lowp_plain_v1 rankn_adview_common_private_base rankn_previous_private_tensor to_view_base_node to_view_base_release to_view_sync_requires r41_rankn_strided_header scanad3845_view_state').split())|{HELPER}

def read_trace(path,expected,before,after):
    sha=hashlib.sha256();git=hashlib.sha1(b'blob '+str(expected['bytes']).encode()+b'\0');size=0
    key=None;obj=[];kind=None;selected=[];returns=[];counts=collections.Counter();replay=bytearray(before);ownerstores=[];ambiguous=0;totalstores=0
    with gzip.open(path,'rb') as f:
        for line in f:
            sha.update(line);git.update(line);size+=len(line)
            if line.startswith(b'  "'): key=line.split(b'"')[1].decode()
            if key in ('events','returns'):
                if line==b'    {\n': obj=[line];kind='object'
                elif obj and kind=='object':
                    obj.append(line)
                    if line in (b'    },\n',b'    }\n'):
                        q=json.loads(b''.join(obj).rstrip(b',\n'));obj=[];kind=None
                        n=q.get('function');counts[key]+=1
                        if key=='returns' and n in TARGETS: returns.append(q)
                        if key=='events' and (n in (HELPER,'to_view_base_node','to_view_sync_requires','terror') or 'ranknmmad3128_audit_shape' in q.get('stack',[])):
                            selected.append(q)
            elif key=='stores':
                if line==b'    [\n':obj=[line];kind='array'
                elif obj and kind=='array':
                    obj.append(line)
                    if line in (b'    ],\n',b'    ]\n'):
                        q=json.loads(b''.join(obj).rstrip(b',\n'));obj=[];kind=None;totalstores+=1
                        need(len(q)==3 and all(type(v)is int for v in q),'complete original byte store row')
                        a,old,new=q;need(0<=old<256 and 0<=new<256,'store bytes')
                        if a>=5056:
                            need(a<len(replay) and replay[a]==old,'unambiguous Owner store previous byte')
                            replay[a]=new;ownerstores.append(q)
                        else: ambiguous+=1
    need(not obj,'stream objects complete')
    actual=dict(bytes=size,sha256=sha.hexdigest(),git_blob_sha=git.hexdigest());need(actual==expected,'whole decoded trace hash, CRC and EOF')
    need(bytes(replay[5056:])==after[5056:],'all unambiguous Owner stores replay exactly')
    return dict(decoded=actual,events_total=counts['events'],returns_total=counts['returns'],selected_complete_events=selected,selected_complete_returns=returns,stores_total=totalstores,unambiguous_owner_stores=ownerstores,ambiguous_small_buffer_store_count=ambiguous,small_store_identity_not_claimed=True,all_owner_bytes_above_5056_reconstructed=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)))
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('read-only 45 second alarm')));signal.alarm(45)
    start=time.monotonic();cpu=time.process_time();r=dict(schema='heptatorch.adam-existing-live-phase.whole-read.v1',status='FAIL',HIA_VM_native_Torch_executed=False,Owner_mutation_executed=False,auditor_modified=False,new_runtime_qualification=False)
    try:
        planraw=a.plan.read_bytes();plan=json.loads(planraw);loaded={};seen={}
        for k,q in plan['inputs'].items():
            path=Path(q['path']);ph=physical(path);b=path.read_bytes();need(not path.is_symlink() and pin(b)==q['content'] and ph==physical(path),'whole fixed input '+k)
            loaded[k]=b;seen[k]=dict(path=str(path),physical=ph,content=q['content'])
        beforefs=bodies(loaded['parent_runtime']);fs=bodies(loaded['runtime']);need(len(beforefs)==4633 and len(fs)==4634,'complete fixed populations')
        changed=sorted(n for n in beforefs if beforefs[n]!=fs[n]);need(changed==['to_view_base_node','to_view_base_release'] and set(fs)-set(beforefs)=={HELPER},'only scoped two calls and one new helper')
        for n in changed:need(beforefs[n].replace(b'"function":"rankn_adview_common_private_base"',b'"function":"adam_rankn_lowp_view_private_base_v1"',1)==fs[n],'exact one callee body relation '+n)
        need(fs[HELPER]==loaded['helper'],'exact helper whole body')
        roots={n:dict(content=pin(fs[n]),body=fs[n].decode(),unchanged_from_parent=n in beforefs and beforefs[n]==fs[n]) for n in sorted(ROOTS)}
        (a.output/'COMPLETE_SOURCE_CONTEXT.json').write_bytes(enc(roots))
        b0=gzip.decompress(loaded['before0']);b1=gzip.decompress(loaded['after0']);b1b=gzip.decompress(loaded['before1']);b2=gzip.decompress(loaded['after1'])
        need(len(b0)==len(b1)==len(b2)==436880 and b1==b1b,'whole original Owner lengths and adjacent endpoint identity')
        need(b0==gzip.decompress(loaded['native_owner']),'same actual legal prefix Owner')
        diff=[dict(offset=i,before=x,after=y)for i,(x,y)in enumerate(zip(b0,b1))if x!=y]
        need(len(diff)==19 and b0[:4096]==b1[:4096],'actual nineteen changed bytes and identical whole header')
        nodes=[];changedwords=[]
        for n in range(1,getw(b0,8)):
            p0,o0,w0=descriptor(b0,n);p1,o1,w1=descriptor(b1,n);need((p0,o0)==(p1,o1),'descriptor addresses preserved')
            changes=[dict(offset=j*8,before=x,after=y)for j,(x,y)in enumerate(zip(w0,w1))if x!=y]
            nodes.append(dict(node=n,virtual_address=str(p0),physical_offset=o0,before=pin(b0[o0:o0+672]),after=pin(b1[o1:o1+672]),before_words=w0,after_words=w1,changed_words=changes))
            changedwords.extend((n,q['offset'],q['before'],q['after'])for q in changes)
        expect=[(3,208,1,2),(3,312,1,2)]+[(n,o,old,new)for n in range(7,11)for o,old,new in[(208,1,2),(312,0,1)]]
        need(changedwords==expect,'only exact original retained reference changes')
        p3,o3,w3=descriptor(b1,3);p6,o6,w6=descriptor(b1,6);p8,o8,w8=descriptor(b1,8)
        need(b0[o6:o6+672]==b1[o6:o6+672],'complete gradient descriptor unchanged')
        need((w3[384//8],w3[392//8],w3[360//8])==(6,6,1),'actual gradient audit arguments parameter3 gradient6')
        need((w6[0],w6[576//8],w6[24//8],w6[32//8],w6[400//8])==(5,5,0,0,1),'whole actual gradient scope')
        actualreport=json.loads(loaded['VM_report']);need(actualreport['status']=='FAIL' and [v['reply_status']for v in actualreport['operations']]==[0,9],'preserve original inserted-sequence failure')
        declared={q['path']:q for q in actualreport['files']}
        proofs=[]
        for i,(bef,aft)in enumerate(((b0,b1),(b1,b2))):
            filename='operation-%02d.COMPLETE_VM_TRACE.json.gz'%i
            q=declared[filename];need(pin(loaded['trace'+str(i)])==q['content'],'actual complete compressed trace pin')
            proofs.append(read_trace(Path(plan['inputs']['trace'+str(i)]['path']),q['decoded'],bef,aft))
        helpercalls=[e for e in proofs[0]['selected_complete_events']if e['function']==HELPER and e['arguments'][1]==8]
        need(helpercalls and all(e['result']==p8 for e in helpercalls),'actual fallback returns exact descriptor pointer of node8')
        basecalls=[e for e in proofs[0]['selected_complete_events']if e['function']=='to_view_base_node' and e.get('result')==8]
        need(basecalls,'actual base-node caller returns node index8')
        rets=proofs[1]['selected_complete_returns'];summary={n:dict(collections.Counter(str(q['result'])for q in rets if q['function']==n))for n in sorted(TARGETS)}
        for n in ('gradient_query_state_r53_v1','ranknmmad3128_gradient','ranknmmad3128_audit_shape','gradient_shape_matches'):need(summary[n]=={'[0]':1},'actual terminal refusal return '+n)
        need(summary['gradient_audit']=={'[9]':1},'actual gradient audit error9')
        # These are fixed-source necessary conditions, not a new interpreter or execution.
        basic=fs['scanad3845_basic'].decode();need('_ident80:u64 = const() {"value":312}'in basic and '_ident83:u64 = bit.or(_ident76,_ident82)'in basic and 'v203:bool = compare.eq(sca_acc,sca_zero)'in basic,'original private count remains in zero-required scalar union')
        leaf=fs['gradient_leaf_state_r53_v1'].decode();need('_ident63:bool = compare.eq(_ident55,_ident62)'in leaf and '_ident62:u64 = int.add.wrap(_ident58,_ident61)'in leaf,'original leaf exact graph plus held sum')
        need(w3[312//8]==2 and descriptor(b0,3)[2][312//8]==1,'private ownership already live before mode5')
        need(w3[208//8] != ((w3[88//8]+w3[600//8])&((1<<64)-1)),'observed leaf sum is outside unowned query branch')
        requests=frames(loaded['requests'],b'HTOWNR01');responses=frames(loaded['responses'],b'HTOWNS01');cap=json.loads(loaded['native_report'])
        need(len(requests)==len(responses)==len(cap['frames'])==250,'complete recorded legal native prefix250')
        sequence=[]
        for i,((raw,q),(rs,payload),row)in enumerate(zip(requests,responses,cap['frames']),1):
            need(pin(raw)==row['request'] and pin(rs)==row['response'],'every original frame content'+str(i))
            status=word(payload,24);need(status==row['status'],'every original response status');words=list(struct.unpack_from('<8Q',q,32))
            if q[:8]==b'HTOPT067' or words[0]==53:sequence.append(dict(frame=i,magic=q[:8].decode(),words=words,status=status,request=pin(q)))
        need(word(requests[228][1],32)==53 and word(responses[228][1],24)==0,'recorded audit229 succeeded at original phase')
        need(requests[249][1]==loaded['bind_request'],'actual bind250 body')
        ops=json.loads(loaded['sequence'])['operations'];need(ops[0]['original_native_frame']==250 and ops[1]['original_native_frame']==229,'diagnostic explicitly moves audit229 after bind250')
        need([x['frame']for x in sequence if x['words'][0]==78]==[136,148],'original first step drops actual optimizer before audit229')
        need(any(x['frame']==145 and x['words'][0]==72 for x in sequence),'original complete step precedes drop148 and audit229')
        proof=dict(whole_source_relation=dict(changed=changed,added=[HELPER]),all_descriptor_rows=nodes,complete_byte_diff=diff,actual_traces=proofs,actual_return_summary=summary,all_250_native_frames_joined=True,original_optimizer_and_audit_sequence=sequence,diagnostic_operations=ops)
        (a.output/'COMPLETE_READONLY_PROOF.json').write_bytes(enc(proof))
        for k,q in plan['inputs'].items():
            path=Path(q['path']);need(physical(path)==seen[k]['physical'] and pin(path.read_bytes())==q['content'],'complete final reread '+k)
        r.update(status='PASS_COMPLETE_EXISTING_OWNER_TRACE_SOURCE_PHASE_READBACK',plan=pin(planraw),inputs=seen,all_original_input_bytes_and_entities_unchanged=True,source_context=pin((a.output/'COMPLETE_SOURCE_CONTEXT.json').read_bytes()),proof=pin((a.output/'COMPLETE_READONLY_PROOF.json').read_bytes()),decoded_trace_bytes=sum(p['decoded']['bytes']for p in proofs),descriptor_rows=len(nodes),changed_bytes=len(diff),gradient_descriptor_whole_unchanged=True,helper_return_is_descriptor_pointer=True,to_view_base_node_return_is_node_index=True,existing_live_private_reference_boundary=True,private_reference_already_positive_before_bind=True,not_proven_that_1_to_2_alone_causes_refusal=True,original_after_release_contract_not_newly_executed=True,intermediate_audit_not_original_cohort_order=True,original_inserted_audit_FAILURE_preserved=True)
    except BaseException as e:r['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,read_only_limits=dict(CPU=30,alarm=45,AS=268435456),original_model_limits_unchanged=dict(CPU=90,alarm=120,outer=150,AS=2147483648,steps=20000000));(a.output/'REPORT.json').write_bytes(enc(r));print(json.dumps({k:r.get(k)for k in ('status','CPU_seconds','wall_seconds','failure')},sort_keys=True))
    return int(r['status']!='PASS_COMPLETE_EXISTING_OWNER_TRACE_SOURCE_PHASE_READBACK')
if __name__=='__main__':raise SystemExit(main())
