#!/usr/bin/env python3
"""Whole original paired product reader plus independently repeated complete2611 source replay."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / 'basis-build-reader.py'
EDITS = HERE / 'build-reader-edits.json'
ORIGINAL_SHA = '58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def derive():
    raw, specification = ORIGINAL.read_bytes(), EDITS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError('whole frozen original native product reader')
    proof = json.loads(specification)
    if proof['original_sha256'] != ORIGINAL_SHA:
        raise ValueError('complete reader inverse parent')
    source = raw.decode()
    for item in proof['edits']:
        before, after, count = item['before'], item['after'], item['count']
        if source.count(before) != count or after in source:
            raise ValueError('complete counted source specialization')
        source = source.replace(before, after)
    inverse = source
    for item in reversed(proof['edits']):
        if inverse.count(item['after']) != item['count']:
            raise ValueError('complete counted source inverse')
        inverse = inverse.replace(item['after'], item['before'])
    if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != proof['derived_sha256']:
        raise ValueError('all original paired product and terminal process predicates recovered')
    ast.parse(source)
    if ORIGINAL.read_bytes() != raw or EDITS.read_bytes() != specification:
        raise ValueError('whole original reader and derivation unchanged')
    profile = load(HERE / 'profile.py', 'clone720_exact_native_profile')
    namespace = dict(__name__='clone2622_complete_original_reader', __file__=str(Path(__file__).resolve()),
        EXACT_ORIGINAL_READER=str(ORIGINAL), EDITS_PATH=str(EDITS), PROFILE=profile)
    exec(compile(source, str(HERE / 'derived-build-reader.py'), 'exec'), namespace)
    return namespace['recheck'], profile, proof


def previous2625_recheck(build_report, source_package):
    function, profile, derivation = derive()
    result = function(Path(build_report), Path(source_package))
    if result['source_sha256'] != profile.SOURCE or result['native_sha256'] != profile.NATIVE:
        raise ValueError('exact actually compiled clone2622 image')
    if result['counts'] != dict(native_products=296, native_processes=96, coordinator_processes=4):
        raise ValueError('all actual47-unit paired products and terminal processes')
    result['reader_derivation'] = derivation
    return result


def recheck(build_report, source_package):
    profile = load(HERE / 'profile.py', 'clone720_exact_common_build_profile')
    raw = profile.COMMON_READER.read_bytes()
    if hashlib.sha256(raw).hexdigest() != profile.COMMON_READER_SHA:
        raise ValueError('whole exact common-image independent build reader')
    reader = load(profile.COMMON_READER, 'clone720_complete_common_image_reader')
    result = reader.recheck(Path(build_report), Path(source_package))
    if (result['source_sha256'] != profile.SOURCE or result['native_sha256'] != profile.NATIVE
            or result['counts'] != profile.COMMON_READER_COUNTS
            or not result['source_inverse_regenerated']
            or result['complete_files_rechecked'] <= 0 or result['complete_reports_rechecked'] <= 0):
        raise ValueError('every exact common source, paired native product and complete original report')
    if profile.COMMON_READER.read_bytes() != raw:
        raise ValueError('whole common reader unchanged')
    result['clone720_common_reader'] = dict(path=str(profile.COMMON_READER), bytes=len(raw),
        sha256=profile.COMMON_READER_SHA, explicit_retained_route=60025, explicit_clone_route=60020)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--image', choices=('common2696',), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError('isolated unoptimized complete build reader')
    profile = load(HERE / 'profile.py', 'clone720_exact_common_profile')
    if args.image == 'baseline2611':
        if hashlib.sha256(profile.PARENT_READER.read_bytes()).hexdigest() != profile.PARENT_READER_SHA:
            raise ValueError('whole fixed parent reader')
        parent = load(profile.PARENT_READER, 'clone720_complete_baseline2611_reader')
        result = parent.recheck(profile.PARENT / 'paired-v1/report.json',
            profile.PARENT / 'source/tools/current_runtime/unified_native_envelope_build_v1')
    else:
        result = recheck(profile.BUILD, profile.SOURCE_PACKAGE)
    with args.output.open('x') as out:
        out.write(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ('status', 'source_sha256', 'native_sha256', 'counts',
        'complete_files_rechecked', 'complete_reports_rechecked')}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
