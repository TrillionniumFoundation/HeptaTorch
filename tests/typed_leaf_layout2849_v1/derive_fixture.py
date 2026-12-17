#!/usr/bin/env python3
"""Derive the new layout population while preserving the complete original Owner observer."""
import argparse,ast,hashlib,json,re
from pathlib import Path

BASIS_SHA='c7df168c0b22b84ead1bca69c2a49ebfdfd2994a838ca32d190c8d73ca496c57'
CASES_SHA='3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022'
GENERATORS='''def cases():
    raw=(HERE/"source/derived-cases.json").read_bytes()
    need(pin(raw)["sha256"]=="3d7cb0fbc788f626347606886bbfa42c68e95611768099023aaa49a3c3805022",
         "entire published six layout expectations")
    basis=json.loads(raw)["cases"];rows=[]
    need(len(basis)==6,"four nonempty and two empty original geometries")
    for dtype in (5,6):
        for original in basis:
            for route in ("identity","direct_view"):
                view_shape=original["shape"] if route=="identity" else original["view_shape"]
                view_strides=original["strides"] if route=="identity" else original["view_strides"]
                offset=original["offset"] if route=="identity" else original["view_offset"]
                rows.append(dict(id=f"d{dtype}-{original['name']}-{route}",dtype=dtype,
                    rank=len(original["shape"]),shape=original["shape"],base_strides=original["strides"],
                    leaf_offset=original["offset"],leaf_storage_elements=original["source_storage_minimum_elements"],
                    view_shape=view_shape,view_strides=view_strides,offset=offset,
                    expected_gradient_strides=original["expected_grad_strides"],
                    route=route,layout_name=original["name"],depth=2,hidden=False,clear=True,
                    seed_layout="holes"))
    need(len(rows)==24 and len({r["id"]for r in rows})==24,"six geometries times two dtypes times two actual graph routes")
    return rows

def encode(case,value):
    if case["dtype"]==5:return struct.unpack("<H",struct.pack("<e",value))[0]
    return struct.unpack("<I",struct.pack("<f",value))[0]>>16

def leaf_geometry(case):
    physical=[0x3555]*case["leaf_storage_elements"];seen=set()
    for i,coordinates in enumerate(itertools.product(*(range(n)for n in case["shape"]))):
        at=case["leaf_offset"]+sum(x*s for x,s in zip(coordinates,case["base_strides"]))
        need(0<=at<len(physical) and at not in seen,"complete injective input leaf addresses")
        physical[at]=encode(case,[1,-2,3.5,0.25][i%4]);seen.add(at)
    need(len(seen)==math.prod(case["shape"]),"all logical leaf elements placed exactly once")
    return dict(shape=case["shape"],strides=case["base_strides"],offset=case["leaf_offset"],
        physical_words=physical,physical_hex=struct.pack("<"+"H"*len(physical),*physical).hex())

def seed_words(case,step):
    count=math.prod(case["view_shape"])
    values=[i+1 if step==0 else ((i+1)/4)*(-1 if i%2 else 1) if step==1
            else (i+1)/8 for i in range(count)]
    return [encode(case,x)for x in values]

def seed_geometry(case,step):
    strides=[];stride=1
    for size in reversed(case["view_shape"]):strides.insert(0,2*stride);stride*=max(size,1)
    count=math.prod(case["view_shape"]);offset=1 if count else 0
    if count:
        span=offset+sum((n-1)*s for n,s in zip(case["view_shape"],strides))
        physical=[0x3555]*(span+4)
    else:physical=[]
    seen=set()
    for coordinates,word in zip(itertools.product(*(range(n)for n in case["view_shape"])),seed_words(case,step)):
        at=offset+sum(i*s for i,s in zip(coordinates,strides))
        need(at not in seen and 0<=at<len(physical),"complete injective physical seed addresses")
        seen.add(at);physical[at]=word
    need(len(seen)==count,"all logical seed words placed exactly once")
    return dict(shape=case["view_shape"],strides=strides,offset=offset,physical_words=physical,
        physical_hex=struct.pack("<"+"H"*len(physical),*physical).hex())

'''

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(x,m):
    if not x:raise ValueError(m)

def derive(original):
    need(pin(original)['sha256']==BASIS_SHA,'entire fixed expanded96 observer')
    text=original.decode();edits=[]
    def change(a,b,n=1):
        nonlocal text
        need(a!=b and text.count(a)==n,('exact original selector',a,text.count(a),n))
        text=text.replace(a,b);edits.append((a,b,n))
    start=text.index('def geometry(');end=text.index('def raw_geometry(')
    change(text[start:end],GENERATORS)
    change('Finite fresh-Torch and native observations for scalar and inline direct views.',
           'Fresh pinned-Torch and complete native observations for six typed leaf layouts.')
    change('    def value(tensor):\n        return None if tensor is None else dict(hex=raw(tensor),version=int(tensor._version))\n',
           '    def value(tensor):\n        return None if tensor is None else dict(hex=raw(tensor),version=int(tensor._version))\n'
           '    def layout(tensor):\n        return dict(shape=list(tensor.shape),strides=list(tensor.stride()),\n'
           '            physical_offset=tensor.storage_offset(),full_storage_hex=bytes(tensor.untyped_storage()).hex())\n')
    change('        leaf=torch.tensor([[1,-2,3.5,0.25][i%4] for i in range(count)],dtype=dtype).reshape(case["shape"]).clone().requires_grad_()\n'
           '        view=torch.as_strided(leaf,case["view_shape"],case["view_strides"],case["offset"])\n',
           '        leaf_spec=leaf_geometry(case)\n'
           '        backing=torch.tensor(leaf_spec["physical_words"],dtype=torch.uint16).view(dtype)\n'
           '        leaf=torch.as_strided(backing,case["shape"],case["base_strides"],case["leaf_offset"]).detach().requires_grad_()\n'
           '        need(leaf.is_leaf and list(leaf.stride())==case["base_strides"] and leaf.storage_offset()==case["leaf_offset"],\n'
           '             "actual detached strided leaf and complete offset")\n'
           '        view=leaf if case["route"]=="identity" else torch.as_strided(leaf,case["view_shape"],case["view_strides"],case["offset"])\n')
    change('                 view=raw(view),clones=[raw(x) for x in clones],steps=[],seed_specs=seed_specs)',
           '                 view=raw(view),clones=[raw(x) for x in clones],steps=[],seed_specs=seed_specs,leaf_spec=leaf_spec)')
    change('                      held=[value(x) for x in held])',
           '                      held=[value(x) for x in held],leaf_layout=layout(leaf.grad))\n'
           '            need(step["leaf_layout"]["shape"]==case["shape"] and step["leaf_layout"]["strides"]==case["expected_gradient_strides"]\n'
           '                 and step["leaf_layout"]["physical_offset"]==0\n'
           '                 and len(bytes.fromhex(step["leaf_layout"]["full_storage_hex"]))==2*count,\n'
           '                 "actual Torch leaf gradient layout and exact fresh storage extent")')
    change('        row["held_final"]=[value(x) for x in held]\n        rows.append(row)',
           '        row["held_final"]=[value(x) for x in held]\n'
           '        need(bytes(backing.untyped_storage()).hex()==leaf_spec["physical_hex"],"all original physical leaf bytes including holes unchanged")\n'
           '        rows.append(row)')
    change('PASS_FRESH_PINNED_LOADED_TORCH_ZERO_POSITIVE_OVERLAP96_REFERENCE',
           'PASS_FRESH_PINNED_LOADED_TORCH_TYPED_LEAF_LAYOUT24_REFERENCE',2)
    change('source=pin(Path(__file__).read_bytes()),rows=rows,cases=96,backward_calls=288,',
           'source=pin(Path(__file__).read_bytes()),rows=rows,cases=24,layout_dtype_pairs=12,backward_calls=72,')
    change('            leaf=create(case["shape"],case["base_strides"],expected["leaf"],"leaf")',
           '            leaf_spec=expected["leaf_spec"]\n'
           '            need(leaf_spec==leaf_geometry(case),"entire fixed physical leaf geometry")\n'
           '            leaf=create(case["shape"],case["base_strides"],leaf_spec["physical_hex"],"leaf",case["leaf_offset"])\n'
           '            original_leaf=read_value(leaf)\n'
           '            need(original_leaf["hex"]==expected["leaf"] and original_leaf["shape"]==case["shape"]\n'
           '                 and original_leaf["strides"]==case["base_strides"] and original_leaf["physical_offset"]==case["leaf_offset"]\n'
           '                 and original_leaf["full_storage_hex"]==leaf_spec["physical_hex"],"all initial physical leaf bytes and layout")')
    change('            geo=raw_geometry(case["dtype"],case["view_shape"],case["view_strides"],\n'
           '                             case["offset"],math.prod(case["shape"]))\n'
           '            view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),"direct-view")["value"]\n'
           '            need(read_value(view)["hex"]==expected["view"],"actual direct-view values")\n'
           '            current=view\n',
           '            if case["route"]=="identity":\n'
           '                view=None;current=leaf\n'
           '                need(read_value(current)["hex"]==expected["view"],"actual identity clone input values")\n'
           '            else:\n'
           '                geo=raw_geometry(case["dtype"],case["view_shape"],case["view_strides"],\n'
           '                                 case["offset"],case["leaf_storage_elements"])\n'
           '                view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),"direct-view")["value"]\n'
           '                need(read_value(view)["hex"]==expected["view"],"actual direct-view values")\n'
           '                current=view\n')
    change('                    observed.append(actual)\n                held_values=',
           '                    observed.append(actual)\n'
           '                need({k:observed[0][k] for k in ("shape","strides","physical_offset","full_storage_hex")}==step["leaf_layout"],\n'
           '                     ("complete actual leaf gradient physical layout",case["id"],i,step["leaf_layout"],observed[0]))\n'
           '                held_values=')
    change('            for i,token in enumerate(reversed(held)):\n',
           '            final_leaf=read_value(leaf)\n'
           '            need(all(final_leaf[k]==original_leaf[k]for k in ("hex","shape","strides","physical_offset","full_storage_hex")),\n'
           '                 "all leaf bytes including holes and original layout survive all backwards")\n'
           '            for i,token in enumerate(reversed(held)):\n')
    change('            if not case["hidden"]:call((211,1,4,view,0,0,0,0),"release-view")',
           '            if view is not None and not case["hidden"]:call((211,1,4,view,0,0,0,0),"release-view")')
    change('PASS_FINITE_ZERO_POSITIVE_OVERLAP96_NATIVE_STRESS','PASS_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE')
    change('FAIL_FINITE_ZERO_POSITIVE_OVERLAP96_NATIVE_STRESS','FAIL_TYPED_LEAF_LAYOUT24_NATIVE_LIFECYCLE')
    change('len(results)==96','len(results)==24',2)
    change('cases=len(results),planned_cases=96,','cases=len(results),planned_cases=24,layout_dtype_pairs=12,')
    inverse=text
    for a,b,n in reversed(edits):
        need(inverse.count(b)==n,('unique whole-source inverse selector',b,inverse.count(b),n));inverse=inverse.replace(b,a)
    need(inverse.encode()==original,'complete original96 observer byte inverse')
    ast.parse(text)
    proof=dict(status='PASS_COMPLETE_ORIGINAL_OBSERVER_SOURCE_INVERSE_ONLY',basis=pin(original),derived=pin(text.encode()),
        complete_original_source_inverse=True,substitutions=[dict(before=a,after=b,count=n)for a,b,n in edits],
        original_full_wire_Owner_Version_held_cleanup_assertions_preserved=True,
        added_leaf_physical_layout_and_storage_assertions=True,native_executed=False,Torch_executed=False)
    return text.encode(),proof

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for x in ['basis','cases','original-source-root','output']:p.add_argument('--'+x,type=Path,required=True)
    a=p.parse_args();raw=a.basis.read_bytes();derived,proof=derive(raw)
    cases=a.cases.read_bytes();need(pin(cases)['sha256']==CASES_SHA,'whole original mathematical cases')
    a.output.mkdir(parents=True,exist_ok=False);(a.output/'source').mkdir()
    (a.output/'leaf-layout24.py').write_bytes(derived)
    (a.output/'source/derived-cases.json').write_bytes(cases)
    files={}
    for name in ['protocol.py','owner_client.py','owner_memory.py','reference_identity.py']:
        data=(a.original_source_root/name).read_bytes();(a.output/'source'/name).write_bytes(data);files[name]=pin(data)
    proof['original_support_files']=files
    (a.output/'source-admission.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    need(a.basis.read_bytes()==raw and a.cases.read_bytes()==cases,'whole original inputs unchanged')
    print(json.dumps({k:proof[k]for k in ['status','basis','derived']}))
if __name__=='__main__':main()
