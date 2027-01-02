#!/usr/bin/env python3
"""Read the original legal failure and derive a scoped logical/physical fix."""
import ast,hashlib,json,os,re,resource,signal,struct,time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/public-cat-stack-f32-v1'
OLD=D/'variable-parents-v2'
OUT=D/'variable-parents-v3'
P=OLD/'complete113-v1/package'
RP='source82/tools/current_runtime/source/runtime.hepta'
UP='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
RUNTIME={'bytes':16112053,'sha256':'99e64d3b6f4fa49f0dd5dac390c635ac4fea54540704af701066a4aae551334b'}
PROFILE={'bytes':42287,'sha256':'3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d'}
NAME='native_f32_graph_arity_r46_v1'
GETW='r43_local_getw_scan3920v1_27'
EDITS=[
 {'before':'  jpp_records:u64 = call(jpp_s,jpp_at) {"function":"r43_local_getw_scan3920v1_27"}\n','after':'  jpp_records:u64 = call(jpp_s,jpp_at) {"function":"r43_local_getw_scan3920v1_27"}\n  jpp_physical:u64 = call(jpp_s,jpp_records) {"function":"object_address"}\n'},
 {'before':'  jpp_low:u64 = bit.and(jpp_records,jpp_mask)\n','after':'  jpp_low:u64 = bit.and(jpp_physical,jpp_mask)\n'},
 {'before':'  jpp_inside:bool = compare.le(jpp_records,jpp_len)\n','after':'  jpp_inside:bool = compare.le(jpp_physical,jpp_len)\n'},
 {'before':'  jpp_room:u64 = int.sub.wrap(jpp_len,jpp_records)\n','after':'  jpp_room:u64 = int.sub.wrap(jpp_len,jpp_physical)\n'}]
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def small(b):return{k:pin(b)[k]for k in('bytes','sha256')}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only write')
 need(p.read_bytes()==b,'whole output readback')
def one(s,b,a):
 need(s.count(b)==1,'unique exact edit');n=s.replace(b,a);need(n.count(a)==1 and n.replace(a,b)==s,'whole edit inverse');return n
def bodies(s):
 mm=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',s,re.M))
 return{m.group(1):s[m.start():(mm[i+1].start()if i+1<len(mm)else len(s))]for i,m in enumerate(mm)}
def calls(s):return re.findall(r'"function":"([^"]+)"',s)
def frames(b,magic):
 out=[];p=0
 while p<len(b):
  need(b[p:p+8]==magic and p+16<=len(b),'exact frame header');n=struct.unpack_from('<Q',b,p+8)[0];e=p+16+n;need(e<=len(b),'complete frame');out.append((b[p+16:e],b[p:e]));p=e
 need(p==len(b),'frame stream EOF');return out
def read_failure():
 root=OLD/'actual-native16-v1';raw=(root/'result/REPORT.json').read_bytes();terminal=(root/'process/TERMINAL.json').read_bytes();r=json.loads(raw)
 need(pin(raw)['git_blob_sha']=='c1d413b82e29065cee03441c7b6c88625087df80','original complete FAIL report')
 need(pin(terminal)['git_blob_sha']=='0ecf3ee620badacbb00824a168c7042428dc42d0','original complete terminal')
 need(r['completed_cases']==16 and r['passed_cases']==2 and r['completed_stages']==18,'original observed failure population')
 rows=[];total_frames=0;root_queries=0
 for row in r['cases']:
  case=row['case'];d=root/'result'/f'case-{case:02d}';qraw=(d/'requests.frames.bin').read_bytes();vraw=(d/'responses.frames.bin').read_bytes()
  need(pin(qraw)==row['complete_saved_files']['requests.frames.bin'] and pin(vraw)==row['complete_saved_files']['responses.frames.bin'],'whole original request and response pins')
  qs=frames(qraw,b'HTOWNR01');vs=frames(vraw,b'HTOWNS01');need(len(qs)==len(vs),'all actual request/response pairs');hits=[]
  for index,((q,qwire),(v,vwire))in enumerate(zip(qs,vs),1):
   need(len(q)>=32 and struct.unpack_from('<Q',q,16)[0]==len(q),'complete request length');count=struct.unpack_from('<Q',q,8)[0]
   magic,version,n,status=struct.unpack_from('<8s3Q',v);need(magic==b'HTORSP03'and version==3 and n==count and status==0,'original successful frame envelope');off=32
   for j in range(count):
    w=struct.unpack_from('<8Q',q,32+64*j);op,err,value,size=struct.unpack_from('<4Q',v,off);off+=32;need(op==w[0]and err==0 and off+size<=len(v),'complete matching response row');payload=v[off:off+size];off+=size
    if op==96 and w[2:4]==(7,0)and value in(50,51):
     need(size==80,'complete owned Node payload');words=list(struct.unpack('<10Q',payload));need(words[0]==2 and words[5]==words[6]==(37 if value==50 else 38)and words[7]==(1<<64)-1,'actual class/kind and unknown arity')
     hits.append(dict(frame=index,request_words=list(w),public_class=value,payload_words=words,request=pin(qwire),response=pin(vwire),payload_hex=payload.hex()))
   need(off==len(v),'whole response EOF')
  if case<14:need(row['status']=='FAIL'and row['failure']['type']=='NotImplementedError'and len(hits)==2,'all14 observed legal graph failures')
  else:need(row['status'].startswith('PASS_')and not hits,'original two no-grad cases')
  total_frames+=len(qs);root_queries+=len(hits);rows.append(dict(case=case,original_status=row['status'],request_stream=pin(qraw),response_stream=pin(vraw),actual_frames=len(qs),unknown_arity_responses=hits))
 need(root_queries==28,'all28 original unknown-arity responses')
 return dict(schema='heptatorch.cat-stack.original78890-readonly-arity.v1',status='PASS_COMPLETE_ORIGINAL_FAILURE_READBACK_ONLY',original_report=pin(raw),original_terminal=pin(terminal),completed_cases=16,original_passed_cases=2,original_completed_stages=18,actual_all_case_frames=total_frames,unknown_arity_responses=root_queries,cases=rows,native_reexecuted=False,internal_Owner_pointer_values_observed=False,original_qualification_unchanged=True)
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('original15wall')));signal.alarm(15);need(os.getpriority(os.PRIO_PROCESS,0)>=19,'nice19')
 raw=(P/RP).read_bytes();pr=(P/'PROFILE.json').read_bytes();need(small(raw)==RUNTIME and small(pr)==PROFILE,'exact original99 source/profile');text=raw.decode();defs=bodies(text);need(len(defs)==4634,'whole original population')
 before=defs[NAME];after=before
 for x in EDITS:after=one(after,x['before'],x['after'])
 inverse=after
 for x in reversed(EDITS):inverse=one(inverse,x['after'],x['before'])
 need(inverse==before,'complete function inverse')
 old_calls=calls(before);new_calls=calls(after);need(old_calls==['dptr',GETW,GETW,GETW,GETW,GETW],'complete known original arity call sequence')
 need(new_calls==old_calls[:5]+['object_address']+old_calls[5:],'single exact call insertion before count read')
 unit=(P/UP).read_text();newunit=one(unit,before,after);candidate=one(text,before,after);newdefs=bodies(candidate)
 need(set(defs)==set(newdefs)and all(newdefs[n]==defs[n]for n in defs if n!=NAME),'all4633 other complete bodies unchanged')
 need([v.splitlines()[0]for v in defs.values()]==[v.splitlines()[0]for v in newdefs.values()],'all4634 original ABI headers unchanged')
 need(re.findall(r'^fn object_address[^\n]*',unit,re.M)==['fn object_address(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()'],'already imported exact object_address ABI')
 need(re.findall(r'^fn [^\n]*',unit,re.M)==re.findall(r'^fn [^\n]*',newunit,re.M),'unit all declarations/exports unchanged')
 context_names=['alloc','so_extent_allocate','object_address','so_data_base','so_uget',GETW,'tensor_join','gradient_parent_count','graph_parent_at','graph_edge_enabled','gradient_parent_at','history_original_record']
 context={n:dict(source=defs[n],**pin(defs[n].encode()))for n in context_names}
 need('  v79:u64 = const() {"value":9223372036854775808}\n  v80:u64 = int.add.wrap(v79,v46)\n  v81:u64 = int.sub.wrap(v80,v57)\n'in defs['alloc'],'original allocator tagged returned address')
 need('  _ident0:u64 = call(v0,v1) {"function":"object_address"}\n'in defs[GETW],'original getw resolves logical namespace')
 counts=dict(functions=len(newdefs),blocks=len(re.findall(r'^block ',candidate,re.M)),instructions=candidate.count(' = '),units_planned=64)
 change=dict(name=NAME,unit=UP,before=dict(source=before,**pin(before.encode())),after=dict(source=after,**pin(after.encode())),old_calls=old_calls,new_calls=new_calls,exact_edits=EDITS)
 patch=dict(schema='heptatorch.cat-stack-variable-parents.address-space-source.v3',parent_runtime=RUNTIME,parent_profile=PROFILE,changes=[change],changed_functions=[NAME],runtime_after=small(candidate.encode()),unit_after=small(newunit.encode()),expected_counts=counts,new_calls_by_function={NAME:['object_address']},call_insertions_by_function={NAME:[dict(index=5,function='object_address')]},scope=dict(existing_join_scope_unchanged=True,dtype=0,output_rank_min=1,output_rank_max=4,raw_kinds=[37,38],public_classes=[50,51],record_stride=16,count_header_bytes=8,maximum_existing_wire_parents=131059,logical_records_kept_for_original_getw=True,physical_address_used_for_alignment_and_buffer_extent=True,original_RReLU52_and_nonjoin_prefix_unchanged=True,all_original_node_lease_validation_unchanged=True,new_native_qualification=False),native_executed=False,source_VM_executed=False,Torch_executed=False)
 put(OUT/'source/before-arity.hepta',before.encode());put(OUT/'source/after-arity.hepta',after.encode());put(OUT/'source/COMPLETE_PATCH.json',enc(patch));put(OUT/'source/COMPLETE_ORIGINAL_ADDRESS_CONTEXT.json',enc(dict(parent_runtime=RUNTIME,functions=context,all_original_provider_bodies_unchanged=True)))
 readback=read_failure();put(OUT/'readonly-original78890/REPORT.json',enc(readback))
 mraw=(OLD/'CLIENT14_MANIFEST.json').read_bytes();m=json.loads(mraw);need(len(m)==14,'original14client')
 for name,want in sorted(m.items()):
  b=(OLD/'client/heptatorch'/name).read_bytes();need(pin(b)==want,'whole fixed client '+name);ast.parse(b,filename=name);put(OUT/'client/heptatorch'/name,b)
 put(OUT/'CLIENT14_MANIFEST.json',mraw);put(OUT/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.cat-stack-variable-parents.address-fix-client.v3',before_manifest_raw=mraw.decode(),after_manifest_raw=mraw.decode(),all14_whole_files_byte_identical=True,changes=[],parent_path=str(OLD/'client/heptatorch'))))
 report=dict(status='PASS_PREPARED_ADDRESS_SPACE_FIX_AND_ORIGINAL_FAILURE_READBACK_ONLY',patch=pin(enc(patch)),runtime_after=patch['runtime_after'],unit_after=patch['unit_after'],counts=counts,changed_functions=[NAME],unchanged_functions=4633,added_original_calls=['object_address'],all_ABI_and_import_declarations_unchanged=True,exact_body_edits=4,all_whole_inverses=True,all14_client_bytes_unchanged=True,original78890_readback=pin(enc(readback)),diagnosis='The original alloc returns an arena-tagged logical pointer; original getw resolves it through object_address. The failed added bounds check compared that logical pointer with physical buffer.len. The new body uses the original physical mapping for alignment and extent while retaining the logical pointer for the original count read.',diagnosis_is_source_relation_with_observed_unknown_arity=True,actual_internal_pointer_not_captured=True,full_Owner_or_first_trap_qualification=False,native_executed=False,Torch_executed=False,source_VM_executed=False,source64_gate_executed=False,observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start)
 need(report['observed_CPU_seconds']<=10 and report['observed_wall_seconds']<=15,'original preparation resources');put(OUT/'PREPARATION_REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
