#!/usr/bin/env python3
"""Execute the complete prepared FE source and original physical cold reader."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types


def need(value, message):
    if not value:
        raise ValueError('actual complete FE source reader: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def write(path, raw):
    with path.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), 'the unchanged isolated CPython source semantics')
    root = args.prepared.resolve(strict=True) / 'candidate'
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists() and not out.is_relative_to(root), 'fresh independent readback root')
    out.mkdir(parents=True)
    started = time.monotonic()
    inputs = {}
    fields = ('st_dev', 'st_ino', 'st_size', 'st_mode', 'st_nlink', 'st_mtime_ns', 'st_ctime_ns')

    def read(path, expected=None):
        path = Path(path)
        a = path.lstat()
        need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(a.st_mode)
             and a.st_nlink == 1, 'canonical whole single-link physical input: ' + str(path))
        raw = path.read_bytes()
        z = path.lstat()
        need(all(getattr(a, k) == getattr(z, k) for k in fields), 'whole input unchanged while read')
        need(expected is None or sha(raw) == expected, 'complete expected source or product SHA: ' + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), physical={k: getattr(z, k) for k in fields})
        need(str(path) not in inputs or inputs[str(path)] == row, 'entire repeated physical identity')
        inputs[str(path)] = row
        return raw

    def module(path, name):
        raw = read(path)
        result = types.ModuleType(name)
        result.__file__ = str(path)
        sys.modules[name] = result
        exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), result.__dict__)
        return result

    def audit(event, arguments):
        if event.startswith(('subprocess.', 'socket.')) or event in ('os.system', 'os.fork', 'os.posix_spawn', 'ctypes.dlopen'):
            raise ValueError('complete FE reader does not execute native, Torch, or another producer')

    sys.addaudithook(audit)
    result = dict(schema='heptatorch.full35.actual-FE97-and29-cold-reader.v1', status='RUNNING',
                  native_executed=False, Torch_executed=False, original33_executed=False,
                  original35_qualified=False, numerical_qualification_transferred=False)
    failed = False
    try:
        path = root / 'tools/current_runtime/successor_admission/fe_routes.py'
        reader = module(path, 'whole_original_FE_reader_with_complete_source_domains')
        owner = json.loads(read(root / 'tools/current_runtime/half_addsub_fe_owner_contract.json', reader.OWNER_CONTRACT))
        tombstone = json.loads(read(root / 'tools/current_runtime/half_addsub_fe_tombstone_contract.json', reader.TOMBSTONE_CONTRACT))
        names = reader.selected_names(owner, tombstone)
        proof = reader.actual_fe_owner_paths(names, read)
        need((proof['selected_functions'], proof['aggregate_functions'], proof['linked_support_functions'],
              proof['actual_functions'], proof['canonical_functions'], proof['changed_body_count']) == (99, 97, 2, 3395, 800, 9),
             'all original FE functions, all nine explicit changes and the complete actual source')
        need(proof['actual_source_sha256'] == '0e4a67dba2cbf163ac71139f55416422391246b6e2251418c3321308bfdcd2ad'
             and proof['canonical_source_sha256'] == 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
             and proof['native_sha256'] == 'cab1b88a6d058718d791e46c4b5ceabfc1f008b3323ffd091eeb5cb3322618f5'
             and proof['build_sha256'] == '677d8cb57a9c66b1bc8cdc502f7f48e1763dcdebaf6063733a7e2cc4373658c9',
             'the whole original/current image and first actual cold report identities')
        bridge = proof['complete_I64_single_argument_bridge']
        need(bridge['whole_forward_and_inverse_equal'] is True
             and bridge['all3394_other_bodies_byte_identical'] is True
             and bridge['all1006_proof_bodies_byte_identical'] is True
             and bridge['whole_original_FE_proof_executed'] is True
             and bridge['original_domain_predicates_and_refusals_unchanged'] is True,
             'the complete parent inverse and unmodified original FE proof')
        closure = bridge['full_transitive_closure']
        need(closure['missing'] == closure['terminal_boundaries_stopped'] == []
             and closure['abstract_primitive_stops'] == closure['canonical_alias_stops'] == []
             and closure['all_reachable_bodies_byte_identical'] is True
             and closure['changed_argument_unreachable'] is True,
             'the changed argument is unreachable through every complete actual FE callee and alias')
        support = proof['support_unit_binding']
        need(support['functions'] == 18 and support['actual_object_count'] == 29
             and support['complete_current_build_and_link_admitted'] is True
             and proof['original_numeric_FE_owner_and_tombstone_predicates_must_execute'] is True
             and proof['unknown_names_discarded'] is False
             and proof['historical_bodies_substituted_for_actual_bodies'] is False,
             'complete original linked source and real cold objects, preserving numerical obligations')
        result.update(status='PASS_COMPLETE_ORIGINAL_FE_COLD_AND_CURRENT_SOURCE', complete_proof=proof,
                      complete_original_FE_cold_reader_returned=True,
                      source_domain_only_flag_retained_inside_proof=True)
    except BaseException:
        failed = True
        result.update(status='FAIL_COMPLETE_ORIGINAL_FE_COLD_AND_CURRENT_SOURCE', error=traceback.format_exc())
        print(result['error'], file=sys.stderr, flush=True)
    finally:
        try:
            for path, original in list(inputs.items()):
                read(Path(path), original['sha256'])
                need(inputs[path] == original, 'every complete original input unchanged after FE gate')
            result['all_complete_inputs_unchanged'] = True
        except BaseException:
            failed = True
            result.update(status='FAIL_COMPLETE_ORIGINAL_FE_COLD_AND_CURRENT_SOURCE', readback_error=traceback.format_exc())
        result.update(inputs=inputs, elapsed_seconds=time.monotonic() - started)
        raw = encoded(result)
        packed = gzip.compress(raw, compresslevel=9, mtime=0)
        write(out / 'report.json', raw)
        write(out / 'complete-report.json.gz', packed)
        summary = {k: result[k] for k in ('schema', 'status', 'elapsed_seconds', 'native_executed', 'Torch_executed', 'original33_executed', 'original35_qualified')}
        summary.update(report=dict(bytes=len(raw), sha256=sha(raw)), gzip=dict(bytes=len(packed), sha256=sha(packed)), physical_inputs=len(inputs))
        write(out / 'summary.json', encoded(summary))
        print(json.dumps(summary, sort_keys=True), flush=True)
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
