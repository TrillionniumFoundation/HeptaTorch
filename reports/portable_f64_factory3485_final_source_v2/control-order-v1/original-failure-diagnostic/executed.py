#!/usr/bin/env python3
"""Capture a complete original FE-controls readback mismatch; no gate weakening."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

CONSUMER=Path('/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_f64_factory3485_final_source_v1')
PARENT=Path('/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/repository/tools/current_runtime/portable_training3478_cold_v1')
FACTORY=Path('/tmp/heptatorch-final3485-desktop-source-inputs-c10d-v1/fixed/factory_consumer')
SOURCE=Path('/tmp/heptatorch-final3485-desktop-complete-source-c10d-v1')
OUT=Path('/tmp/heptatorch-final3485-desktop-fe-output-diagnostic-c10d-v1')
LOCK='0f67fce8f1a53ed69eeed9e745cb9ade2789508ef473bd267870a78ba66028e7'
COMMON='d6849fc78b0bce9861a4ac09863f208acc8a4745580eb8ad2d17de1401c236ec'

def load(path,name):
    raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    assert path.read_bytes()==raw
    return module

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert not OUT.exists() and OUT.parent.resolve(strict=True)==OUT.parent
    assert hashlib.sha256((CONSUMER/'common.py').read_bytes()).hexdigest()==COMMON
    C=load(CONSUMER/'common.py','_diagnostic_common');K,F,S,consumers=C.bootstrap(PARENT,FACTORY,LOCK)
    OUT.mkdir();K.save(OUT/'executed.py',Path(__file__).read_bytes())
    L=K.load(CONSUMER/'layers.py','_diagnostic_complete_fixed_layers')
    R=K.load(CONSUMER/'final_replay.py','_diagnostic_original_reader')
    spec=L.specifications(C,K,SOURCE,sys.executable)['fe-controls']
    version=L.compatibility(C,K,SOURCE)
    before=C.files(K,SOURCE/'fe-producer','fe',True);target=Path(spec['output'])
    old=R.Outputs;captured=[]
    def differences(left,right,path=(),rows=None):
        if rows is None:rows=[]
        if len(rows)>=64:return rows
        if type(left) is not type(right):
            rows.append(dict(path=list(path),original_type=type(left).__name__,recomputed_type=type(right).__name__));return rows
        if isinstance(left,dict):
            if set(left)!=set(right):rows.append(dict(path=list(path),original_keys=sorted(left),recomputed_keys=sorted(right)))
            for name in sorted(set(left)&set(right)):differences(left[name],right[name],path+(name,),rows)
        elif isinstance(left,list):
            if len(left)!=len(right):rows.append(dict(path=list(path),original_length=len(left),recomputed_length=len(right)))
            for n,(a,b) in enumerate(zip(left,right)):differences(a,b,path+(n,),rows)
        elif left!=right:
            if isinstance(left,str):
                at=next((i for i,(a,b) in enumerate(zip(left,right)) if a!=b),min(len(left),len(right)))
                rows.append(dict(path=list(path),first_different_character=at,original_length=len(left),recomputed_length=len(right),original_excerpt=left[max(0,at-180):at+400],recomputed_excerpt=right[max(0,at-180):at+400]))
            else:rows.append(dict(path=list(path),original=left,recomputed=right))
        return rows
    class Capture(old):
        def accept(self,path,raw):
            actual,row=K.read(path,self.before[str(path.relative_to(self.root))],0o644)
            if actual!=raw:
                assert not captured
                original=K.save(OUT/'original-report.json',actual)
                recomputed=K.save(OUT/'recomputed-report.json',raw)
                a,b=K.parse_json(actual),K.parse_json(raw)
                captured.append(dict(original=original,recomputed=recomputed,original_physical_record=row,
                    json_differences=differences(a,b),raw_bytes_exactly_equal=False))
            return old.accept(self,path,raw)
    R.Outputs=Capture
    failure=None
    try:
        R.execute(K,Path(spec['argv'][4]),L.script_pin(C,K,SOURCE,'fe-controls',spec,version),
            spec['argv'],target,set(spec['files']),K.read(SOURCE/'processes/fe-controls/stdout',mode=0o644)[0],spec['kind'])
    except BaseException:
        failure=traceback.format_exc()
    finally:R.Outputs=old
    assert len(captured)==1 and failure is not None
    assert K.same(before,C.files(K,SOURCE/'fe-producer','fe',True))
    assert K.same(consumers,C.bootstrap(PARENT,FACTORY,LOCK)[3])
    result=dict(status='OBSERVED_COMPLETE_ORIGINAL_FE_OUTPUT_REPLAY_MISMATCH',mismatch=captured[0],
        original_reader_exception=failure,complete_fixed_inputs_unchanged=True,original_accept_assertion_executed=True,
        source_gate_passed=False,cold_or_native_or_Torch_executed=False)
    K.save(OUT/'report.json',result)
    print(json.dumps(dict(status=result['status'],difference_paths=[r['path'] for r in captured[0]['json_differences']],report=K.pin(K.read(OUT/'report.json')[0])),sort_keys=True),flush=True)

if __name__=='__main__':main()
