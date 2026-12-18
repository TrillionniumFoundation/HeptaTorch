"""Freeze a new explicit nested reader package; never execute a full binding."""
import argparse,ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def json_bytes(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def package(root,digest):
    raw=(root/'inputs.json').read_bytes();need(pin(raw)['sha256']==digest,'fixed whole dependency lock')
    lock=json.loads(raw);result={'inputs.json':raw}
    for name,row in lock['files'].items():
        b=(root/name).read_bytes();need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'whole dependency source '+name)
        result[name]=b
    return result
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('basis','parser','parent-pin','output'):ap.add_argument('--'+name,type=Path,required=True)
    args=ap.parse_args();need(not args.output.exists(),'new independent source-owned runtime')
    old=package(args.basis,'34fd09cd007312946df78f3cbebd04b3cffc4e680103efdcab0eec2d17d2dc1c')
    parser=package(args.parser,'3fdf8a3924c424eaface66de3f64082b4acac9d214b0db7d0fbc069b19a9d42d')
    parent=package(args.parent_pin,'3bb9b1cf10469dc3eef98fa0f03f4cb15f5dadfcfd56c8b25fa45aba20e673f7')
    files={name:b for name,b in old.items() if name!='inputs.json'}
    files.update({'basis-optimized/'+name:b for name,b in old.items()})
    files.update({'parser/'+name:b for name,b in parser.items()})
    files.update({'parent-pin/'+name:b for name,b in parent.items()})
    rules_raw=(HERE/'nested-loader-rules-v2.json').read_bytes();rules=json.loads(rules_raw)
    files['nested-loader-rules.json']=rules_raw
    for name in ('nested_derivation.py','nested_context.py','integration.py'):files[name]=(HERE/name).read_bytes()
    for row in rules.values():
        b=(HERE/'basis'/row['filename']).read_bytes();need(pin(b)==row['basis'],'fixed complete nested basis')
        files['basis-nested/'+row['filename']]=b
    declared=set(files)|{'consumer-inverse.json'}
    raw=old['optimized_bind.py'];current=raw;edits=[]
    def edit(before,after):
        nonlocal current
        a,b=before.encode(),after.encode();need(current.count(a)==1,'one complete entry anchor')
        i=current.index(a);edits.append(dict(offset=i,before=before,after=after))
        current=current[:i]+b+current[i+len(a):]
    before=next(line for line in raw.decode().splitlines(keepends=True) if line.startswith('FILES='))
    edit(before,'FILES={'+','.join(repr(name) for name in sorted(declared))+'}\n')
    edit('heptatorch.noalias3485.explicit-optimized-full-bind-inputs.v1','heptatorch.noalias3485.explicit-nested-optimized-full-bind-inputs.v1')
    edit('    adapter=A.Adapter(P,G)\n',
         "    I=load(sources['integration.py'],HERE/'integration.py','explicit_nested_loader_integration')\n"
         '    adapter,context,nested_before=I.prepare(sources,HERE,args,A,P,G,read,parse,load,need,pin)\n')
    edit("    source_derived,source_proof=G.source(sources['basis-source.py'])\n",
         "    source_derived,source_proof=context.candidates['final-source'],context.proofs['final-source']\n")
    edit('heptatorch.noalias3485.explicit-optimized-single-bind.v1','heptatorch.noalias3485.explicit-nested-optimized-single-bind.v1')
    edit('        whole_binding_derivation=proof,whole_source_verify_derivation=source_proof,whole_custody_derivation=custody_proof,\n',
         '        whole_binding_derivation=proof,whole_source_verify_derivation=source_proof,whole_custody_derivation=custody_proof,\n'
         '        original_nested_inputs_before=nested_before,initial_nested_derivations=context.report(),\n')
    edit('    old_argv=sys.argv\n',
         "    for role,value in context.candidates.items():save(directory/('executed-nested-'+role+'.py'),value)\n"
         '    old_argv=sys.argv\n')
    edit("        if args.original_result_reference is not None:\n",
         '        nested_after=I.recheck(nested_before,read,canonical,need)\n'
         '        nested_actual=context.report(require_complete=True)\n'
         "        if args.original_result_reference is not None:\n")
    edit("        evidence.update(status='PASS_EXPLICIT_OPTIMIZED_COMPLETE_SINGLE_BIND_ONLY',consumer_inputs_after=consumer_after,\n",
         "        evidence.update(status='PASS_EXPLICIT_NESTED_OPTIMIZED_COMPLETE_SINGLE_BIND_ONLY',consumer_inputs_after=consumer_after,\n"
         '            original_nested_inputs_after=nested_after,actual_nested_source_execution=nested_actual,\n')
    edit("        evidence.update(status='FAIL_EXPLICIT_OPTIMIZED_SINGLE_BIND',elapsed_seconds=time.monotonic()-started,complete_traceback=traceback.format_exc())\n",
         "        evidence.update(status='FAIL_EXPLICIT_NESTED_OPTIMIZED_SINGLE_BIND',elapsed_seconds=time.monotonic()-started,complete_traceback=traceback.format_exc(),actual_nested_source_execution=context.report())\n")
    restored=current
    for row in reversed(edits):
        i=row['offset'];a=row['before'].encode();b=row['after'].encode()
        need(restored[i:i+len(b)]==b,'entire current entry inverse span')
        restored=restored[:i]+a+restored[i+len(b):]
    need(restored==raw,'entire original entry inverse')
    def definitions(b):
        lines=b.splitlines(keepends=True)
        return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
    old_defs,new_defs=definitions(raw),definitions(current)
    need(list(old_defs)==list(new_defs),'entire entry function population')
    changed=[name for name in old_defs if old_defs[name]!=new_defs[name]]
    need(changed==['bootstrap','main'],'only explicit package bootstrap and main integration changed')
    compile(current,'explicit-nested-optimized-bind.py','exec',dont_inherit=True,optimize=0)
    files['optimized_bind.py']=current
    files['consumer-inverse.json']=json_bytes(dict(
        schema='heptatorch.noalias3485.explicit-nested-entry-source-inverse.v1',
        status='PASS_COMPLETE_PRIOR_ENTRY_SOURCE_INVERSE_ONLY',basis=pin(raw),candidate=pin(current),
        edits=edits,whole_original_restored=pin(restored),changed_functions=changed,
        unchanged_functions={name:pin(body) for name,body in old_defs.items() if name not in changed},
        complete_reader_executed=False,native_executed=False,performance_qualified=False))
    need(set(files)==declared,'exact new complete runtime source population')
    lock=dict(schema='heptatorch.noalias3485.explicit-nested-optimized-full-bind-inputs.v1',
              files={name:dict(pin(b),mode=0o644) for name,b in sorted(files.items())},
              source_owned_runtime=True,original_consumer_modified=False,full_reader_qualified=False,
              performance_qualified=False,numerical_qualification_transferred=False)
    files['inputs.json']=json_bytes(lock)
    args.output.mkdir(parents=True)
    for name,b in sorted(files.items()):
        p=args.output/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
        p.chmod(0o644);need(p.read_bytes()==b,'entire new source output readback')
    print(json.dumps(dict(status='PASS_EXPLICIT_NESTED_RUNTIME_SOURCE_ONLY',files=len(files),
                         lock=pin(files['inputs.json']),entry=pin(current)),sort_keys=True))
if __name__=='__main__':main()
