#!/usr/bin/env python3
"""Test complete source construction, without a reference or native execution."""
import ast
import gzip
import hashlib
import json
from pathlib import Path
import traceback
import types
ROOT = Path(__file__).resolve().parent
def need(value, message):
    if not value:
        raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def load(raw, name):
    module = types.ModuleType(name)
    exec(compile(raw, '<'+name+'>', 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module
def main():
    names = ('derive.py','basis-derive-v1.py','basis-dual168.py','basis-run_bound.py','reference_reader.py','complete-population.json')
    raw = {name:(ROOT/name).read_bytes() for name in names}
    output = ROOT/'source-controls-v1'
    output.mkdir(exist_ok=False)
    report = dict(status='RUNNING_SOURCE_CONSTRUCTION_CONTROLS', source_only=True, inputs={n:pin(v) for n,v in raw.items()},
        actual_reference_produced=False, native_executed=False, Torch_executed=False, runtime_qualified=False,
        source_derivation_from_actual_reference_qualified=False)
    positives, rejected = [], []
    try:
        module = load(raw['derive.py'], 'branch252_source_controls')
        original = load(raw['basis-derive-v1.py'], 'original_branch252_source_controls')
        for name, expected in {
            'basis-dual168.py':(28261,'a55677d1c4f6b55d28a30f39516d6a7ad8a1b597b63ad212098e86b48eee3f11'),
            'basis-run_bound.py':(4855,'e45336664d6b31c222ee2a8ece91bfed074c62af31e5c81a4dceb5dd923468f9'),
            'reference_reader.py':(21147,'985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c'),
            'complete-population.json':(531885,'2f1c89d91b091cb3502bd69759d23ce38171c588e77f1761f2cde90c8216a016')
        }.items():
            need(pin(raw[name]) == dict(bytes=expected[0],sha256=expected[1]),'whole fixed source '+name)
        # This has no cases/observations. It is a pure constructor unit input,
        # cannot pass production reference admission, and is never written as a reference.
        unit_input = b'{"source_construction_unit_only":true}\n'
        packed = gzip.compress(unit_input,mtime=0)
        arguments = [raw['basis-dual168.py'],raw['basis-run_bound.py'],unit_input,packed,raw['reference_reader.py'],raw['complete-population.json']]
        actual, wrapper, fixture_edits, wrapper_edits, inputs = module._construct_sources(*arguments)
        compile(actual,'<unexecuted-source-unit-observer>','exec',dont_inherit=True,optimize=0)
        compile(wrapper,'<unexecuted-source-unit-wrapper>','exec',dont_inherit=True,optimize=0)
        positives.append('entire constructor completes and both generated sources compile')
        for candidate, basis, edits in ((actual,raw['basis-dual168.py'],fixture_edits),(wrapper,raw['basis-run_bound.py'],wrapper_edits)):
            restored = candidate.decode('ascii')
            for edit in reversed(edits):
                at,old,new = edit['offset_at_edit'],edit['old'],edit['new']
                need(restored[at:at+len(new)]==new,'exact complete inverse slice')
                restored=restored[:at]+old+restored[at+len(new):]
            need(restored.encode('ascii')==basis,'whole original source inverse')
        positives.append('entire generated observer and wrapper independently invert to fixed originals')
        tree=ast.parse(actual)
        native=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='native')
        loop=next(n for n in native.body if isinstance(n,ast.For))
        helpers={n.name:n for n in loop.body if isinstance(n,ast.FunctionDef)}
        need({'owner','call','create','read_value','relations','stable_value'}<=set(helpers),'all helpers at original per-case scope')
        need(not any(isinstance(n,ast.FunctionDef) for n in ast.walk(helpers['read_value']) if n is not helpers['read_value']),'new helpers cannot be nested inside read_value')
        positives.append('both observation helpers are in the actual per-case scope')
        need("expected=252" in wrapper.decode() and "report['planned_backward_calls']==756" in wrapper.decode()
             and 'child_timeout_seconds=3600' in wrapper.decode() and "free>=20*(1<<30)" in wrapper.decode(),'full population and unchanged runtime limits')
        positives.append('full252 and756 planned backwards preserve3600seconds and20GiB floor')
        source=original.Derivation(raw['basis-dual168.py'])
        selector="   def read_value(token):\n    memory,_=owner('observe-value');return tensor(memory,token)\n"
        need(source.text.count(selector)==0,'actual original missing selector')
        try:
            source.change('original-v1-missing-helper-selector',selector,selector+original.HELPERS)
        except AssertionError as error:
            report['original_v1_failure']=dict(error_type=type(error).__name__,error=str(error),actual_selector_count=0,original_script_still_compiles=True,actual_reference_or_native_attempted=False)
        else:
            raise AssertionError('original source-construction failure was not reproduced')
        positives.append('original v1 missing-selector failure reproduced')
        def forbidden_constructor(*args):
            raise RuntimeError('production admission incorrectly reached construction')
        module._construct_sources=forbidden_constructor
        probes=[('no real fixed reference',arguments)]
        for label,at in (('changed original observer',0),('changed original wrapper',1),('changed exact reader',4),('changed complete population',5)):
            modified=list(arguments);modified[at]+=b'\n';probes.append((label,modified))
        modified=list(arguments);modified[3]=gzip.compress(b'changed input',mtime=0)
        probes.append(('mismatched compressed reference',modified))
        for label,args in probes:
            try:
                module.derive(*args)
            except (AssertionError,KeyError,ValueError,TypeError) as error:
                rejected.append(dict(name=label,error_type=type(error).__name__,error=str(error),rejected_before_construction=True))
            else:
                raise AssertionError('production admission accepted '+label)
        need(all((ROOT/name).read_bytes()==value for name,value in raw.items()),'all actual source inputs unchanged')
        report.update(status='PASS_SOURCE_CONSTRUCTION_AND_PRODUCTION_ADMISSION_REFUSALS_ONLY',
            positives=positives,rejected=rejected,positive_count=len(positives),refusal_count=len(rejected),
            fixture_edit_count=len(fixture_edits),wrapper_edit_count=len(wrapper_edits),
            generated_sources_compiled_only=True,generated_source_files_written=False,
            actual_reference_or_native_qualification_added=False)
    except BaseException:
        report.update(status='FAIL_SOURCE_CONSTRUCTION_CONTROLS',error=traceback.format_exc())
        raise
    finally:
        (output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','positives','rejected')},sort_keys=True))
if __name__=='__main__':
    main()
