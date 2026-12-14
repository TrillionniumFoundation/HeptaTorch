#!/usr/bin/env python3
"""Bind both own2026 builds and compare all117 original native artifacts."""
import argparse
import hashlib
import json
import sys
import types
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPOSITORY=HERE.parents[1]
QUALIFY_SHA='5a64118547decc9dea2373e3311771686802b23ec775db11921293bb52b56882'
ARTIFACTS_SHA='9d12fc97c1e8ba9577049eaf28fb9b6e5aa638ecedd421b20f6852dc6af25fe8'
PARENT_READER_SHA='14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5'

def need(ok,message):
    if not ok:raise AssertionError(message)

def load(path,pin,name):
    raw=path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==pin,('complete frozen reader',str(path)))
    result=types.ModuleType(name);result.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),result.__dict__)
    return result

def bind(directory,reader,artifacts,repository):
    raw,_=reader.whole(directory.parent/'candidate.json');outer=json.loads(raw)
    need(outer['schema']=='heptatorch.transpose2026.cold-ci.v1'
         and outer['status']=='PASS_FRESH_OWN_NATIVE_BUILD_ONLY'
         and outer['functions']==2026 and outer['units']==37 and outer['processes']==38
         and outer['source_sha256']==reader.SOURCE_SHA and outer['native_sha256']==reader.BINARY_SHA
         and outer['Tensor_executed'] is False and outer['Torch_executed'] is False,
         'complete actual own2026 source/build coordinator')
    need(Path(outer['repository']).resolve(strict=True)==repository,'same complete frozen repository')
    for name,expected in outer['source_inventory'].items():
        value,_=reader.whole(Path(name))
        need(reader.identity(value)==expected,('whole unchanged executed build input',name))
    own=reader.bind_build(directory,directory/'heptatorch')
    native=artifacts.bind(directory,2026,'transpose2026_v1',repository)
    need(own==outer['native_binding'] and native==outer['artifact_binding'],
         'all actual own source, compiler objects, link request, tools and both streams')
    parent=Path(outer['parent']).resolve(strict=True)
    need(parent.name=='runtime.hepta' and parent.parent.name=='native','actual2019 parent location')
    old=load(repository/'tests/typed_view_vjp_combined_v1/build_binding.py',
             PARENT_READER_SHA,'transpose_original_complete2019_ancestry')
    actual_parent=old.bind_current(parent.parent/'build.json',parent.parent/'heptatorch')
    need(actual_parent==outer['parent_binding'],'complete actual2019 parent and child ancestry unchanged')
    return dict(coordinator=reader.identity(raw),native=own,artifacts=native,
                source_inventory=outer['source_inventory'],parent=actual_parent)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('first','second','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--repository',type=Path,default=REPOSITORY)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated read-only complete cold-pair entry')
    repository=args.repository.resolve(strict=True)
    reader=load(HERE/'qualify.py',QUALIFY_SHA,'transpose_frozen_own_build_reader')
    artifacts=load(repository/'tools/current_runtime/transpose_copy168_common2019_v1/artifacts37.py',
                   ARTIFACTS_SHA,'transpose_complete117_artifact_reader')
    first=args.first.resolve(strict=True);second=args.second.resolve(strict=True)
    need(first!=second,'two independent cold-build directories')
    a=bind(first,reader,artifacts,repository);b=bind(second,reader,artifacts,repository)
    pair=artifacts.check(first,second,2026,'transpose2026_v1',repository)
    need(pair['compared_files']==117 and pair['actual_artifacts_compared_byte_for_byte']
         and pair['shared_artifact_inodes_rejected'],'entire actual pair, independent physical inodes')
    need(bind(first,reader,artifacts,repository)==a and bind(second,reader,artifacts,repository)==b,
         'all actual external inputs and native outputs unchanged')
    report=dict(schema='heptatorch.transpose2026.cold-pair.v1',status='PASS_COMPLETE_OWN2026_COLD_PAIR',
        first_binding=a,second_binding=b,pair=pair,functions=2026,objects_per_build=37,
        processes_per_build=38,native_executed=False,Torch_executed=False,
        historical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x') as stream:stream.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],compared_files=117,functions=2026),sort_keys=True))

if __name__=='__main__':main()
