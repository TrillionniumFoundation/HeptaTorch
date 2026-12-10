#!/usr/bin/env python3
"""Guard the unchanged SELU pure-replay predicates against any live execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def audit(event, arguments):
    if event in ('subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.posix_spawnp',
                 'os.fork', 'os.forkpty', 'resource.prlimit', 'resource.setrlimit'):
        raise RuntimeError('pure SELU replay refuses live execution and resource changes')
    if event == 'import' and arguments and (arguments[0] == 'torch' or arguments[0].startswith('torch.')):
        raise RuntimeError('pure SELU replay refuses Torch import')
    if event == 'open' and arguments and isinstance(arguments[0], (str, bytes)):
        spelling = arguments[0].decode() if isinstance(arguments[0], bytes) else arguments[0]
        if spelling == '/proc' or spelling.startswith('/proc/'):
            raise RuntimeError('pure SELU replay refuses live process observations')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('directory', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    for name in ('expected-report-sha256', 'expected-reader-sha256', 'expected-source-contract-sha256'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
    assert sys.flags.dont_write_bytecode and not sys.flags.optimize and 'torch' not in sys.modules
    raw = (HERE / 'source-contract.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == args.expected_source_contract_sha256
    contract = json.loads(raw)
    assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest() == contract['local_inputs']['pure_reader.py']
    reader_path = HERE / 'read_record.py'
    reader = reader_path.read_bytes()
    assert hashlib.sha256(reader).hexdigest() == args.expected_reader_sha256 == contract['local_inputs']['read_record.py']
    sys.addaudithook(audit)
    spec = importlib.util.spec_from_file_location('combined_selu_frozen_pure_reader', reader_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(reader, str(reader_path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    module.run(args)
    assert 'torch' not in sys.modules and reader_path.read_bytes() == reader


if __name__ == '__main__':
    main()
