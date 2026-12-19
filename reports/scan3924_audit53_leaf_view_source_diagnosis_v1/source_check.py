#!/usr/bin/env python3
"""Read complete frozen bodies and correlate the exact retained audit failures."""
import argparse,hashlib,json,math
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 lock=json.loads((a.source/'source-lock.json').read_bytes());data={}
 for n,v in lock['files'].items():
  q=a.source/n;need(q.is_file()and not q.is_symlink(),'input file')
  b=q.read_bytes();need(pin(b)==v,'complete body pin '+n);data[n]=b.decode()
 audit=data['originals/f64_dtype_audit.hepta'];selected=data['originals/f64leafviewad_selected_v1.hepta'];geometry=data['originals/f64ad_geometry.hepta']
 need('branch leaf_ok view_state(leaf_s,leaf_index,leaf_node) invalid()'in audit,'prior success still enters view audit')
 need('invalid_root8:bool = compare.gt(root8,one8)'in audit and 'invalid_view8:bool = compare.ne(view8,root8)'in audit,'complete flags comparison')
 need('branch invalid_state8 genuine_leaf_view(s8,index8) next(s8,index8)'in audit and '"function":"f64leafviewad_requires_v1"'in audit,'actual old tail callee')
 need('"function":"f64leafviewad_selected_v1"'in data['originals/f64leafviewad_requires_v1.hepta'],'requires helper selected')
 need('original_bound:u64 = const() {"value":256}'in selected and 'bounded:bool = compare.le(numel,original_bound)'in selected and 'selected_result:u64 = select(bounded,success,failure)'in selected,'unconditional selected capacity bound')
 need('"function":"f64leafview_valid_v1"'in selected and '"function":"f64leafview_plain_state_v1"'in data['originals/f64leafview_valid_v1.hepta']and '"function":"f64ad_geometry"'in data['originals/f64leafview_plain_state_v1.hepta'],'complete legacy geometry chain')
 need('v10:bool = compare.le(v5,v9)'in geometry and 'v9:u64 = const() {"value":4}'in geometry and 'v33:bool = bool.and(v10,v12)'in geometry and 'v40:u64 = select(v37,v38,v39)'in geometry,'rank four conjunction bound')
 current=json.loads(data['current/functions.json']);derivation=json.loads(data['current/derivation.json'])
 need(len(current)==78 and len(derivation['hooks'])==17 and len(derivation['forks'])==40,'actual3924 current census')
 for n in ('f64_dtype_audit','f64leafviewad_requires_v1','f64leafviewad_selected_v1','f64leafview_valid_v1','f64leafview_plain_state_v1','f64ad_geometry'):
  need(n not in current and n not in derivation['hooks'],'legacy chain not replaced')
 need('"function":"scanad3845_view_state"'in current['ranknmmad3128_audit_f64'],'new earlier validator does not replace later gate')
 base=json.loads(data['frozen-cases.json'])['cases'];need(len(base)==240 and all(c['index']==i for i,c in enumerate(base)),'complete frozen240')
 failures=json.loads(data['actual-failures.json']);expected=[204,205,206,207,216,217,218,219,444,445,446,447,456,457,458,459]
 need([f['index']for f in failures]==expected,'all sixteen actual failure rows')
 rows=[]
 for f in failures:
  c=base[f['index']%240];shape=c['input']['shape'];numel=math.prod(shape);rank=len(shape)
  need(c['dtype']==4 and c['input']['is_view']and c['kind']=='normal','real tracked F64 leaf-view case')
  need(rank>4 or numel>256,'forced original rejection independent of remaining conjuncts')
  need(f['error']['record']['opcodes']==[53]and f['error']['record']['decoded_refusal']['status']==9 and f['cleanup_audit_error']is None,'original audit53 refusal and successful cleanup')
  rows.append(dict(index=f['index'],operation=('cumprod','cumsum')[f['index']//240],shape=shape,numel=numel,old_rank_bound=4,old_numel_bound=256,forced_original_helper_result=0,old_audit_result=9))
 result=dict(schema='scan3924-audit53-source-diagnosis.v1',status='PASS_SOURCE_DIAGNOSIS',findings=rows,complete_input_pins=lock['files'],runtime_trace_claimed=False,native_executed=False,process_memory_read=False,reference_reexecuted=False,qualification_granted=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
 with a.output.open('xb')as out:out.write(raw)
 print(json.dumps(dict(status=result['status'],failures=len(rows),report=pin(raw)),sort_keys=True))
if __name__=='__main__':main()
