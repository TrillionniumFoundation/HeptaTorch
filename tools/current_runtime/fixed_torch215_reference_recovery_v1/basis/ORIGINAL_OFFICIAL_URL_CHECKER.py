#!/usr/bin/env python3
"""Read the fixed official wheel and every ZIP member; never import Torch."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import struct
import zipfile

WHEEL = dict(bytes=209530490, sha256='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3')
MANIFEST = '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0'
URL = 'https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl'
SELECTED = (
    'torch/_C.cpython-312-x86_64-linux-gnu.so', 'torch/__init__.py', 'torch/lib/libtorch_cpu.so',
    'torch/autograd/graph.py', 'torch/include/torch/csrc/autograd/functions/accumulate_grad.h',
    'torch/include/torch/csrc/autograd/utils/grad_layout_contract.h',
)


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode), 'ordinary complete official input')
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    b = path.lstat()
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_mtime_ns', 'st_ctime_ns')
    need(all(getattr(a, k) == getattr(b, k) for k in fields), 'all original wheel bytes stable during read')
    return dict(bytes=a.st_size, sha256=digest)


def verify(wheel, reference_inputs):
    wheel = Path(wheel).resolve(strict=True)
    directory = Path(reference_inputs).resolve(strict=True)
    manifest_path = directory / 'typed_reference/official-wheel-members.json.gz'
    before = identity(manifest_path)
    compressed = manifest_path.read_bytes()
    raw = gzip.decompress(compressed)
    need(hashlib.sha256(raw).hexdigest() == MANIFEST, 'complete frozen official wheel member manifest')
    manifest = json.loads(raw)
    need(manifest['wheel']['url'] == URL
         and {k: manifest['wheel'][k] for k in WHEEL} == WHEEL
         and manifest['member_count'] == len(manifest['members']) == 13337
         and manifest['file_count'] == 12568 and manifest['directory_count'] == 769,
         'exact official archive and full original member census')
    need(identity(wheel) == WHEEL, 'all209530490 original wheel bytes and fixed SHA')
    # The fixed wheel is a single ordinary ZIP with its original complete footer.
    with wheel.open('rb') as stream:
        stream.seek(max(0, WHEEL['bytes'] - 65557))
        tail = stream.read()
    position = tail.rfind(b'PK\x05\x06')
    need(position >= 0 and position + 22 <= len(tail), 'complete original ZIP EOCD')
    end = struct.unpack('<4s4H2LH', tail[position:position + 22])
    need(end[1] == end[2] == 0 and end[3] == end[4] == 13337
         and position + 22 + end[7] == len(tail)
         and end[5] + end[6] == WHEEL['bytes'] - len(tail) + position,
         'original central directory ends exactly at the complete ZIP footer')
    observed, selected = {}, {}
    total = files = directories = 0
    with zipfile.ZipFile(wheel) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        need(len(names) == len(set(names)) == 13337 and set(names) == set(manifest['members']),
             'every unique original official ZIP member, with no missing or extra member')
        for item in infos:
            name = item.filename
            safe = PurePosixPath(name)
            need(name and not safe.is_absolute() and '..' not in safe.parts and '\\' not in name
                 and str(safe) == name.rstrip('/') and not item.flag_bits & 1,
                 'literal unencrypted original wheel member')
            expected = manifest['members'][name]
            mode = stat.S_IMODE(item.external_attr >> 16)
            kind = 'directory' if item.is_dir() else 'file'
            need(expected['kind'] == kind and item.file_size == expected['bytes']
                 and mode == expected['mode'], 'complete official member header and original mode')
            digest, length = hashlib.sha256(), 0
            with archive.open(item) as stream:
                for block in iter(lambda: stream.read(1 << 20), b''):
                    length += len(block)
                    digest.update(block)
            value = dict(bytes=length, sha256=digest.hexdigest(), mode=mode, kind=kind)
            need(value == expected, 'entire decompressed member and CRC at EOF: ' + name)
            observed[name] = value
            total += length
            files += kind == 'file'
            directories += kind == 'directory'
            if name in SELECTED:
                selected[name] = dict(bytes=length, sha256=digest.hexdigest(), mode=mode)
    need(files == 12568 and directories == 769 and set(selected) == set(SELECTED)
         and total == manifest['member_payload_bytes'], 'complete official member byte and file totals')
    need(identity(wheel) == WHEEL and identity(manifest_path) == before,
         'entire official wheel and captured manifest unchanged after every member CRC/read')
    return dict(schema='heptatorch.common2699.official-wheel-complete-readback.v1',
        status='PASS_FULL_OFFICIAL_WHEEL_EVERY_MEMBER_CRC_SHA_MODE_AND_EOF',
        wheel=dict(path=str(wheel), **WHEEL), manifest=dict(path=str(manifest_path), **before),
        complete_uncompressed_manifest_sha256=MANIFEST, members=13337, files=files,
        directories=directories, member_bytes=total, selected_members=selected,
        all_zip_members_fully_read=True, all_member_CRC_and_EOF_verified=True,
        entire_wheel_before_after_equal=True, all_original_loaded_members_fully_read_from_official_wheel=True,
        current_installation_or_current_Torch_execution_claimed=False,
        historical_installation_receipts_rewritten=False, Torch_executed=False, native_executed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ('wheel', 'reference-inputs', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.wheel, args.reference_inputs)
    with args.output.open('x') as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write('\n')
    print(json.dumps({key: result[key] for key in ('status', 'members', 'member_bytes')}))


if __name__ == '__main__': main()
