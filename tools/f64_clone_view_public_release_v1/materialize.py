"""Apply only the two frozen lifetime bodies to the complete d666 source.

Run against a restored cd13 source directory and its complete build receipt.
The output is a new directory; this tool never edits the basis or a default.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
BASIS_SOURCE = 'd6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53'
BASIS_MANIFEST = 'e63ac98b67b684c4459c64e254f65996a6365eeff3ef0868faa3ad921ed09052'
BASIS_BUILD = '162dcdae8b27c9885743526cd6828bdd89301d40880844ef0a36631f4d95d5aa'
CANDIDATE_SOURCE = '36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5'
CANDIDATE_MANIFEST = 'c0cb7c6ce3dac42e358bc3495c172338a6172cbd5d8cfb712560e6b4fd8fe83b'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    assert not path.is_symlink()
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno()); raw = stream.read(); after = os.fstat(stream.fileno())
    fields = lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    assert stat.S_ISREG(before.st_mode) and fields(before)==fields(after)
    return raw, dict(bytes=len(raw),sha256=sha(raw),device=before.st_dev,inode=before.st_ino,
                     mode=stat.S_IMODE(before.st_mode),links=before.st_nlink,
                     mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns)


def encoded(value):
    return (json.dumps(value,indent=2,sort_keys=True)+'\n').encode()


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis-source',type=Path,required=True)
    parser.add_argument('--basis-build',type=Path,required=True)
    parser.add_argument('--patches',type=Path,default=HERE/'patch')
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    assert not args.output.exists() and not args.output.is_symlink()
    inputs = {}
    def read(path,expected=None):
        raw,physical = pin(path)
        assert expected is None or sha(raw)==expected
        inputs[str(path.resolve())] = physical
        return raw
    source = args.basis_source.resolve()
    runtime = read(source/'runtime.hepta',BASIS_SOURCE)
    manifest_raw = read(source/'manifest.json',BASIS_MANIFEST)
    receipt = read(args.basis_build.resolve(),BASIS_BUILD)
    build = json.loads(receipt)
    assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==BASIS_SOURCE
    target = copy.deepcopy(json.loads(manifest_raw))
    pairs = []
    for name in ('typedclone2711_previous_tensor_row_release','graph_collect_since'):
        before = read(args.patches/'bodies-before'/(name+'.hepta'))
        after = read(args.patches/'bodies-after'/(name+'.hepta'))
        assert re.fullmatch(rb'fn '+name.encode()+rb'\(.*\nend\n',before,re.S)
        assert re.fullmatch(rb'fn '+name.encode()+rb'\(.*\nend\n',after,re.S)
        assert runtime.count(before)==1
        pairs.append((before,after))
    changed_runtime = runtime
    for before,after in pairs:
        changed_runtime = changed_runtime.replace(before,after)
    assert sha(changed_runtime)==CANDIDATE_SOURCE
    target['name']='f64_clone_view_public_release_v2'
    target.pop('expected_native_sha256',None)
    target['runtime'].update(sha256=sha(changed_runtime),
        functions=len(re.findall(rb'^fn ',changed_runtime,re.M)),
        blocks=len(re.findall(rb'^block ',changed_runtime,re.M)),
        instructions=changed_runtime.count(b' = '))
    files = {'runtime.hepta':changed_runtime}
    changed_units = []
    for entry in target['units']:
        relative = Path(entry['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        raw = read(source/relative,entry['sha256'])
        changed = raw
        for before,after in pairs:
            changed = changed.replace(before,after)
        if changed!=raw:
            changed_units.append(entry['name'])
            entry.pop('expected_object_sha256',None)
        else:
            entry['expected_object_sha256']=next(item['object_sha256'] for item in build['units'] if item['name']==entry['name'])
        entry['sha256']=sha(changed)
        files[entry['path']]=changed
    assert changed_units==['scan3920v1_04']
    files['manifest.json']=encoded(target)
    assert sha(files['manifest.json'])==CANDIDATE_MANIFEST
    args.output.mkdir(parents=True,exist_ok=False)
    outputs = {}
    for relative,raw in sorted(files.items()):
        path = args.output/relative
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
        path.chmod(0o600)
        actual,physical = pin(path)
        assert actual==raw and physical['links']==1
        outputs[relative]=physical
    assert len(outputs)==33
    assert all(pin(Path(path))[1]==physical for path,physical in inputs.items())
    report = dict(status='PASS_EXACT_MATERIALIZATION_ONLY',inputs=inputs,outputs=outputs,
                  all_inputs_unchanged=True,changed_functions=[
                      'typedclone2711_previous_tensor_row_release','graph_collect_since'],
                  changed_units=changed_units,source_sha256=CANDIDATE_SOURCE,
                  manifest_sha256=CANDIDATE_MANIFEST,native_executed=False,
                  source33_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
    with (args.output/'materialization.json').open('xb') as stream:
        stream.write(encoded(report))
    print(json.dumps({key:report[key] for key in ('status','changed_units','source_sha256','manifest_sha256')},sort_keys=True))


if __name__=='__main__':
    main()
