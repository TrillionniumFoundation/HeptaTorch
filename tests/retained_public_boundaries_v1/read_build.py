#!/usr/bin/env python3
"""Isolate all original emitter module caches while reading every build product."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 'isolated unoptimized original build reader')
    profile = binding.load(binding.HERE / 'profile.py', 'retained_boundary_build_profile')
    reader = binding.load(profile.READER, 'retained_boundary_original_whole_build_reader', profile.READER_SHA)
    proof = reader.recheck(profile.BUILD_REPORT, profile.SOURCE_PACKAGE)
    binding.need(proof['source_sha256'] == profile.SOURCE and proof['native_sha256'] == profile.NATIVE,
                 'exact fixed source and ELF from the complete original reader')
    binding.need(binding.identity(profile.BINARY)['sha256'] == profile.NATIVE,
                 'whole executable independently matches the reader')
    binding.save(args.output, proof)
    print(json.dumps(dict(status=proof['status'], source_sha256=profile.SOURCE, native_sha256=profile.NATIVE), sort_keys=True))


if __name__ == '__main__':
    main()
