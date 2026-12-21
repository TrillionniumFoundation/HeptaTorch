"""Portable frozen source/products/client and complete wire replay; no producers."""
import argparse,copy,hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(path,x):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as f:b=encoded(x);assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root=a.restored.resolve(strict=True);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);packet=Path(__file__).resolve().parent
    manifest=json.loads(a.manifest.read_bytes());assert manifest['schema']=='heptatorch.nn-mse-loss.reference-cas.v1'
    old_roots={k:Path(v)for k,v in manifest['roots'].items()};m=root/'mse';dep=root/'dependency/originals';basis=root/'dependency/basis'
    assert len(manifest['files'])==6125
    processes=[];inverses=[];t0=time.monotonic()
    def mapped(path):
        path=Path(path)
        for alias,old in sorted(old_roots.items(),key=lambda x:len(str(x[1])),reverse=True):
            try:return root/alias/path.relative_to(old)
            except ValueError:pass
        return path
    def execute(name,script,args,expected=0):
        target=out/name;control=out/'controls'/name;control.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,'-I','-S','-B',str(packet/'offline.py'),'--sha256',pin(script.read_bytes())['sha256'],str(script),*map(str,args)]
        save(control/'request.json',{'argv':argv,'cwd':str(out),'timeout_seconds':120,'stdin_bytes':0,'native_Torch_compiler_allowed':False})
        start=time.monotonic();r=subprocess.run(argv,cwd=out,input=b'',stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
        (control/'stdout.bin').write_bytes(r.stdout);(control/'stderr.bin').write_bytes(r.stderr)
        row={'name':name,'exit_code':r.returncode,'expected_exit_code':expected,'seconds':time.monotonic()-start,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'timed_out':False,'native_Torch_compiler_executed':False}
        save(control/'terminal.json',row);processes.append(row)
        assert r.returncode==expected,(name,r.returncode,r.stderr.decode(errors='replace'))
        assert r.stderr==b'',(name,r.stderr.decode(errors='replace'))
        return target
    def profile(name,old,bindings):
        raw=old.read_bytes();before=json.loads(raw);after=copy.deepcopy(before);after['bindings']=str(bindings)
        for v in after.get('products',{}).values():v['path']=str(mapped(v['path']))
        assert {q.name for q in bindings.glob('*.py')}==set(before['modules']) and len(before['modules'])==12
        for n,w in before['modules'].items():assert pin((bindings/n).read_bytes())==w,(name,n)
        reverse=copy.deepcopy(after);reverse['bindings']=before['bindings'];reverse['products']=before['products'];assert reverse==before
        q=out/'profiles'/name;save(q,after)
        ir={'before_file':str(old),'before_bytes_sha256':pin(raw),'before':before,'after':after,'after_bytes_sha256':pin(q.read_bytes()),'changed_paths':['bindings']+['products.'+k+'.path'for k in before['products']],'module_pins_unchanged':True,'whole_JSON_inverse':True}
        save(out/'profile-inverses'/(name+'.json'),ir);inverses.append(ir);return q
    def compare_json(a,b):assert json.loads(a.read_bytes())==json.loads(b.read_bytes()),(str(a),str(b))
    def equivalent_report(actual,old,volatile=()):
        x=json.loads(actual.read_bytes());y=json.loads(old.read_bytes())
        for k in volatile:x.pop(k,None);y.pop(k,None)
        assert x==y,(str(actual),x,y)
    materializations=[]
    for tag,old in [('frozen-client',m/'frozen'),('current-client',m/'current-client-composition-v1')]:
        work=out/'materialization'/tag;work.mkdir(parents=True)
        shutil.copytree(old/'baseline',work/'baseline');(work/'source').mkdir()
        for n in ('materialize.py','functional-mse.py','MSELoss.py'):shutil.copyfile(old/'source'/n,work/'source'/n)
        shutil.copyfile(old/'baseline-profile.json',work/'baseline-profile.json')
        execute('materialize-'+tag,work/'source/materialize.py',[])
        report=json.loads((work/'delta/report.json').read_bytes());assert report['status']=='PASS_COMPLETE_TWO_FILE_BYTE_AND_AST_INVERSES' and report['unchanged_modules']==10
        for q in sorted((old/'candidate-v1/heptatorch').glob('*.py')):assert q.read_bytes()==(work/'candidate-v1/heptatorch'/q.name).read_bytes(),(tag,q.name)
        compare_json(work/'delta/report.json',old/'delta/report.json');materializations.append({'population':tag,'modules':12,'changed':2,'complete_byte_AST_inverse':True})
    identity={**manifest,'restore_root':str(root)};save(out/'identity-manifest.json',identity)
    products=execute('source-products',packet/'portable_products.py',['--production',m/'production-v3r1','--basis',basis,'--axis-reader',m/'scan-axis-original-reader.py','--identity-manifest',out/'identity-manifest.json','--output',out/'source-products'])
    product_report=json.loads((products/'report.json').read_bytes())
    assert product_report['status']=='PASS_COMPLETE_MSE_SOURCE_AND_66_COLD_PRODUCTS'
    assert product_report['product_count']==66 and product_report['tool_count']==32 and product_report['prelaunch_inputs']==37
    plan=m/'frozen/plans/frozen-plan.json';observer=m/'frozen/source/observer.py';runner=m/'frozen/source/run.py';comparer=m/'frozen/source/compare.py'
    assert pin(plan.read_bytes())=={'bytes':32376,'sha256':'9124a90a8418b8eb10db878cd303b7dfbef336729ab0655e351e201ee5e832a6'}
    assert pin(observer.read_bytes())=={'bytes':6851,'sha256':'16b3c9901838f3e11191a850fcb47096c7f85ec8b755e2b260eb64b62e1fc9cb'}
    assert pin(runner.read_bytes())=={'bytes':7461,'sha256':'1b81440008704eae8dbd6c2e01bc313fc2561b8d78f52ef6bb135e1a6dd1dcee'}
    assert pin(comparer.read_bytes())=={'bytes':3373,'sha256':'671038a3e137f8cc5509c59dcab24f8fed4086555634ff6d3731d49c67785eed'}
    assert observer.read_bytes()==(m/'reference/source/observer.py').read_bytes()
    assert plan.read_bytes()==(m/'reference/source/frozen-plan.json').read_bytes()
    populations=[
      ('historical-baseline',m/'frozen/baseline-profile.json',m/'frozen/baseline/heptatorch',m/'first-capture/native-baseline',m/'first-capture/wire-baseline',m/'first-capture/compare-baseline',0),
      ('historical-frontend-v1',m/'frozen/profiles/candidate-v1.json',m/'frozen/candidate-v1/heptatorch',m/'first-capture/native-candidate',m/'first-capture/wire-candidate',m/'first-capture/compare-candidate',87),
      ('mse-v3r1',m/'profiles/candidate-v3r1.json',m/'frozen/candidate-v1/heptatorch',m/'native-v3r1',m/'wire-v3r1',m/'compare-v3r1',93),
      ('current-mse93',m/'current-client-composition-v1/profiles/mse93.json',m/'current-client-composition-v1/candidate-v1/heptatorch',m/'native-v3r1',m/'current-client-composition-v1/mse93-wire',m/'current-client-composition-v1/mse93-compare',93)]
    result=[]
    for name,oldprof,binding,original,oldwire,oldcompare,want in populations:
        pr=profile(name+'.json',oldprof,binding)
        wire=execute(name+'-wire',runner,['--profile',pr,'--plan',plan,'--observer',observer,'--output',out/(name+'-wire'),'--replay',original])
        compare_json(wire/'case-results.json',oldwire/'case-results.json')
        equivalent_report(wire/'report.json',oldwire/'report.json',('elapsed_seconds',))
        comp=execute(name+'-compare',comparer,['--reference',m/'reference/actual-v1','--native',wire,'--plan',plan,'--output',out/(name+'-compare')],0 if want==93 else 1)
        compare_json(comp/'case-comparisons.json',oldcompare/'case-comparisons.json');compare_json(comp/'report.json',oldcompare/'report.json')
        cr=json.loads((comp/'report.json').read_bytes());wr=json.loads((wire/'report.json').read_bytes());assert cr['cases']==wr['cases']==93 and cr['passed']==want
        result.append({'name':name,'cases':93,'sessions':wr['sessions'],'frames':wr['frames'],'semantic_passed':want,'failed_ids':cr['failed_ids'],'comparison_policy_unchanged':True,'every_saved_frame_consumed':True,'historical_failure_is_preserved':want<93})
    c=m/'current-client-composition-v1';binding=c/'candidate-v1/heptatorch';task=dep/'task';current=[]
    for name,worker,fixture,ob,original in [
      ('loadstate74','run.py','plan.json','observer.py','v2_native74'),
      ('loadstate18','run_controls.py','native-controls.json','controls_observer_v2.py','v2_native18')]:
        pr=profile(name+'.json',c/'profiles'/(name+'.json'),binding)
        wire=execute(name+'-wire',task/'source'/worker,['--profile',pr,'--plan',task/'frozen-v1'/fixture,'--observer',task/'source'/ob,'--output',out/(name+'-wire'),'--replay',dep/original])
        compare_json(wire/'case-results.json',c/(name+'-wire')/'case-results.json');equivalent_report(wire/'report.json',c/(name+'-wire')/'report.json',('elapsed_seconds',))
        wr=json.loads((wire/'report.json').read_bytes());current.append({'name':name,'cases':wr['cases'],'sessions':wr['sessions'],'frames':wr['frames']})
        if name=='loadstate74':
            q=execute('loadstate74-compare',task/'source/compare.py',['--reference',task/'reference-v1/restored-originals/actual-v1','--native',wire,'--plan',task/'frozen-v1/plan.json','--output',out/'loadstate74-compare'])
            compare_json(q/'case-comparisons.json',c/'loadstate74-compare/case-comparisons.json');compare_json(q/'report.json',c/'loadstate74-compare/report.json')
        else:
            q=execute('loadstate18-verify',task/'source/verify_controls.py',['--root',wire,'--plan',task/'frozen-v1/native-controls.json','--output',out/'loadstate18-verify'])
            compare_json(q/'cases.json',c/'loadstate18-verify/cases.json');compare_json(q/'report.json',c/'loadstate18-verify/report.json')
    pr=profile('loadstate-session.json',c/'profiles/loadstate-session.json',binding)
    q=execute('loadstate-cross-session',task/'source/session_boundary.py',['--profile',pr,'--plan',task/'frozen-v1/session-boundary-v1.json','--replay-worker',task/'source/run.py','--replay',dep/'session_boundary','--output',out/'loadstate-cross-session'])
    compare_json(q/'observation.json',c/'loadstate-cross-session/observation.json');compare_json(q/'report.json',c/'loadstate-cross-session/report.json')
    cr=json.loads((q/'report.json').read_bytes());current.append({'name':'loadstate-cross-session','cases':cr['cases'],'sessions':cr['sessions'],'frames':cr['frames']})
    assert sum(x['cases']for x in current)==93 and sum(x['sessions']for x in current)==94 and sum(x['frames']for x in current)==11876
    assert result[-1]['frames']+sum(x['frames']for x in current)==20302
    report={'schema':'heptatorch.nn-mse-loss.portable-replay.v1','status':'PASS_COMPLETE_PORTABLE_MSE_SOURCE_PRODUCTS_AND_RECORDS',
      'source_products':{'functions':3829,'changed_functions':['scanpartial_v1_previous_incoming_describe'],'tools':32,'products':66,'original_inputs':37,'limits':14},
      'client_materializations':materializations,'MSE_populations':result,'loadstate_current_population':current,
      'current_composition':{'cases':186,'sessions':187,'frames':20302,'separate_historical_native_images':True,'single_combined_image_qualified':False},
      'total_cases':sum(x['cases']for x in result+current),'total_sessions':sum(x['sessions']for x in result+current),'total_frames':sum(x['frames']for x in result+current),
      'profile_inverses':len(inverses),'processes':processes,'all_frozen_observers_plans_expectations_unchanged':True,'all_replayed_semantics_and_original_comparisons_byte_or_JSON_equal':True,
      'historical_v2_and_old_final_v3_raw_gap_recovered':False,'new_native_execution':False,'new_Torch_execution':False,'compiler_or_linker_executed':False,
      'source33_qualified':False,'original35_qualified':False,'default_promoted':False,'seconds':time.monotonic()-t0}
    assert report['total_cases']==465 and report['total_sessions']==466
    save(out/'report.json',report)
    print(json.dumps({k:report[k]for k in ('status','total_cases','total_sessions','total_frames','profile_inverses','seconds')},sort_keys=True))
if __name__=='__main__':main()
