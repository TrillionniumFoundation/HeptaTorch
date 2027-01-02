#!/usr/bin/env python3
"""Create-only scoped Cat/Stack public-parent source and client relations."""
import ast, hashlib, json, re
from pathlib import Path

B=Path('/workspace/library-files/heptatorch-execution-cp175')
D=B/'precision/public-cat-stack-f32-v1'
O=D/'variable-parents-v2'
P=D/'complete113-v3/package'
RP='source82/tools/current_runtime/source/runtime.hepta'
UP='source82/tools/current_runtime/source/units/scan3920v1_27.hepta'
RUNTIME={'bytes':16108734,'sha256':'78728fdda0ec07f1a6766659d9003f0a6be5d2673ab883e3060feaa9d18cf12b'}
PROFILE={'bytes':40450,'sha256':'f60fd8a1381c34e76572b05d8c36b073788e970f0e10d0ff4a4d8c239037c806'}
NAMES=['native_f32_graph_arity_r46_v1','native_f32_owned_graph_query_r46_v1']

def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def small(b):return{k:pin(b)[k]for k in('bytes','sha256')}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'complete create-only output')
 need(p.read_bytes()==b,'whole output readback')
def one(s,b,a):
 need(s.count(b)==1,'unique exact old text');n=s.replace(b,a);need(n.count(a)==1 and n.replace(a,b)==s,'whole inverse');return n
def bodies(s):
 mm=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',s,re.M))
 return{m.group(1):s[m.start():(mm[i+1].start()if i+1<len(mm)else len(s))]for i,m in enumerate(mm)}
def calls(s):return re.findall(r'"function":"([^"]+)"',s)

ARITY_TAIL='''  jp_cat:u64 = const() {"value":37}
  jp_stack:u64 = const() {"value":38}
  jp_is_cat:bool = compare.eq(rg_arity_x4,jp_cat)
  jp_is_stack:bool = compare.eq(rg_arity_x4,jp_stack)
  jp_is_join:bool = bool.or(jp_is_cat,jp_is_stack)
  branch jp_is_join jp_type(ra_s,rg_arity_x1) jp_original(rrelu_arity)
block jp_original(jpo_arity:u64)
  ret(jpo_arity)
block jp_type(jpt_s:mutbuf,jpt_p:u64)
  jpt_rank:u64 = call(jpt_s,jpt_p) {"function":"r43_local_getw_scan3920v1_27"}
  jpt_dtype_offset:u64 = const() {"value":576}
  jpt_dtype_at:u64 = int.add.wrap(jpt_p,jpt_dtype_offset)
  jpt_dtype:u64 = call(jpt_s,jpt_dtype_at) {"function":"r43_local_getw_scan3920v1_27"}
  jpt_zero:u64 = const() {"value":0}
  jpt_one:u64 = const() {"value":1}
  jpt_four:u64 = const() {"value":4}
  jpt_f32:bool = compare.eq(jpt_dtype,jpt_zero)
  jpt_lower:bool = compare.ge(jpt_rank,jpt_one)
  jpt_upper:bool = compare.le(jpt_rank,jpt_four)
  jpt_rank_ok:bool = bool.and(jpt_lower,jpt_upper)
  jpt_admit:bool = bool.and(jpt_f32,jpt_rank_ok)
  branch jpt_admit jp_pointer(jpt_s,jpt_p) jp_unknown()
block jp_pointer(jpp_s:mutbuf,jpp_p:u64)
  jpp_offset:u64 = const() {"value":184}
  jpp_at:u64 = int.add.wrap(jpp_p,jpp_offset)
  jpp_records:u64 = call(jpp_s,jpp_at) {"function":"r43_local_getw_scan3920v1_27"}
  jpp_len_usize:usize = buffer.len(jpp_s)
  jpp_len:u64 = int.cast(jpp_len_usize) {"mode":"wrap"}
  jpp_zero:u64 = const() {"value":0}
  jpp_mask:u64 = const() {"value":7}
  jpp_word:u64 = const() {"value":8}
  jpp_low:u64 = bit.and(jpp_records,jpp_mask)
  jpp_aligned:bool = compare.eq(jpp_low,jpp_zero)
  jpp_positive:bool = compare.gt(jpp_records,jpp_zero)
  jpp_inside:bool = compare.le(jpp_records,jpp_len)
  jpp_room:u64 = int.sub.wrap(jpp_len,jpp_records)
  jpp_header:bool = compare.ge(jpp_room,jpp_word)
  jpp_nonzero_aligned:bool = bool.and(jpp_positive,jpp_aligned)
  jpp_bounded:bool = bool.and(jpp_inside,jpp_header)
  jpp_admit:bool = bool.and(jpp_nonzero_aligned,jpp_bounded)
  branch jpp_admit jp_count(jpp_s,jpp_records,jpp_room) jp_unknown()
block jp_count(jpc_s:mutbuf,jpc_records:u64,jpc_room:u64)
  jpc_count:u64 = call(jpc_s,jpc_records) {"function":"r43_local_getw_scan3920v1_27"}
  jpc_word:u64 = const() {"value":8}
  jpc_shift:u64 = const() {"value":4}
  jpc_zero:u64 = const() {"value":0}
  jpc_max_wire_count:u64 = const() {"value":131059}
  jpc_unknown:u64 = const() {"value":18446744073709551615}
  jpc_remaining:u64 = int.sub.wrap(jpc_room,jpc_word)
  jpc_slots:u64 = int.shr.checked(jpc_remaining,jpc_shift)
  jpc_positive:bool = compare.gt(jpc_count,jpc_zero)
  jpc_extent:bool = compare.le(jpc_count,jpc_slots)
  jpc_wire:bool = compare.le(jpc_count,jpc_max_wire_count)
  jpc_nonzero_bounded:bool = bool.and(jpc_positive,jpc_extent)
  jpc_admit:bool = bool.and(jpc_nonzero_bounded,jpc_wire)
  jpc_result:u64 = select(jpc_admit,jpc_count,jpc_unknown)
  ret(jpc_result)
block jp_unknown()
  jpu_value:u64 = const() {"value":18446744073709551615}
  ret(jpu_value)
'''

QUERY_ADDITION='''  join_edge_cat:u64 = const() {"value":50}
  join_edge_stack:u64 = const() {"value":51}
  join_edge_is_cat:bool = compare.eq(rpl_class,join_edge_cat)
  join_edge_is_stack:bool = compare.eq(rpl_class,join_edge_stack)
  join_edge_is_join:bool = bool.or(join_edge_is_cat,join_edge_is_stack)
  join_edge_admitted:bool = bool.or(rrelu_edge_admitted,join_edge_is_join)
'''

CLIENT_OLD='''        if arity not in (0, 1, 2, (1 << 64) - 1):
            raise ProtocolError("invalid native Node logical arity")
'''
CLIENT_NEW='''        if row.value in (50, 51):
            expected_kind = 37 if row.value == 50 else 38
            # The original join packet has a 32-byte header, one 64-byte
            # command, and an 8-byte count before its 8-byte handles.
            max_join_parents = (MAX_BODY_BYTES - 104) // 8
            if kind != expected_kind or not (
                    arity == (1 << 64) - 1 or 1 <= arity <= max_join_parents):
                raise ProtocolError("invalid native join Node logical arity")
        elif arity not in (0, 1, 2, (1 << 64) - 1):
            raise ProtocolError("invalid native Node logical arity")
'''

def main():
 raw=(P/RP).read_bytes();need(small(raw)==RUNTIME,'fixed whole787 source')
 profile=(P/'PROFILE.json').read_bytes();need(small(profile)==PROFILE,'fixed whole787 profile')
 text=raw.decode();defs=bodies(text);need(len(defs)==4634,'complete parent population')
 before={n:defs[n]for n in NAMES};after={}
 after[NAMES[0]]=one(before[NAMES[0]],'  ret(rrelu_arity)\n',ARITY_TAIL)
 query=before[NAMES[1]]
 anchor='  rrelu_edge_admitted:bool = bool.or(cgp_admitted,rrelu_edge_is)\n'
 query=one(query,anchor,anchor+QUERY_ADDITION)
 query=one(query,'select(rrelu_edge_admitted,real_graph_payload_lease_x8,real_graph_payload_lease_x35)','select(join_edge_admitted,real_graph_payload_lease_x8,real_graph_payload_lease_x35)')
 after[NAMES[1]]=query
 need(calls(after[NAMES[0]])==calls(before[NAMES[0]])+['r43_local_getw_scan3920v1_27']*4,'old arity calls followed by exact four scoped reads')
 need(calls(after[NAMES[1]])==calls(before[NAMES[1]]),'all query ordered calls unchanged')
 unit=(P/UP).read_text();newtext=text;newunit=unit;changes=[]
 for n in NAMES:
  need(before[n].splitlines()[0]==after[n].splitlines()[0],'same ABI header')
  newtext=one(newtext,before[n],after[n]);newunit=one(newunit,before[n],after[n])
  changes.append(dict(name=n,unit=UP,before=dict(source=before[n],**pin(before[n].encode())),after=dict(source=after[n],**pin(after[n].encode())),old_calls=calls(before[n]),new_calls=calls(after[n])))
  put(O/'source'/('before-'+n+'.hepta'),before[n].encode());put(O/'source'/('after-'+n+'.hepta'),after[n].encode())
 nd=bodies(newtext);need(set(nd)==set(defs),'all original functions')
 need(all(nd[n]==defs[n]for n in defs if n not in NAMES),'all4632 nonchanged full bodies')
 need([v.splitlines()[0]for v in nd.values()]==[v.splitlines()[0]for v in defs.values()],'all4634 ABI same')
 context_names=['gradient_parent_count','gradient_parent_at','graph_parent_at','graph_edge_enabled','history_original_record','tensor_join','native_f32_graph_lease_r46_v1','native_f32_graph_external_owner_r46_v1','capacity_graph_classification_shared_r46_v1']
 context={n:dict(source=defs[n],**pin(defs[n].encode()))for n in context_names}
 put(O/'source/COMPLETE_ORIGINAL_CONTEXT.json',enc(dict(parent_runtime=RUNTIME,functions=context,original_bodies_unchanged=True)))
 counts=dict(functions=len(nd),blocks=len(re.findall(r'^block ',newtext,re.M)),instructions=newtext.count(' = '),units_planned=64)
 patch=dict(schema='heptatorch.cat-stack-variable-parents.scoped-source.v1',parent_runtime=RUNTIME,parent_profile=PROFILE,changes=changes,changed_functions=NAMES,runtime_after=small(newtext.encode()),unit_after=small(newunit.encode()),expected_counts=counts,new_calls_by_function={NAMES[0]:['r43_local_getw_scan3920v1_27']*4,NAMES[1]:[]},scope=dict(dtype=0,output_rank_min=1,output_rank_max=4,raw_kinds=[37,38],public_classes=[50,51],maximum_existing_wire_parents=131059,original_wire_body_bytes=1048576,record_stride=16,count_header_bytes=8,other_node_arity_paths_unchanged=True,RReLU52_prefix_unchanged=True,all_original_node_lease_validation_unchanged=True),native_executed=False,source_VM_executed=False,Torch_executed=False)
 put(O/'source/COMPLETE_PATCH.json',enc(patch))
 original=D/'gradfn-patch-v2/client/heptatorch';manifest_path=D/'gradfn-patch-v2/CLIENT14_MANIFEST.v3.json';mraw=manifest_path.read_bytes();manifest=json.loads(mraw);need(len(manifest)==14,'complete14')
 client_relation=[];new_manifest={}
 for name,want in sorted(manifest.items()):
  b=(original/name).read_bytes();need(pin(b)==want,'exact client '+name);a=b
  if name=='_tensor.py':a=one(b.decode(),CLIENT_OLD,CLIENT_NEW).encode();client_relation.append(dict(path=name,before=b.decode(),after=a.decode(),before_pin=pin(b),after_pin=pin(a),exact_edits=[dict(before=CLIENT_OLD,after=CLIENT_NEW)]))
  ast.parse(a,filename=name);compile(a,name,'exec');put(O/'client/heptatorch'/name,a);new_manifest[name]=pin(a)
 old_ast=ast.parse(client_relation[0]['before']);new_ast=ast.parse(client_relation[0]['after']);old_funcs={n.name:ast.dump(n,include_attributes=False)for n in old_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))};new_funcs={n.name:ast.dump(n,include_attributes=False)for n in new_ast.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(set(old_funcs)==set(new_funcs),'same public/internal definitions');need([n for n in old_funcs if old_funcs[n]!=new_funcs[n]]==['_native_owned_grad_node'],'only owned payload arity decoder changes')
 native=(original/'_native.py').read_text();need(re.search(r'^MAX_BODY_BYTES = 1 << 20$',native,re.M),'exact original transport limit');need((1048576-104)//8==131059,'whole join count bound')
 put(O/'CLIENT14_MANIFEST.json',enc(new_manifest));put(O/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.cat-stack-variable-parents.client.v1',parent_manifest_raw=mraw.decode(),new_manifest_raw=enc(new_manifest).decode(),changes=client_relation,unchanged_modules=sorted(set(manifest)-{'_tensor.py'}),all_other_top_level_function_and_class_AST_equal=True,original_numeric_client_and_HIA_dispatch_unchanged=True,public_old_node_types_unchanged=True)))
 report=dict(status='PASS_PREPARED_SCOPED_VARIABLE_PARENT_SOURCE_AND_CLIENT',runtime_after=patch['runtime_after'],unit_after=patch['unit_after'],counts=counts,changed_functions=NAMES,unchanged_HIA_functions=4632,changed_client_modules=1,unchanged_client_modules=13,all_whole_body_inverses=True,all_whole_client_inverses=True,all_original_ABI_unchanged=True,original14_limits_changed=False,native_executed=False,source_VM_executed=False,Torch_executed=False,source64_gate_executed=False)
 put(O/'PREPARATION_REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
