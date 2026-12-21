"""Reapply the frozen whole-body delta under the original source limits.

Only absolute input locations are mapped. Original requests and every original
source/product remain untouched. No compiler, native image, or Torch is run.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import runpy
import stat
import sys

OLD = Path('/HeptaTorch-numeric-axis-reduction-resume-v2')

def encoded(x):
    return (json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()

def pin(b):
    return {'bytes':len(b), 'sha256':hashlib.sha256(b).hexdigest()}

def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(b); f.flush(); os.fsync(f.fileno())

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a=p.parse_args(); root=a.root.resolve(); a.output.mkdir(parents=True,exist_ok=False)
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    original=(root/'generated-complete-v10r1/materializer-request.json').read_bytes()
    request=json.loads(original); assert encoded(request)==original
    mapped=copy.deepcopy(request); mappings=[]
    for group in ('modified','added'):
        for name,row in mapped[group].items():
            old=row['path']; path=root/Path(old).relative_to(OLD)
            raw=path.read_bytes(); assert hashlib.sha256(raw).hexdigest()==row['sha256']
            row['path']=str(path); mappings.append({'group':group,'name':name,'before':old,'after':str(path),**pin(raw)})
    reverse=copy.deepcopy(mapped)
    for row in mappings: reverse[row['group']][row['name']]['path']=row['before']
    assert encoded(reverse)==original
    req=a.output/'relocated-request.json'; put(req,encoded(mapped)); put(a.output/'original-request.json',original)
    script=root/'source/materialize_axis_v1.py'
    argv=[str(script),'--basis',str(root/'capacity22-candidate'),'--toolchain',str(root/'basis-v1/toolchain'),
          '--request',str(req),'--output',str(a.output/'materialized')]
    put(a.output/'invocation.json',encoded({'argv':argv,'request_mappings':mappings,'whole_request_inverse':True}))
    sys.argv=argv; runpy.run_path(str(script),run_name='__main__')
    oldmat=root/'materialized-v10r1'; newmat=a.output/'materialized'; rows=[]
    for folder in ('candidate','toolchain','delta'):
        names={str(x.relative_to(oldmat/folder)) for x in (oldmat/folder).rglob('*') if x.is_file()}
        assert names=={str(x.relative_to(newmat/folder)) for x in (newmat/folder).rglob('*') if x.is_file()}
        for name in sorted(names):
            before=oldmat/folder/name; after=newmat/folder/name
            b=before.read_bytes(); n=after.read_bytes()
            if folder=='delta' and name=='request.json':
                assert b==original and n==encoded(mapped)
            else: assert b==n,(folder,name)
            assert stat.S_IMODE(before.stat().st_mode)==stat.S_IMODE(after.stat().st_mode)
            rows.append({'path':folder+'/'+name,**pin(n),'same_original_bytes':b==n})
    assert json.loads((newmat/'report.json').read_bytes())==json.loads((oldmat/'report.json').read_bytes())
    # Whole-file frontend inverse, plus an independent AST check of its scope.
    oldclient=root/'frozen-v1/baseline-bindings/heptatorch'; newclient=root/'client-v2/heptatorch'
    names={x.name for x in oldclient.glob('*.py')}; assert names=={x.name for x in newclient.glob('*.py')} and len(names)==12
    before=(oldclient/'_tensor.py').read_text(); after=(newclient/'_tensor.py').read_text()
    def members(s):
        tree=ast.parse(s); cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Tensor')
        method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='_reduce')
        return tree,method
    ot,om=members(before); nt,nm=members(after)
    oldbody=ast.get_source_segment(before,om); newbody=ast.get_source_segment(after,nm)
    assert after.count(newbody)==1 and after.replace(newbody,oldbody,1)==before
    nm.body=copy.deepcopy(om.body); nm.args=copy.deepcopy(om.args)
    assert ast.dump(nt,include_attributes=False)==ast.dump(ot,include_attributes=False)
    for name in names-{'_tensor.py'}: assert (oldclient/name).read_bytes()==(newclient/name).read_bytes()
    report={'status':'PASS_ORIGINAL_MATERIALIZER_AND_WHOLE_INVERSES','products':rows,'files':len(rows),
            'source_report_exactly_equal':True,'request_whole_inverse':True,'frontend_whole_inverse':True,
            'frontend_only_changed_method':'Tensor._reduce','original_12_modules':True,
            'compiler_executed':False,'native_executed':False,'Torch_executed':False,
            'original35_qualified':False,'source33_qualified':False,'default_promoted':False}
    put(a.output/'report.json',encoded(report)); print(json.dumps({k:v for k,v in report.items() if k!='products'}))

if __name__=='__main__': main()
