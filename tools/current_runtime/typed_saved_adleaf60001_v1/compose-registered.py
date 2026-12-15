#!/usr/bin/env python3
"""Require current-main registration while generating the unchanged saved60001 HIA.

The independent own cold is not inherited by a future formal run. The source
contract is frozen after these source files; actual run identities stay external.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
PACKAGE = 'tools/current_runtime/typed_saved_adleaf60001_v1'
PARENT = 'tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'
CANDIDATE = PACKAGE+'/aggregate.hepta'
FIXED = {"compose.py":{"bytes":6836,"sha256":"2a786b59764bf8a1d584d17b1225e44eba752f19407c13d319e2b4f876b7f3fe","git_blob_sha1":"3b6b23cc34fd5113fc7a081b5126d3562e00024b"},"check-main-routes.py":{"bytes":6968,"sha256":"4ab3722fec90911d4154f31003695623ec925968e5c1c905ab4fc4f7b38f7b7c","git_blob_sha1":"19c5a2fbea0fdb7118e588c5cb7d6245e5926fbe"},"protocol-registration.json":{"bytes":1537,"sha256":"70227ef0b545947f4a5e4b22a8af119f70a7f29902aeebe56a88ac511afcf5bd","git_blob_sha1":"fe478dbf778b07a1e5e7f8666098956f92fbb349"},"routing-inputs.json":{"bytes":1818800,"sha256":"80397c63a17fed560655ae07ca30bfbb479c578bff2f3b149bb7e45fe6b62489","git_blob_sha1":"0e6c4cd7143e8fe4fea3ec0f295aafd17a49dcab"},"current-main-inputs.json":{"bytes":6079351,"sha256":"20567e7815b8ef6215ea6950fdb4bb7a6a36d54eec19f13c92af355de71f72fc","git_blob_sha1":"560118ac471459b025ed1269bbe39ebf14b0a194"},"current-main-census.json":{"bytes":2749800,"sha256":"39b4b7d4908020d4df889784c0328efffd673fee4a7421c69981fab737d55984","git_blob_sha1":"eea0e166b0d2c807d10c4b230131fb80cbb7a61e"},"registry.json":{"bytes":3139,"sha256":"94888c66d65dc837d5c0d9989a7a0d86ca2d3561442814ac0f6f36492831d07b","git_blob_sha1":"a76c2f7c89e380774f9f4a5f0b478f58a6631555"},"check-registration.py":{"bytes":8095,"sha256":"90c98c5350d2d8fd51731e6826b549a603298ffe911e732e8c14c5d3d513854d","git_blob_sha1":"64bc992b13dc9d48f686bc4a8083e1ab1741f2e1"},"check-current-main.py":{"bytes":12662,"sha256":"e5ee4f2c8cf9f1c4a0d4db6850f27d48b7c65ef2b6f0a3e2d1c14528c669e5ee","git_blob_sha1":"9fea125f28a12eb6566ec994610276d9967ac659"}}

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def read(path,expected=None):
    path=Path(path);before=path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink()
    raw=path.read_bytes();after=path.lstat()
    assert all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink'))
    assert len(raw)==before.st_size
    if expected is not None:assert pin(raw)==expected,(str(path),'complete input identity')
    return raw

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;spec.loader.exec_module(result);return result

def generate(root):
    root=Path(root).resolve(strict=True);here=root/PACKAGE
    original={n:read(here/n,p) for n,p in FIXED.items()}
    census=module(here/'check-current-main.py','saved60001_complete_current_census')
    routing=census.verify(original['current-main-inputs.json'],original['current-main-census.json'])
    initial=module(here/'compose.py','saved60001_original_wire_only_composer')
    parent=read(root/PARENT,initial.PARENT)
    candidate,inverse,first_report,old_census=initial.compose(parent.decode(),original['protocol-registration.json'].decode(),original['routing-inputs.json'].decode())
    candidate=candidate.encode();assert pin(candidate)==census.CANDIDATE and read(root/CANDIDATE,census.CANDIDATE)==candidate
    registry=json.loads(original['registry.json']);data=json.loads(original['current-main-inputs.json'])
    assert registry['audited_main']==routing['main']==census.MAIN
    assert registry['candidate']==pin(candidate)
    assert registry['main_census']==census.CENSUS and registry['main_census_inputs']==census.INPUT
    assert registry['main_original_registry']==pin(data['original_registry_sdk_content'].encode())
    assert registry['main_registry_modified'] is False and registry['future_main_requires_new_check'] is True
    assert registry['current_main_numeric_qualification'] is False
    assert registry['hold']==dict(namespace='saved_adleaf60001_',bytes=192,magic_hex='0x3130303644415448',magic_decimal='3544385916372079688')
    check=module(here/'check-registration.py','saved60001_exact_registry_checker')
    admitted,retired,registry_inputs=check.load_registry(root,registry)
    actual=check.check_runtime(candidate,admitted,retired,[60001])
    assert actual['functions']==2136 and actual['present_opcodes']==[60001]
    assert actual['registered_dispatcher_aliases']=={'60001':['command']}
    assert set(registry_inputs)=={PARENT,CANDIDATE}
    assert all(read(here/n,p)==original[n] for n,p in FIXED.items())
    assert read(root/PARENT,initial.PARENT)==parent and read(root/CANDIDATE,census.CANDIDATE)==candidate
    inputs={PACKAGE+'/'+n:p for n,p in FIXED.items()}
    inputs[PARENT]=pin(parent);inputs[CANDIDATE]=pin(candidate)
    inputs[PACKAGE+'/compose-registered.py']=pin(read(here/'compose-registered.py'))
    report=dict(schema='heptatorch.saved-adleaf60001.registered-source.v2',
        status='PASS_COMPLETE_SOURCE_INVERSE_AND_FIXED_MAIN_REGISTRATION',main=census.MAIN,
        source=pin(candidate),parent=pin(parent),functions=2136,all_source_inputs=inputs,
        initial_wire_only_source_report=first_report,complete_current_main_census=routing,
        exact_registration=actual,registry=pin(original['registry.json']),
        unchanged_candidate_from_independent_own_cold=True,all25_whole_function_inverses_preserved=True,
        current_main_numerical_qualification=False,qualification_transferred_from_saved228=False,
        formal_parser=None,formal_cold_first=None,formal_cold_second=None,formal_native=None,formal_official_reference=None,
        stages=['freeze HIA and source inputs','freeze SOURCE contract and partition',
                'execute SOURCE and two fresh cold builds','bind actual ELF and same-run native/reference records'],
        source_hash_binding_cycle=False)
    return candidate,(json.dumps(inverse,indent=2)+'\n').encode(),(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12)
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    result=generate(a.root);a.output.parent.resolve(strict=True);a.output.mkdir(mode=0o700,exist_ok=False)
    for name,raw in zip(('aggregate.hepta','whole-inverse.json','source-report.json'),result):
        path=a.output/name
        with path.open('xb') as f:f.write(raw)
        path.chmod(0o600);assert path.read_bytes()==raw
    print(result[-1].decode(),end='')
if __name__=='__main__':main()
