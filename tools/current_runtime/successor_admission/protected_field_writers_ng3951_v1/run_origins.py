"""Source-only whole writer-origin composition; every unknown remains in scope."""
from pathlib import Path
import argparse, collections, gzip, hashlib, importlib.util, json, sys, time, traceback

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def main():
    p=argparse.ArgumentParser()
    for key in('artifact','source','previous','output'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False);inputs={};artifacts={};status='FAILED';started=time.monotonic()
    def read(path):
        path=Path(path).absolute();s=path.stat();b=path.read_bytes();t=path.stat()
        assert(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
        row=dict(**pin(b),mode=t.st_mode&511);assert str(path)not in inputs or inputs[str(path)]==row;inputs[str(path)]=row;return b
    def load(path,name):
        raw=read(path);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
        exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
        dst=a.output/'executed-source'/path.name;dst.parent.mkdir(exist_ok=True);dst.write_bytes(raw)
        return m
    def emit(name,value):
        raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode();data=gzip.compress(raw,mtime=0)
        (a.output/(name+'.json.gz')).write_bytes(data);assert gzip.decompress(data)==raw
        artifacts[name]=dict(path=name+'.json.gz',compressed=pin(data),original=pin(raw))
    read(Path(__file__))
    try:
        prior=json.loads(read(a.previous/'report.json'));assert prior['status']=='PASS_COMPLETE_TYPED_LINKED_WRITE_INVENTORY'
        for path,expected in prior['inputs'].items():
            read(path);assert inputs[str(Path(path).absolute())]==expected
        for row in prior['artifacts'].values():assert pin(read(a.previous/row['path']))==row['compressed']
        old=json.loads(gzip.decompress(read(a.previous/'writes.json.gz')))
        P=load(a.source/'ssa_paths.py','writer_origin_parser');I=load(a.source/'typed_inventory.py','writer_origin_types')
        O=load(a.source/'origins.py','writer_origins');A=load(a.source/'origin_census.py','writer_origin_census');C=load(a.source/'origin_controls.py','writer_origin_controls')
        manifest_raw=read(a.artifact/'manifest.json');assert pin(manifest_raw)['sha256']=='4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1'
        manifest=json.loads(manifest_raw);units={r['path'].split('/',1)[1]:read(a.artifact/r['path'])for r in manifest['units']}
        definitions,resolutions,exports,unit_rows,calls=P.linked(units,manifest_raw)
        controls=C.run(P,I,O,A,definitions,resolutions,exports,a.output/'controls');emit('controls',controls)
        roots={(r['unit'],r['function'])for r in old['writer_roots']}
        for r in old['writer_roots']:assert P.pin(definitions[(r['unit'],r['function'])])==r['body']
        complete=old['primitive_writes']+old['direct_writer_calls']
        chosen={(r['unit'],r['function'])for r in complete+old['lifetime_operations']}
        write_rows=[];life_rows=[];hints=[];functions=[]
        for key in sorted(chosen):
            model=I.function(P,key,definitions[key],definitions,resolutions);value=A.annotate(I,O,model,roots)
            write_rows+=value['writes'];life_rows+=value['lifetime'];hints+=value['hints'];functions.append(value['function'])
        expected={'/'.join((r['unit'],r['function'],r['block'],str(r['position']))):r for r in complete}
        assert len(expected)==len(write_rows)==3216 and len({r['id']for r in write_rows})==3216
        for r in write_rows:
            oldrow=expected[r['id']];assert r['instruction']==oldrow['instruction'] and r['operation']==oldrow['operation']
            assert [v['reference']for v in r['arguments']]==oldrow['arguments']
            assert r.get('resolved_target')==oldrow.get('resolved_target')
            assert not r['excluded_from_protected_field_obligations']
        assert len(life_rows)==len(old['lifetime_operations'])==66
        emit('origins',dict(writes=write_rows,lifetime=life_rows,all_3216_prior_sites_retained=True,unknown_addresses_excluded=0))
        emit('function-origins',dict(functions=functions,whole_previous_type_inventory_retained=True))
        emit('protected-hints',dict(source_hints=hints,scope='Search hints only. All 3216 writes remain in the global invariant obligation.',alias_or_preservation_proof=False))
        summary=dict(status='PASS_COMPLETE_CONSERVATIVE_WRITE_ORIGIN_INVENTORY',functions=len(functions),write_sites=len(write_rows),
                     lifetime_sites=len(life_rows),source_hint_sites=len({h['site']for h in hints}),typed_source_controls=len(controls['cases']),
                     unknown_addresses_excluded=0,finite_origin_cap=O.CAP,
                     widened_value_nodes=sum(len(f['fixedpoint']['widened_unknown_nodes'])for f in functions),
                     native_executed=False,source33_qualified=False,protected_field_preservation_proved=False,original_guard_budget_unchanged=True)
        emit('summary',summary);status=summary['status']
    except BaseException as e:
        (a.output/'failure.json').write_text(json.dumps(dict(error=repr(e),traceback=traceback.format_exc()),sort_keys=True,indent=2)+'\n');traceback.print_exc()
    for path in list(inputs):read(path)
    report=dict(status=status,artifacts=artifacts,inputs=inputs,inputs_unchanged=True,elapsed_seconds=time.monotonic()-started,
                native_executed=False,source33_qualified=False)
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items()if k!='inputs'},sort_keys=True),flush=True)
    assert status!='FAILED','failed origin inventory preserved'

if __name__=='__main__':main()
