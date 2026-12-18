"""Finite source, custody and process controls. No HIA/Torch is started."""
import argparse, ast, copy, contextlib, hashlib, importlib.util, io, json, os, shutil, sys, types
from pathlib import Path
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('consumer','fixed','old-builder','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();a.output.mkdir(exist_ok=False)
    K=load(a.consumer/'custody.py','control_K');D=load(a.consumer/'derivation.py','control_D')
    B=load(a.consumer/'build.py','control_B');R=load(a.consumer/'binding.py','control_R')
    initial=K.census(a.consumer);locksha=K.pin(K.read(a.consumer/'inputs.json')[0])['sha256']
    rows=[];children=0
    def need(v,label):
        if not v:raise AssertionError(label)
    def yes(n,f):
        v=f();rows.append(dict(name=n,kind='accept',passed=True));return v
    def no(n,f):
        try:f()
        except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as e:
            rows.append(dict(name=n,kind='reject',passed=True,error_type=type(e).__name__,message=str(e)));return
        raise AssertionError('mutation accepted: '+n)
    yes('whole eight-file immutable consumer',lambda:need(len(K.bootstrap(a.consumer,locksha)[1])==8,'eight files'))
    yes('both complete outer producer inverses',lambda:D.verify_outer(K,a.consumer))
    derived,proof=D.derive_backend(a.old_builder.read_bytes(),(a.fixed/'fixed-a7-cold/builder_adapter.py').read_bytes())
    yes('original builder whole inverse and all six complete helpers',lambda:need(proof['historical_parent_binding_executed'] is False and len(proof['unchanged_complete_original_helpers'])==6,'six original helpers'))
    original_binding=(a.fixed/'fixed-a7-cold/binding.py').read_bytes()
    artifact,artifactproof=D.derive_artifact_reader(original_binding)
    yes('artifact whole inverse with96 artifacts and38 inputs',lambda:need(artifactproof['all96_artifacts_and38_actual_inputs_retained'] is True and len(artifactproof['unchanged_complete_original_helpers'])==len(D.basis().definitions(original_binding))-1,'all original helpers except explicit entry'))
    original_context=a.output/'original-context/repository/tools/current_runtime/basis/build.py'
    original_context.parent.mkdir(parents=True,exist_ok=False);K.save(original_context,a.old_builder.read_bytes())
    O=types.ModuleType('original_process_control');O.__file__=str(original_context)
    exec(compile(derived,str(a.old_builder)+':control-derived','exec',dont_inherit=True,optimize=0),O.__dict__);O.ROOT=a.output
    AR=types.ModuleType('original_process_reader_control');AR.__file__=str(a.fixed/'fixed-a7-cold/binding.py')
    exec(compile(artifact,'complete-derived-original-artifact-reader','exec',dont_inherit=True,optimize=0),AR.__dict__)
    paths={n:str(a.output/n) for n in ('source_package','prepared','successor_consumer','successor_prepared','successor_module','e891_consumer','e891_prepared','e891_module','writer_basis')}
    paths['parent_consumer']=str(a.fixed/'fixed-a7-cold')
    context=dict(paths=paths,parent_report_sha256='a'*64,successor_report_sha256='b'*64,e891_report_sha256='c'*64,consumer_lock_sha256=locksha)
    target=a.output/'unexecuted-cold'
    plan=B.command_plan(context,target,sys.executable)
    expected=load(a.fixed/'fixed-a7-cold/build.py','unchanged_command_plan').command_plan(Path(paths['prepared']),Path(paths['source_package']),target,'a'*64,K.PARENT_CONSUMER_LOCK,sys.executable)
    part=expected['commands']['partition']['argv']
    part[part.index('typed-leaf-overlap3478-v1')]='f64-autograd-factory3485-v1';part[part.index('hiaoverlap3478')]='hiafactory3485'
    for phase in ('before','after'):
        cmd=[sys.executable,'-I','-S','-B',str(Path(paths['successor_consumer'])/'source.py')]
        roles={'parent_consumer':paths['parent_consumer'],'parent_source_package':paths['source_package'],'parent_prepared':paths['prepared'],'e891_consumer':paths['e891_consumer'],'e891_prepared':paths['e891_prepared'],'e891_module':paths['e891_module'],'successor_module':paths['successor_module'],'writer_basis':paths['writer_basis'],'expected_parent_report_sha256':'a'*64,'expected_e891_report_sha256':'c'*64,'expected_inputs_sha256':K.SUCCESSOR_SOURCE_LOCK,'output':paths['successor_prepared']}
        for n,v in roles.items():cmd.extend(['--'+n.replace('_','-'),v])
        cmd.extend(['--verify','--result-output',str(target/'source-replays'/phase/'result.json')])
        expected['commands']['source-'+phase]=dict(argv=cmd,timeout_seconds=1200)
    yes('complete five argv vectors, cwd and original1200/1200/1800 deadlines',lambda:need(K.same(plan,expected),'entire original commands'))
    K.save(a.output/'unexecuted-command-plan.json',plan)
    yes('exact21GiB initial and20GiB running byte boundaries',lambda:need(B.disk_result(21<<30,True)['passed'] is True and B.disk_result((21<<30)-1,True)['passed'] is False and B.disk_result(20<<30,False)['passed'] is True and B.disk_result((20<<30)-1,False)['passed'] is False,'strict floor'))
    for n,x,i in [('bool',True,True),('float',float(21<<30),True),('negative',-1,False),('nonbool-initial',21<<30,1)]:
        no('disk domain '+n,lambda x=x,i=i:B.disk_result(x,i))
    flags=('compiler_executed','native_application_executed','Torch_executed','historical_parent_binding_executed','historical_qualification_transferred','runtime_qualified','full_argument_domain_qualification','full_pytorch_rewrite_complete')
    ctx={'successor_report':{'explicit_scope':'synthetic interface value only','count':3485}}
    synthetic={'schema':'heptatorch.portable3485-factory.complete-source-replay.v1','status':'PASS_COMPLETE_FACTORY3485_SOURCE_REPLAY_ONLY','source':K.SOURCE,'parent_source':K.E891_SOURCE,'base_source':K.PARENT_SOURCE,'all_original_fields_and_physical_identities_equal':True,'complete_original_result':ctx['successor_report'],'all_five_original_cli_readbacks':{n:{} for n in ('source','writer-routes','source-relations','writer-controls','dispatch-domain')},**{n:False for n in flags}}
    yes('synthetic source result discriminator only',lambda:B.source_check(K,ctx,synthetic))
    for n in flags:
        v=copy.deepcopy(synthetic);v[n]=True
        no('no qualification transfer '+n,lambda v=v:B.source_check(K,ctx,v))
    for n,mut in [
        ('missing gate',lambda v:v['all_five_original_cli_readbacks'].pop('dispatch-domain')),
        ('extra gate',lambda v:v['all_five_original_cli_readbacks'].__setitem__('extra',{})),
        ('base/e891 confusion',lambda v:v.__setitem__('parent_source',K.PARENT_SOURCE)),
        ('factory source substitution',lambda v:v.__setitem__('source',K.E891_SOURCE)),
        ('source byte bool',lambda v:v['source'].__setitem__('bytes',True)),
        ('physical equality int',lambda v:v.__setitem__('all_original_fields_and_physical_identities_equal',1)),
        ('report numeric type',lambda v:v['complete_original_result'].__setitem__('count',3485.0))]:
        v=copy.deepcopy(synthetic);mut(v)
        no('synthetic full result '+n,lambda v=v:B.source_check(K,ctx,v))
    prior_mask=os.umask(0o077);prior_argv=sys.argv
    try:
        def ordinary_main():
            need(sys.argv==['ordinary-only-control'],'original argv')
            (a.output/'ordinary-created.txt').write_bytes(b'ordinary file, no compiler or HIA\n')
        receipt=yes('actual022 creation and original077 restoration',lambda:B.run_backend(K,types.SimpleNamespace(main=ordinary_main),['ordinary-only-control']))
        yes('strict complete creation receipt',lambda:R.check_creation_receipt(K,receipt))
        need((a.output/'ordinary-created.txt').stat().st_mode&0o777==0o644 and sys.argv is prior_argv and os.umask(0o077)==0o077,'actual mode and restored process state')
        def fail_main():
            (a.output/'ordinary-failed-created.txt').write_bytes(b'preserved failure original\n')
            raise ValueError('explicit ordinary backend failure')
        no('actual failure still restores umask and argv',lambda:B.run_backend(K,types.SimpleNamespace(main=fail_main),['failure-control']))
        need(os.umask(0o077)==0o077 and sys.argv is prior_argv,'actual failure process state restored')
    finally:os.umask(prior_mask)
    K.save(a.output/'creation-receipt.json',receipt)
    for n,bad in [('requested_umask',True),('inherited_umask',True),('mask_before_restore',0o077),('observed_restored_umask',0o022),('backend_returned_normally',1),('original_argv_restored',False)]:
        v=copy.deepcopy(receipt);v[n]=bad
        no('creation receipt '+n,lambda v=v:R.check_creation_receipt(K,v))
    v=copy.deepcopy(receipt);v['extra']='bad';no('creation receipt extra field',lambda:R.check_creation_receipt(K,v))
    processdir=a.output/'ordinary-processes';processdir.mkdir()
    cmd=[sys.executable,'-I','-S','-B','-c','print("complete ordinary supervisor control",flush=True)']
    prior_mask=os.umask(0o022)
    try:
        terminal=yes('one real ordinary child through original run',lambda:O.run(cmd,processdir/'success',1200));children+=1
        observed=yes('full original request terminal and dual stream reader',lambda:AR.process(K,processdir/'success',cmd,a.output,1200,terminal))
        visible=io.StringIO()
        with contextlib.redirect_stdout(visible):
            no('original failed child retains terminal and streams',lambda:O.run([sys.executable,'-I','-S','-B','-c','import sys;print("failure-prefix",flush=True);sys.exit(3)'],processdir/'failure',1200));children+=1
        K.save(a.output/'failed-stage-visible-output.txt',visible.getvalue().encode())
        fail=K.parse_json(K.read(processdir/'failure/terminal.json')[0])
        need(type(fail['exit_code']) is int and fail['exit_code']==3 and fail['stdout_EOF'] is True and fail['stderr_EOF'] is True,'actual failure preserved')
    finally:os.umask(prior_mask)
    for n,bad in [('exit_code',True),('pid',True),('stdout_EOF',1),('stderr_EOF',False),('timed_out',True)]:
        directory=processdir/('mutation-'+n);shutil.copytree(processdir/'success',directory)
        v=copy.deepcopy(terminal);v[n]=bad;(directory/'terminal.json').write_bytes(K.json_bytes(v));(directory/'terminal.json').chmod(0o644)
        no('original process rejects '+n,lambda directory=directory,v=v:AR.process(K,directory,cmd,a.output,1200,v))
    no('original request deadline',lambda:AR.process(K,processdir/'success',cmd,a.output,1199,terminal))
    no('original request argv',lambda:AR.process(K,processdir/'success',cmd+['extra'],a.output,1200,terminal))
    inverse0=K.parse_json(K.read(a.consumer/'producer-inverses.json')[0])
    for i,(n,mut) in enumerate([
        ('count bool',lambda v:v['files']['build.py']['inverse']['stages'][0].__setitem__('count',True)),
        ('input offset',lambda v:v['files']['build.py']['inverse']['stages'][0]['input_positions'].__setitem__(0,0)),
        ('output offset bool',lambda v:v['files']['build.py']['inverse']['stages'][0]['output_positions'].__setitem__(0,True)),
        ('old sha',lambda v:v['files']['binding.py']['inverse']['original'].__setitem__('sha256','0'*64)),
        ('new bytes',lambda v:v['files']['binding.py']['inverse']['derived'].__setitem__('bytes',1)),
        ('helper population',lambda v:v['files']['build.py']['unchanged_complete_functions'].append('invented')),
        ('scope',lambda v:v.__setitem__('scope','RUNTIME_QUALIFIED')),
        ('missing original',lambda v:v['files'].pop('binding.py'))]):
        directory=a.output/('inverse-mutation-%02d'%i);shutil.copytree(a.consumer,directory)
        v=copy.deepcopy(inverse0);mut(v);(directory/'producer-inverses.json').write_bytes(K.json_bytes(v));(directory/'producer-inverses.json').chmod(0o644)
        no('entire inverse '+n,lambda directory=directory:D.verify_outer(K,directory))
    bad=a.output/'whole-producer-mutation';shutil.copytree(a.consumer,bad)
    with (bad/'build.py').open('ab') as stream:stream.write(b'\n# unapproved byte\n')
    no('entire current build mutation',lambda:D.verify_outer(K,bad))
    no('immutable caller lock',lambda:K.bootstrap(a.consumer,'0'*64))
    phys=a.output/'physical';phys.mkdir();(phys/'mode').write_bytes(b'mode');(phys/'mode').chmod(0o600)
    no('mode0600 cannot replace0644',lambda:K.read(phys/'mode',mode=0o644))
    (phys/'symlink').symlink_to(phys/'mode');no('linked source',lambda:K.read(phys/'symlink'))
    os.link(phys/'mode',phys/'hardlink');no('multiple link source',lambda:K.read(phys/'hardlink'))
    need(K.same(initial,K.census(a.consumer)),'all production inputs unchanged')
    result={'schema':'heptatorch.factory3485.cold-source-interface-controls.v1','status':'PASS_FINITE_SOURCE_AND_ORDINARY_PROCESS_CONTROLS_ONLY','positive':sum(r['kind']=='accept' for r in rows),'rejected':sum(r['kind']=='reject' for r in rows),'rows':rows,'actual_ordinary_python_children':children,'compiler_executed':False,'HIA_executed':False,'Torch_executed':False,'full_source_chain_executed':False,'full_cold_binding_executed':False,'current_source_inputs':initial,'whole_builder_inverse':proof,'whole_artifact_reader_inverse':artifactproof,'whole_outer_producer_inverses':D.verify_outer(K,a.consumer),'actual_process_readback':observed,'all_production_inputs_unchanged':True}
    K.save(a.output/'report.json',result)
    print(json.dumps({n:result[n] for n in ('status','positive','rejected','actual_ordinary_python_children')},sort_keys=True),flush=True)
if __name__=='__main__':main()
