#!/usr/bin/env python3
"""Parse every frozen Python file without importing or executing any product."""
from pathlib import Path
import argparse,ast,hashlib,json,stat,sys

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def main():
    p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only checker')
    root=a.package.resolve(strict=True);manifest=json.loads((root/'source-manifest.json').read_bytes())
    expected=manifest['files'];actual=set();parsed=[]
    for path in root.rglob('*'):
        s=path.lstat()
        if stat.S_ISDIR(s.st_mode):continue
        need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,'ordinary single-link source')
        actual.add(path.relative_to(root).as_posix())
    need(actual==set(expected)|{'source-manifest.json'},'entire frozen source population')
    for name,wanted in expected.items():
        raw=(root/name).read_bytes();need(pin(raw)==wanted,'whole source '+name)
        if name.endswith('.py'):
            tree=ast.parse(raw,filename=name);compile(tree,name,'exec',dont_inherit=True,optimize=0)
            parsed.append(dict(name=name,functions=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))for n in ast.walk(tree))))
    plan=json.loads((root/'reference/fixed-inputs.json').read_bytes())
    need(len(plan['cases'])==30 and len({r['case_id']for r in plan['cases']})==30
         and sum(r['domain']=='candidate-supported-finite'for r in plan['cases'])==26
         and sum(r['domain']=='candidate-domain-refusal'for r in plan['cases'])==4,'frozen complete26+4 reference input population')
    result=dict(schema='heptatorch.typed-chain218.source-parse.v1',status='PASS_SOURCE_PARSE_ONLY',
        source_files=len(expected)+1,python_files=parsed,reference_cases=30,
        actual_Torch_executed=False,actual_native_executed=False,modules_imported=False)
    need(not a.output.exists(),'new checker output')
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))

if __name__=='__main__':main()
