"""Extend F64 add/multiply differentiation through admitted permutation views."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,raw):
    if not isinstance(raw,bytes):raw=(json.dumps(raw,indent=2,sort_keys=True)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    assert path.read_bytes()==raw
def once(raw,old,new):
    assert raw.count(old)==1,old[:120]
    result=raw.replace(old,new,1);assert result.replace(new,old,1)==raw;return result

OPERAND=b'''fn f64permview_operand_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  leaf:u64 = call(s,node) {"function":"f64inplacead_leaf_valid"}
  one:u64 = const() {"value":1}
  valid:bool = compare.eq(leaf,one)
  branch valid yes() view(s,node)
block view(vs:mutbuf,vn:u64)
  result:u64 = call(vs,vn) {"function":"f64permview_valid_v1"}
  ret(result)
block yes()
  result_one:u64 = const() {"value":1}
  ret(result_one)
end
'''

ACCUMULATE=b'''fn f64permview_accumulate_v1(s:mutbuf,node:u64,gradient:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64,gradient:u64)
  mapped:u64 = call(s,node,gradient) {"function":"f64permview_gradient_v1"}
  zero:u64 = const() {"value":0}
  made:bool = compare.ne(mapped,zero)
  branch made retained(s,node,gradient,mapped) no()
block retained(rs:mutbuf,rn:u64,rg:u64,rm:u64)
  retained_result:u64 = call(rs,rn,rg) {"function":"f64binaryad_retain"}
  one:u64 = const() {"value":1}
  retained_ok:bool = compare.eq(retained_result,one)
  branch retained_ok layout(rs,rn,rm) no()
block layout(ls:mutbuf,ln:u64,lm:u64)
  parent_field:u64 = const() {"value":48}
  parent:u64 = call(ls,ln,parent_field) {"function":"cumprodad3845_field"}
  laid_out:u64 = call(ls,parent,lm) {"function":"f64inplacead_gradient_layout"}
  empty:u64 = const() {"value":0}
  layout_ok:bool = compare.ne(laid_out,empty)
  branch layout_ok accumulate(ls,parent,laid_out) no()
block accumulate(as:mutbuf,an:u64,ag:u64)
  result:u64 = call(as,an,ag) {"function":"f64savedfix_accumulate_body"}
  ret(result)
block no()
  absent:u64 = const() {"value":0}
  ret(absent)
end
'''

def route(body,name):
    old=b'block start(start_s:mutbuf,start_leaf:u64,start_gradient:u64)\n'
    new=b'''block start(ps:mutbuf,pn:u64,pg:u64)
  view:u64 = call(ps,pn) {"function":"f64permview_valid_v1"}
  one:u64 = const() {"value":1}
  selected:bool = compare.eq(view,one)
  branch selected view_route(ps,pn,pg) original_start(ps,pn,pg)
block view_route(vs:mutbuf,vn:u64,vg:u64)
  result:u64 = call(vs,vn,vg) {"function":"f64permview_accumulate_v1"}
  ret(result)
block original_start(start_s:mutbuf,start_leaf:u64,start_gradient:u64)
'''
    body=once(body,old,new)
    return once(body,('fn '+name+'(start_s:mutbuf,start_leaf:u64,start_gradient:u64)').encode(),('fn '+name+'(ps:mutbuf,pn:u64,pg:u64)').encode())

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--source',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    original=a.source.read_bytes()
    assert pin(original)['sha256']=='fc0a7e47e1656a4f46dda6a44b3fa5989027cb9d9503655bcafa5aa5b4e950b5'
    f={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',original,re.M|re.S)}
    changes={}
    for name in ('binary','f64binaryad_node_valid'):
        body=f[name];old=b'{"function":"f64inplacead_leaf_valid"}';new=b'{"function":"f64permview_operand_v1"}'
        assert body.count(old)==2
        replacement=body.replace(old,new);assert replacement.replace(new,old)==body
        changes[name]=replacement
    for name in ('f64binaryad_add_leaf','f64binaryad_computed_leaf'):changes[name]=route(f[name],name)
    helpers={'f64permview_operand_v1':OPERAND,'f64permview_accumulate_v1':ACCUMULATE}
    a.output.mkdir(parents=True,exist_ok=False);edits=[];added=[]
    for name,body in changes.items():
        old_path='inverses/'+name+'.old.hepta';new_path='inverses/'+name+'.new.hepta'
        write(a.output/old_path,f[name]);write(a.output/new_path,body)
        edits.append(dict(function=name,original_file=old_path,replacement_file=new_path,original=pin(f[name]),replacement=pin(body)))
    for name,body in helpers.items():
        assert name not in f;path='helpers/'+name+'.hepta';write(a.output/path,body)
        added.append(dict(function=name,path=path,identity=pin(body),unit=3 if name.endswith('operand_v1')else 18))
    write(a.output/'source-change.json',dict(schema='heptatorch.f64-native-binary-permutation.delta.v1',previous=pin(original),edits=edits,new_functions=added,numerical_qualification=False))
    print(json.dumps(dict(status='GENERATED_SOURCE_ONLY',edits=len(edits),new_functions=len(added))))

if __name__=='__main__':main()
