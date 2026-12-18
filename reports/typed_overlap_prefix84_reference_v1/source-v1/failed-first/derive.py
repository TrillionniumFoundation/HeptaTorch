#!/usr/bin/env python3
"""Exact fixed216 source derivative for84 absolute-offset-zero reference cases."""
import argparse,ast,hashlib,itertools,json,math,stat,textwrap
from pathlib import Path
BASE_BYTES=15543
BASE_SHA='4aab94e5ff635d6ce7ccc4967fb5889b0fc7c6701ffd490c7fe2d082aa76874f'
EXTRA={'label':'rank6_visible_vector_boundary','shape':[2]*6,'stride':[1,1,2,4,8,16],'offset':1}
VIEWS="""def view_population(layout,extent):
 return [
  dict(label='offset0_full_common_span_1d',shape=[extent+1],stride=[1],offset=0),
  dict(label='offset0_broadcast_missing_leaf_tail',shape=[2,extent,1],stride=[0,1,1],offset=0)]
"""
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 need(p.is_file()and not p.is_symlink(),'regular fixed parent');a=p.stat();b=p.read_bytes();z=p.stat()
 fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
 need(all(getattr(a,n)==getattr(z,n)for n in fields),'whole fixed parent stable')
 return b,{n:getattr(a,n)for n in fields}
def one_fn(source,name):
 nodes=[n for n in ast.walk(ast.parse(source))if isinstance(n,ast.FunctionDef)and n.name==name]
 need(len(nodes)==1,'one complete function '+name);n=nodes[0];lines=source.splitlines(keepends=True)
 return n,textwrap.dedent(''.join(lines[n.lineno-1:n.end_lineno]))
def layout_assignment(text):
 tree=ast.parse(text)
 rows=[n for n in ast.walk(tree)if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='layouts'for t in n.targets)]
 need(len(rows)==1,'one original full leaf assignment');n=rows[0]
 need(n.lineno==n.end_lineno,'fixed one-line complete layout literal')
 return ast.literal_eval(n.value),text.splitlines(keepends=True)[n.lineno-1]
def derive(base):
 need(pin(base)==dict(bytes=BASE_BYTES,sha256=BASE_SHA),'complete actual216 parent')
 text=base.decode();edits=[]
 def edit(before,after):
  nonlocal text
  need(text.count(before)==1,'one exact source replacement '+before[:70])
  at=text.index(before);text=text[:at]+after+text[at+len(before):];edits.append(dict(offset=at,before=before,after=after))
 edit('Independent fixed-Torch overlapping leaf views: altered rank, span, offset and empty views.','Independent fixed-Torch overlapping leaf views at absolute offset zero with a visible vector boundary.')
 edit('OUT=Path("/tmp/heptatorch-typed-overlap-viewbounds216-reference-c10d-v1")','OUT=Path("/tmp/heptatorch-typed-overlap-prefix84-reference-c10d-v1")')
 edit(one_fn(text,'view_population')[1],VIEWS)
 edit('heptatorch.reference-only.typed-overlap-viewbounds216.v1','heptatorch.reference-only.typed-overlap-prefix84.v1')
 edit('original_overlap108_executed=False,original_overlap108_replaced=False,candidate2954_qualified=False,','original_overlap108_executed=False,original_overlap108_replaced=False,candidate2954_qualified=False,\n  original_viewbounds216_executed=False,original_viewbounds216_replaced=False,candidate2960_qualified=False,')
 original_layouts,line=layout_assignment(text);need(len(original_layouts)==6,'all six original leaf layouts')
 edit(line,'  layouts='+repr(original_layouts+[EXTRA])+'\n')
 edit('len(report["cases"])==216','len(report["cases"])==84')
 edit('len({r["id"]for r in report["cases"]})==216','len({r["id"]for r in report["cases"]})==84')
 edit('complete distinct view-bounds diagnostic population','complete distinct offset-zero visible-prefix diagnostic population')
 edit('PASS_FIXED_TORCH_TYPED_OVERLAP_VIEWBOUNDS216_OBSERVATIONS_ONLY','PASS_FIXED_TORCH_TYPED_OVERLAP_PREFIX84_OBSERVATIONS_ONLY')
 edit('cases_count=216,backward_calls=648,casts_count=0','cases_count=84,backward_calls=252,casts_count=0')
 target=text.encode();inverse=text
 for e in reversed(edits):
  at=e['offset'];after=e['after'];need(inverse[at:at+len(after)]==after,'whole exact inverse position')
  inverse=inverse[:at]+e['before']+inverse[at+len(after):]
 need(inverse.encode()==base,'complete216 byte inverse')
 forward=base.decode()
 for e in edits:
  at=e['offset'];before=e['before'];need(forward[at:at+len(before)]==before,'whole exact forward position')
  forward=forward[:at]+e['after']+forward[at+len(before):]
 need(forward.encode()==target,'complete independent forward')
 ast.parse(target)
 preserved={}
 for name in ('need','sha','enc','identity','save','words','signed','verify_core','canonical','maybe_overlapping','physical_words','observe_tensor','equal_values','observe'):
  before_node,before_text=one_fn(base.decode(),name);after_node,after_text=one_fn(text,name)
  need(before_text==after_text and ast.dump(before_node,include_attributes=False)==ast.dump(after_node,include_attributes=False),'whole original function '+name)
  preserved[name]=pin(before_text.encode())
 begin='      held=[];seeds=[];seed_specs=[]\n';end="      row['inputs_unchanged']=True;report['cases'].append(row)\n"
 def section(s):return s[s.index(begin):s.index(end)+len(end)]
 need(section(base.decode())==section(text),'all three backwards, held, clear, Version and full input observations unchanged')
 layouts,_=layout_assignment(text)
 need(layouts[:6]==original_layouts and layouts[6:]==[EXTRA],'entire requested72 leaf basis preserved plus exactlyone new leaf')
 ns={};exec(compile(ast.Module(body=[one_fn(text,'view_population')[0]],type_ignores=[]),'<pure-view-population>','exec'),ns)
 cases=[];coverage=[];first72_ids=[]
 for dtype in (5,6):
  for li,layout in enumerate(layouts):
   shape=layout['shape'];stride=layout['stride'];offset=layout['offset']
   keys=[sum(i*s for i,s in zip(c,stride))for c in itertools.product(*(range(n)for n in shape))]
   extent=max(keys)+1;capacity=offset+extent+3
   need(offset==1 and len(set(keys))<math.prod(shape)and capacity==extent+4,'real overlap and exact physical capacity')
   views=ns['view_population'](layout,extent);need(len(views)==2,'exact two offset-zero views')
   if li==6:need(extent==33 and capacity==37 and set(keys)==set(range(33)),'new witness has visible key31 within original small capacity')
   for vi,view in enumerate(views):
    addresses=[view['offset']+sum(i*s for i,s in zip(c,view['stride']))for c in itertools.product(*(range(n)for n in view['shape']))]
    need(view['offset']==0 and len(view['shape'])!=len(shape)and all(0<=x<capacity for x in addresses),'all distinct-rank absolute addresses fit unchanged storage')
    need((extent in addresses)==(vi==0),'first includes leaf tail; second deliberately omits it')
    common_start=min(offset,view['offset']);common_extent=max(offset+extent,max(addresses)+1)-common_start;vector_prefix=common_extent//32*32;base_shift=offset-common_start
    changed_keys=sorted(key for key in set(keys)if (key<vector_prefix)!=(key+base_shift<vector_prefix]))
    need(changed_keys==([31]if li==6 else []),'exact visible boundary distinction')
    coverage.append(dict(dtype=dtype,layout=layout['label'],view=view['label'],extent=extent,capacity=capacity,common_start=common_start,common_extent=common_extent,base_shift=base_shift,relative_vector_limit=max(0,vector_prefix-base_shift),visible_leaf_keys_that_distinguish_missing_shift=changed_keys,all_relative_leaf_keys=sorted(set(keys))))
    for pattern in ('positive_integers','mixed_special','signed_zero'):
     identifier='d%d-%s-%s-%s'%(dtype,layout['label'],view['label'],pattern)
     count=math.prod(view['shape']);seed_stride=[];size=1
     for n in reversed(view['shape']):seed_stride.insert(0,2*size);size*=max(n,1)
     seed_addresses=[1+sum(i*s for i,s in zip(c,seed_stride))for c in itertools.product(*(range(n)for n in view['shape']))]
     need(len(seed_addresses)==count and len(set(seed_addresses))==count,'whole original nonoverlap seed geometry')
     cases.append(dict(id=identifier,dtype=dtype,pattern=pattern,layout=layout,view_layout=view,leaf_count=len(keys),view_count=count,leaf_capacity_words=capacity,all_relative_leaf_addresses=keys,all_absolute_view_addresses=addresses,seed_strides=seed_stride,seed_capacity_words=max(seed_addresses)+4,seed_rotations=[0,5,11],backwards=3,retained_clones=2,clear_after_step=1))
     if li<6:first72_ids.append(identifier)
 need(len(cases)==84 and len({r['id']for r in cases})==84 and len(first72_ids)==len(set(first72_ids))==72,'full84 contains all original requested72 without exclusions')
 witness=next(r for r in cases if r['dtype']==6 and r['layout']['label']==EXTRA['label']and r['view_layout']['label']=='offset0_full_common_span_1d'and r['pattern']=='mixed_special')
 need(witness['all_absolute_view_addresses'][32]==32 and 31 in witness['all_relative_leaf_addresses'],'key31 at absolute32 is observed and seeded')
 # The unchanged mixed pattern begins with positive quiet NaN; rotation0/index32 selects it.
 need('0x7fc1,0xffc2,0x7f81,0xff82' in text,'original BF16 mixed-special pattern retained')
 admission=dict(schema='heptatorch.typed-overlap-prefix84.source.v1',status='PASS_COMPLETE216_SOURCE_INVERSE_AND_PREFIX84_SOURCE_POPULATION_ONLY',parent=pin(base),producer=pin(target),edits=edits,complete216_byte_inverse=True,complete_forward_equal=True,complete_unchanged_functions=preserved,whole_three_backward_observation_block=pin(section(text).encode()),cases=84,planned_backwards=252,dtypes=[5,6],leaf_layouts=7,view_layouts=2,patterns=3,all_requested72_preserved=True,requested72_ids=first72_ids,original_leaf_capacities_preserved=True,added_leaf=EXTRA,added_leaf_extent=33,added_leaf_capacity=37,Torch_executed=False,native_executed=False,HIA_executed=False,numerical_qualification_granted=False,coverage_note='The original six layouts retain the known visible-prefix coverage gap. The new seventh layout makes relative key31 visible at absolute32; under common origin0 its BF16 division is scalar, whereas omitting the shift would choose vector. The unchanged mixed-special seed at first-step logical32 is positive qNaN0x7fc1. These are source/mathematical expectations, not actual Torch results.')
 return target,admission,cases,coverage
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--basis',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 base,before=read(a.basis);target,admission,cases,coverage=derive(base)
 again,after=read(a.basis);need(again==base and after==before,'original parent physically unchanged')
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/'producer.py').write_bytes(target);(a.output/'basis-viewbounds216.py').write_bytes(base)
 for name,value in [('source-inverse.json',admission),('population.json',dict(cases=cases,coverage=coverage,numerical_execution=False)),('physical-parent.json',dict(path=str(a.basis),before=before,after=after,pin=pin(base)))]:
  (a.output/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:admission[k]for k in('status','parent','producer','cases','planned_backwards')}),flush=True)
if __name__=='__main__':main()

