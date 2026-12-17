#!/usr/bin/env python3
"""Restore every complete donor/reference capsule member without rewriting receipts."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import io
import json
import lzma
import stat
import tarfile

HERE = Path(__file__).resolve().parent
MANIFEST_SHA256 = '598aa12181721075cf8d10f3d0c3f25adc80cd03cbe8154aa50d6d316dd6acd5'
MANIFEST_BYTES = 15652


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def relative(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and str(p) == name and '..' not in p.parts and '\\' not in name,
         'literal safe original capsule path')
    return p


def read_manifest():
    raw = (HERE / 'capsule-manifest.json').read_bytes()
    need(pin(raw) == dict(bytes=MANIFEST_BYTES, sha256=MANIFEST_SHA256), 'complete frozen supplemental manifest')
    manifest = json.loads(raw)
    need(manifest['schema'] == 'heptatorch.common2671.complete-reused-input-capsule.v1'
         and manifest['status'] == 'FROZEN_COMPLETE_DONOR_AND_REUSED_ACTUAL_REFERENCES'
         and manifest['total_files'] == len(manifest['members']) == 42
         and manifest['original_reference_files'] == 41 and manifest['source_files'] == 1
         and manifest['original_bytes'] == sum(x['bytes'] for x in manifest['members'].values()) == 16081108,
         'complete donor and both original actual-reference populations')
    need(manifest['donor_source_sha256'] == '021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb'
         and manifest['fresh_Torch_reference_claimed'] is False
         and manifest['historical20_stages_rebuilt'] is False
         and manifest['original_reference_directories_complete'] is True,
         'explicit reused inputs without transferred numerical qualification')
    return raw, manifest


def verify_restored(output):
    output = Path(output).resolve(strict=True)
    raw, manifest = read_manifest()
    need((output / 'capsule-manifest.json').read_bytes() == raw, 'complete restored original manifest')
    names = {p.relative_to(output).as_posix() for p in output.rglob('*') if p.is_file() or p.is_symlink()}
    need(names == set(manifest['members']) | {'capsule-manifest.json', 'restore-report.json'},
         'entire restored capsule file census')
    observed = {}
    for name, expected in manifest['members'].items():
        p = output.joinpath(*relative(name).parts)
        before = p.lstat()
        need(stat.S_ISREG(before.st_mode), 'complete ordinary restored member')
        data = p.read_bytes()
        after = p.lstat()
        fields = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
        need(all(getattr(before, k) == getattr(after, k) for k in fields), 'restored input unchanged during full read')
        value = dict(**pin(data), mode=stat.S_IMODE(before.st_mode))
        need(value == {k: expected[k] for k in value}, 'every restored original byte and mode: ' + name)
        observed[name] = value
    report_raw = (output / 'restore-report.json').read_bytes()
    report = json.loads(report_raw)
    need(report['status'] == 'PASS_COMPLETE42_ORIGINAL_MEMBERS_AND_LITERAL_RECEIPTS_RESTORED'
         and report['output'] == str(output) and report['restored'] == observed
         and report['manifest'] == pin(raw) and report['all_original_receipt_bytes_unchanged'] is True,
         'complete actual restoration mapping and unchanged receipt proof')
    need((HERE / 'capsule-manifest.json').read_bytes() == raw, 'complete manifest unchanged after physical recheck')
    return dict(schema='heptatorch.common2671.reused-inputs-physical-check.v1',
                status='PASS_ALL42_COMPLETE_RESTORED_FILES_AND_ORIGINAL_RECEIPTS',
                root=str(output), manifest=pin(raw), restore_report=pin(report_raw), restored=observed,
                all_original_receipt_bytes_unchanged=True, actual_Torch_reexecuted=False, native_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    raw_manifest, manifest = read_manifest()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), 'fresh explicit ordinary restoration root')
    packed = (HERE / 'payload.tar.xz').read_bytes()
    need(pin(packed) == manifest['archive']['xz'] and len(packed) <= 16 * (1 << 20), 'whole bounded compressed capsule')
    need(manifest['archive']['tar']['bytes'] <= 20 * (1 << 20), 'bounded complete original tar size')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    raw = decoder.decompress(packed, max_length=manifest['archive']['tar']['bytes'] + 1)
    need(decoder.eof and not decoder.unused_data and pin(raw) == manifest['archive']['tar'],
         'complete single XZ stream, EOF and full original tar hash')
    output.mkdir(parents=True)
    observed = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        entries = archive.getmembers()
        need([x.name for x in entries] == sorted(manifest['members']), 'all42 unique original members in order')
        for item in entries:
            expected = manifest['members'][item.name]
            need(item.isfile() and not item.islnk() and not item.issym(), 'ordinary original member only')
            need((item.mode, item.size, item.uid, item.gid, item.mtime)
                 == (expected['mode'], expected['bytes'], 0, 0, 0), 'complete deterministic header and original mode')
            with archive.extractfile(item) as source:
                data = source.read()
            need(pin(data) == {k: expected[k] for k in ('bytes', 'sha256')}, 'every complete original member byte')
            target = output.joinpath(*relative(item.name).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as saved:
                saved.write(data)
            target.chmod(expected['mode'])
            observed[item.name] = dict(**pin(data), mode=expected['mode'])
        need(not any(raw[archive.offset:]), 'complete zero tar tail')
    need((HERE / 'capsule-manifest.json').read_bytes() == raw_manifest
         and pin((HERE / 'payload.tar.xz').read_bytes()) == manifest['archive']['xz'],
         'all capsule bytes unchanged after complete restoration')
    with (output / 'capsule-manifest.json').open('xb') as f:
        f.write(raw_manifest)
    report = dict(schema='heptatorch.common2671.complete-reused-input-restore.v1',
                  status='PASS_COMPLETE42_ORIGINAL_MEMBERS_AND_LITERAL_RECEIPTS_RESTORED',
                  output=str(output), files=42, original_bytes=16081108, manifest=pin(raw_manifest),
                  archive=manifest['archive'], restored=observed, all_original_receipt_bytes_unchanged=True,
                  all_original_modes_preserved=True, complete_single_XZ_EOF=True,
                  original_historical_paths_rewritten=False, compiler_executed=False, native_executed=False, Torch_executed=False)
    (output / 'restore-report.json').write_text(json.dumps(report, sort_keys=True, indent=2) + '\n')
    verify_restored(output)
    print(json.dumps({k: report[k] for k in ('status', 'files', 'original_bytes', 'manifest')}, sort_keys=True))


if __name__ == '__main__':
    main()
