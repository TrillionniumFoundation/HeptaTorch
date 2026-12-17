#!/usr/bin/env python3
"""Derive the complete original rank-N Owner observer for explicit Int64 image scope."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCES = {False:'72e526bb094879656228094e5efdb1d0ab672977ae64952be0b4b8cb6f1e6a85',
           True:'7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252'}
IMAGES = {False:'b56c95027144efab3d389a5ca70aa4b32a7b0321788c198c4c7554dddfbf2004'}
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def save(p,j): p.write_text(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n')

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--baseline',action='store_true');a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual source-producer flags')
    build_raw=(a.build/'build.json').read_bytes();build=json.loads(build_raw)
    pair_raw=(a.build.parent/'report.json').read_bytes();pair=json.loads(pair_raw)
    src=(a.build/'runtime.hepta').read_bytes();elf=(a.build/'heptatorch').read_bytes()
    count=2846 if a.baseline else 2856
    need(pin(src)['sha256']==SOURCES[a.baseline] and build['source_sha256']==SOURCES[a.baseline]
         and build['native_sha256']==pin(elf)['sha256'] and build['functions']==count
         and build['units_planned']==55 and not build['objects_reused'] and build['all_inputs_unchanged'],
         'complete frozen source, actual image and original55-unit cold report')
    if not a.baseline:need(pin(elf)['sha256']==IMAGES[False],'actual independently cold-built integer image')
    need(pair['functions']==count and pair['source']==pin(src) and pair['native_sha256']==pin(elf)['sha256']
         and pair['complete_products_identical'] and pair['complete_parent_inverse'] and pair['all_inputs_unchanged'],
         'entire actual original paired cold predicates')
    basis=(HERE/'basis/basis-rankn-probe.py').read_bytes()
    need(pin(basis)==dict(bytes=14590,sha256='f93a5051c7187ac8d2a75cdca185e1ceaaa6c0e9881b20ecb65c440e292ed286'),
         'whole original rank-N observer')
    current=basis.decode();edits=[]
    def edit(x,y):
        nonlocal current
        n=current.count(x);need(n>0 and x!=y and y not in current,('precise observer edit',x,n))
        current=current.replace(x,y);edits.append(dict(before=x,after=y,count=n))
    edit('SOURCE="24b2ecb9a21f7382ad9746a1871fca5f5e76addad85982d8f9620a7eeea762b2"', 'SOURCE="'+SOURCES[a.baseline]+'"')
    edit('IMAGE="20492b880eeb90e851c468505a79c17997ad1d6fac907ec05894f2b1e9f737fd"',
         'IMAGE="'+pin(elf)['sha256']+'"\nBASELINE='+repr(a.baseline))
    edit('Normal rank-N F32/F64 matmul with original true AsStrided inputs on exact2792.',
         'Normal Int64 rank1-to-64 matmul, original complete Owner checks, explicit '+('2846 refusal baseline.' if a.baseline else '2856 candidate.'))
    edit('def raw_values(spec):\n    return struct.pack("<"+("d" if spec["dtype"]==4 else "f")*len(spec["values"]),*spec["values"])',
         'def raw_values(spec):\n    dtype=spec["dtype"];values=spec["values"]\n    if dtype in (1,2,3):\n        return struct.pack("<"+{1:"B",2:"q",3:"Q"}[dtype]*len(values),*values)\n    return G.module("literal_encoding").encode(dtype,values)')
    edit('width={0:4,4:8}[dtype]','width={0:4,1:1,2:8,3:8,4:8,5:2,6:2}[dtype]')
    edit('if spec["requires"]:', 'if spec["requires"] or spec["dtype"]==3:')
    edit('if prior[0]<=4 and prior[4]:', 'if prior[0]<=4 and (prior[4] or prior[72]==3):')
    edit('if node[0]<=4 and node[4]:self.one((41,token))', 'if node[0]<=4 and (node[4] or node[72]==3):self.one((41,token))')
    edit('need(status==spec["error"],"actual native matmul status matches exact declared domain")',
         'need(status==(7 if BASELINE else spec["error"]),"actual native matmul status matches exact declared image domain")')
    edit('build["functions"]==2792 and build["units_planned"]==54',
         'build["functions"]=='+str(count)+' and build["units_planned"]==55')
    edit('len(plan["cases"])==52 and plan["success_cases"]==36 and plan["refusal_cases"]==16',
         'len(plan["cases"])==94 and plan["success_cases"]==80 and plan["refusal_cases"]==14')
    edit('whole fixed literal52 plan','whole fixed literal94 Int64 plan')
    edit('schema="heptatorch.rankn-matmul52.true-asstrided-actual-native-owner.v3"',
         'schema="heptatorch.int64-matmul94.actual-native-owner.v1"')
    edit('PASS_ALL52_NORMAL_RANKN_CASES_AND_COMPLETE_OWNER','PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER')
    edit('cases=52,rows=rows','cases=94,baseline=BASELINE,rows=rows')
    edit('expected_supported_forward_cases=36,shape_dtype_refusals=10,unsupported_gradient_refusals=2,native_resource_refusals=4',
         'expected_supported_forward_cases=(0 if BASELINE else 80),shape_dtype_refusals=12,unsupported_gradient_refusals=0,native_resource_refusals=2')
    helper=(HERE/"uint64-factory-control-v5.py").read_bytes()
    need(pin(helper)=={'bytes': 2957, 'sha256': 'fe96a5ff25fd58b3f0764a3240a15cad776c92f90e75bdff338c88f1b6034acf'},"complete explicit unsupported UInt64 factory observer")
    edit("def case(binary,out,wire,memory,lifetime,spec):\n", helper.decode()+"\ndef case(binary,out,wire,memory,lifetime,spec):\n    if spec[\"name\"]==\"refuse_UInt64\":return uint64_factory_case(binary,out,wire,memory,lifetime,spec)\n")
    edit("shape_dtype_refusals=12,unsupported_gradient_refusals=0", "shape_dtype_refusals=11,native_factory_refusals=1,unsupported_gradient_refusals=0")
    inverse=current
    for row in reversed(edits):
        need(inverse.count(row['after'])==row['count'],'whole original observer inverse count')
        inverse=inverse.replace(row['after'],row['before'])
    need(inverse.encode()==basis,'entire original rank-N observer recovered')
    original_tree=ast.parse(basis);derived_tree=ast.parse(current)
    # The complete Owner storage, geometry, release and lifetime assertions survive.
    for name in ('need','pin','read','save','load','strides','literal'):
        before=next(n for n in original_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        after=next(n for n in derived_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False),'unchanged original function '+name)
    module_spec=importlib.util.spec_from_file_location('int64_literal_plan',HERE/'plan.py')
    m=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(m);plan=m.plan()
    a.output.mkdir(parents=True,exist_ok=False)
    for path in sorted((HERE/'basis').rglob('*')):
        if path.is_file():
            target=a.output/path.relative_to(HERE/'basis');target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(path.read_bytes())
    # UInt64 is deliberately absent from original rank-N factory147. Use its
    # actual low-rank factory97/query/release so the refusal is really matmul32.
    low_path=a.output/'original/probe.py';low_original=low_path.read_bytes();low=low_original.decode();low_edits=[]
    for before,after in [
        ('("d" if dtype==4 else "f")', '("Q" if dtype==3 else "d" if dtype==4 else "f")'),
        ('dtype in (0,4) and width=={0:4,4:8}[dtype]', 'dtype in (0,3,4) and width=={0:4,3:8,4:8}[dtype]')]:
        n=low.count(before);need(n==1 and after not in low,'exact UInt64 low-rank observer specialization');low=low.replace(before,after);low_edits.append(dict(before=before,after=after,count=n))
    low_inverse=low
    for change in reversed(low_edits):
        need(low_inverse.count(change['after'])==change['count'],'complete low-rank observer inverse count');low_inverse=low_inverse.replace(change['after'],change['before'])
    need(low_inverse.encode()==low_original,'entire old low-rank observer unchanged outside exact UInt64 width/source')
    (a.output/'original/basis-f32-f64-probe.py').write_bytes(low_original);low_path.write_text(low)
    save(a.output/'original/UInt64-observer-inverse.json',dict(basis=pin(low_original),derived=pin(low.encode()),edits=low_edits,whole_original_inverse=True,rankN_UInt64_factory_claimed=False,real_factory97_required=True))
    (a.output/'probe.py').write_text(current)
    (a.output/'plan.py').write_bytes((HERE/'plan.py').read_bytes());save(a.output/'cases.json',plan)
    save(a.output/'observer-inverse.json',dict(schema='heptatorch.int64-matmul94.observer-whole-inverse.v1',basis=pin(basis),derived=pin(current.encode()),edits=edits,whole_original_inverse=True,
         build=pin(build_raw),paired=pin(pair_raw),source=pin(src),image=pin(elf),baseline=a.baseline,native_executed=False))
    entries={path.relative_to(a.output).as_posix():pin(path.read_bytes()) for path in sorted(a.output.rglob('*')) if path.is_file()}
    save(a.output/'source-index.json',dict(schema='heptatorch.int64-matmul94.complete-source-index.v1',files=entries))
    index=(a.output/'source-index.json').read_bytes()
    print(json.dumps(dict(status='PASS_COMPLETE_INT64_OBSERVER_SOURCE_INVERSE',source_files=len(entries)+1,source_index=pin(index),baseline=a.baseline,
                         cases=94,source=pin(src),image=pin(elf),native_executed=False)),flush=True)

if __name__=='__main__':main()
