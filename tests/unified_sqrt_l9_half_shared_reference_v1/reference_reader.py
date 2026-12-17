"""Execute the complete original reference reader at its actual producer repository."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
PINS={'half_mul':('57ddd2bb858ff062e6a35633ec265a44f72a03de64f091beccdf078c35d146df',312),
 'half_neg':('f36fe06d82b539d5f4d3324a91ce2d0d9ab6a9d2033892e274d8c1377c53bec2',371),
 'half_addsub':('eeb053e4f9e3d9526693ecb80149b370000fc5ecd43ee808e5fbf2b916e9ce75',1006),
 'half_div':('0af272b169d22aeab9e3faf7d8b69a130b339d3b3b4dd5ea36140e30c7397454',1196)}
def need(v,m):
    if not v:raise ValueError(m)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for k in ('repository','reference','execution','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--family',choices=tuple(PINS),required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated original reader')
    repo=a.repository.resolve(strict=True);reference=a.reference.resolve(strict=True);execution=a.execution.resolve(strict=True)
    path=repo/'tests'/a.family/'run.py';raw=path.read_bytes();digest,count=PINS[a.family]
    need(identity(raw)['sha256']==digest,'entire immutable original family reader')
    attempts=[]
    def audit(event,args):
        if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.spawn','os.fork','os.forkpty'):
            attempts.append(event);raise ValueError('original reference-only reader forbids process launch')
    sys.addaudithook(audit);sys.path.insert(0,str(repo/'tests'))
    spec=importlib.util.spec_from_file_location(a.family+'.run',path)
    reader=importlib.util.module_from_spec(spec);sys.modules[spec.name]=reader
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),reader.__dict__)
    need(Path(reader.__file__).resolve()==path and reader.ROOT==repo,'actual original reader and actual producer root')
    inputs=reader.Inputs();inputs.bind(path,digest)
    actual=reader.read_reference(reference,execution,inputs);inputs.recheck()
    report=actual['report'];process=json.loads(inputs.bind(execution/'process.json'))
    need(len(report['rows'])==count and path.read_bytes()==raw and not attempts,'complete original population and source unchanged')
    need('torch' not in sys.modules,'no Torch execution by isolated reference reader')
    result=dict(schema='heptatorch.shared-half.original-complete-reference-reader.v1',
        status='PASS_COMPLETE_ORIGINAL_REFERENCE_READER_AT_ACTUAL_PRODUCER',
        family=a.family,cases=count,repository=str(repo),reader=dict(path=str(path),**identity(raw)),
        reference=str(reference),execution=str(execution),reference_report=identity((reference/'report.json').read_bytes()),
        case_sha256=report['case_sha256'],actual_process=report['actual_process'],
        original_process=process,complete_original_reader_inputs=inputs.records,
        original_reader_modified=False,original_expected_values_computed=False,
        native_executed=False,Torch_executed=False,process_launch_attempts=attempts,
        all_complete_inputs_unchanged=True,actual_flags=dict(isolated=sys.flags.isolated,no_site=sys.flags.no_site,
            dont_write_bytecode=sys.flags.dont_write_bytecode,optimize=sys.flags.optimize))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
    print(json.dumps(dict(status=result['status'],family=a.family,cases=count,reference_sha256=result['reference_report']['sha256'])),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
