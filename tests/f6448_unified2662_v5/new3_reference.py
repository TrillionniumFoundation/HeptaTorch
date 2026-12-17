"""Observe exactly three newly accepted original87 F64 requests with the fixed Torch wheel."""
import argparse,hashlib,json,os,runpy,stat,struct,sys,traceback
from pathlib import Path
REPO=Path('/data/heptatorch-26f138-typedrelu776-unary15-successor-v1/repository')
ORIGINAL=Path('/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110/controls736.py')
CONTROL_SHA='16daead20d5bf9934371a8283b18a94dc03a45d3390b346d7ef5d7019d8820d8'
RECIPES=(('unsupported-F64-sqrt','sqrt',3,11),('unsupported-F64-detach','detach',19,None),('unsupported-F64-data-alias','data',55,None))
WORDS=(0x3ff0000000000000,0x8000000000000000)
sys.path.insert(0,str(REPO/'tests'))
from numeric_predicates.reference import tensor,identity
def need(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(path,v):
    with path.open('xb') as f:f.write((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.absolute();out.mkdir(exist_ok=False);(out/'blobs').mkdir()
    need(Path.cwd()==REPO and __debug__ and sys.dont_write_bytecode,'exact original reference source environment')
    files=[Path(__file__).resolve(),ORIGINAL,REPO/'tests/numeric_predicates/reference.py',REPO/'tests/numeric_predicates/cases.py',REPO/'tests/numeric_predicates/__init__.py',
        REPO/'tests/pytorch_oracle.py',REPO/'compatibility/pytorch-oracle-lock.json',REPO/'compatibility/upstream-lock.json',REPO/'build/pytorch-install.json',Path(sys.executable).resolve()]
    inputs={str(x):identity(x) for x in files};need(inputs[str(ORIGINAL)]['sha256']==CONTROL_SHA,'complete original87 control source')
    need(inputs[str(REPO/'tests/numeric_predicates/reference.py')]['sha256']=='3ec85934110f2d8f273bc1e209a9c9ce13331cc4ff915dc9d7058d81913d0abd','whole unchanged original tensor observer')
    need(inputs[str(REPO/'tests/pytorch_oracle.py')]['sha256']=='ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae'
        and inputs[str(REPO/'compatibility/pytorch-oracle-lock.json')]['sha256']=='ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944','complete original oracle and official lock')
    report=dict(schema='heptatorch.original87.new3.fixed-Torch-reference.v1',status='FAIL_INCOMPLETE',expected_cases=3,rows=[],inputs=inputs,
        original_controls_sha256=CONTROL_SHA,original_raw_words=list(WORDS),native_executed=False,Torch_executed=False,
        native_factory_raw_words_1_2_not_numerically_referenced=True,actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),python=identity(sys.executable)),failures=[])
    try:
        original=sys.argv
        try:
            sys.argv=[str(REPO/'tests/pytorch_oracle.py'),str(out/'NO_NATIVE_EXECUTION'),str(out/'oracle-provenance.json'),str(REPO/'compatibility/pytorch-oracle-lock.json')]
            ctx=runpy.run_path(str(REPO/'tests/pytorch_oracle.py'),run_name='original87_three_new_actual_reference')
        finally:sys.argv=original
        torch,provenance=ctx['torch'],ctx['PROVENANCE']
        need(provenance['status']=='PASS' and len(provenance['checks'])==11 and all(provenance['checks'].values()),'all unchanged fixed-wheel provenance predicates')
        need(torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.get_num_threads()==1,'explicit actual AVX2 single-thread profile')
        raw=struct.pack('<2Q',*WORDS);rng=bytes(torch.get_rng_state().tolist());rngpath=out/'blobs'/(sha(rng)+'.bin');rngpath.write_bytes(rng)
        def create():return torch.frombuffer(bytearray(raw),dtype=torch.float64).clone()
        def invoke(source,operation):return torch.sqrt(source) if operation=='sqrt' else source.detach() if operation=='detach' else source.data
        for index,(label,operation,opcode,action) in enumerate(RECIPES):
            source=create();before=tensor(torch,source,out);result=invoke(source,operation);observed=tensor(torch,result,out)
            need(bytes(source.view(torch.uint8).tolist())==raw and tensor(torch,source,out)==before,'exact literal input and unchanged original tensor')
            probe=create();alias=invoke(probe,operation);v0=[probe._version,alias._version]
            with torch.no_grad():alias[0]=2.0
            v1=[probe._version,alias._version]
            probe_observation=dict(before_versions=v0,after_result_write_versions=v1,
                original_version_advanced=probe._version!=v0[0],result_version_advanced=alias._version!=v0[1],
                source_after=tensor(torch,probe,out),result_after=tensor(torch,alias,out),separate_probe_original_input_untouched=True)
            row=dict(index=index,label=label,operation=operation,opcode=opcode,action=action,original_words=list(WORDS),input=before,result=observed,
                accepted=True,fresh_tensor=result._cdata!=source._cdata,shared_storage=result.untyped_storage()._cdata==source.untyped_storage()._cdata,
                shared_version_observed_by_separate_write=probe_observation['original_version_advanced'],version_probe=probe_observation,
                input_unchanged=tensor(torch,source,out)==before,rng_unchanged=bytes(torch.get_rng_state().tolist())==rng)
            need(row['fresh_tensor'] and row['input_unchanged'] and row['rng_unchanged'],'actual result, original input and RNG observations')
            report['rows'].append(row);save(out/('case-%03d.json'%index),row)
        need(all(identity(p)==inputs[str(p)] for p in files),'every complete actual producer input unchanged')
        report.update(status='OBSERVED_ORIGINAL87_THREE_NEW_SUCCESSORS',cases=3,Torch_executed=True,oracle_provenance=provenance,
            torch_version=torch.__version__,torch_git_version=torch.version.git_version,cpu_capability='AVX2',num_threads=1,
            rng=dict(path='blobs/'+sha(rng)+'.bin',bytes=len(rng),sha256=sha(rng)),all_inputs_unchanged=True,host_expected_values_computed=False)
    except BaseException as error:report.update(status='FAIL',error=repr(error),traceback=traceback.format_exc())
    save(out/'report.json',report);print(json.dumps({k:report.get(k) for k in ('status','cases','expected_cases','error')}),flush=True)
    return 0 if report['status']=='OBSERVED_ORIGINAL87_THREE_NEW_SUCCESSORS' else 1
if __name__=='__main__':raise SystemExit(main())
