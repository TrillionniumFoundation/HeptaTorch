"""Capture real Hard-activation calls and original native Owner reads, unchanged."""
import importlib
import math
import os
from pathlib import Path
import resource as actual_resource
import runpy
import sys
from types import MethodType

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from capture_common import Blobs, Inputs, load, need, regular, save_new, sha

CUSTODY = 'fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
HALF = '9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f'
ROLES = ('native','resource-0-0','resource-0-1','resource-1-0','resource-1-1','predecessor-refusal')
FORWARD_COUNTS = {'hardsigmoid':529,'hardswish':529,'leaky_relu':2,'round':4}


def implementation_paths(repository):
    runtime = repository / 'tools/current_runtime'
    paths = set(HERE.glob('*.py')) | set(HERE.glob('*.json'))
    for relative in ('unified_cpu','opt_in_round_strided','opt_in_round_rne',
                     'opt_in_integral_prod','opt_in_count_nonzero'):
        paths.update(p for p in (runtime / relative).iterdir() if p.is_file()
                     and p.suffix in ('.py','.json','.hepta'))
    for relative in ('tests/half_logical','tests/integer_tensor_review/wire',
                     'tests/differentiable_view_native_review'):
        paths.update((repository / relative).glob('*.py'))
    paths.update(repository / relative for relative in (
        'tests/pytorch_oracle.py','tests/pinned_reference_custody.py',
        'compatibility/pytorch-oracle-lock.json','compatibility/upstream-lock.json',
        'compatibility/pytorch-reference-requirements.txt','build/pytorch-install.json',
        'build/pytorch-reference-support-install.json'))
    return sorted(paths)


def logical_bytes(raw, shape, strides, offset, width):
    need(len(shape)==len(strides) and all(type(x) is int and x>=0 for x in shape), 'tensor dimensions')
    need(all(type(x) is int and x>=0 for x in strides) and type(offset) is int and offset>=0,
         'original nonnegative tensor strides and offset')
    count = math.prod(shape)
    chunks=[]
    for index in range(count):
        at, remainder = offset, index
        for size,stride in reversed(tuple(zip(shape,strides))):
            at += (remainder % size) * stride
            remainder //= size
        start=at*width
        need(0<=start<=len(raw)-width, 'complete logical element inside actual physical storage')
        chunks.append(raw[start:start+width])
    return b''.join(chunks)


def address_limit(raw):
    lines=[line for line in raw.decode().splitlines() if line.startswith('Max address space')]
    need(len(lines)==1, 'one full process address-space limit')
    fields=lines[0][len('Max address space'):].split()
    need(len(fields)==3 and fields[2]=='bytes', 'address-space limit units')
    return tuple(-1 if value=='unlimited' else int(value) for value in fields[:2])


class Resource:
    RLIMIT_AS=actual_resource.RLIMIT_AS
    RLIM_INFINITY=actual_resource.RLIM_INFINITY

    def __init__(self,state): self.state=state

    def prlimit(self,pid,kind,limits=None):
        adapter=self.state.by_pid(pid)
        need(adapter.name in ROLES[1:5] and kind==self.RLIMIT_AS, 'original four address-space resource roles')
        before=Path('/proc/%d/limits'%pid).read_bytes()
        result=(actual_resource.prlimit(pid,kind) if limits is None
                else actual_resource.prlimit(pid,kind,limits))
        after=Path('/proc/%d/limits'%pid).read_bytes()
        need(tuple(result)==address_limit(before), 'actual syscall previous limit matches full proc data')
        need(address_limit(after)==(tuple(result) if limits is None else tuple(limits)), 'actual requested limit applied')
        self.state.event(dict(kind='prlimit',session=adapter.name,pid=pid,frame=adapter.frame,
            resource=kind,limits=None if limits is None else list(limits),result=list(result),
            before=self.state.blobs.put(before),after=self.state.blobs.put(after)))
        return result


class Session:
    def __init__(self,state,wire,core,name,image,directory):
        self.state,self.core,self.name=state,core,name
        self.image,self.directory=Path(image).resolve(),Path(directory).resolve()
        self.pid=core.pid
        self.finished=False
        self.run=MethodType(wire.Session.run,self)
        self.error=MethodType(wire.Session.error,self)
        self.read_constant=MethodType(wire.Session.read_constant,self)

    @property
    def frame(self): return self.core.s.frames

    def exchange(self,request):
        need(not self.finished,'native session remains open')
        return self.core.exchange(request)

    def owner(self):
        need(not self.finished,'actual Owner remains observable')
        return self.core.owner()

    def poll(self):
        result=self.core.s.poll()
        if not self.finished:
            self.state.event(dict(kind='poll',session=self.name,pid=self.pid,frame=self.frame,result=result))
        return result

    def close_input(self): return self.core.s.close_input()

    def finish(self):
        need(not self.finished,'one actual normal finish for each native session')
        result=self.core.finish()
        self.finished=True
        self.state.session_rows[self.name]['finish']=result
        return result


class FunctionalProxy:
    def __init__(self,state,actual): self.state,self.actual=state,actual
    def __getattr__(self,name):
        function=getattr(self.actual,name)
        if name not in ('hardsigmoid','hardswish','leaky_relu'): return function
        return lambda *args,**kwargs: self.state.forward(name,function,args,kwargs)


class NNProxy:
    def __init__(self,state,actual):
        self.actual=actual
        self.functional=FunctionalProxy(state,actual.functional)
    def __getattr__(self,name): return getattr(self.actual,name)


class TorchProxy:
    def __init__(self,state,actual):
        self.state,self.actual=state,actual
        self.nn=NNProxy(state,actual.nn)
    def __getattr__(self,name):
        value=getattr(self.actual,name)
        if name=='round': return lambda *args,**kwargs: self.state.forward(name,value,args,kwargs)
        return value


class State:
    def __init__(self,args,qualifier):
        self.repository,self.output=Path(args.repository).resolve(),Path(args.output).resolve()
        self.qualifier=Path(qualifier).resolve()
        self.capture=self.output/'capture'
        self.capture.mkdir(exist_ok=False)
        self.pytorch=self.capture/'pytorch76'
        self.pytorch.mkdir()
        self.inputs=Inputs()
        for path in implementation_paths(self.repository): self.inputs.bind(path)
        self.inputs.bind(self.qualifier)
        need(self.inputs.bind(args.install_report)==self.inputs.bind(self.repository/'build/pytorch-install.json'),
             'same original actual installation receipt')
        self.custody=load(self.repository/'tests/pinned_reference_custody.py','hard_capture_custody',CUSTODY,self.inputs)
        self.actual_script=Path(sys.argv[0]).resolve(strict=True)
        self.inputs.bind(self.actual_script)
        need(self.actual_script==self.qualifier,'actual script is the frozen qualifier')
        self.initial=self.custody.actual_process(self.actual_script)
        self.inputs.bind(self.initial['python']['path'],self.initial['python']['sha256'])
        need(self.initial['cwd']==str(self.repository) and self.initial['flags']['isolated']==1
             and self.initial['flags']['optimize']==0,'actual isolated original reference process')
        self.inputs.bind(self.repository/'tests/half_logical/native.py',HALF)
        sys.path.insert(0,str(self.repository/'tests'))
        self.half=importlib.import_module('half_logical.native')
        need(Path(self.half.__file__).resolve()==self.repository/'tests/half_logical/native.py','pinned Live/Replay module')
        self.blobs=Blobs(self.capture)
        self.resource=Resource(self)
        self.sessions=[]
        self.session_rows={}
        self.events=[]
        self.calls=[]
        self.context=None
        self.real_torch=None
        self.finished=False
        self.import_finished=False
        self.wheel=None
        save_new(self.capture/'begin.json',dict(initial_process=self.initial,
            qualifier=self.inputs.files[str(self.qualifier)],capture_source=self.inputs.files[str(Path(__file__).resolve())]))
        self.import_capture=self.custody.begin_torch_capture(self.pytorch)

    def check_provenance(self,checks):
        need(self.context is None and len(checks)==11 and all(type(v) is bool and v for v in checks.values()),
             'all original eleven actual provenance predicates')
        support=self.repository/'tests/pytorch_oracle.py'
        lock=self.repository/'compatibility/pytorch-oracle-lock.json'
        cwd,argv=Path.cwd(),sys.argv
        try:
            os.chdir(self.output/'oracle/oracle-inputs')
            sys.argv=[str(support),str(self.output/'oracle/NO_NATIVE'),str(self.output/'oracle/oracle-error.json'),str(lock)]
            observed=runpy.run_path(str(support),run_name='hard_actual_original_metadata_capture')
        finally:
            os.chdir(cwd)
            sys.argv=argv
        provenance=observed['PROVENANCE']
        need(provenance['status']=='PASS' and provenance['checks']==checks,'same complete original provenance recapture')
        self.real_torch=observed['torch']
        self.custody.finish_torch_capture(self.import_capture)
        self.import_finished=True
        actual=self.custody.actual_process(self.actual_script)
        receipt=self.custody.record_reference(self.repository,self.pytorch,self.real_torch,provenance,False)
        need(receipt['actual_process']==actual,'complete actual reference process')
        self.wheel=self.custody.capture_wheel_entities(self.repository,self.pytorch,actual)
        self.context=dict(schema='heptatorch.hard-activation.reference-context.v1',local_observed_oracle=False,
            paths=dict(repository=str(self.repository),output=str(self.output),script=str(self.actual_script)),
            initial_process=self.initial,actual_process=actual,qualifier=self.inputs.files[str(self.qualifier)],
            oracle_provenance=provenance,original_observe_checks=checks,
            complete_original_metadata_branch_reexecuted=True,extra_tensor_matrix_executed=False)
        save_new(self.capture/'context.json',self.context)

    def wrap_torch(self,torch):
        need(self.context is not None and torch is self.real_torch,'the same actual Torch module')
        return TorchProxy(self,torch)

    def tensor(self,tensor):
        need(isinstance(tensor,self.real_torch.Tensor),'actual Torch tensor observed')
        storage=tensor.untyped_storage()
        raw=bytes(storage)
        shape=tuple(tensor.shape)
        strides=tuple(tensor.stride())
        offset=int(tensor.storage_offset())
        width=tensor.element_size()
        need(width in (2,4) and str(tensor.dtype) in ('torch.float32','torch.float16','torch.bfloat16'),
             'only original actual tensor encodings')
        logical=logical_bytes(raw,shape,strides,offset,width)
        need(tensor.numel()==math.prod(shape) and len(raw)==storage.nbytes(),'actual full tensor byte extent')
        return dict(dtype=str(tensor.dtype),element_bytes=width,shape=list(shape),strides=list(strides),
            offset=offset,numel=tensor.numel(),version=tensor._version,
            requires_grad=bool(tensor.requires_grad),is_leaf=bool(tensor.is_leaf),is_view=bool(tensor._is_view()),
            python_id=id(tensor),storage_id=int(storage._cdata),storage_data_ptr=storage.data_ptr(),
            storage_bytes=len(raw),physical=self.blobs.put(raw),logical=self.blobs.put(logical))

    def current_case(self):
        path=self.output/'current-case.json'
        return __import__('json').loads(path.read_bytes()) if path.is_file() else None

    def call(self,row):
        row=dict(row,index=len(self.calls))
        self.calls.append(row)
        save_new(self.capture/'torch-events'/('call-%04d.json'%row['index']),row)

    def forward(self,name,function,args,kwargs):
        need(name in FORWARD_COUNTS and len(args)==1,'one original forward Tensor argument')
        need(kwargs==({'negative_slope':-0.25} if name=='leaky_relu' else {}),'exact original forward keyword arguments')
        before=self.tensor(args[0])
        result=function(*args,**kwargs)
        after=self.tensor(args[0])
        need(before==after,'recording confirms unchanged real forward input')
        self.call(dict(kind='forward',operation=name,current_case=self.current_case(),kwargs=kwargs,
                       input=before,input_after=after,output=self.tensor(result)))
        return result

    def backward(self,tensor,gradient,*,observed_leaf,**kwargs):
        need(kwargs in ({},{'retain_graph':True}),'original backward arguments')
        before=self.tensor(tensor)
        seed=self.tensor(gradient)
        leaf_before=self.tensor(observed_leaf)
        need(observed_leaf.is_leaf,'original observed gradient belongs to the real leaf')
        previous_grad=None if observed_leaf.grad is None else self.tensor(observed_leaf.grad)
        row=dict(kind='backward',current_case=self.current_case(),kwargs=kwargs,input=before,gradient=seed,
                 leaf_before=leaf_before,previous_leaf_gradient=previous_grad)
        try:
            result=tensor.backward(gradient,**kwargs)
        except BaseException as error:
            row.update(succeeded=False,exception=dict(type=type(error).__name__,module=type(error).__module__,message=str(error)),
                leaf_after=self.tensor(observed_leaf),observed_leaf_gradient=(None if observed_leaf.grad is None else self.tensor(observed_leaf.grad)))
            self.call(row)
            raise
        row.update(succeeded=True,exception=None,leaf_after=self.tensor(observed_leaf),
            observed_leaf_gradient=(None if observed_leaf.grad is None else self.tensor(observed_leaf.grad)))
        need(result is None,'original Tensor.backward returns None')
        self.call(row)
        return result

    def add_(self,tensor,value):
        need(type(value) is float and value==1.0 and not self.real_torch.is_grad_enabled(),
             'the original four no-grad add_(1.0) calls')
        before=self.tensor(tensor)
        result=tensor.add_(value)
        after=self.tensor(tensor)
        need(result is tensor,'actual in-place operation returns the same real Tensor')
        self.call(dict(kind='add_inplace',operation='Tensor.add_',current_case=self.current_case(),
            value_binary64_word=0x3ff0000000000000,grad_enabled=False,input=before,input_after=after,
            returned_same_tensor=True))
        return result

    def add(self,left,right):
        left_before,right_before=self.tensor(left),self.tensor(right)
        result=left+right
        left_after,right_after=self.tensor(left),self.tensor(right)
        need(left_before==left_after and right_before==right_after,'actual original fanout inputs unchanged')
        self.call(dict(kind='add',operation='Tensor.__add__',current_case=self.current_case(),
            left=left_before,right=right_before,left_after=left_after,right_after=right_after,
            grad_enabled=bool(self.real_torch.is_grad_enabled()),output=self.tensor(result)))
        return result

    def session(self,wire,image,*,directory):
        directory=Path(directory).resolve()
        need(len(self.sessions)<len(ROLES) and directory==self.output/ROLES[len(self.sessions)],
             'exact complete six original native session roles and order')
        name=ROLES[len(self.sessions)]
        self.inputs.bind(image)
        core=self.half.Live(Path(image),wire,directory,self.inputs.bind)
        adapter=Session(self,wire,core,name,image,directory)
        self.sessions.append(adapter)
        self.session_rows[name]=dict(name=name,directory=str(directory),image=self.inputs.files[str(Path(image).absolute())],
                                    pid=adapter.pid,finish=None)
        return adapter

    def by_pid(self,pid):
        found=[s for s in self.sessions if s.pid==pid and not s.finished]
        need(len(found)==1,'one exact actual native session PID')
        return found[0]

    def event(self,row):
        row=dict(row,index=len(self.events))
        self.events.append(row)
        save_new(self.capture/'io-events'/('event-%04d.json'%row['index']),row)

    def status(self,pid):
        session=self.by_pid(pid)
        need(session.name in ROLES[1:5],'one original resource-session status read')
        raw=Path('/proc/%d/status'%pid).read_bytes()
        values=dict(line.split(':',1) for line in raw.decode().splitlines() if ':' in line)
        need(int(values['Pid'].strip())==pid and int(values['Tgid'].strip())==pid,'actual complete native process status')
        self.event(dict(kind='status',session=session.name,pid=pid,frame=session.frame,data=self.blobs.put(raw)))
        return raw.decode()

    def finish_failure(self,error,original_traceback):
        """Persist only the actual prefix; never conceal or convert the exception."""
        errors=[]
        def attempt(role,function):
            try:
                return function()
            except BaseException as failure:
                errors.append(dict(role=role,type=type(failure).__name__,message=str(failure),
                    traceback=__import__('traceback').format_exc()))
                return None
        def finish_import():
            if not self.import_finished:
                self.custody.finish_torch_capture(self.import_capture)
                self.import_finished=True
        attempt('torch-import-stream-finalization',finish_import)
        wheel_after=False
        if self.wheel is not None:
            before_after=self.pytorch/'installed-after.json'
            if not before_after.exists():
                attempt('actual-post-failure-wheel-read',lambda:self.custody.finish_wheel_entities(
                    self.wheel,self.custody.actual_process(self.actual_script)))
            wheel_after=before_after.is_file() and not any(row['role']=='actual-post-failure-wheel-read' for row in errors)
        attempt('already-observed-source-inputs-unchanged',self.inputs.finish)
        attempt('torch-prefix',lambda:save_new(self.capture/'torch-calls-prefix.json',
            dict(status='FAILED_CAPTURE_PREFIX',calls=self.calls,complete_matrix=False)))
        attempt('native-prefix',lambda:save_new(self.capture/'sessions-prefix.json',
            dict(status='FAILED_CAPTURE_PREFIX',sessions=[self.session_rows[s.name] for s in self.sessions],
                 events=self.events,complete_six_sessions=False)))
        attempt('source-prefix',lambda:save_new(self.capture/'source-inputs-prefix.json',self.inputs.files))
        files=[]
        def census():
            for path in sorted(self.output.rglob('*')):
                need(not path.is_symlink() and (path.is_file() or path.is_dir()),'regular actual failed-output prefix')
                if path.is_file():
                    raw,record=regular(path)
                    files.append(dict(path=str(path.relative_to(self.output)),bytes=len(raw),sha256=sha(raw),mode=record['mode']))
        attempt('complete-prefix-file-census',census)
        forward=sum(row['kind']=='forward' for row in self.calls)
        backward=sum(row['kind']=='backward' for row in self.calls)
        arithmetic=sum(row['kind'] in ('add_inplace','add') for row in self.calls)
        missing=[]
        if self.context is None: missing.append('complete-original-eleven-provenance-and-reference-context')
        if self.wheel is None: missing.append('complete-installed-wheel-before')
        if not wheel_after: missing.append('complete-installed-wheel-after')
        if len(self.sessions)!=6 or not all(s.finished for s in self.sessions): missing.append('complete-six-normal-session-finishes')
        if forward!=1064 or backward!=831 or arithmetic!=5: missing.append('complete-original-reference-call-matrix')
        missing.extend(['complete-1044-case-report','complete-2935-expected-index','full-67-predicate-replay'])
        manifest=dict(schema='heptatorch.hard-activation.failed-capture-prefix.v1',status='FAILED_CAPTURE_PREFIX',
            recorded_output=str(self.output),error=dict(type=type(error).__name__,module=type(error).__module__,
                message=str(error),traceback=original_traceback),current_case=self.current_case(),
            initial_process=self.initial,actual_process=None if self.context is None else self.context['actual_process'],
            source_inputs=self.inputs.files,files=files,actual_forward_calls=forward,actual_backward_calls=backward,
            actual_arithmetic_calls=arithmetic,actual_native_sessions=len(self.sessions),resource_events=len(self.events),
            full_installed_wheel_read_after_failure=wheel_after,missing_complete_roles=missing,finalizer_errors=errors,
            successful_capture_completed_before_later_failure=bool(self.finished),
            original_exception_rethrown=True,runtime_qualified=False,complete_matrix=False,full_predicate_replay_performed=False,
            preexisting_failed_capture_repaired=False)
        return attempt('failure-prefix-manifest',lambda:save_new(self.capture/'failure-prefix.json',manifest))

    def finish(self):
        need(not self.finished and self.context is not None,'one complete successful capture')
        need(len(self.sessions)==6 and all(s.finished for s in self.sessions),'all original six sessions ended normally')
        forward={key:0 for key in FORWARD_COUNTS}
        backwards=[]
        arithmetic={'add_inplace':0,'add':0}
        for row in self.calls:
            if row['kind']=='forward': forward[row['operation']]+=1
            elif row['kind']=='backward': backwards.append(row)
            else:
                need(row['kind'] in arithmetic,'only five declared original arithmetic calls')
                arithmetic[row['kind']]+=1
        need(arithmetic=={'add_inplace':4,'add':1},'all five original arithmetic calls recorded')
        need(forward==FORWARD_COUNTS and len(backwards)==831,'all actual forward/backward calls in the original expanded matrix')
        need(sum(row['succeeded'] for row in backwards)==829
             and sum(row['exception'] is not None for row in backwards)==2,'both real saved-version refusals and every successful backward')
        for name in ROLES[1:5]:
            events=[row for row in self.events if row['session']==name]
            need([row['kind'] for row in events]==['prlimit','status','prlimit','poll','prlimit'],
                 'all original resource operations recorded in order')
        need(len(self.events)==20,'complete four resource-event sequences')
        self.custody.finish_wheel_entities(self.wheel,self.custody.actual_process(self.actual_script))
        save_new(self.capture/'torch-calls.json',dict(schema='heptatorch.hard-activation.actual-torch-calls.v1',
            calls=self.calls,forward_counts=forward,backward_calls=831,backward_successes=829,backward_exceptions=2,
            observed_leaf_gradients_after_success=829,
            real_Tensor_objects_returned_without_wrapping=True,actual_autograd_computation_unchanged=True,
            standalone_factory_view_add_and_mutation_calls_intercepted=False,
            standalone_factory_and_view_calls_intercepted=False,
            all_original_arithmetic_calls_intercepted=True,arithmetic_counts=arithmetic,
            coverage='Every original functional activation/round and Tensor.backward call, actual leaf gradients, all four add_(1.0) mutations and the one fanout addition. Factory/view construction is reconstructed from original bytes and integer layout during replay; it is not counted as intercepted Torch calls.'))
        save_new(self.capture/'sessions.json',dict(schema='heptatorch.hard-activation.actual-native-sessions.v1',
            sessions=[self.session_rows[name] for name in ROLES],events=self.events))
        for module in list(sys.modules.values()):
            filename=getattr(module,'__file__',None)
            if filename and Path(filename).is_file() and Path(filename).resolve().is_relative_to(self.repository):
                self.inputs.bind(Path(filename).resolve())
        self.inputs.finish()
        save_new(self.capture/'source-inputs.json',self.inputs.files)
        files=[]
        for path in sorted(self.output.rglob('*')):
            need(not path.is_symlink(),'no symlinks in actual captured output')
            need(path.is_file() or path.is_dir(),'no special files in actual captured output')
            if not path.is_file(): continue
            raw,entity=regular(path)
            files.append(dict(path=str(path.relative_to(self.output)),bytes=len(raw),sha256=sha(raw),mode=entity['mode']))
        manifest=dict(schema='heptatorch.hard-activation.complete-capture.v1',status='COMPLETE_CAPTURE',
            recorded_output=str(self.output),actual_process=self.context['actual_process'],files=files,
            source_inputs=self.inputs.files,native_sessions=6,actual_forward_calls=1064,actual_backward_calls=831,
            actual_backward_successes=829,actual_backward_exceptions=2,
            actual_arithmetic_calls=5,arithmetic_counts=arithmetic,
            all_original_owner_reads_saved=True,all_original_request_response_streams_saved=True,
            full_installed_wheel_captured_before_and_after=True,all_inputs_unchanged=True,
            Torch_executed=True,native_executed=True,full_predicate_replay_performed=False)
        save_new(self.capture/'manifest.json',manifest)
        self.finished=True
        return manifest


def begin(args,qualifier):
    state=State(args,qualifier)
    args._hard_actual_capture_state=state
    return state
