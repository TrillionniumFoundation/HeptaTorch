"""Independently apply the original current Generator131 reader to all actual raw records."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

ASSEMBLY=Path('/var/tmp/HeptaTorch-original-generator131-current3632-tool-source-v3/assembly-v1')
EXECUTION=Path('/var/tmp/HeptaTorch-original-generator131-current3632-all131-v3')
OUTPUT=Path('/var/tmp/HeptaTorch-original-generator131-current3632-all131-v3-readback-v1')
REPORT_SHA='047455cc9acc727e5aee2507ca65a3f25cfa8ee247e5504158acf0307536131f'
def need(ok,why):
    if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def loaded(path,raw,name):
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated original predicates')
    need(not OUTPUT.exists(),'fresh independent readback');OUTPUT.mkdir()
    candidate=ASSEMBLY/'candidate';package=ASSEMBLY/'references/qualifier131'
    path=candidate/'tests/current_runtime_original35/binding.py';raw=path.read_bytes()
    need(identity(raw)==dict(bytes=2773,sha256='29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a'),'whole original input binder')
    binder=loaded(path,raw,'generator131_original_input_binder');inputs=binder.Inputs();inputs.bind(path)
    result=dict(schema='heptatorch.generator131.current3632.complete-independent-functional-readback.v1',status='FAIL',
        original_execution_report_sha256=REPORT_SHA,original_functions_comparisons_deadlines_changed=False,
        native_or_Torch_executed_by_readback=False,expected_source_classification_pending=True,
        whole35_qualified=False,full_pytorch_rewrite_complete=False,error=None)
    try:
        path=candidate/'tests/current_runtime_generator131.py'
        raw=inputs.bind(path,'551affdbea47afe7397182a96f274ef9536881914c1f00044fb91c9f1a48d150')
        inputs.bind(candidate/'tests/current_runtime_generator_fixtures.py','7076ce2f0737869ba7bff8249a079c40254ab93facb2476604bfa1447f95fb6c')
        sys.path.insert(0,str(candidate/'tests'))
        reader=loaded(path,raw,'generator131_original_current_reader')
        report_raw=inputs.bind(EXECUTION/'actual-v1/report.json',REPORT_SHA)
        need(len(report_raw)==14082978,'entire original all131 report')
        report=json.loads(report_raw)
        need(report['status']=='PASS_CURRENT3632_GENERATOR131'and report['cases']==131,'actual original all131 result')
        result['functional_qualification']=reader.qualify_generator131(report,candidate,
            Path('/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first'),
            '54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e',
            EXECUTION/'actual-v1',package,ASSEMBLY/'references/candidate712',ASSEMBLY/'references/original26',
            Path('/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1/build-v1'),
            Path('/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1/build-v1/stack-build'),inputs)
        p=package/'process_population.py';raw=inputs.bind(p,'b7ae622945b89aa3b57d201c21e6264e97a2f5caffcb0da052b645c1d43de614')
        process_reader=loaded(p,raw,'generator131_original_independent_process_reader')
        population=process_reader.readback_population(EXECUTION/'actual-v1',inputs.bind)
        need(population['status']=='PASS_COMPLETE_INDEPENDENT_NATIVE_POPULATION'and population['independent_births']==139
             and population['all_raw_streams_and_owners_read']is True and population['expected_population_classified']is False,
             'entire139 independent original processes and explicit classification boundary')
        save(OUTPUT/'independent-population-readback.json',population)
        result['population_readback']=identity((OUTPUT/'independent-population-readback.json').read_bytes())
        result['status']='PASS_ALL131_ORIGINAL_FUNCTIONAL_AND_COMPLETE_RAW_READBACK'
    except BaseException:result['error']=traceback.format_exc()
    finally:
        result['inputs']=inputs.records
        try:
            result['changed_inputs']=inputs.recheck();need(not result['changed_inputs'],'all bound complete inputs unchanged')
            result['all_inputs_unchanged']=True
        except BaseException:result.update(status='FAIL',input_recheck_error=traceback.format_exc())
        save(OUTPUT/'report.json',result)
        for root,rel in ((EXECUTION,'actual-v1/report.json'),(OUTPUT,'report.json'),(OUTPUT,'independent-population-readback.json')):
            path=root/rel
            if not path.exists():continue
            raw=path.read_bytes();name=('original-execution-report'if root==EXECUTION else path.stem)+'.json.gz'
            compressed=gzip.compress(raw,mtime=0);(OUTPUT/name).write_bytes(compressed)
            need(gzip.decompress(compressed)==raw,'complete report compressed transport')
        print(json.dumps({k:result.get(k)for k in ('status','functional_qualification','population_readback','all_inputs_unchanged','error','input_recheck_error')},sort_keys=True),flush=True)
    return 0 if result['status']=='PASS_ALL131_ORIGINAL_FUNCTIONAL_AND_COMPLETE_RAW_READBACK'else 1
if __name__=='__main__':raise SystemExit(main())
