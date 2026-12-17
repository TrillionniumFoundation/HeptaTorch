#!/usr/bin/env python3
"""Cold-build the pinned HIA capsule using only its included project files and native tools."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

MANIFEST_SHA256 = '1c39848abb15871d90f6e7d3421dbf6a725a91004dabed264b6c751badd9fe2e'
MANIFEST_BYTES = 97503
HERE = Path(__file__).resolve().parent

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--capsule', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    capsule = args.capsule.resolve(strict=True)
    output = args.output.absolute()
    assert not output.is_relative_to(capsule) and not capsule.is_relative_to(output)
    manifest_raw = (HERE/'capsule-manifest.json').read_bytes()
    assert pin(manifest_raw) == dict(bytes=MANIFEST_BYTES, sha256=MANIFEST_SHA256)
    assert (capsule/'capsule-manifest.json').read_bytes() == manifest_raw
    manifest = json.loads(manifest_raw)
    def snapshot():
        observed = {}
        for name, row in manifest['members'].items():
            path = capsule/name
            assert path.is_file() and not path.is_symlink()
            observed[name] = pin(path.read_bytes())
            assert observed[name] == {key:row[key] for key in ('bytes','sha256')}
            assert (path.stat().st_mode & 0o777) == row['mode']
        return observed
    before = snapshot()
    output.mkdir(parents=True,exist_ok=False)
    (output/'processes').mkdir()
    supervisor_path = capsule/'source/tests/current_runtime_process.py'
    assert pin(supervisor_path.read_bytes()) == dict(bytes=9586,
        sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    spec=importlib.util.spec_from_file_location('capsule_original_complete_process_supervisor',supervisor_path)
    supervisor=importlib.util.module_from_spec(spec);spec.loader.exec_module(supervisor)
    result=dict(schema='heptatorch.clone2696.portable-capsule-rebuild.v1',status='FAIL_INCOMPLETE',
        source_sha256=manifest['source']['sha256'],native_sha256=manifest['native']['sha256'],
        manifest=pin(manifest_raw),processes=[],runtime_qualified=False,
        full_pytorch_rewrite_complete=False,prior_numeric_qualifications_transferred=False)
    def execute(label,argv):
        directory=output/'processes'/label;directory.mkdir()
        argv=[str(value) for value in argv]
        with (directory/'request.json').open('xb') as saved:
            saved.write(encoded(dict(argv=argv,cwd=str(capsule),timeout_seconds=1200)))
        receipt=supervisor.execute(argv,directory,1200,cwd=capsule)
        result['processes'].append(dict(stage=label,receipt=receipt))
        assert receipt['started'] and receipt['exit_code']==0
        assert receipt['stdout_EOF'] and receipt['stderr_EOF'] and receipt['stderr_bytes']==0
        assert not receipt['forced_cleanup'] and not receipt.get('timed_out')
        assert not receipt['cleanup_errors'] and not receipt['running_descendants_after_cleanup']
        assert not receipt['terminated_process_groups']
        assert json.loads((directory/'runner.json').read_bytes())==receipt
        for channel in ('stdout','stderr'):
            assert pin((directory/('runner.'+channel)).read_bytes())==dict(
                bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])
        return receipt
    try:
        python=[sys.executable,'-I','-S','-B']
        tools=capsule/'source/tools/current_runtime'
        execute('partition',python+[tools/'integrated_is_set_to1317_v1/partition_portable.py',
            '--runtime',capsule/'runtime/aggregate.hepta',
            '--rng',tools/'integrated_is_set_to1317_v1/rng03.hepta',
            '--owners',tools/'integrated_is_set_to1317_v1/owners.hepta',
            '--name','clone-view-release2696-v1','--prefix','hiacrelease','--output',output/'source'])
        partition=json.loads((output/'source/partition.json').read_bytes())
        assert partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN'
        assert partition['functions']==2696 and partition['units_planned']==53
        assert (output/'source/manifest.json').read_bytes()==(capsule/'native/manifest.json').read_bytes()
        execute('native',python+[tools/'linker_image16_v1/portable.py',
            '--manifest',output/'source/manifest.json','--source-root',output/'source',
            '--compiler',capsule/'native/toolchain/stack-module-compiler',
            '--linker',capsule/'native/toolchain/stack-linker-session','--output',output/'native'])
        build=json.loads((output/'native/build.json').read_bytes())
        original=json.loads((capsule/'native/build.json').read_bytes())
        assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged']
        for key in ('source_sha256','native_sha256','native_bytes','functions','blocks','instructions',
                    'units_planned','complete_core_bodies_matched','global_exports','module_dependencies',
                    'compiler_sha256','linker_sha256','limits','stack','units','linker_image16_derivation'):
            assert build[key]==original[key],key
        products={}
        for path in sorted((output/'native').rglob('*')):
            assert not path.is_symlink()
            if path.is_file() and path.relative_to(output/'native').as_posix()!='build.json':
                products[path.relative_to(output/'native').as_posix()]=pin(path.read_bytes())
        assert len(products)==166 and products==manifest['native_products']
        assert pin((output/'native/heptatorch').read_bytes())==manifest['native']
        assert len(build['processes'])==54
        for record in build['processes']:
            assert record['started'] and record['exit_code']==0 and record['stdout_EOF'] and record['stderr_EOF']
            assert record['stderr_bytes']==0 and not record.get('timed_out')
        all_project_inputs={}
        for report in (partition,build):
            for path,expected in report['inputs'].items():
                target=Path(path).resolve(strict=True)
                assert target.is_relative_to(capsule) or target.is_relative_to(output/'source')
                actual=pin(target.read_bytes())
                if isinstance(expected,str):assert actual['sha256']==expected
                else:assert actual==expected
                all_project_inputs[str(target)]=actual
        assert snapshot()==before
        assert (HERE/'capsule-manifest.json').read_bytes()==manifest_raw
        result.update(status='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_166_PRODUCTS',
            original_product_inventory_byte_equal=True,complete_products=products,
            project_input_files=len(all_project_inputs),all_project_inputs=all_project_inputs,
            all_project_inputs_inside_capsule_or_fresh_partition=True,
            all_capsule_files_unchanged=True,functions=2696,units=53,
            native_processes=54,coordinator_processes=2,
            new_build=pin((output/'native/build.json').read_bytes()),
            new_partition=pin((output/'source/partition.json').read_bytes()))
    except BaseException as error:
        result.update(status='FAIL_PORTABLE_CAPSULE_REBUILD',error=dict(type=type(error).__name__,
            message=str(error),traceback=traceback.format_exc()))
    with (output/'report.json').open('xb') as saved:saved.write(encoded(result))
    print(json.dumps({key:result.get(key) for key in ('status','functions','units','native_processes',
        'coordinator_processes','project_input_files','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_PORTABLE_COLD_BUILD_AND_ALL_166_PRODUCTS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
