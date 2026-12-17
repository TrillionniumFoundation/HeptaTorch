#!/usr/bin/env python3
"""Exercise actual public192 context entry, exact inputs and failure cleanup."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import types

def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);return module

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--consumer',type=Path,required=True);p.add_argument('--repository',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need=lambda ok,why: None if ok else (_ for _ in ()).throw(ValueError(why))
    need(not a.output.exists(),'fresh complete control output')
    a.output.mkdir(parents=True)
    C=load(a.consumer,'public192_actual_context_controls')
    source=a.repository.resolve(strict=True);original=(source/C.READER).read_bytes()
    need(C.sha(original)==C.ORIGINAL_READER,'complete fixed original consumer source')
    rows=[];old_path=sys.path[:];old_bytecode=sys.dont_write_bytecode
    absent=object();old={n:sys.modules.get(n,absent) for n in C.NAMES}
    sentinel={n:types.ModuleType('existing_'+n) for n in C.NAMES}
    def restored():
        need(sys.path==old_path and sys.dont_write_bytecode==old_bytecode,'caller path and bytecode restored')
        need(all(sys.modules.get(n,absent) is sentinel[n] for n in C.NAMES),'all six caller module objects restored')
    def save(name,value):
        (a.output/name).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
    def failure(name,action,reason,classes=(ValueError,)):
        try:action()
        except classes as error:
            need(reason in str(error),'the intended control failed for its exact reason')
            rows.append(dict(name=name,status='REJECTED',exception=type(error).__name__,message=str(error)))
            restored()
        else:raise ValueError('accepted invalid source control: '+name)
    for name,value in sentinel.items():sys.modules[name]=value
    try:
        # This reproduces the old gate's precise lazy call on the actual original.
        observer=load(source/C.READER,'actual_original_public192_lazy_control')
        old_inputs=C.Inputs();lazy=observer.frozen_reader(source,old_inputs)
        need(type(lazy).__name__=='_GeneratorContextManager' and old_inputs.records=={},
             'returning the original context performs zero source bindings')
        restored()
        lazy.gen.close()
        rows.append(dict(name='original_lazy_gate_reproduction',status='OBSERVED_ZERO_SOURCE_ADMISSION',
                         result_type=type(lazy).__name__,bound_files=0,context_entered=False))
        inputs=C.Inputs();positive=C.verify(source,inputs);inputs.recheck();restored()
        save('canonical-entered.json',positive)
        rows.append(dict(name='complete_original_entry_with_existing_module_objects',status='PASS',
                         sources=len(positive['nine_complete_sources']),
                         executed_modules=len(positive['actual_repo_module_executions'])))
        # Fault occurs after cases/common have really loaded and replaced sentinels.
        class ReadFailure(C.Inputs):
            def __init__(self):super().__init__();self.native_reads=0;self.observed_partial_module_install=False
            def bind(self,path,expected=None):
                raw=super().bind(path,expected)
                if Path(path)==source/'tests/public_f64_logical/native.py':
                    self.native_reads+=1
                    if self.native_reads==3:
                        self.observed_partial_module_install=(sys.modules['cases'] is not sentinel['cases']
                            and sys.modules['common'] is not sentinel['common'])
                        raise OSError('injected read failure after actual two-module entry')
                return raw
        fault=ReadFailure()
        failure('real_partial_entry_failure_restores_all_caller_state',lambda:C.verify(source,fault),
                'injected read failure after actual two-module entry',(OSError,))
        need(fault.observed_partial_module_install,'fault reached the actual partly-entered original context')
        changed=a.output/'changed-wrapper';shutil.copytree(source,changed)
        q=changed/'tests/public_f64_logical/qualify736.py'
        q.write_bytes(q.read_bytes()+b'\n# explicit negative source control\n')
        failure('whole_wrapper_byte_change',lambda:C.verify(changed,C.Inputs()),
                'changed reader requires the complete original source inverse')
        missing=a.output/'missing-wrapper';shutil.copytree(source,missing)
        (missing/'tests/public_f64_logical/qualify736.py').unlink()
        failure('missing_ninth_complete_source',lambda:C.verify(missing,C.Inputs()),
                'qualify736.py',(FileNotFoundError,))
        skipped=a.output/'changed-context';shutil.copytree(source,skipped)
        before=b'        yield modules[names[-1]]';after=b'        yield None'
        need(original.count(before)==1,'one original yielded full qualifier')
        modified=original.replace(before,after,1);(skipped/C.READER).write_bytes(modified)
        def explicit_inverse(relative,raw,bind):
            need(relative==C.READER and raw==modified and raw.count(after)==1,'one exact synthetic negative source inverse')
            restored_bytes=raw.replace(after,before,1)
            need(restored_bytes==original,'whole explicit negative source inverse')
            return restored_bytes,dict(synthetic_negative_control=True,
                whole_file_inverse_exact=True,original_sha256=C.sha(original),actual_sha256=C.sha(raw))
        failure('changed_context_rejected_even_with_whole_source_inverse',
                lambda:C.verify(skipped,C.Inputs(),explicit_inverse),'complete original context body')
        old_torch=sys.modules.get('torch',absent);sys.modules['torch']=types.ModuleType('explicit_synthetic_torch_control')
        try:
            failure('preloaded_Torch_is_not_source_only',lambda:C.verify(source,C.Inputs()),'no preloaded Torch')
        finally:
            if old_torch is absent:sys.modules.pop('torch',None)
            else:sys.modules['torch']=old_torch
        need(sum(r['status']=='REJECTED' for r in rows)==5 and len(rows)==7,'all exact declared control cases')
        save('controls.json',dict(schema='heptatorch.public192.actual-context-source-controls.v1',
            status='PASS_ACTUAL_ORIGINAL_CONTEXT_AND_FIVE_REJECTIONS',
            consumer=C.pin(a.consumer.read_bytes()),original_reader=C.pin(original),rows=rows,
            original_lazy_gate_falsely_accepted_source_type=True,
            actual_entered_original_nine_source_reader_verified=True,
            real_failure_after_two_module_imports_restored_all_caller_state=True,
            native_executed=False,Torch_executed=False,numerical_cases_qualified=0,
            full_pytorch_rewrite_complete=False))
        print(json.dumps(dict(status='PASS_ACTUAL_ORIGINAL_CONTEXT_AND_FIVE_REJECTIONS',
                              positive=1,lazy_original_reproductions=1,rejections=5,native_executed=False,Torch_executed=False)))
    finally:
        sys.path[:]=old_path;sys.dont_write_bytecode=old_bytecode
        for name,value in old.items():
            if value is absent:sys.modules.pop(name,None)
            else:sys.modules[name]=value

if __name__=='__main__':main()
