"""Restore sources, all cold products, and recorded bounded F64 Linear results."""
import argparse,importlib.util,json,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE='ecb3da6b225ec5d9eeb34ba1b76ff1d712d32c2800eb2b8f847771a21ec9f9db'
IMAGE={'bytes':14274560,'sha256':'d0fe68627e6f68a949f67615a6156b7953ab2ca4499d5e71624b5f2a348bb5ee'}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    spec=importlib.util.spec_from_file_location('linear_public_support',HERE/'support.py')
    S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((HERE/'manifest.json').read_bytes());files=manifest['files']
    assert len({r['path'] for r in files})==len(files)
    assert {p.relative_to(HERE).as_posix() for p in HERE.rglob('*') if p.is_file()}=={r['path'] for r in files}|{'manifest.json'}
    public={}
    for row in files:
        p=HERE/row['path'];before=S.physical(p);raw=p.read_bytes();assert S.physical(p)==before
        assert S.pin(raw)=={k:row[k] for k in ('bytes','sha256')} and p.stat().st_mode&0o777==row['mode']
        public[str(p)]={'pin':S.pin(raw),'physical':before}
    p=HERE/'manifest.json';public[str(p)]={'pin':S.pin(p.read_bytes()),'physical':S.physical(p)}
    originals=out/'originals'
    recovery=S.load('linear_f64_capsule',HERE/'recover.py').recover(HERE,originals)
    S.put(out/'recovery.json',S.encode(recovery))
    stable={str(p):{'pin':S.pin(p.read_bytes()),'physical':S.physical(p)} for p in originals.rglob('*') if p.is_file()}
    config=json.loads((originals/'execution-config.json').read_bytes())
    runner=S.Runner(originals,out);execute=runner.execute
    execute('whole-source-and-31-unit-inverse',S.python(HERE/'verify_source.py','--materialized',originals/'materialized',
        '--materializer',originals/'f64/source/materialize_v1.py','--output',out/'source'))
    source=json.loads((out/'source/report.json').read_bytes())
    assert source['runtime']['sha256']==SOURCE and source['functions']==3828 and source['external_calls']==32598
    execute('whole-three-Linear-AST-composition',S.python(HERE/'verify_client.py',
        '--before',originals/'f64/client-base/bindings/python/heptatorch',
        '--after',originals/'f64/client-candidate-v1/bindings/python/heptatorch',
        '--tested',originals/'post-reset/frozen-client-v4/heptatorch','--profile',originals/'post-reset/profile.json',
        '--output',out/'client'))
    before=(originals/'readers/product-reader-before.py').read_text()
    derivation=json.loads((originals/'readers/product-reader-derivation.json').read_bytes());current=before
    for edit in derivation['edits']:
        assert current.count(edit['old'])==1;current=current.replace(edit['old'],edit['new'],1)
    assert current.encode()==(originals/'readers/product-reader.py').read_bytes()
    for edit in reversed(derivation['edits']):
        assert current.count(edit['new'])==1;current=current.replace(edit['new'],edit['old'],1)
    assert current==before
    native=originals/'cold/cold/native';build=json.loads((native/'build.json').read_bytes())
    prefix='/HeptaTorch-linear-f64-successor-v6/materialized-v2/';mapping={}
    for name,expected in build['inputs'].items():
        assert name.startswith(prefix);p=originals/'materialized'/name.removeprefix(prefix)
        assert S.pin(p.read_bytes())==expected;mapping[name]=str(p)
    assert len(mapping)==37;S.put(out/'cold-input-map.json',S.encode(mapping))
    execute('complete-recorded-66-products',S.python(originals/'readers/product-path-adapter.py',
        '--reader',originals/'readers/product-reader.py','--input-map',out/'cold-input-map.json',
        '--restored',originals,'--native',native,'--output',out/'products'))
    products=json.loads((out/'products/report.json').read_bytes())
    assert products['product_count']==66 and products['process_count']==32 and products['entire_link_request_reconstructed']
    execute('all-31-objects-stack-reinspection',S.python(HERE/'verify_stack.py','--materialized',originals/'materialized',
        '--native',native,'--output',out/'stack'))
    linear=S.load('linear_record_populations',HERE/'linear_records.py').run(S,originals,out,config,execute)
    extras=[]
    for row in config['extra_replays']:
        destination=out/row['name']
        arguments=row.get('arguments',['--root','{root}','--output','{output}'])
        arguments=[value.replace('{root}',str(originals/row['root'])).replace('{output}',str(destination)) for value in arguments]
        execute(row['name'],S.python(originals/row['script'],*arguments),timeout=600)
        result=json.loads((destination/row.get('report','report.json')).read_bytes())
        for key,value in row['expected'].items():assert result[key]==value,(row['name'],key)
        extras.append({'name':row['name'],'sessions':row['sessions'],'frames':row['frames'],
                       'report':S.pin((destination/row.get('report','report.json')).read_bytes())})
    for path,row in {**public,**stable}.items():
        p=Path(path);assert S.physical(p)==row['physical'] and S.pin(p.read_bytes())==row['pin']
    report={'status':'PASS_BOUNDED_F64_LINEAR_COMPLETE_PUBLIC_ENTRY',
       'recovery':{k:recovery[k] for k in ('originals','original_bytes','objects')},
       'source':SOURCE,'image':IMAGE,'functions':3828,'units':31,'external_calls':32598,
       'original_limits_unchanged':True,'complete_recorded_products':66,'recorded_tool_processes':32,
       **linear,'extra_replays':extras,'original_RNG18_not_recovered':True,'losses':config['losses'],
       'all_recorded_sessions':linear['all_F64_recorded_sessions']+linear['F32_recorded_sessions']+sum(r['sessions'] for r in extras),
       'all_recorded_frames':linear['all_F64_recorded_frames']+linear['F32_recorded_frames']+sum(r['frames'] for r in extras),
       'new_Torch_capture':False,'new_compiler_execution':False,'new_native_execution':False,
       'all_public_and_original_inputs_physically_unchanged':True,'commands':runner.commands,
       'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
    S.put(out/'report.json',S.encode(report))
    print(json.dumps({k:report[k] for k in ('status','recovery','F64_Linear_cases','F32_Linear_cases','historical_F64_failures_reproduced','extra_replays')}))
if __name__=='__main__':main()
