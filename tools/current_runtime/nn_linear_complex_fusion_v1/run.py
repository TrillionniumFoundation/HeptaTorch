"""Recover and independently replay the complete bounded 519-session fusion."""
import argparse,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
IMAGE={'bytes':14278656,'sha256':'791dffd64233d11c43c6386660cc9a52d504913a2bed4bdce8ad02c305522545'}
CLIENT='82cb2c5053d0e4153258ab51c796614ea942330cf8f4992d0d5d48066c887c15'
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    spec=importlib.util.spec_from_file_location('fusion_public_support',HERE/'support.py')
    S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    manifest=json.loads((HERE/'manifest.json').read_bytes());files=manifest['files']
    assert len({r['path']for r in files})==len(files)
    assert {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in files}|{'manifest.json'}
    public={}
    for row in files:
        p=HERE/row['path'];before=S.physical(p);raw=p.read_bytes();assert S.physical(p)==before
        assert S.pin(raw)=={k:row[k]for k in ('bytes','sha256')}and p.stat().st_mode&0o777==row['mode']
        public[str(p)]={'pin':S.pin(raw),'physical':before}
    p=HERE/'manifest.json';public[str(p)]={'pin':S.pin(p.read_bytes()),'physical':S.physical(p)}
    originals=out/'originals';recovery=S.load('fusion_original_capsule',HERE/'recover.py').recover(HERE,originals)
    S.put(out/'recovery.json',S.encode(recovery))
    stable={str(p):{'pin':S.pin(p.read_bytes()),'physical':S.physical(p)}for p in originals.rglob('*')if p.is_file()}
    config=json.loads((originals/'execution-config.json').read_bytes())
    runner=S.Runner(originals,out);execute=runner.execute
    for row in config['reader_inverses']:
        before=(originals/row['before']).read_text();current=before
        record=json.loads((originals/row['derivation']).read_bytes());edits=record[row['list']]
        for edit in edits:
            old,new=edit[row['old']],edit[row['new']];assert current.count(old)==1;current=current.replace(old,new,1)
        assert current.encode()==(originals/row['after']).read_bytes()
        for edit in reversed(edits):
            old,new=edit[row['old']],edit[row['new']];assert current.count(new)==1;current=current.replace(new,old,1)
        assert current==before
    execute('whole-source-and-all-unit-inverses',S.python(HERE/'verify_source.py',
        '--materialized',originals/'materialized','--materializer',originals/'source/materialize.py','--output',out/'source'))
    source=json.loads((out/'source/report.json').read_bytes())
    assert source['runtime']=={'bytes':12347960,'sha256':SOURCE}
    assert source['functions']==3829 and source['external_calls']==32614
    assert source['modified_old_bodies']==2 and source['added_bodies']==1 and source['unchanged_old_bodies']==3826
    assert source['whole_function_moves']==0 and source['whole_unit_inverses']==31 and len(source['original_limits'])==14
    client=originals/'records217/client/heptatorch'
    execute('whole-three-Linear-AST-composition',S.python(HERE/'verify_client.py',
        '--before',originals/'client-before/heptatorch','--after',client,'--tested',client,
        '--profile',originals/'records217/execution/profile.json','--output',out/'client'))
    profile=json.loads((originals/'records217/execution/profile.json').read_bytes())
    assert S.pin((client/'nn.py').read_bytes())=={'bytes':41576,'sha256':CLIENT}
    assert profile['image']==IMAGE and profile['source']==source['runtime']
    native=originals/'cold/cold/native';build=json.loads((native/'build.json').read_bytes())
    prefix='/HeptaTorch-linear-complex-fusion-v1/materialized-v1/';mapping={}
    for name,expected in build['inputs'].items():
        assert name.startswith(prefix);p=originals/'materialized'/name.removeprefix(prefix)
        assert S.pin(p.read_bytes())==expected;mapping[name]=str(p)
    assert len(mapping)==37;S.put(out/'cold-input-map.json',S.encode(mapping))
    execute('complete-recorded-66-products',S.python(originals/'readers/product-path-adapter.py',
        '--reader',originals/'readers/products.py','--input-map',out/'cold-input-map.json',
        '--restored',originals,'--native',native,'--output',out/'products'))
    products=json.loads((out/'products/report.json').read_bytes())
    assert products['product_count']==66 and products['process_count']==32 and products['entire_link_request_reconstructed']
    assert products['products']['heptatorch']==IMAGE
    execute('all-31-objects-stack-reinspection',S.python(HERE/'verify_stack.py',
        '--materialized',originals/'materialized','--native',native,'--output',out/'stack'))
    populations=[];expected={'fusion217':(217,10550),'fusion147':(147,14751),'fusion155':(155,10451)}
    assert [r['name']for r in config['replays']]==list(expected)
    for row in config['replays']:
        destination=out/row['name'];arguments=[]
        for value in row['arguments']:arguments.append(value.replace('{root}',str(originals/row['root'])).replace('{output}',str(destination)))
        execute(row['name'],S.python(originals/row['script'],*arguments),timeout=600)
        p=destination/row.get('report','report.json');result=json.loads(p.read_bytes())
        assert result['status']==row['expected_status']and(result['sessions'],result['frames'])==expected[row['name']]
        populations.append({'name':row['name'],'sessions':result['sessions'],'frames':result['frames'],'report':S.pin(p.read_bytes())})
    assert sum(x['sessions']for x in populations)==519 and sum(x['frames']for x in populations)==35752
    for path,row in {**public,**stable}.items():
        p=Path(path);assert S.physical(p)==row['physical']and S.pin(p.read_bytes())==row['pin']
    report={'status':'PASS_BOUNDED_F64_LINEAR_COMPLEX_FUSION_COMPLETE_PUBLIC_ENTRY',
        'recovery':{k:recovery[k]for k in ('originals','original_bytes','objects')},
        'source':source['runtime'],'image':IMAGE,'client':profile['bindings'],'functions':3829,'units':31,'external_calls':32614,
        'unchanged_old_bodies':3826,'modified_old_bodies':2,'added_bodies':1,'whole_function_moves':0,
        'original_14_limits_unchanged':True,'complete_recorded_products':66,'recorded_tool_processes':32,
        'populations':populations,'sessions':519,'frames':35752,'case_policies_unchanged':True,
        'single_new_fused_image_for_all_captured_populations':True,'original_shape_configuration_failure_preserved':True,
        'historical_rng18_not_recovered':True,'restoration_and_prior_record_limits':config['limitations'],
        'new_Torch_capture':False,'new_compiler_execution':False,'new_native_execution':False,
        'all_public_and_original_inputs_physically_unchanged':True,'commands':runner.commands,
        'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'full_rewrite_complete':False}
    S.put(out/'report.json',S.encode(report))
    print(json.dumps({k:report[k]for k in ('status','recovery','sessions','frames','source','image')}))
if __name__=='__main__':main()
