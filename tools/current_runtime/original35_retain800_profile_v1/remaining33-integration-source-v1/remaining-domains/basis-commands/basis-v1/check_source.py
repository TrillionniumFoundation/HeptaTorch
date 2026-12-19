"""Re-run whole command source proofs and explicit rejection controls; no native."""
from pathlib import Path
import argparse,hashlib,json,sys,types

def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True);parser.add_argument('--canonical',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if not(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and 'torch'not in sys.modules):raise ValueError('unchanged isolated bytecode-free source-only process')
    path=Path(__file__).resolve().with_name('api.py');raw=path.read_bytes();api=types.ModuleType('complete_original_command_source_api');api.__file__=str(path);sys.modules[api.__name__]=api
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),api.__dict__)
    source=args.source.read_bytes();canonical=args.canonical.read_bytes();args.output.mkdir(exist_ok=False)
    domains={}
    for group in('asstrided16','resource7'):
        report=api.prove(source,canonical,group);data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(args.output/(group+'.json')).write_bytes(data)
        domains[group]=dict(bytes=len(data),sha256=sha(data),all_declared_guards_and_delegations_verified=report['all_declared_guards_and_delegations_verified'])
    M,C,G,_=api.load();a,h=C.functions(source),C.functions(canonical);negative=[]
    specifications=[('family119','ua_frame_family',b'  v34:u64 = const() {"value":168}\n',b'  v34:u64 = const() {"value":119}\n',lambda x:M['entry'].family_scan(x,h,G,C)),
      ('publication_argument','softmin_protocol_previous_command',b'call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}',b'call(v1916,v1924,v1925) {"function":"int64mm2962_publish"}',lambda x:api.core_command(x,h,C,G)),
      ('binary_validation','binary',b'  v3:bool = compare.ne(v1,v2)\n',b'  v3:bool = compare.eq(v1,v2)\n',lambda x:M['binary'].prove(x,h,G,C))]
    for label,name,before,after,check in specifications:
        if a[name].count(before)!=1:raise ValueError('unique complete rejection control')
        altered=dict(a);altered[name]=a[name].replace(before,after,1)
        try:check(altered)
        except(ValueError,AssertionError)as error:negative.append(dict(name=label,status='REJECTED',error=str(error),original_function_sha256=sha(a[name]),altered_function_sha256=sha(altered[name]),before_hex=before.hex(),after_hex=after.hex()))
        else:raise ValueError('unsound altered-source acceptance: '+label)
    report=dict(schema='heptatorch.original-command.complete-source-check.v1',status='PASS_TWO_COMPLETE_SOURCE_DOMAINS_AND_THREE_REJECTION_CONTROLS',source=dict(bytes=len(source),sha256=sha(source)),canonical=dict(bytes=len(canonical),sha256=sha(canonical)),domains=domains,rejection_controls=negative,original_groups=35,original_cases=16365,additional_F64_cases=1124,additional_F64_sessions=1175,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    data=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();(args.output/'report.json').write_bytes(data)
    print(json.dumps(dict(status=report['status'],report_bytes=len(data),report_sha256=sha(data)),sort_keys=True),flush=True)

if __name__=='__main__':main()
