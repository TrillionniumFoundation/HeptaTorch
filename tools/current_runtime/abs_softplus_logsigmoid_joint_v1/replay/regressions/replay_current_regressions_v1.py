"""Replay final current12 308 and frozen11 163 recorded cases; execute no producers."""
import argparse,ast,copy,hashlib,json,os,subprocess,sys,time
from pathlib import Path, PurePosixPath
import stat
OLD_F=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def encoded(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def save(p,v):
    b=v if isinstance(v,bytes)else encoded(v);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def physical(p):
    s=p.lstat();assert p.is_file()and not p.is_symlink()and s.st_nlink==1
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--restored',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    packet=Path(__file__).resolve().parent;root=a.restored.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    rows=json.loads(a.manifest.read_bytes())['files'];assert isinstance(rows,list) and rows
    old_q=Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/regression471-v1/regression308-v1')
    old_n=Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/regression471-v1/regression163-v1')
    old_basis_cross=Path('/var/tmp/HeptaTorch-weighted-f64-l1-joint-v1/regression-controls-v1/regression308-v1/loadstate-cross-session')
    old_failed_control=Path('/var/tmp/HeptaTorch-mode-tanh-regression471-v1/control308-v1')
    old_mse=Path('/var/tmp/HeptaTorch-root-env6-mse93-v1');old_task=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/originals/task')
    old_client=Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/candidate-v1/client/heptatorch')
    old_native=Path('/var/tmp/HeptaTorch-abs-softplus-logsigmoid-joint-v1/cold-v1/native')
    selected_roots=[old_q,old_n,OLD_F/'qualification-v1/axis-inputs',old_mse/'frozen/source',old_mse/'frozen/plans',old_mse/'reference/actual-v1',old_task/'source',old_task/'frozen-v1',old_task/'reference-v1/restored-originals/actual-v1',old_client,old_basis_cross,old_failed_control]
    selected_products={old_native/n for n in('heptatorch','runtime.hepta','manifest.json','build.json')}
    by_source={};inputs={};selected_sources=set();historical_fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    for r in rows:
        source=r['source'];rel=r['path'];assert isinstance(source,str) and isinstance(rel,str)
        original=Path(source);assert original.is_absolute() and str(original)==source and '..'not in original.parts and '\\'not in source
        relpath=PurePosixPath(rel);assert relpath.parts and not relpath.is_absolute() and str(relpath)==rel and '..'not in relpath.parts and '\\'not in rel
        current=root/rel;assert source not in by_source and current.is_relative_to(root)
        by_source[source]=current
        if original not in selected_products and not any(original.is_relative_to(old)for old in selected_roots):continue
        assert current.resolve(strict=True)==current and str(current)not in inputs
        observed={'physical':physical(current),**pin(current.read_bytes())}
        assert {k:observed[k]for k in('bytes','sha256')}=={k:r[k]for k in('bytes','sha256')}
        assert stat.S_IMODE(observed['physical'][2])==r['mode']
        h=r['physical'];assert isinstance(h,dict) and set(h)in(set(historical_fields),set(historical_fields+('st_uid','st_gid')))
        old=[int(h[k])for k in historical_fields]
        assert stat.S_ISREG(old[2]) and old[3]==1 and old[4]==r['bytes'] and stat.S_IMODE(old[2])==r['mode']
        inputs[str(current)]=observed;selected_sources.add(source)
    assert len(set(by_source.values()))==len(by_source)
    def mapped(path):
        key=str(Path(path));assert key in selected_sources,('missing selected original',key);return by_source[key]
    def tree(path):
        old=Path(path);matches=[(Path(k),v)for k,v in by_source.items()if Path(k).is_relative_to(old)]
        assert matches,('missing original tree',str(old))
        anchor,current=matches[0];target=current
        for _ in anchor.relative_to(old).parts:target=target.parent
        assert target.is_relative_to(root) and target.resolve(strict=True)==target and target.is_dir()
        assert all(v==target/k.relative_to(old)for k,v in matches)
        return target
    F=tree(OLD_F);Q=tree(old_q);N=tree(old_n);W=N/'work';mse=tree(old_mse);task=tree(old_task)
    image=mapped(old_native/'heptatorch');client=tree(old_client);A=tree(OLD_F/'qualification-v1/axis-inputs')
    assert pin(image.read_bytes())=={'bytes':14442496,'sha256':'aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f'}
    assert pin((Q/'report.json').read_bytes())=={'bytes':29850,'sha256':'0a8067893c12a5bf24a837b03589455613d01e7a053bc5b60a573ce234815518'}
    assert pin((N/'report.json').read_bytes())=={'bytes':18614,'sha256':'e63fc3779f415a830f43ec7f47b188db5ae58a577367fa49efcdfabad5935b61'}
    for old in selected_roots:
        current=tree(old)
        assert all(str(p)in inputs for p in current.rglob('*')if p.is_file())
    auxiliary=[Path(__file__).resolve(),a.manifest.resolve(),packet/'offline.py',packet/'source/targeted/before.py',packet/'source/targeted/replay_targeted_portable_v1.py',packet/'source/targeted/derivation.json',packet/'derivation/before.py',packet/'derivation/after.py',packet/'derivation/replacements.json',packet/'derivation/report.json',packet/'source/transport/verify_mode_constructor_transport_v1.py']
    for path in auxiliary:
        observed={'physical':physical(path),**pin(path.read_bytes())};assert str(path)not in inputs or inputs[str(path)]==observed;inputs[str(path)]=observed
    assert pin((packet/'offline.py').read_bytes())=={'bytes':1022,'sha256':'9441c2172dd6b0d571a84ebec3fb4f7046121e49e015438a51cbd4d059f6b17d'}
    processes=[];inverses=[];populations=[];started=time.monotonic()
    def load(path):return json.loads(path.read_bytes())
    def execute(name,script,args,expected=0):
        control=out/'controls'/name;control.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,'-I','-S','-B',str(packet/'offline.py'),'--sha256',pin(script.read_bytes())['sha256'],str(script),*map(str,args)]
        save(control/'request.json',{'argv':argv,'cwd':str(out),'timeout_seconds':180,'stdin_bytes':0,'native_Torch_compiler_allowed':False})
        t=time.monotonic();r=subprocess.run(argv,cwd=out,input=b'',stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
        save(control/'stdout.bin',r.stdout);save(control/'stderr.bin',r.stderr)
        result={'name':name,'exit_code':r.returncode,'expected_exit_code':expected,'seconds':time.monotonic()-t,'stdout':pin(r.stdout),'stderr':pin(r.stderr),'stdout_EOF':True,'stderr_EOF':True,'process_stopped':True,'timed_out':False}
        save(control/'terminal.json',result);processes.append(result)
        print(json.dumps(result,sort_keys=True),flush=True)
        assert r.returncode==expected and not r.stderr,(name,r.returncode,r.stderr.decode(errors='replace'))
        return out/name
    def equal(a,b):assert load(a)==load(b),(str(a),str(b))
    def equivalent(a,b,volatile=('elapsed_seconds',)):
        x,y=load(a),load(b)
        for k in volatile:x.pop(k,None);y.pop(k,None)
        assert x==y,(str(a),x,y)
    def profile(name,old,bindings,axis=False):
        before=load(old);after=copy.deepcopy(before);after['bindings']=str(bindings)
        if axis:
            wanted={r['name']:{k:r[k]for k in('bytes','sha256')}for r in before['modules']}
            for k in ('image','runtime','build'):after[k]['path']=str(mapped(before[k]['path']))
        else:
            wanted=before['modules']
            for value in after['products'].values():value['path']=str(mapped(value['path']))
        values=[after[k]for k in('image','runtime','build')]if axis else list(after['products'].values())
        for value in values:assert pin(Path(value['path']).read_bytes())=={k:value[k]for k in('bytes','sha256')}
        assert len(wanted)==12 and {q.name:pin(q.read_bytes())for q in bindings.glob('*.py')}==wanted
        reverse=copy.deepcopy(after);reverse['bindings']=before['bindings']
        if axis:
            for k in ('image','runtime','build'):reverse[k]=before[k]
        else:reverse['products']=before['products']
        assert reverse==before
        path=out/'profiles'/name;save(path,after)
        inv={'before_utf8':old.read_text(),'after_utf8':path.read_text(),'only_explicit_paths_changed':True,'whole_JSON_inverse':True,'module_product_numeric_pins_unchanged':True}
        save(out/'profile-inverses'/(name+'.json'),inv);inverses.append(inv);return path
    # Bind the final current12 module bytes to the actual same-image 308 capture.
    recorded=load(Q/'report.json');wanted=recorded['current_client_profile']['modules']
    actual={p.name:pin(p.read_bytes())for p in client.glob('*.py')}
    assert len(actual)==12 and actual==wanted
    assert actual['_tensor.py']=={'bytes':57265,'sha256':'ecd165f3700c831139df345c39d459674e99ede8f1776df51c02de3f4a084d59'}
    assert actual['_functional.py']=={'bytes':18370,'sha256':'427421036c2b72fc3bb159506b5f6c839f7158fefe11e42b85bcc9b050a68ca0'}
    assert actual['nn.py']=={'bytes':54342,'sha256':'74451a5f818750553ca4d7830d0cf48da48cef29c18b5581a8709e1b71e8941c'}
    assert pin(image.read_bytes())=={k:recorded['products']['image'][k]for k in('bytes','sha256')}
    save(out/'client-population.json',{'status':'PASS_FINAL_CURRENT12_BYTES_BOUND_TO_NATIVE308','modules':actual,'recorded_report':pin((Q/'report.json').read_bytes()),'full_profile_path_inverses_follow':True,'frozen11_not_substituted':True})
    # Preserve the original single incorrect expectation and its explicit successor policy.
    fixture=A/'frozen-v1/cases.json';fh='de46620f735f3f2868bd62c11362a566f79d60281989ed01a17de9f2d2010beb'
    for name,script,expected in [('axis-original-policy','compare.py',1),('axis-corrected-policy','compare_policy_v2.py',0),('axis-population','verify_population_binding_v1.py',0)]:
        d=execute(name,A/'source'/script,['--fixture',fixture,'--fixture-sha256',fh,'--native',Q/'axis122-native','--reference',A/'torch-v1/actual-v1','--output',out/name],expected)
        old_name={'axis-original-policy':'axis122-original-policy','axis-corrected-policy':'axis122-corrected-policy','axis-population':'axis122-population'}[name]
        if name!='axis-population':equal(d/'case-comparisons.json',Q/old_name/'case-comparisons.json');equal(d/'report.json',Q/old_name/'report.json')
    ax=execute('axis-wire',A/'source/replay.py',['--capture',Q/'axis122-native','--fixture',fixture,'--fixture-sha256',fh,'--bindings',client,'--output',out/'axis-wire'])
    equal(ax/'cases.json',Q/'axis122-wire/cases.json');equal(ax/'report.json',Q/'axis122-wire/report.json')
    assert load(out/'axis-corrected-policy/report.json')['passed']==122 and load(out/'axis-original-policy/report.json')['passed']==121
    assert [r['id']for r in load(out/'axis-original-policy/case-comparisons.json')if not r['pass']]==['f64axis-v1-093']
    ar=load(ax/'report.json');assert ar['cases']==122 and ar['frames']==18391
    populations.append({'name':'axis122-current12','cases':122,'sessions':122,'frames':18391,'semantic_passed':122,'original_policy_passed':121})
    # MSE93: same image and current12, original observer, plan and reference.
    mp=profile('mse93.json',Q/'profiles/mse93.json',client);plan=mse/'frozen/plans/frozen-plan.json';M=mse/'frozen/source'
    mw=execute('mse93-wire',M/'run.py',['--profile',mp,'--plan',plan,'--observer',M/'observer.py','--replay',Q/'mse93-native','--output',out/'mse93-wire'])
    equal(mw/'case-results.json',Q/'mse93-wire/case-results.json');equivalent(mw/'report.json',Q/'mse93-wire/report.json')
    mc=execute('mse93-compare',M/'compare.py',['--reference',mse/'reference/actual-v1','--native',mw,'--plan',plan,'--output',out/'mse93-compare'])
    equal(mc/'case-comparisons.json',Q/'mse93-compare/case-comparisons.json');equal(mc/'report.json',Q/'mse93-compare/report.json')
    wr,cr=load(mw/'report.json'),load(mc/'report.json');assert wr['cases']==wr['sessions']==cr['passed']==93 and wr['frames']==8519 and cr['compared_fields']==28035
    populations.append({'name':'mse93-current12','cases':93,'sessions':93,'frames':8519,'semantic_passed':93})
    # Load-state 74 values + 18 atomic refusals + one cross-session pair.
    for name,worker,fixture_name,observer_name in [('loadstate74','run.py','plan.json','observer.py'),('loadstate18','run_controls.py','native-controls.json','controls_observer_v2.py')]:
        prof=profile(name+'.json',Q/'profiles'/(name+'.json'),client);plan=task/'frozen-v1'/fixture_name
        wire=execute(name+'-wire',task/'source'/worker,['--profile',prof,'--plan',plan,'--observer',task/'source'/observer_name,'--replay',Q/(name+'-native'),'--output',out/(name+'-wire')])
        equal(wire/'case-results.json',Q/(name+'-wire')/'case-results.json');equivalent(wire/'report.json',Q/(name+'-wire')/'report.json')
        wr=load(wire/'report.json');expected=74 if name=='loadstate74'else 18
        assert wr['cases']==wr['sessions']==expected and wr['frames']==(11145 if expected==74 else 784)
        if expected==74:
            comp=execute(name+'-compare',task/'source/compare.py',['--reference',task/'reference-v1/restored-originals/actual-v1','--native',wire,'--plan',plan,'--output',out/(name+'-compare')])
            equal(comp/'case-comparisons.json',Q/(name+'-compare')/'case-comparisons.json');equal(comp/'report.json',Q/(name+'-compare')/'report.json')
            assert load(comp/'report.json')['passed']==74 and load(comp/'report.json')['compared_fields']==22003
        else:
            comp=execute(name+'-verify',task/'source/verify_controls.py',['--root',wire,'--plan',plan,'--output',out/(name+'-verify')])
            equal(comp/'cases.json',Q/(name+'-verify')/'cases.json');equal(comp/'report.json',Q/(name+'-verify')/'report.json')
            assert load(comp/'report.json')['passed']==18 and load(comp/'report.json')['checks']==182
        populations.append({'name':name+'-current12','cases':expected,'sessions':expected,'frames':wr['frames'],'semantic_passed':expected})
    sp=profile('loadstate-session.json',Q/'profiles/loadstate-session.json',client)
    sw=execute('loadstate-cross-session',task/'source/session_boundary.py',['--profile',sp,'--plan',task/'frozen-v1/session-boundary-v1.json','--replay-worker',task/'source/run.py','--replay',Q/'loadstate-cross-session','--output',out/'loadstate-cross-session'])
    equal(sw/'observation.json',Q/'loadstate-cross-session-wire/observation.json');equal(sw/'report.json',Q/'loadstate-cross-session-wire/report.json')
    sr=load(sw/'report.json');assert sr['cases']==1 and sr['sessions']==2 and sr['frames']==41 and sr['no_copy_command_sent']
    populations.append({'name':'loadstate-cross-session-current12','cases':1,'sessions':2,'frames':41,'semantic_passed':1})
    assert sum(x['cases']for x in populations)==308 and sum(x['sessions']for x in populations)==309 and sum(x['frames']for x in populations)==38880
    # Verify the actual two mode setter frames and preserve the earlier outer assertion failure.
    guard=packet/'source/transport/verify_mode_constructor_transport_v1.py'
    assert pin(guard.read_bytes())=={'bytes':5861,'sha256':'edc69ea15094f39db6fedbbea60abc0cb20314a2df2517884fb99f58b0521883'}
    proof=execute('mode-constructor-transport-proof',guard,['--current',Q/'loadstate-cross-session','--basis',tree(old_basis_cross),'--output',out/'mode-constructor-transport-proof'])
    pr=load(proof/'report.json')
    assert pr['status']=='PASS_TWO_REAL_MODE_FRAMES'and pr['basis_frames']==39 and pr['current_frames']==41 and pr['added_configuration_frames']==2
    assert pr['semantic_equal']and pr['remaining_request_and_response_bytes_equal']and not pr['numeric_policy_changed']
    historical_failure=mapped(old_failed_control/'report.json');historical_stderr=mapped(old_failed_control/'qualification-stderr.bin')
    assert pin(historical_failure.read_bytes())=={'bytes':589,'sha256':'4f7ff92183756c9145266011f08ed618fd67876b68b5d8ce2caa4ea8316a3b67'}
    assert pin(historical_stderr.read_bytes())=={'bytes':499,'sha256':'51fe60f9449a66a697978665dc5554c8298e9cbcb40fe034b16703400069c93b'}
    save(out/'preserved-outer-39-frame-failure.json',{'report':load(historical_failure),'stderr_utf8':historical_stderr.read_text(),'source_report_pin':pin(historical_failure.read_bytes()),'source_stderr_pin':pin(historical_stderr.read_bytes()),'retained':True,'actual_two_setter_frames_verified':True})
    # Frozen old11 regression clients remain their own population and are not substituted by current12.
    numeric=[]
    dag=W/'required-regressions-v10r1/dag64'
    dg=execute('dag64-wire',dag/'source/replay_cases_v2.py',['--root',dag,'--output',out/'dag64-wire'])
    dr=load(dg/'report.json');assert dr['sessions']==64 and dr['frames']==8363 and dr['native_executed']is False
    numeric.append({'name':'dag64-frozen11','cases':64,'sessions':64,'frames':8363,'semantic_passed':64})
    red=W/'required-regressions-v10r1/reduction65'
    rr=execute('reduction65-wire',red/'source/replay_reduction_new_identity_v1.py',['--root',red,'--output',out/'reduction65-wire'])
    r=load(rr/'report.json');assert r['sessions']==65 and r['frames']==5030 and r['native_executed']is False
    numeric.append({'name':'reduction65-frozen11','cases':65,'sessions':65,'frames':5030,'semantic_passed':65})
    rng=W/'required-regressions-v10r1/rng18'
    rw=execute('rng18-wire',rng/'source/replay_v2.py',['--root',rng,'--actual',rng/'native-v1','--output',out/'rng18-wire'])
    rc=execute('rng18-compare',rng/'source/compare.py',['--root',rng,'--native',rng/'native-v1','--torch',rng/'reference-v1','--output',out/'rng18-compare'])
    r,c=load(rw/'report.json'),load(rc/'report.json');assert r['cases']==r['sessions']==c['passed']==18 and r['frames']==1358 and c['raw_word_tolerance']==0
    assert c['complete_generator_state_bytes_compared_per_case']==5056*5 and c['historical_rng18_recovered']is False
    numeric.append({'name':'rng-successor18-frozen11','cases':18,'sessions':18,'frames':1358,'semantic_passed':18,'historical_old18_gap_recovered':False})
    target=W/'targeted-regressions-v10r1'
    original=packet/'source/targeted/before.py';portable=packet/'source/targeted/replay_targeted_portable_v1.py';derivation=load(packet/'source/targeted/derivation.json')
    assert original.read_bytes()==(W/'source/replay_targeted_v1.py').read_bytes()
    assert pin(original.read_bytes())==derivation['before']and pin(portable.read_bytes())==derivation['after']
    text=original.read_text()
    for pair in derivation['replacements']:
        assert text.count(pair['before'])==1;text=text.replace(pair['before'],pair['after'],1)
    assert text.encode()==portable.read_bytes()
    for pair in reversed(derivation['replacements']):assert text.count(pair['after'])==1;text=text.replace(pair['after'],pair['before'],1)
    assert text.encode()==original.read_bytes()
    for suite,cases,frames in [('old8',8,410),('old6',6,207),('linear2',2,164)]:
        d=execute(suite+'-wire',portable,['--root',target,'--suite',suite,'--image',image,'--output',out/(suite+'-wire')])
        r=load(d/'report.json');assert r['status']=='PASS'and r['sessions']==cases and r['frames']==frames and not r['native_executed']
        numeric.append({'name':suite+'-frozen11','cases':cases,'sessions':cases,'frames':frames,'semantic_passed':cases})
    lin=target/'linear2-r1'
    lc=execute('linear2-compare',lin/'source/compare_linear2_v1.py',['--native',lin/'actual-v1/report.json','--reference',lin/'original/reference-report.json','--plan',lin/'original/frozen-plan-v1.json','--output',out/'linear2-compare'])
    lr=load(lc/'report.json');assert lr['status']=='PASS'and lr['passed']==2
    assert sum(x['cases']for x in numeric)==163 and sum(x['sessions']for x in numeric)==163 and sum(x['frames']for x in numeric)==15532
    populations.extend(numeric)
    assert inputs=={path:{'physical':physical(Path(path)),**pin(Path(path).read_bytes())}for path in inputs}
    # The public replay controller itself is a complete reversible derivative.
    sd=packet/'derivation';replacements=load(sd/'replacements.json');derivation=load(sd/'report.json')
    source_before=(sd/'before.py').read_bytes();source_after=(sd/'after.py').read_bytes()
    assert pin(source_before)=={'bytes':23150,'sha256':'7ab6c1be625a3113a2760b38db794b7d9c727aff92ab1297bc8888a7fee21653'}
    assert source_after==Path(__file__).read_bytes()
    assert pin(source_before)==derivation['before'] and pin(source_after)==derivation['after']
    text=source_before.decode();assert len(replacements)==derivation['replacement_count']
    for pair in replacements:
        assert text.count(pair['before'])==1;text=text.replace(pair['before'],pair['after'],1)
    assert text.encode()==source_after
    for pair in reversed(replacements):
        assert text.count(pair['after'])==1;text=text.replace(pair['after'],pair['before'],1)
    assert text.encode()==source_before
    save(out/'inputs-before-after.json',{'files':inputs,'all_complete_bytes_and_physical_unchanged':True})
    result={'schema':'heptatorch.abs-softplus-logsigmoid-joint.current-regressions.portable-replay.v1','status':'PASS_FINAL_CURRENT12_308_AND_FROZEN11_163_WIRE_REPLAY',
      'cases':sum(x['cases']for x in populations),'sessions':sum(x['sessions']for x in populations),'frames':sum(x['frames']for x in populations),
      'populations':populations,'current12':{'cases':308,'sessions':309,'frames':38880},'frozen11':{'cases':163,'sessions':163,'frames':15532},
      'same_image':pin(image.read_bytes()),'source_products_are_a_separate_gate':True,'manifest_file_count':len(rows),'selected_replay_originals':len(selected_sources),
      'final_current12_bytes_bound_to_native_capture':True,'replay_controller_complete_source_inverse':True,'profile_path_inverses':len(inverses),'historical_093_original_policy_failure_preserved':True,'historical_outer39_frame_failure_preserved':True,'two_actual_mode_setter_frames_verified':True,
      'old_RNG18_custody_gap_recovered':False,
      'complete_selected_scientific_inputs_bound':True,'all_original_observers_comparers_and_numeric_expectations_preserved':True,
      'all_complete_requests_responses_consumed':True,'inputs_unchanged':True,'processes':processes,'new_native_Torch_compiler_execution':False,
      'original35_source33_default_qualified':False,'seconds':time.monotonic()-started}
    assert result['cases']==471 and result['sessions']==472 and result['frames']==54412
    save(out/'report.json',result)
    print(json.dumps({k:result[k]for k in('status','cases','sessions','frames','seconds')},sort_keys=True))
if __name__=='__main__':main()
