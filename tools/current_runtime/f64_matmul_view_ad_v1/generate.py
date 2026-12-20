"""Connect admitted tracked F64 views to native matmul input and reverse traversal."""
from pathlib import Path
import argparse,hashlib,json,re

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,value):
 raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as output:output.write(raw)
 assert path.read_bytes()==raw
def once(raw,old,new):
 assert raw.count(old)==1
 result=raw.replace(old,new,1);assert result.count(new)==1 and result.replace(new,old,1)==raw
 return result
def prepend(body,name,args,branch):
 old=('block start('+args+')\n').encode()
 names='mv_s:mutbuf,mv_node:u64'+(',mv_gradient:u64'if 'gradient'in args else'')
 new=('block start('+names+')\n'+branch+'block original_start('+args+')\n').encode()
 body=once(body,old,new)
 return once(body,('fn '+name+'('+args+')').encode(),('fn '+name+'('+names+')').encode())

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
 original=a.source.read_bytes();assert pin(original)['sha256']=='926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8'
 f={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',original,re.M|re.S)}
 changed={}
 name='f64mmad2806_leaf_base'
 changed[name]=prepend(f[name],name,'start_s:mutbuf,start_node:u64','''  mv_valid:u64 = call(mv_s,mv_node) {"function":"f64permview_valid_v1"}
  mv_one:u64 = const() {"value":1}
  mv_selected:bool = compare.eq(mv_valid,mv_one)
  branch mv_selected view_parent(mv_s,mv_node) original_start(mv_s,mv_node)
block view_parent(mvp_s:mutbuf,mvp_node:u64)
  mvp_offset:u64 = const() {"value":48}
  mvp_parent:u64 = call(mvp_s,mvp_node,mvp_offset) {"function":"cumprodad3845_field"}
  ret(mvp_parent)
''')
 name='trainingf64_input_layout_step'
 changed[name]=prepend(f[name],name,'start_s:mutbuf,start_node:u64,start_gradient:u64','''  mv_valid:u64 = call(mv_s,mv_node) {"function":"f64permview_valid_v1"}
  mv_one:u64 = const() {"value":1}
  mv_selected:bool = compare.eq(mv_valid,mv_one)
  branch mv_selected view_gradient(mv_s,mv_node,mv_gradient) original_start(mv_s,mv_node,mv_gradient)
block view_gradient(mvg_s:mutbuf,mvg_node:u64,mvg_gradient:u64)
  mvg_parent_gradient:u64 = call(mvg_s,mvg_node,mvg_gradient) {"function":"f64permview_gradient_v1"}
  ret(mvg_parent_gradient)
''')
 name='f64mmunary2845_input_check'
 old=b'  branch v14 saved(live_s,live_p,live_operation) freed(live_s)\n'
 new=b'''  branch v14 view_kind(live_s,live_p,live_operation) freed(live_s)
block view_kind(mvk_s:mutbuf,mvk_p:u64,mvk_operation:u64)
  mvk_tag:u64 = const() {"value":44}
  mvk_selected:bool = compare.eq(mvk_operation,mvk_tag)
  branch mvk_selected parent(mvk_s,mvk_p) saved(mvk_s,mvk_p,mvk_operation)
'''
 changed[name]=once(f[name],old,new)
 old=b'  branch v3 kind(loop_s,loop_node) clone(loop_s,loop_node)\n'
 new=b'''  branch v3 kind(loop_s,loop_node) admitted_view(loop_s,loop_node)
block admitted_view(mva_s:mutbuf,mva_node:u64)
  mva_valid:u64 = call(mva_s,mva_node) {"function":"f64permview_valid_v1"}
  mva_one:u64 = const() {"value":1}
  mva_selected:bool = compare.eq(mva_valid,mva_one)
  branch mva_selected kind(mva_s,mva_node) clone(mva_s,mva_node)
'''
 changed[name]=once(changed[name],old,new)
 a.output.mkdir(parents=True,exist_ok=False);edits=[]
 for name,body in changed.items():
  old_path='inverses/'+name+'.old.hepta';new_path='inverses/'+name+'.new.hepta'
  write(a.output/old_path,f[name]);write(a.output/new_path,body)
  edits.append(dict(function=name,original_file=old_path,replacement_file=new_path,original=pin(f[name]),replacement=pin(body)))
 write(a.output/'source-change.json',dict(schema='heptatorch.f64-native-matmul-view.delta.v1',previous=pin(original),edits=edits,new_functions=[],numerical_qualification=False))
 print(json.dumps(dict(status='GENERATED_SOURCE_ONLY',changed_functions=len(changed),new_functions=0),sort_keys=True))

if __name__=='__main__':main()
