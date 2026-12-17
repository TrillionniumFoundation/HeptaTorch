#!/usr/bin/env python3
"""Preserve every original qualification byte in a directly reversible Git envelope."""
import base64
import hashlib
import json
from pathlib import Path
import zlib

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'qualification-final/qualification.json'


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write(path, value):
    with path.open('x') as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    raw = SOURCE.read_bytes()
    assert identity(raw) == dict(bytes=1153725, sha256='6780003d3258f2c765e407a948fa25d22bb3829761f0fa9f1c8446592281c929')
    original = json.loads(raw)
    parts = sorted((ROOT / 'qualification-final/source-transfer').glob('qualification.json.gz.chunk-*'))
    assert len(parts) == 4
    compressed = b''.join(path.read_bytes() for path in parts)
    assert identity(compressed) == dict(bytes=207143, sha256='850a2ae65b439cf93f27f7d2b338c934009ab5bd831d059c46c77fd660edf42a')
    decoder = zlib.decompressobj(31)
    restored = decoder.decompress(compressed, len(raw) + 1) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and restored == raw
    envelope = dict(schema='heptatorch.f64-ad2504.complete-original-qualification-envelope.v1',
        status='LOSSLESS_COMPLETE_ORIGINAL_QUALIFICATION_REPORT', codec='gzip+base64',
        original=identity(raw), compressed=identity(compressed), data=base64.b64encode(compressed).decode(),
        original_status=original['status'], all_original_json_bytes_retained=True,
        original_files_modified=False, numerical_predicates_modified=False,
        source_sha256=original['source_sha256'], native_sha256=original['native_sha256'])
    output = ROOT / 'qualification-publication'
    output.mkdir(exist_ok=False)
    write(output / 'qualification-original.json', envelope)
    read = json.loads((output / 'qualification-original.json').read_bytes())
    assert read == envelope and base64.b64decode(read['data'], validate=True) == compressed
    summary = {key: original[key] for key in ('schema', 'status', 'scope', 'source_sha256', 'native_sha256',
        'counts', 'complete_original_native_files', 'complete_original_native_physical_bytes',
        'complete_kernel_process_files', 'complete_mapping_observations', 'ordinary_bounded_metadata_successes',
        'original_freed_graph_refusals', 'numerical_summary', 'original_numerical_predicates_unchanged',
        'original_engine_sha256', 'reference_report', 'reference_population_sha256', 'plan',
        'native_report', 'pure_report', 'build_final', 'build_counts', 'complete_build_inputs',
        'complete_build_reports', 'processes', 'initial_failure_preserved', 'cases', 'source_files',
        'complete_checked_files', 'complete_checked_physical_bytes', 'original_evidence_modified',
        'new_HIA_functions_introduced', 'Torch_executed_by_qualification', 'native_executed_by_qualification',
        'full_pytorch_rewrite_complete')}
    summary.update(publication_kind='Compact index with the complete original qualification in the adjacent reversible envelope',
        complete_original_qualification=identity(raw), original_envelope=dict(path='qualification-original.json',
            **identity((output / 'qualification-original.json').read_bytes())),
        full_original_input_map_and_all_other_fields_preserved_in_envelope=True)
    write(output / 'local-qualification.json', summary)
    assert SOURCE.read_bytes() == raw
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_QUALIFICATION_ENVELOPE', original=identity(raw),
        envelope=identity((output / 'qualification-original.json').read_bytes()),
        compact_index=identity((output / 'local-qualification.json').read_bytes())), sort_keys=True))


if __name__ == '__main__':
    main()
