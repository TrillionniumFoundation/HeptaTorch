"""Connect bounded component views to existing no-AD consumers."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import generate_v2 as prior
from generate_v2 import pin,enc
from generate import replace,prefix
RUNTIME=prior.RUNTIME
PLACEMENT=prior.PLACEMENT
def generate(runtime,helper_bodies=None):
 old,ch,ad,rep=prior.generate(runtime,helper_bodies);updates=[]
 name='complex_component_pair_v1';b=ad[name].encode()
 source=b'  branch x126 next(classify_s,classify_p,classify_offset) zero_field(classify_s,classify_p,classify_offset)\n'
 replacement=b'''  axis176:u64 = const() {"value":176}
  axis184:u64 = const() {"value":184}
  is_axis176:bool = compare.eq(classify_offset,axis176)
  is_axis184:bool = compare.eq(classify_offset,axis184)
  is_axis:bool = bool.or(is_axis176,is_axis184)
  branch is_axis axis_field(classify_s,classify_p,classify_offset) ordinary_field(classify_s,classify_p,classify_offset,x126)
block ordinary_field(ofs:mutbuf,ofp:u64,ofi:u64,allowed:bool)
  branch allowed next(ofs,ofp,ofi) zero_field(ofs,ofp,ofi)
block axis_field(afs:mutbuf,afp:u64,afi:u64)
  axis_address:u64 = int.add.wrap(afp,afi)
  axis_value:u64 = call(afs,axis_address) {"function":"getw"}
  axis_four:u64 = const() {"value":4}
  bounded_axis:bool = compare.lt(axis_value,axis_four)
  branch bounded_axis next(afs,afp,afi) no()
'''
 out=replace(b,source,replacement);ad[name]=out.decode();rep['added'][name]=pin(out);updates.append({'function':name,'before':pin(b),'after':pin(out),'reason':'No-AD transpose stores normalized axes in descriptor 176/184; each remains <4.'})
 name='rankn_views_admit';b=old[name]
 head=b'fn rankn_views_admit(cpas:mutbuf,cpan:u64) -> (u64) effects(read,write,trap) entry(component_node_range)'
 blocks=b'''block component_node_range(cpas:mutbuf,cpan:u64)
  cpa_zero:u64 = const() {"value":0}
  cpa_eight:u64 = const() {"value":8}
  cpa_limit:u64 = call(cpas,cpa_eight) {"function":"getw"}
  cpa_positive:bool = compare.gt(cpan,cpa_zero)
  cpa_bounded:bool = compare.lt(cpan,cpa_limit)
  cpa_range:bool = bool.and(cpa_positive,cpa_bounded)
  branch cpa_range component_tag(cpas,cpan) complex_view_start(cpas,cpan)
block component_tag(cpts:mutbuf,cptn:u64)
  cpt_pointer:u64 = call(cpts,cptn) {"function":"dptr"}
  cpt_offset:u64 = const() {"value":664}
  cpt_address:u64 = int.add.wrap(cpt_pointer,cpt_offset)
  cpt_value:u64 = call(cpts,cpt_address) {"function":"getw"}
  cpt_five:u64 = const() {"value":5}
  cpt_selected:bool = compare.eq(cpt_value,cpt_five)
  branch cpt_selected component_checked(cpts,cptn) complex_view_start(cpts,cptn)
block component_checked(cpcs:mutbuf,cpcn:u64)
  cpc_valid:u64 = call(cpcs,cpcn) {"function":"complex_component_valid_v1"}
  cpc_one:u64 = const() {"value":1}
  cpc_good:bool = compare.eq(cpc_valid,cpc_one)
  branch cpc_good yes() error7(cpcs)
'''
 out=prefix(b,head,blocks);ch[name]=out.decode();rep['changed'][name]={'before':pin(b),'after':pin(out)};updates.append({'function':name,'before':pin(b),'after':pin(out),'original_complete_blocks_unchanged':True,'selected_tag':5,'selected_full_validator':'complex_component_valid_v1'})
 name='complex_component_command_v1';b=ad[name].encode()
 source=b'  branch cmp_clean lookup(cmp_rr,cmp_ro,cmp_rs,cmp_rrec,cmp_rat,cmp_rfloor) format(cmp_ro,cmp_rs,cmp_rat,cmp_rfloor)\n'
 replacement=b'''  selector24:u64 = const() {"value":24}
  selector_at:u64 = int.add.wrap(cmp_rrec,selector24)
  selector_lane:u64 = call(cmp_rr,selector_at) {"function":"getr"}
  selector_one:u64 = const() {"value":1}
  selector_bounded:bool = compare.le(selector_lane,selector_one)
  selector_format:bool = bool.and(cmp_clean,selector_bounded)
  branch selector_format lookup(cmp_rr,cmp_ro,cmp_rs,cmp_rrec,cmp_rat,cmp_rfloor) format(cmp_ro,cmp_rs,cmp_rat,cmp_rfloor)
'''
 out=replace(b,source,replacement);ad[name]=out.decode();rep['added'][name]=pin(out);updates.append({'function':name,'before':pin(b),'after':pin(out),'reason':'The public real/imag selector is exactly0/1; reject other selectors with the frozen request-format status7 before public lookup.'})
 rep['consumer_repairs']=updates;rep['schema']='heptatorch.complex-components.delta.v3'
 return old,ch,ad,rep
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--runtime',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();old,ch,ad,rep=generate(a.runtime.read_bytes());a.output.mkdir(parents=True,exist_ok=False)
 for label,rows in [('before',{n:old[n] for n in ch}),('after',{n:b.encode() for n,b in ch.items()}),('added',{n:b.encode() for n,b in ad.items()})]:
  (a.output/label).mkdir()
  for n,b in rows.items():
   with (a.output/label/(n+'.hepta')).open('xb')as f:assert f.write(b)==len(b)
 (a.output/'helper-derivation.json').write_bytes(enc(rep));print(json.dumps(rep,sort_keys=True))
if __name__=='__main__':main()
