#!/usr/bin/env python3
"""Run the frozen full pair reader in its real cold interpreter.

This read-only child exists because original270 runs inside private Torch while
the formal pair records an isolated system Python. No argv or interpreter field
is replaced, and no candidate, compiler or Torch module is executed here.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent

def need(ok,rule):
    if not ok:raise AssertionError(rule)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repository','binding','expected-binding-sha256','config','expected-config-sha256','output'):
        parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2]==(3,12),'unchanged real isolated CPython3.12')
    repository=Path(os.path.abspath(args.repository))
    need(repository.resolve(strict=True)==repository and HERE.parents[2]==repository,
         'exact original270 helper location')
    config_path=Path(os.path.abspath(args.config))
    need(config_path==HERE/'config.json','fixed full configuration role')
    config_raw=config_path.read_bytes()
    import hashlib
    need(hashlib.sha256(config_raw).hexdigest()==args.expected_config_sha256,
         'entire already frozen configuration before loading helper')
    config=json.loads(config_raw)
    need(config['schema']=='heptatorch.inherited270.saved2090.preparation-config.v1',
         'exact inherited270 configuration schema')
    helper_path=HERE/'binding.py';raw=helper_path.read_bytes()
    expected=config['entry_tools']['binding.py']
    need(len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
         and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected['git_blob_sha1'],
         'entire frozen context reader before import')
    spec=importlib.util.spec_from_file_location('inherited270_real_cold_context',helper_path)
    helper=importlib.util.module_from_spec(spec);sys.modules[spec.name]=helper
    exec(compile(raw,str(helper_path),'exec',dont_inherit=True,optimize=0),helper.__dict__)
    need(helper.read(config_path,args.expected_config_sha256)[0]==config_raw
         and helper.read(helper_path,expected)[0]==raw,'stable complete loaded helper and configuration')
    for name,expected in config['entry_tools'].items():helper.read(HERE/name,expected)
    binding_path=Path(os.path.abspath(args.binding))
    bound_raw,bound_record=helper.read(binding_path,args.expected_binding_sha256);bound=json.loads(bound_raw)
    need(bound.get('state')==helper.STATE and bound['repository']==str(repository)
         and bound['cold_python']==sys.executable and bound['cold_python_version']==sys.version
         and bound['cold_interpreter']==str(Path(sys.executable).resolve(strict=True))
         and helper.read(Path(sys.executable).resolve(strict=True))[1]==bound['cold_python_record'],
         'real original cold Python with full bytes and original physical identity')
    output=Path(os.path.abspath(args.output))
    need(output.parent.resolve(strict=True)==output.parent and not os.path.lexists(output)
         and not output.is_relative_to(repository)
         and all(not output.is_relative_to(Path(bound[k]))for k in ('formal_source','first','second')),
         'exclusive evidence output outside the source and both cold evidence roots')
    actual=helper.context(repository,bound['formal_source'],bound['first'],bound['second'],
        bound['pair_path'],bound['complete_receipts']['pair']['sha256'])
    need(helper.activation(actual)==bound and helper.read(binding_path)==(bound_raw,bound_record),
         'whole original same-run pair and activation, unchanged')
    result=dict(schema='heptatorch.inherited270.saved2090.readonly-context.v1',
        status='PASS_COMPLETE_FORMAL_PAIR_READ_ONLY',argv=sys.argv,orig_argv=sys.orig_argv,
        interpreter=str(Path(sys.executable).resolve()),python=sys.version,
        original_binding_sha256=args.expected_binding_sha256,complete_actual_context=actual,
        candidate_executed=False,Torch_executed=False)
    data=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    fd=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb')as stream:
        os.fchmod(stream.fileno(),0o600);stream.write(data);stream.flush();os.fsync(stream.fileno())
    readback,receipt=helper.read(output)
    need(readback==data,'whole exclusive read-only context result')
    print(json.dumps(dict(status=result['status'],result=receipt),sort_keys=True),flush=True)

if __name__=='__main__':main()
