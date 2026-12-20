"""Compose a successor of the fully admitted 31-unit lifecycle source."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,stat,sys

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
INPUTS={}
def read(path,wanted=None):
    path=Path(path).resolve(strict=True);before=path.stat();raw=path.read_bytes();after=path.stat()
    assert stat.S_ISREG(before.st_mode) and (before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns)
    if isinstance(wanted,str):assert pin(raw)['sha256']==wanted,str(path)
    elif wanted is not None:assert pin(raw)==wanted,str(path)
    assert str(path) not in INPUTS or INPUTS[str(path)]==pin(raw);INPUTS[str(path)]=pin(raw)
    return raw
def write(path,raw):
    if not isinstance(raw,bytes):raw=(json.dumps(raw,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(raw)
    assert path.read_bytes()==raw

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('basis','delta','output'):p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    prior=json.loads(read(a.basis/'source-report.json'))
    assert prior['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
    assert prior['source']['sha256']=='4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5'
    assert prior['full_source']['sha256']=='72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8'
    parser=read(a.basis/'sources/current-support-parser.py',prior['parser_derivation']['after'])
    P=importlib.util.module_from_spec(importlib.util.spec_from_file_location('source_parser',a.basis/'sources/current-support-parser.py'))
    exec(compile(parser,'current-support-parser.py','exec'),P.__dict__)
    limits=prior['limits'];manifest=json.loads(read(a.basis/'manifest.json'))
    original,old_units,admitted=P.check_sources(manifest,a.basis,read)
    assert pin(original)==prior['source'];full_original=read(a.basis/'full-aggregate.hepta',prior['full_source'])
    before=P.parse_source(original);full_before=P.parse_source(full_original)
    spec=json.loads(read(a.delta/'source-change.json'));assert spec['previous']==pin(original)
    changes={};helpers={};inverse=[]
    for row in spec['edits']:
        name=row['function'];old=read(a.delta/row['original_file'],row['original']);new=read(a.delta/row['replacement_file'],row['replacement'])
        assert name not in changes and before['definitions'][name]==full_before['definitions'][name]==old and old!=new
        changes[name]=new;inverse.append((name,old,new))
        write(a.output/row['original_file'],old);write(a.output/row['replacement_file'],new)
    for row in spec['new_functions']:
        name=row['function'];body=read(a.delta/row['path'],row['identity'])
        assert name not in full_before['definitions'] and name not in helpers
        helpers[name]=body;write(a.output/row['path'],body)
    def compose(raw):
        out=raw
        for name,old,new in inverse:assert out.count(old)==1;out=out.replace(old,new,1)
        tail=b''.join(helpers.values());out+=tail;back=out[:-len(tail)]
        for name,old,new in reversed(inverse):assert back.count(new)==1;back=back.replace(new,old,1)
        assert back==raw;return out
    current=compose(original);full_current=compose(full_original)
    parsed=P.parse_source(current);full_parsed=P.parse_source(full_current)
    for old,new in ((before,parsed),(full_before,full_parsed)):
        assert set(new['definitions'])-set(old['definitions'])==set(helpers)
        assert {n for n,b in old['definitions'].items()if new['definitions'][n]!=b}==set(changes)
        assert all(old['signatures'][n]==new['signatures'][n]for n in old['definitions'])
    assert all(full_parsed['definitions'][n]==b for n,b in parsed['definitions'].items())
    write(a.output/'runtime.hepta',current);write(a.output/'full-aggregate.hepta',full_current)
    write(a.output/'sources/current-support-parser.py',parser);write(a.output/'sources/prepare.executed.py',read(Path(__file__)))
    write(a.output/'source-change.json',read(a.delta/'source-change.json'))
    names=[r['name']for r in manifest['units']];core=names[1:-1]
    assert len(names)==31 and names[0]=='rng03' and names[-1]=='owners'
    old_raw={r['name']:raw for r,raw,u in old_units};old_parsed={r['name']:u for r,raw,u in old_units}
    where={};position={};providers={}
    for name in names:
        u=old_parsed[name]
        providers.update({fn:u['definitions'][fn]for fn in u['exports']})
        if name in core:
            for j,fn in enumerate(u['definitions']):where[fn]=core.index(name);position[fn]=(core.index(name),j)
    assert set(where)==set(before['definitions']);old_where=where.copy()
    where.update({r['function']:r['unit']for r in spec['new_functions']})
    for relocation_request in spec.get('whole_function_relocation_requests',[]):
        fn=relocation_request['function'];assert fn not in changes and fn not in helpers
        assert old_where[fn]==relocation_request['before'] and pin(before['definitions'][fn])==relocation_request['identity']
        assert relocation_request['after']<len(core) and relocation_request['after']>=0
        where[fn]=relocation_request['after']
    assert old_where['rng_state_canonical']==5
    assert old_where['zero_grad_none']==18
    where['zero_grad_none']=18
    moved=True
    while moved:
        moved=False
        for fn,targets in parsed['calls'].items():
            for callee in targets & where.keys():
                if where[callee]>where[fn]:where[callee]=where[fn];moved=True
    locations={name:[n for n in parsed['definitions']if where[n]==i]for i,name in enumerate(core)}
    for name in core:locations[name].sort(key=lambda fn:position.get(fn,(29,list(helpers).index(fn)if fn in helpers else 0)))
    bodies=dict(providers,**parsed['definitions']);measurements=[];overruns=[];external=0;changed_units=[];removed_imports={}
    new_manifest=dict(schema=manifest['schema'],name='f64_clone_dirty_view_combination_native_v1',runtime=dict(path='runtime.hepta',sha256=pin(current)['sha256'],**{k:parsed[k]for k in('functions','blocks','instructions')}),units=[])
    for name in names:
        u=old_parsed[name]
        if name not in core:raw=old_raw[name]
        else:
            functions=locations[name];local=set(functions);needed=set().union(*(parsed['calls'][fn]for fn in functions))-local
            unchanged=functions==list(u['definitions']) and all(parsed['definitions'][fn]==body for fn,body in u['definitions'].items()) and needed<=set(u['imports'])
            if unchanged:raw=old_raw[name]
            else:
                imports=[n for n in u['imports']if n in needed]+sorted(needed-set(u['imports']))
                removed_imports[name]=[n for n in u['imports']if n not in needed]
                headers=[]
                for target in imports:
                    header=bodies[target].splitlines(keepends=True)[0]
                    header=re.sub(rb'entry\([A-Za-z0-9_]+\)\n$',b'external()\n',header)
                    assert header.endswith(b'external()\n');headers.append(header)
                raw=old_raw[name].splitlines(keepends=True)[0]+('exports('+','.join(functions)+')\n').encode()+b''.join(headers)+b''.join(parsed['definitions'][fn]for fn in functions)
                changed_units.append(name);write(a.output/'unit-inverses'/(name+'.original.hepta'),old_raw[name])
        measured=dict(source_bytes=len(raw),functions=len(P.HEADER.findall(raw)),blocks=len(re.findall(rb'^block ',raw,re.M)),instructions=raw.count(b' = '))
        bad={k:v for k,v in measured.items()if v>limits[k]}
        measurements.append(dict(unit=name,**measured));write(a.output/'units'/(name+'.hepta'),raw)
        if bad:overruns.append(dict(unit=name,overruns=bad));continue
        u=P.parse_source(raw,unit=True);external+=sum(t.decode()in u['imports']for t in P.CALL.findall(raw))
        new_manifest['units'].append(dict(name=name,path='units/'+name+'.hepta',sha256=pin(raw)['sha256']))
    relocation=[dict(function=n,before=core[old_where[n]],after=core[where[n]])for n in old_where if old_where[n]!=where[n]]
    write(a.output/'partition-measurements.json',dict(overruns=overruns,measurements=measurements,external_calls=external,relocations=relocation,removed_unused_imports=removed_imports,new_helpers={n:core[where[n]]for n in helpers}))
    assert not overruns,overruns
    assert len(new_manifest['units'])==31 and external<=32768
    write(a.output/'manifest.json',new_manifest)
    checked,units,admission=P.check_sources(new_manifest,a.output,read);assert checked==current and len(units)==31
    for path,wanted in list(INPUTS.items()):assert pin(Path(path).read_bytes())==wanted
    report=dict(schema='heptatorch.f64-clone-dirty-view-combination.source.v1',status='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION',previous_source=pin(original),source=pin(current),full_previous=pin(full_original),full_source=pin(full_current),projected_functions=parsed['functions'],full_functions=full_parsed['functions'],new_functions=list(helpers),changed_functions=list(changes),original_functions_removed=[],complete_source_inverses=True,all_unchanged_bodies_preserved=True,original_unit_count=31,current_unit_count=31,changed_units=changed_units,whole_function_relocations=relocation,removed_unused_imports=removed_imports,external_calls=external,limits=limits,parser_derivation=prior['parser_derivation'],source_admission=admission,inputs=INPUTS,native_executed=False,numerical_qualification=False,old_physical_qualification_transferred=False)
    write(a.output/'source-report.json',report)
    print(json.dumps({k:v for k,v in report.items()if k not in('inputs','source_admission')},sort_keys=True),flush=True)

if __name__=='__main__':main()
