#!/usr/bin/env python3
"""Prepare exact2748 normal native48 or native96 sources with complete old source inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import os
import sys

HERE = Path(__file__).resolve().parent
SOURCE = '012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27'
NATIVE = '1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b'
COMMON = dict(bytes=4977, sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
INDEX = dict(bytes=1575659, sha256='54fbc1266dd95c7655c8023640c6e8505ac1420805717b64f51c47ca0322d416')
HELPERS = {
    'cloud_binding.py': dict(bytes=2069, sha256='e557fa5a235e804affbd80d1d8566be5123a01d7b07ea0eeb8ba08ed5511d368'),
    'typed_observer.py': dict(bytes=3776, sha256='133538d27dbcd6f30598849eb8ff002e4d5320ebb15e6689c892ba3041067434'),
    'basis-complete-chain-owner.py': dict(bytes=21147, sha256='73e6d04b63ba58260a87d5983ba7b6ebfa0c7c2fdfcedb291d17455e9d10acc3'),
    'owner-derivation.json': dict(bytes=2263, sha256='d8ac6eee0679343604f70b7fe9264e1e44fc10ba3c03371681abe70afb0d3e5e'),
    'complete-helper-origins.json': dict(bytes=535, sha256='cee606f7af9c8bd522b7dd8d77e53dc2a1b5d36018455a8c9f5d5703fad236e2'),
}
FAMILIES = {
    'retained48': dict(count=48, template='native48-template.py', matrix='basis-matrix48.py',
        reference_status='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_CLONE48'),
    'directview96': dict(count=96, template='native96-template.py', matrix='matrix-direct96.py',
        reference_status='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_DIRECT_VIEW_CLONE96'),
    'retainedview160': dict(count=160, template='native160-template.py', matrix='matrix-retained160.py',
        reference_status='PASS_COMPLETE_NEW_CI_PRIVATE_ACTUAL_TYPED_RETAINED_VIEW160'),
}
def need(value,message):
    if not value:
        raise ValueError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load_common(path):
    need(pin(path.read_bytes())==COMMON,'whole original complete-file identity module')
    spec=importlib.util.spec_from_file_location('typed2748_native_prepare_common',path)
    common=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    return common
def derive(original,edits):
    value=original.decode()
    log=[]
    for before,after in edits:
        count=value.count(before)
        need(count>0 and before!=after and after not in value,'counted complete original substitution')
        value=value.replace(before,after)
        log.append(dict(before=before,after=after,count=count))
    inverse=value
    for edit in reversed(log):
        need(inverse.count(edit['after'])==edit['count'],'whole inverse cardinality')
        inverse=inverse.replace(edit['after'],edit['before'])
    need(inverse.encode()==original,'complete original source inverse')
    compile(value,'<explicit-complete-derived-source>','exec')
    return value.encode(),dict(original=pin(original),derived=pin(value.encode()),edits=log,whole_original_inverse=True)
def prepare(repository,paired,restored,actual,family,output,manifest_sha):
    repository=Path(repository).resolve(strict=True)
    paired=Path(paired).resolve(strict=True)
    restored=Path(restored).resolve(strict=True)
    actual=Path(actual).resolve(strict=True)
    output=Path(output).absolute()
    need(family in FAMILIES,'declared complete normal family')
    plan=FAMILIES[family]
    common=load_common(repository/'tests/fixed_torch_ci_v2/common.py')
    inputs=common.source_manifest(HERE,manifest_sha)
    need(not output.exists(),'fresh normal native producer output')
    source=output/'source'
    source.mkdir(parents=True,exist_ok=False)
    index_path=repository/'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json'
    index=json.loads(common.read(index_path,INDEX))
    inputs[str(index_path)]=common.identity(index_path)
    restoration_path=restored/'report.json'
    restoration=json.loads(common.read(restoration_path))
    need(restoration['status']=='PASS_COMPLETE_ARCHIVE_AND_INDEPENDENT_RESTORED_NORMAL4_PURE'
        and restoration['complete_original_files']==2293 and restoration['complete_original_bytes']==505889723,
        'complete distinct original normal4 corpus restoration outcome')
    inputs[str(restoration_path)]=common.identity(restoration_path)
    copied={}
    for name,wanted in HELPERS.items():
        logical=index['native_root']+'/source/'+name
        expected=index['files'][logical]
        need({key:expected[key] for key in ('bytes','sha256')}==wanted,'fixed original complete helper pin')
        path=restored/'tree'/logical.lstrip('/')
        row=common.identity(path)
        need(common.simple(row)==wanted and row['mode']==expected['mode'],'entire original helper and original mode')
        raw=common.read(path,wanted)
        target=source/name
        with target.open('xb') as stream:
            stream.write(raw)
        os.chmod(target,expected['mode'])
        need(common.simple(common.identity(target))==wanted and common.identity(target)['mode']==expected['mode'],
            'new complete helper copy preserves all original bytes and mode')
        inputs[str(path)]=row
        copied[name]=dict(original=str(path),pin=wanted,mode=expected['mode'])
    cold_path=paired/'report.json'
    cold=json.loads(common.read(cold_path))
    need(cold['status']=='PASS_TYPED_RETAINED_VIEW2748_PAIRED_COLD_BUILD_ONLY'
        and cold['functions']==2748 and cold['source']['sha256']==SOURCE and cold['native_sha256']==NATIVE
        and cold['complete_products_identical'] and cold['all_inputs_unchanged'] and cold['complete_parent_inverse'],
        'exact actual two-cold2748 admission')
    need(common.simple(common.identity(paired/'composed/aggregate.hepta'))==dict(bytes=9091888,sha256=SOURCE)
        and common.simple(common.identity(paired/'native-first/heptatorch'))==dict(bytes=10493952,sha256=NATIVE),
        'whole final HIA and native ELF identities')
    inputs[str(cold_path)]=common.identity(cold_path)
    reference_path=actual/'report.json'
    reference=json.loads(common.read(reference_path))
    need(reference['status']==plan['reference_status'] and reference['actual_torch_executed']
        and not reference['native_executed'] and reference['installation_files']==17467
        and reference['wheel_members']==12567,
        'complete matching new physical reference; full actual custody is revalidated by native entry')
    inputs[str(reference_path)]=common.identity(reference_path)
    reader=actual/'source/read_actual.py'
    reader_row=common.identity(reader)
    inputs[str(reader)]=reader_row
    profile=('from pathlib import Path\n'
        +'CANDIDATE=Path('+repr(str(paired.parent))+')\n'
        +'BINARY=CANDIDATE/\'paired/native-first/heptatorch\'\n'
        +'SOURCE='+repr(SOURCE)+'\nNATIVE='+repr(NATIVE)+'\n'
        +'ACTUAL=Path('+repr(str(actual))+')\n'
        +'FIXED_CODE=Path('+repr(str(repository/'tests/fixed_torch_ci_v2'))+')\n'
        +'ACTUAL_READER_SHA='+repr(reader_row['sha256'])+'\n').encode()
    need(paired.name=='paired','original complete paired output component')
    with (source/'profile.py').open('xb') as stream:
        stream.write(profile)
    template=common.read(HERE/plan['template'])
    native,proof=derive(template,[('__PROFILE_SHA__',pin(profile)['sha256'])])
    with (source/'run.py').open('xb') as stream:
        stream.write(native)
    for old,new in ((plan['matrix'],'matrix_observer.py'),('reference-admission.py','reference_admission.py')):
        raw=common.read(HERE/old)
        with (source/new).open('xb') as stream:
            stream.write(raw)
    common.save(source/'native-source-inverse.json',dict(
        schema='heptatorch.typed2748.actual-normal-native-source-derivation.v1',
        family=family,cases=plan['count'],native=proof,profile=pin(profile),copied_original_helpers=copied,
        all_original48_numerical_tensor_owner_retain_backward_clear_release_predicates_retained=True,
        outer_Owner_success_mapping_predicate_explicitly_corrected=True,
        new_direct_view_census_added=family in ('directview96','retainedview160'),
        new_retained_view_census_added=family=='retainedview160',prior_numerical_PASS_transferred=False))
    common.save(source/'source-inputs.json',inputs)
    common.unchanged(inputs)
    return dict(source=str(source),family=family,cases=plan['count'],inputs=inputs,
        profile=pin(profile),native_source=pin(native),copied_original_helpers=copied,
        native_executed=False,Torch_executed=False,original_helper_bytes_and_modes_unchanged=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('repository','paired','basis-restored','actual','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--family',choices=tuple(FAMILIES),required=True)
    parser.add_argument('--source-manifest-sha256',required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'isolated unoptimized source preparation')
    result=prepare(args.repository,args.paired,args.basis_restored,args.actual,args.family,args.output,
        args.source_manifest_sha256)
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
    main()
