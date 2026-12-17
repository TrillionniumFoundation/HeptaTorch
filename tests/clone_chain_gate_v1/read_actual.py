#!/usr/bin/env python3
"""Read every actual chain observation and validate complete physical snapshots."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL_READER = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source/tests/rankn_triangle_autograd_v1/reference_rows.py')
ORIGINAL_READER_SHA = 'ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df'


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--actual', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete observation reader without Torch')
    source = ORIGINAL_READER.read_bytes()
    need(hashlib.sha256(source).hexdigest() == ORIGINAL_READER_SHA, 'entire original complete physical-snapshot reader')
    parsed = ast.parse(source)
    definitions = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == 'validate_snapshot']
    need(len(definitions) == 1, 'one complete original snapshot predicate')
    original_function = ast.get_source_segment(source.decode(), definitions[0])
    namespace = dict(need=need, math=math, itertools=itertools)
    exec(compile(original_function, str(ORIGINAL_READER), 'exec'), namespace)
    validate = namespace['validate_snapshot']
    spec = importlib.util.spec_from_file_location('clone_chain_complete_observation_cases', HERE / 'cases.py')
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    recipes = cases.cases()
    report = json.loads((args.actual / 'report.json').read_bytes())
    need(report['status'] == 'PASS_ACTUAL_PINNED_TORCH_CLONE_CHAIN_GATE'
         and report['population_sha256'] == cases.digest(recipes)
         and report['actual_torch_executed'] and not report['native_executed']
         and report['sources_before'] == report['sources_after'] and report['wheel_before'] == report['wheel_after'],
         'complete actual observation and original input custody')
    for path, expected in report['sources_before'].items():
        need(pin(path) == expected, 'every entire original actual producer unchanged')
    for name, expected in report['artifacts'].items():
        need(Path(name).name == name and pin(args.actual / name) == expected, 'every complete actual artifact')
    need(json.loads((args.actual / 'population.json').read_bytes()) == recipes, 'all literal actual inputs')
    before = json.loads((args.actual / 'installed-before.json').read_bytes())
    after = json.loads((args.actual / 'installed-after.json').read_bytes())
    need(before == after, 'entire immutable installation before and after actual execution')
    library = str(Path(before['root']) / 'torch/lib/libtorch_cpu.so')
    for name in ('maps-before.txt', 'maps-after.txt'):
        need(library in (args.actual / name).read_text(), 'verified actual mapped library')
    with gzip.open(args.actual / 'cases.jsonl.gz', 'rb') as stream:
        rows = [json.loads(line) for line in stream]
        need(stream.read() == b'', 'entire original compressed stream to CRC and EOF')
    need(len(rows) == len(recipes) == 168, 'complete fixed chain168 population')
    counts = dict(cases=0, view_success=0, view_error=0, construction_success=0, construction_error=0, backward_success=0, backward_error=0)
    snapshots = 0
    def visit(value):
        nonlocal snapshots
        if isinstance(value, dict):
            if 'physical_hex' in value and 'logical_hex' in value:
                validate(value)
                need(value['dtype'] == 0 and len(value['shape']) in (5, 16, 64), 'explicit probe snapshot dtype and rank')
                snapshots += 1
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    for recipe, row in zip(recipes, rows):
        need(row['recipe'] == recipe and row['id'] == recipe['id']
             and row['actual_torch_executed'] and not row['native_executed'], 'every complete ordered actual case')
        counts['cases'] += 1
        need(len(row['constructions']) == recipe['clone_depth'] and len(row['backward']) == 4
             and len(row['view_constructions']) == len(recipe['views'])
             and len(row['retention']) == 1 + len(recipe['views']) + recipe['clone_depth']
             and len(row['releases']) == len(row['retention']),
             'all actual view and clone nodes, retained gradients, backward and release events')
        for event in row['view_constructions']:
            counts['view_' + event['status']] += 1
        for event in row['constructions']:
            counts['construction_' + event['status']] += 1
        for index, event in enumerate(row['backward']):
            need(event['index'] == index and event['retain_graph'] == recipe['retain_graph'][index]
                 and event['create_graph'] is False, 'every actual backward argument')
            counts['backward_' + event['status']] += 1
        visit(row)
    coverage = cases.coverage(recipes)
    need(counts == report['counts'] and counts['cases'] == 168
         and counts['construction_success'] + counts['construction_error'] == coverage['clone_constructions']
         and counts['view_success'] + counts['view_error'] == coverage['view_constructions']
         and counts['backward_success'] + counts['backward_error'] == coverage['backward_calls'],
         'every actual chain observation independently counted without expected gradient arithmetic')
    need(ORIGINAL_READER.read_bytes() == source, 'whole original snapshot-reader source unchanged')
    result = dict(status='PASS_COMPLETE_ACTUAL_CLONE_CHAIN_GATE_READBACK', counts=counts,
        population_sha256=cases.digest(recipes), complete_snapshots=snapshots,
        original_snapshot_reader=pin(ORIGINAL_READER), original_report=pin(args.actual / 'report.json'),
        original_artifacts=report['artifacts'], actual_torch_executed=False, native_executed=False,
        expected_gradient_arithmetic_computed=False, runtime_numerical_qualified=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], counts=counts, complete_snapshots=snapshots), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
