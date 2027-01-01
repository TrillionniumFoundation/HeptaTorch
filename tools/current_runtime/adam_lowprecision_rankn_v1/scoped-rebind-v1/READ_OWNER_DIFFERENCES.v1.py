#!/usr/bin/env python3
"""Read complete lawful snapshots; do not execute HIA or alter any Owner."""
import gzip,hashlib,json,re,resource,signal,struct,time
from pathlib import Path
S=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def physical(p):
 x=p.lstat();return{k:getattr(x,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();start=time.monotonic()
 table=(S/'OWNER_DIFFERENCE_INPUTS.json').read_bytes();inputs=json.loads(table);raw={};watched={}
 for k,row in inputs.items():
  p=Path(row['path']);ph=physical(p);b=p.read_bytes();need(not p.is_symlink()and ph==physical(p)and pin(b)=={n:row[n]for n in('bytes','sha256')},'complete fixed input '+k);raw[k]=b;watched[k]=ph
 before=gzip.decompress(raw['before']);after=gzip.decompress(raw['after']);audit_before=gzip.decompress(raw['audit_before']);need(len(before)==len(after)==436880 and audit_before==after,'continuous original full Owner')
 text=raw['runtime'].decode();defs={m.group(1):m.group(0)for m in re.finditer(r'^fn ([^(]+)\([^\n]*\n.*?^end\n',text,re.M|re.S)};need(len(defs)==4634,'exact candidate full source')
 names=['dptr','object_address','so_uget','so_data_base','to_view_sync_requires','to_view_base_node','adam_rankn_lowp_view_private_base_v1','rankn_adview_common_private_base','adam_public_state_bind_r46_v1','gradient_query_state_r53_v1','gradient_leaf_state_r53_v1','ranknmmad3128_audit_shape','scanad3845_previous_ranknmmad3128_audit_shape']
 context={n:defs[n]for n in names}
 # These exact fixed bodies define the address arithmetic below; retain whole bodies.
 need('"value":4096'in defs['dptr']and'"value":672'in defs['dptr']and'"value":255'in defs['dptr'],'fixed descriptor-page arithmetic')
 need('"value":139264'in defs['object_address']and'"value":9223372036854775807'in defs['object_address'],'fixed virtual tag translation')
 need('"value":552'in defs['so_data_base']and'"value":144'in defs['so_data_base'],'fixed complete object prefix')
 def q(a,i):need(0<=i<=len(a)-8,'whole word in snapshot');return struct.unpack_from('<Q',a,i)[0]
 def address(a,node):
  virtual=q(a,4096+8*(node>>8))+672*(node&255)
  result=virtual if virtual<2**63 else 139264+144+552*q(a,139264+16)+(virtual&(2**63-1))
  need(0<=result<=len(a)-672,'complete actual descriptor');return result
 old_report=json.loads(raw['original_report'])
 for row in old_report['actual_original_nodes']:need(address(before,row['node'])==row['descriptor_offset'],'independent four original VM address observations')
 need(q(before,8)==q(after,8)==15 and before[:4096]==after[:4096],'whole unchanged state header and node population')
 rows=[];changed=[]
 for node in range(1,15):
  aa,bb=address(before,node),address(after,node);need(aa==bb,'descriptor not moved');x=struct.unpack_from('<84Q',before,aa);y=struct.unpack_from('<84Q',after,bb)
  diffs=[dict(offset=8*i,before=u,after=v)for i,(u,v)in enumerate(zip(x,y))if u!=v]
  rows.append(dict(node=node,address=aa,before_words=list(x),after_words=list(y),changes=diffs))
  if diffs:changed.append(node)
  need(all(x[i//8]==y[i//8]for i in(0,8,24,32,40,48,56,64,88,96,104,112,192,200,216,224,232,240,304,320,360,384,392,400,408,576,600,640,648,656,664)),'all shape/type/gradient/identity/view fields unchanged')
 need(changed==[3,7,8,9,10],'exact changed descriptors')
 for row in rows:
  n=row['node']
  expected=[]if n not in changed else [dict(offset=208,before=1,after=2),dict(offset=312,before=1 if n==3 else 0,after=2 if n==3 else 1)]
  need(row['changes']==expected,'exact retained-reference deltas')
 full=[dict(offset=i,before=q(before,i),after=q(after,i))for i in range(0,len(before)-7,8)if before[i:i+8]!=after[i:i+8]]
 need(sum(a!=b for a,b in zip(before,after))==19 and len(full)==19,'complete 19-byte and 19-word difference population')
 metadata=[]
 # Every descriptor geometry body and payload extent remains byte-identical except the enumerated words.
 report=dict(schema='heptatorch.lowp-rebind.complete-owner-difference.v1',status='PASS_COMPLETE_LAWFUL_OWNER_DIFFERENCE_READ',native_VM_Torch_executed=False,input_owner_modified=False,original_VM_address_anchors=len(old_report['actual_original_nodes']),inputs=inputs,physical_before_after_equal=watched,before=pin(before),after=pin(after),public53_input_exactly_equals_bind_output=True,complete_descriptor_rows=rows,complete_changed_words=full,unchanged_state_header_bytes=4096,changed_byte_count=19,node6_whole_descriptor_unchanged=True,all_requires_grad_and_view_flags_unchanged=True,all_dtype_shape_metadata_identity_storage_version_fields_unchanged=True,new_reference_counts={str(n):next(x['changes']for x in rows if x['node']==n)for n in changed},complete_source_context=context,limitations=['Pure address translation derived from exact complete HIA bodies and independently cross-checked against four actual original VM address observations.','No new VM or native execution.','Successful bind is an inner original-VM observation; the additional public53 was inserted before client step72 and failed. It is not the completed native cohort.','No shared gradient auditor acceptance is inferred or changed.'])
 for k,row in inputs.items():p=Path(row['path']);need(physical(p)==watched[k]and p.read_bytes()==raw[k],'complete input readback '+k)
 need((S/'OWNER_DIFFERENCE_INPUTS.json').read_bytes()==table,'fixed input table unchanged');report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456));need(report['CPU_seconds']<=10 and report['wall_seconds']<15,'original pure-read bounds')
 out=S/'owner-difference-v1';out.mkdir(exist_ok=False);b=enc(report)
 with(out/'REPORT.json').open('xb')as f:f.write(b)
 need((out/'REPORT.json').read_bytes()==b,'whole report readback');signal.alarm(0);print(json.dumps(dict(status=report['status'],report=pin(b),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds']),sort_keys=True))
if __name__=='__main__':main()
