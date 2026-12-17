#!/usr/bin/env python3
"""Source-only refusal controls; synthetic link records grant no runtime qualification."""
import argparse
import copy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C
import prepare as P
assert sys.path.pop(0) == str(HERE)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original-source',type=Path,required=True)
    p.add_argument('--prepared',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a = p.parse_args(); C.flags(); out = a.output.absolute(); out.mkdir(parents=True,exist_ok=False)
    inputs = C.Inputs(); files,modes,proof = P.derive_sources(a.original_source,inputs)
    files2,modes2,proof2 = P.derive_sources(a.original_source,inputs)
    C.need(files == files2 and modes == modes2 and C.same(proof,proof2), 'deterministic complete original inverse')
    prep_raw = (a.prepared/'source-admission.json').read_bytes()
    C.load_prepared(a.prepared,C.sha(prep_raw),inputs)
    with C.originals(a.prepared,inputs) as old:
        for name in ('raw_reader.py','pure59.py'):
            module = C.module(a.prepared/'active/readers'/name,'source_control_'+name[:-3],inputs)
            C.need(callable(getattr(module,'children' if name == 'raw_reader.py' else 'replay_sessions')),
                   'complete scoped original helper imports and is callable')
        C.need(len(old['run'].PLAN) == 24 and callable(old['run'].native11),'both complete original groups load')
    rows = []
    def rejected(name, fn):
        try: fn()
        except (ValueError,AssertionError,KeyError,TypeError) as e:
            rows.append(dict(name=name,status='PASS_REJECTED',exception=type(e).__name__,message=str(e)))
        else: raise AssertionError('control accepted: '+name)
    rejected('source inverse occurrence count',lambda:P.replace(files['reference.py'],[('class Reference:','class Changed:',2)]))
    rejected('source numerical method change even with exact reversible bytes',
             lambda:P.replace(files['reference.py'],[('v=f32(unit)','v=f32(unit)+1',1)]))
    rejected('source whole function replacement',lambda:P.replace(files['run.py'],[('def native11(', 'def weakened_native11(',1)]))
    rejected('absolute member',lambda:C.safe_name('/absolute'))
    rejected('parent traversal member',lambda:C.safe_name('a/../b'))
    rejected('backslash member',lambda:C.safe_name('a\\b'))
    # No native ELF, request, compiler or Tensor is involved in these records.
    build = dict(schema='heptatorch.generator131-image16.new-link-record.v1',status='PASS_NEW_54_OBJECT_LINK_ONLY',
        linker_sha256=C.LINKER,native_sha256=C.IMAGE,actual_compile_processes=0,reused_original_objects=54,
        actual_native_link_processes=1,complete_cold_build_qualified=False)
    process = dict(started=True,actual_executable_observed=True,tool=dict(sha256=C.LINKER),exit_code=0,
        timed_out=False,stdout_EOF=True,stderr_EOF=True,stdout=dict(sha256=C.IMAGE),stderr=dict(bytes=0),
        deadline_seconds=30,elapsed_seconds=1.0)
    link = dict(status='PASS_NEW_FIXED2831_LINK_AND_COMPLETE_ENTRY_ABI',all_original_inputs_unchanged=True,
                actual_native_link_processes=1,processes=[process])
    C.check_link_records(build,link)
    mutations = [
      ('cold qualification transfer','build','complete_cold_build_qualified',True),
      ('compiled object substitution','build','actual_compile_processes',1),
      ('missing object','build','reused_original_objects',53),
      ('boolean process count','build','actual_native_link_processes',True),
      ('boolean zero compile count','build','actual_compile_processes',False),
      ('old linker identity','build','linker_sha256','63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'),
      ('wrong image','build','native_sha256','0'*64),
      ('missing stdout EOF','process','stdout_EOF',False),
      ('missing stderr EOF','process','stderr_EOF',False),
      ('native timeout','process','timed_out',True),
      ('boolean exit code','process','exit_code',False),
      ('deadline increase','process','deadline_seconds',31),
      ('late original link','process','elapsed_seconds',30.000001),
      ('negative elapsed','process','elapsed_seconds',-1),
      ('unobserved executable','process','actual_executable_observed',False),
      ('nonempty stderr','stderr','bytes',1),
      ('input mutation','link','all_original_inputs_unchanged',False),
    ]
    for name,where,key,value in mutations:
        b,l = copy.deepcopy(build),copy.deepcopy(link)
        target = {'build':b,'link':l,'process':l['processes'][0],'stderr':l['processes'][0]['stderr']}[where]
        target[key] = value
        rejected(name,lambda b=b,l=l:C.check_link_records(b,l))
    b,l = copy.deepcopy(build),copy.deepcopy(link); l['processes'].append(copy.deepcopy(process))
    rejected('complete extra successful link process',lambda:C.check_link_records(b,l))
    C.need(not C.same(True,1) and not C.same({'index':True},{'index':1}),'JSON type-aware outer join')
    # Recompute the entire prepared output. Refreshing a file's outer digest
    # cannot erase the actual full-source relation to the original62 package.
    mutated = out/'mutated-prepared'; (mutated/'active').mkdir(parents=True)
    for name,raw in files.items():
        path = mutated/'active'/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(raw); path.chmod(modes[name])
    (mutated/'source-admission.json').write_bytes(prep_raw)
    target = mutated/'active/run.py'; target.write_bytes(target.read_bytes().replace(b"report['frames']>0",b"report['frames']>=0",1))
    if target.read_bytes() == files['run.py']: target.write_bytes(files['run.py']+b'\n# altered complete original bytes\n')
    rejected('altered original whole run body with outer metadata intact',lambda:C.load_prepared(mutated,C.sha(prep_raw),C.Inputs()))
    report = dict(schema='heptatorch.generator35.source-controls.v1',status='PASS_COMPLETE_SOURCE_AND_REFUSAL_CONTROLS',
        actual_original62_inverse=proof,original_source_inputs=inputs.finish(),positive_controls=3,
        rejected_controls=len(rows),controls=rows,synthetic_link_records_only=True,
        native_executed=False,Torch_executed=False,original35_qualified=False,original131_qualified=False)
    C.save(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','positive_controls','rejected_controls','native_executed','Torch_executed')}))

if __name__ == '__main__': main()
