#!/usr/bin/env python3
"""Execute only real source environment guards with a declared synthetic fixture.

No Torch, native image, numerical recipe, wheel installation or CI is run.
The real original actual_process()/identity() and the complete frozen
cache_dir() function record the current stdlib process. Wheel/recipe callbacks
are explicitly synthetic and supply no official-provenance qualification.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import types

def need(value,message):
    if not value:raise AssertionError(message)

def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def compile_nodes(nodes,path,environment):
    body=ast.Module(body=copy.deepcopy(nodes),type_ignores=[])
    ast.fix_missing_locations(body)
    exec(compile(body,str(path),'exec',dont_inherit=True,optimize=0),environment)

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    return result

def extract(path):
    raw=path.read_bytes();tree=ast.parse(raw)
    main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main')
    wrapper=next(x for x in main.body if isinstance(x,ast.FunctionDef)and x.name=='capture_then_execute')
    outer=next(x for x in main.body if isinstance(x,ast.Try))
    stop=next(i for i,x in enumerate(outer.body)if isinstance(x,ast.Assign)
        and ast.dump(x.targets[0])=="Attribute(value=Name(id='sys', ctx=Load()), attr='argv', ctx=Store())")
    initialization=outer.body[:stop]
    need(len(initialization)==10,'complete actual initialization block')
    need(ast.unparse(outer.finalbody[0])=="context['final_process'] = custody.actual_process(target)",
         'actual final process record is the first finally statement')
    return raw,wrapper,initialization,outer.finalbody[0]

def read_guards(path):
    tree=ast.parse(path.read_bytes())
    main=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='read_reference')
    first=next(i for i,x in enumerate(main.body)if isinstance(x,ast.Assign)
        and ast.unparse(x)=="actual = context['actual_process']")
    last=next(i for i,x in enumerate(main.body[first:],first)
        if isinstance(x,ast.Assign)and ast.unparse(x).startswith("intent = inputs.json("))
    return main.body[first:last]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    root=args.root.resolve(strict=True);out=args.output.absolute()
    need(not out.exists()and not out.is_symlink(),'fresh mechanical output')
    out.mkdir()
    ref=root/'reference/repository/tests/successor2044_owned_sgd_reference_v1'
    native=root/'native/repository/tests/successor2044_owned_sgd_v1'
    before_pin=lambda path:pin(path.read_bytes())
    custody_path=root/'reference/repository/tests/pinned_reference_custody.py'
    custody=load(custody_path,'mechanical_real_original_process_identity')
    need(before_pin(custody_path)['sha256']=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e',
         'complete original real-process helper')
    common=load(ref/'common.py','mechanical_existing_common')
    sys.path.insert(0,str(ref))
    from record_io import Inputs
    refraw,wrapper,initialization,finalnode=extract(ref/'reference_runner.py')
    natraw,nwrapper,ninit,nfinal=extract(native/'reference_runner.py')
    representation=lambda x:ast.dump(ast.Module(body=x,type_ignores=[]),include_attributes=False)
    need(representation([wrapper])==representation([nwrapper])
         and representation(initialization)==representation(ninit)
         and representation([finalnode])==representation([nfinal]),
         'both actual wrappers retain identical complete environment/execute bodies')
    guards=read_guards(ref/'custody_reader.py')
    need(representation(guards)==representation(read_guards(native/'custody_reader.py'))
         ==representation(read_guards(native/'reference_custody.py')),
         'all three complete new reader environment/identity guard blocks are identical')
    cache_path=root/'frozen-cache-dir-utils.py';cache_raw=cache_path.read_bytes()
    need(pin(cache_raw)['sha256']=='e009cb55b15513c48d84e02d1d3b498cce90f8b33cc000697dbbbc751d92e24b',
         'full frozen upstream helper identity')
    cache_function=next(x for x in ast.parse(cache_raw).body if isinstance(x,ast.FunctionDef)and x.name=='cache_dir')
    cache_env=dict(os=os)
    compile_nodes([cache_function],cache_path,cache_env)
    saved_environment=dict(os.environ);old_orig=list(sys.orig_argv);old_cwd=Path.cwd()
    results=[]
    modes=['declared-cache','post-add','post-remove-base','post-change-base','post-change-cache',
           'initial-extra','during-recipe-extra']
    try:
        for phase in('original24','schedule5','compare5'):
            for mode in modes:
                case=out/(phase+'-'+mode);case.mkdir()
                os.chdir(case);os.environ.clear();os.environ.update(custody.BASE_ENVIRONMENT)
                target=case/'synthetic-recipe.py';target.write_text('# no numerical recipe or Torch imported\n')
                capsule=case/'reference-custody';capsule.mkdir()
                report=case/'observations.json'
                provenance={'status':'PASS','checks':{str(i):True for i in range(11)}}
                provenance_path=case/'observations-provenance.json'
                provenance_path.write_text(json.dumps(provenance,sort_keys=True)+'\n')
                token=object();returned=[dict(PROVENANCE=provenance,torch=token)]
                context=dict(execute_calls=0,support_import=dict(calls=1,returned=True,
                    provenance_file=pin(provenance_path.read_bytes())))
                calls=[];inputs=Inputs();actual_helper=custody.actual_process
                def record_reference(repository,directory,torch,value,local):
                    need(repository==case and directory==capsule and torch is token
                         and value==provenance and local is False,'unchanged callback arguments')
                    value=dict(actual_process=actual_helper(target),synthetic=True)
                    (capsule/'reference-inputs.json').write_text(json.dumps(value,sort_keys=True)+'\n')
                    return value
                def capture_wheel(repository,directory,actual):
                    return dict(actual_process=copy.deepcopy(actual),synthetic=True)
                def finish_wheel(state,actual):
                    need(state['actual_process']==actual,'synthetic full process postcondition')
                def original_execute(*values,**keywords):
                    need(values==(token,)and keywords=={'fixture':phase},'exact original function arguments')
                    calls.append(dict(args_same_identity=True,keyword=phase))
                    if mode=='during-recipe-extra':os.environ['UNDECLARED_OWNED_SGD_TEST']='1'
                    return token
                fake=types.SimpleNamespace(BASE_ENVIRONMENT=custody.BASE_ENVIRONMENT,
                    actual_process=actual_helper,finish_torch_capture=lambda state:None,
                    record_reference=record_reference,capture_wheel_entities=capture_wheel,
                    finish_wheel_entities=finish_wheel)
                environment=dict(custody=fake,target=target,context=context,old_orig_argv=old_orig,
                    ROOT=case,os=os,sys=sys,capsule=capsule,need=need,capture={},
                    returned_support=returned,inputs=inputs,report_path=report,pin=pin,
                    json=json,original_execute=original_execute)
                if mode=='initial-extra':os.environ['UNDECLARED_OWNED_SGD_TEST']='1'
                error=None;result=None;guard_result=None
                try:
                    compile_nodes(initialization,ref/'reference_runner.py',environment)
                    # Exercise the complete pinned cache function, not an imitation.
                    need(cache_env['cache_dir']()==str(capsule/'torchinductor-cache'),'real upstream declared cache path')
                    if mode=='post-add':os.environ['UNDECLARED_OWNED_SGD_TEST']='1'
                    elif mode=='post-remove-base':del os.environ['LANG']
                    elif mode=='post-change-base':os.environ['LANG']='not-the-fixed-locale'
                    elif mode=='post-change-cache':os.environ['TORCHINDUCTOR_CACHE_DIR']=str(case/'other-cache')
                    compile_nodes([wrapper],ref/'reference_runner.py',environment)
                    result=environment['capture_then_execute'](token,fixture=phase)
                except AssertionError as exc:
                    error=str(exc)
                finally:
                    compile_nodes([finalnode],ref/'reference_runner.py',environment)
                if mode=='declared-cache':
                    need(error is None and result is token and len(calls)==1
                         and context['whole_original_installed_before_after_complete']is True,
                         'positive guard delegates once and preserves return identity')
                    reader=dict(context=context,custody=custody,output=case,ROOT=case,
                        runner={'pid':os.getpid()},command=old_orig,inputs=inputs,
                        file_identity=lambda p,i:custody.identity(p),Path=Path,target=target,need=need)
                    compile_nodes(guards,ref/'custody_reader.py',reader)
                    guard_result='PASS_COMPLETE_ORIGINAL_READER_ENVIRONMENT_BLOCK'
                    need(context['initial_process']['environment']==custody.BASE_ENVIRONMENT
                         and context['actual_process']['environment']==dict(custody.BASE_ENVIRONMENT,
                             TORCHINDUCTOR_CACHE_DIR=str(capsule/'torchinductor-cache'))
                         and 'ATEN_CPU_CAPABILITY'not in os.environ,'only one declared cache key')
                else:
                    need(error is not None,'all undeclared transitions fail')
                    need(len(calls)==(1 if mode=='during-recipe-extra'else 0),'guard failure precedes synthetic recipe except explicit during-recipe case')
                    need(context['final_process']['environment']==dict(os.environ),'final actual changed state retained')
                    if mode.startswith('post-'):
                        need(context['actual_process']['environment']==dict(os.environ),'post-import rejected state retained before assertion')
                    if mode=='initial-extra':
                        need('initialized_process'not in context and 'TORCHINDUCTOR_CACHE_DIR'not in os.environ,
                             'dirty initial environment refused without initialization')
                need(sys.orig_argv==old_orig and inputs.recheck()==[],'actual OS argv and all bound fixture inputs unchanged')
                results.append(dict(phase=phase,mode=mode,error=error,recipe_callbacks=len(calls),
                    context=context,reader_guard=guard_result,fixture_only=True))
    finally:
        os.environ.clear();os.environ.update(saved_environment);os.chdir(old_cwd)
    need(sys.orig_argv==old_orig,'real OS invocation never assigned or rewritten')
    result=dict(status='PASS_ACTUAL_SOURCE_ENVIRONMENT_GUARDS_MECHANICAL_ONLY',
        cases=len(results),positive=3,negative=18,wrappers=[pin(refraw),pin(natraw)],
        original_process_helper=pin(custody_path.read_bytes()),official_cache_helper=pin(cache_raw),
        complete_actual_callback_AST=True,complete_actual_initialization_AST=True,
        full_reader_guard_AST=True,results=results,
        no_Torch_import_or_numerical_recipe=True,no_native_or_H_or_CI=True,
        original_failed_environment_keys_still_unknown=True,official_reference_qualification=False)
    (out/'report.json').write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='results'},sort_keys=True))

if __name__=='__main__':main()
