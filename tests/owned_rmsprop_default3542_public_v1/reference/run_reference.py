#!/usr/bin/env python3
"""Use the fixed installation's existing custody, pins, lock, and supervisor."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

PACKAGE = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2')
ENVIRONMENT = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json')
ENVIRONMENT_SHA256 = '0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0'
COMMON_SHA256 = 'a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'
CUSTODY_SHA256 = '80e9de0b88855db7318d02499c12fe31b58b4d2d42542ff3602103f3a3666189'
PROCESS_SHA256 = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected):
    if pin(path.read_bytes())['sha256'] != expected:
        raise ValueError('fixed original dependency: ' + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with path.open('xb') as stream:
        stream.write(raw)
    return pin(raw)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--source-manifest-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__):
        raise ValueError('isolated non-optimized supervisor')
    source = args.source.resolve(strict=True)
    manifest_raw = (source/'reference-source-manifest.json').read_bytes()
    if pin(manifest_raw)['sha256'] != args.source_manifest_sha256:
        raise ValueError('entire RMSprop reference source manifest')
    manifest = json.loads(manifest_raw)
    for name, expected in manifest['files'].items():
        if pin((source/name).read_bytes()) != expected:
            raise ValueError('entire mathematical producer ' + name)
    output = args.output.absolute()
    output.mkdir(exist_ok=False, parents=True)
    common = load(PACKAGE/'common.py','rmsprop_fixed_common',COMMON_SHA256)
    custody = load(PACKAGE/'custody.py','rmsprop_fixed_custody',CUSTODY_SHA256)
    process = load(PACKAGE/'basis-process.py','rmsprop_fixed_process',PROCESS_SHA256)
    env_raw = common.read(ENVIRONMENT)
    if pin(env_raw)['sha256'] != ENVIRONMENT_SHA256:
        raise ValueError('entire fixed environment record')
    environment = json.loads(env_raw)
    pins = common.load_pins(PACKAGE)
    prefix = Path(environment['private_prefix']).resolve(strict=True)
    python = prefix / pins['python']['path']
    python_identity = common.identity(python)
    if common.simple(python_identity) != {key:pins['python'][key] for key in ('bytes','sha256')}:
        raise ValueError('exact physical reference interpreter bytes')
    reference_output = output/'reference.json'
    command = [str(python), '-B', str(source/'reference.py'), '--cases', str(source/'cases.json'),
               '--cases-sha256',manifest['files']['cases.json']['sha256'], '--output',str(reference_output)]
    process_dir = output/'process'
    process_dir.mkdir()
    save(output/'intent.json',dict(argv=command,cwd=environment['reference_repository']))
    lock_path = prefix/'strict-oracle.lock'
    lock_identity = common.identity(lock_path)
    receipt = None
    with lock_path.open('r+b') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        before = custody.verify(ENVIRONMENT, ENVIRONMENT_SHA256)
        before_pin = save(output/'custody-before.json',before)
        del before
        try:
            receipt = process.execute(command,process_dir,120,cwd=Path(environment['reference_repository']),mirror_stderr=False)
        finally:
            after = custody.verify(ENVIRONMENT, ENVIRONMENT_SHA256)
            after_pin = save(output/'custody-after.json',after)
            del after
        if before_pin != after_pin:
            raise ValueError('the whole installation custody changed')
        if common.identity(lock_path) != lock_identity:
            raise ValueError('original lock file changed')
    if receipt is None or not common.complete_receipt(receipt,command):
        raise ValueError('reference process lacks a successful complete terminal receipt')
    if common.identity(python) != python_identity:
        raise ValueError('physical Python changed')
    for name, expected in manifest['files'].items():
        if pin((source/name).read_bytes()) != expected:
            raise ValueError('mathematical producer changed')
    reference = json.loads(reference_output.read_bytes())
    report = dict(schema='heptatorch.owned-rmsprop-default-scalar.fixed-public-reference-custody.v1',
        status='PASS_FIXED_REFERENCE_CUSTODY_AND_FINITE_OBSERVATION',
        cases=reference['cases'],snapshots=reference['snapshots'],
        environment=pin(env_raw),fixed_package_pins=pin((PACKAGE/'pins.json').read_bytes()),
        reference_source_manifest=pin(manifest_raw),reference=pin(reference_output.read_bytes()),
        custody_before=before_pin,custody_after=after_pin,entire_before_after_custody_equal=True,
        actual_python=python_identity,process=receipt,lock_released=True,
        HIA_native_executed=False,whole_PyTorch_rewrite_complete=False)
    save(output/'report.json',report)
    print(json.dumps({key:report[key] for key in ('status','cases','snapshots','entire_before_after_custody_equal')}),flush=True)


if __name__ == '__main__':
    main()
