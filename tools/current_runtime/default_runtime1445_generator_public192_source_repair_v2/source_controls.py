#!/usr/bin/env python3
"""Explicit source-only refusals and entry/finally observations; no Tensor execution."""
import ast
import copy
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types


def need(value,message):
    if not value:raise ValueError('Generator/public192 source controls: '+message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def static(project,arguments,derivation,rewrite,before,original,destination):
    """Exercise complete source inputs and metadata predicates, retaining all originals."""
    rows=[]
    def reject(label,call,contains):
        try:call()
        except ValueError as error:
            need(contains in str(error),'the named predicate rejected '+label)
            rows.append(dict(label=label,status='REJECTED',exception_type='ValueError',message=str(error)))
        else:raise AssertionError('source control accepted '+label)
    g,stage,p=project.derive(*arguments,derivation,rewrite)
    project.metadata(before,g,stage,p,arguments[2],original,destination)
    for index,label,reason in (
        (0,'changed predecessor Generator','two exact failed predecessor'),
        (1,'changed predecessor preflight','two exact failed predecessor'),
        (2,'changed whole owners inverse carrier','fixed owner source transition'),
        (3,'changed original712 witness','fixed owner source transition'),
        (4,'changed actual owners product source','exact two owner source subjects'),
        (5,'changed historical builder','unchanged old builder'),
        (6,'substituted actual portable producer','unchanged old builder'),
        (7,'changed original19459 public192 observer','unchanged old builder')):
        altered=list(arguments);altered[index]=arguments[index]+b'\n'
        reject(label,lambda altered=altered:project.derive(*altered,derivation,rewrite),reason)
    for label,change,reason in (
        ('Generator incomplete inverse endpoints',lambda d:d['generator']['after'].__setitem__('bytes',1),'both complete source endpoints'),
        ('Generator duplicate replacement count',lambda d:d['generator']['edits'][0].__setitem__('count',2),'one explicit nontrivial source transition'),
        ('public192 incomplete inverse endpoints',lambda d:d['public192_preflight']['before'].__setitem__('bytes',1),'both complete source endpoints'),
        ('public192 undeclared source-body endpoint',lambda d:d['public192_preflight']['after'].__setitem__('text',d['public192_preflight']['after']['text']+'\n'),'both complete source endpoints')):
        d=copy.deepcopy(derivation);change(d)
        reject(label,lambda d=d:project.derive(*arguments,d,rewrite),reason)
    # JSON mutations remain valid JSON and reach the exact semantic cross-reference.
    for label,name,change,reason in (
        ('omitted original206 member','preparation.json',lambda x:x['original_files_sha256'].pop(next(iter(x['original_files_sha256']))),'entire original206 declared source domain'),
        ('changed untouched original member','preparation.json',lambda x:x['derived_files_sha256'].__setitem__('tests/bf16_copy/cases.py','0'*64),'entire original206 declared source domain'),
        ('changed original35 denominator','preparation.json',lambda x:x.__setitem__('original_cases',16364),'every unchanged original denominator'),
        ('changed complete2829 denominator','fixture-inputs.json',lambda x:x.__setitem__('matched_files',2828),'entire2829 original fixed validation tree'),
        ('changed actual source identity','resource-preparation.json',lambda x:x.__setitem__('source_sha256','0'*64),'same immutable actual source and ELF'),
        ('changed actual ELF identity','f64-successor-preparation.json',lambda x:x.__setitem__('native_sha256','0'*64),'same immutable actual source and ELF'),
        ('wrong current preflight helper','candidate/tools/current_runtime/successor_admission/run-config.json',lambda x:x['helper_inputs'].__setitem__(project.PREFLIGHT,'0'*64),'current post206 configuration'),
        ('preexisting owners helper','candidate/tools/current_runtime/successor_admission/run-config.json',lambda x:x['helper_inputs'].__setitem__(project.OWNER_HELPER,project.OWNER_INVERSE),'current post206 configuration'),
        ('changed fixed12570 denominator','unique-reference-preparation.json',lambda x:x.__setitem__('files',12569),'all12570 original unique physical reference inputs'),
        ('wrong retained base digest','resource-preparation.json',lambda x:x.__setitem__('predecessor_preparation_sha256','0'*64),'every original exact base and fixture cross-reference'),
        ('wrong unified complete predecessor','unified-preparation.json',lambda x:x['predecessor_preparations']['physical'].__setitem__('bytes',1),'every original predecessor receipt'),
        ('numerical transfer flag','unified-preparation.json',lambda x:x.__setitem__('numerical_qualification_granted',True),'no predecessor numerical qualification')):
        altered=dict(before);value=json.loads(before[name]);change(value);altered[name]=project.encoded(value)
        # Preserve unrelated hash dependencies so each test reaches its named field.
        if name=='fixture-inputs.json':
            b=json.loads(altered['preparation.json']);b['fixture_preparation_sha256']=sha(altered[name]);altered['preparation.json']=project.encoded(b)
            for child,key in (('unique-reference-preparation.json','predecessor_preparation_sha256'),
                              ('resource-preparation.json','predecessor_preparation_sha256'),
                              ('f64-successor-preparation.json','base_preparation_sha256')):
                x=json.loads(altered[child]);x[key]=sha(altered['preparation.json']);altered[child]=project.encoded(x)
            u=json.loads(altered['unified-preparation.json'])
            for label2,file2 in (('base','preparation.json'),('physical','unique-reference-preparation.json'),
                                 ('resource','resource-preparation.json'),('f64','f64-successor-preparation.json')):
                u['predecessor_preparations'][label2]['bytes']=len(altered[file2]);u['predecessor_preparations'][label2]['sha256']=sha(altered[file2])
            altered['unified-preparation.json']=project.encoded(u)
        reject(label,lambda altered=altered:project.metadata(altered,g,stage,p,arguments[2],original,destination),reason)
    reject('same predecessor and successor directory',lambda:project.metadata(before,g,stage,p,arguments[2],original,original),'separate absolute predecessor and successor roots')
    need(len(rows)==25 and len({r['label']for r in rows})==25,'all distinct source and metadata refusal controls')
    return dict(status='PASS_COMPLETE_SOURCE_AND_METADATA_CONTROLS_ONLY',refusals=rows,refusal_count=len(rows),
        complete_source_positive=True,complete_metadata_positive=True,original206=206,original2829=2829,
        original12570=12570,native_executed=False,Torch_executed=False)


def lifted(raw,function,parent=None,namespace=None):
    """Compile an unchanged complete FunctionDef in a private control namespace."""
    tree=ast.parse(raw)
    nodes=tree.body
    if parent is not None:
        matches=[n for n in nodes if isinstance(n,ast.FunctionDef)and n.name==parent]
        need(len(matches)==1,'one complete outer function');nodes=matches[0].body
    matches=[n for n in nodes if isinstance(n,ast.FunctionDef)and n.name==function]
    need(len(matches)==1,'one complete controlled function')
    node=copy.deepcopy(matches[0]);module=ast.Module(body=[node],type_ignores=[])
    values=dict(namespace or {})
    exec(compile(module,'<complete-source-function-control>','exec',dont_inherit=True,optimize=0),values)
    return values[function]


def context_entry(repository,files,old_preflight,new_preflight,observer_raw):
    """Use the original full observer and unchanged frozen_reader, including its finally."""
    repository=Path(repository)
    need(sha(observer_raw)=='44f6c1ccfc159110c7b298e0654b70a2959191ee0717c541ecca7bd33aaca161',
         'unchanged complete19459 public192 observer')
    namespace=dict(importlib=importlib,sys=sys)
    load=lifted(old_preflight,'load',namespace=namespace)
    observer_path=repository/'tests/current_runtime_public_f64_logical192.py'
    observer=load(observer_path,'source_repair_complete_public192_observer')
    need(files.bind(observer_path,sha(observer_raw))==observer_raw,'physical observer whole bytes')
    names=('cases','common','native','derive736','run736','_current_public_f64_qualification')
    absent=object()
    def state():return(dict((n,sys.modules.get(n,absent))for n in names),sys.path[:],sys.dont_write_bytecode)
    def same(previous):
        modules,path,bytecode=previous
        return sys.path==path and sys.dont_write_bytecode==bytecode and all(sys.modules.get(n,absent)is v for n,v in modules.items())
    def restore(previous):
        modules,path,bytecode=previous;sys.path[:]=path;sys.dont_write_bytecode=bytecode
        for n,v in modules.items():
            if v is absent:sys.modules.pop(n,None)
            else:sys.modules[n]=v
    counts=dict(entered=0,exited=0)
    paths=[]
    class Inputs:
        def bind(self,path,expected=None):
            raw=files.bind(path,expected);paths.append(dict(path=str(Path(path)),bytes=len(raw),sha256=sha(raw)))
            return raw
    inputs=Inputs()
    @contextmanager
    def counted(root,values):
        counts['entered']+=1
        try:
            with observer.frozen_reader(root,values)as reader:yield reader
        finally:counts['exited']+=1
    proxy=types.SimpleNamespace(frozen_reader=counted)
    def chosen(path,name):
        need(Path(path)==observer_path and name=='preflight_public192','unchanged source action observer lookup')
        return proxy
    globals_=dict(ROOT=repository,inputs=inputs,load=chosen,Path=Path,sys=sys,hashlib=hashlib)
    old_action=lifted(old_preflight,'public192','main',globals_)
    new_action=lifted(new_preflight,'public192','main',globals_)
    previous=state();old=old_action()
    need(type(old).__name__=='_GeneratorContextManager'and counts==dict(entered=0,exited=0)
         and not paths and same(previous),'the original action constructed a context and entered none of its body')
    try:json.dumps(old,allow_nan=False)
    except TypeError:pass
    else:raise AssertionError('original unentered context unexpectedly serialized')
    old.gen.close()
    before=state();positive=new_action()
    need(counts==dict(entered=1,exited=1)and same(before)
         and positive['original_context_body_entered']is True
         and positive['original_source_derivation_executed']is True
         and positive['original_context_finally_restored']is True,
         'the unchanged original context really entered and restored all six slots')
    needed={str(repository/'tests/public_f64_logical'/n)for n in (*observer.READER_FILES,*observer.WRAPPER_FILES)}
    need(needed<={r['path']for r in paths},'all six original readers and all three full wrappers actually read')
    class BodyStop(Exception):pass
    before=state()
    try:
        with observer.frozen_reader(repository,inputs)as reader:
            need(reader is sys.modules[names[-1]],'actual original yielded reader before deliberate user-body exception')
            raise BodyStop('intentional source-control body exception')
    except BodyStop:pass
    else:raise AssertionError('deliberate context-body exception was suppressed')
    need(same(before),'the original finally restores the same state on body exception')
    errors=[]
    @contextmanager
    def wrong_reader(root,values):
        with observer.frozen_reader(root,values)as reader:
            yield types.SimpleNamespace(__file__=reader.__file__,__name__=reader.__name__)
    @contextmanager
    def wrong_cleanup(root,values):
        with observer.frozen_reader(root,values)as reader:yield reader
        sys.path.append('__source_control_deliberate_bad_finally__')
    for label,context,message in (
        ('wrong yielded module identity',wrong_reader,'did not yield its physical reader'),
        ('missing final path restoration',wrong_cleanup,'finally did not restore')):
        previous=state();proxy.frozen_reader=context
        try:
            try:new_action()
            except ValueError as error:
                need(message in str(error),'the exact public192 guard rejected '+label)
                errors.append(dict(label=label,exception_type='ValueError',message=str(error)))
            else:raise AssertionError('public192 source control accepted '+label)
        finally:restore(previous)
        need(same(previous),'all private control state restored')
    return dict(status='PASS_ACTUAL_ORIGINAL_CONTEXT_ENTRY_AND_FINALLY_SOURCE_ONLY',
        original_marker_body_entries=0,original_marker_body_exits=0,original_marker_return_type=type(old).__name__,
        actual_positive=positive,all_original_nine_reader_wrapper_inputs_observed=True,
        original_finally_normal_exit_restored=True,original_finally_body_exception_restored=True,
        guard_refusals=errors,guard_refusal_count=2,actual_source_read_events=paths,
        complete_observer_sha256=sha(observer_raw),original33_stage_order_changed=False,
        numerical_assertions_changed=False,native_executed=False,Torch_executed=False)
