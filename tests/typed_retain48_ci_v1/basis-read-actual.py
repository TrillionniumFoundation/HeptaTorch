#!/usr/bin/env python3
"""Read every complete actual typed clone lifecycle observation without Torch or native execution."""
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
         'isolated unoptimized pure reader without site imports')
    source = ORIGINAL_READER.read_bytes()
    need(hashlib.sha256(source).hexdigest() == ORIGINAL_READER_SHA, 'whole unchanged actual physical-snapshot decoder')
    parsed = ast.parse(source)
    definitions = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == 'validate_snapshot']
    need(len(definitions) == 1, 'one entire original physical projection predicate')
    namespace = dict(need=need, math=math, itertools=itertools)
    exec(compile(ast.get_source_segment(source.decode(), definitions[0]), str(ORIGINAL_READER), 'exec'), namespace)
    validate = namespace['validate_snapshot']
    spec = importlib.util.spec_from_file_location('typed_complete_original_cases', HERE / 'cases.py')
    cases = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cases)
    recipes = cases.cases()
    report = json.loads((args.actual / 'report.json').read_bytes())
    need(report['status'] == 'PASS_ACTUAL_PINNED_TORCH_TYPED_RETAINED_CLONE48'
         and report['population_sha256'] == cases.digest(recipes)
         and report['actual_torch_executed'] and not report['native_executed']
         and report['sources_before'] == report['sources_after']
         and report['wheel_before'] == report['wheel_after'], 'actual complete original typed reference custody')
    for path, expected in report['sources_before'].items():
        need(pin(path) == expected, 'every whole original observation producer')
    for name, expected in report['artifacts'].items():
        need(Path(name).name == name and pin(args.actual / name) == expected, 'each complete actual reference artifact')
    need(json.loads((args.actual / 'population.json').read_bytes()) == recipes, 'all original literal typed input recipes')
    before = json.loads((args.actual / 'installed-before.json').read_bytes())
    after = json.loads((args.actual / 'installed-after.json').read_bytes())
    need(before == after, 'whole fixed actual Torch installation unchanged')
    library = str(Path(before['root']) / 'torch/lib/libtorch_cpu.so')
    for name in ('maps-before.txt', 'maps-after.txt'):
        need(library in (args.actual / name).read_text(), 'verified actual libtorch_cpu remained mapped')
    with gzip.open(args.actual / 'cases.jsonl.gz', 'rb') as stream:
        rows = [json.loads(line) for line in stream]
        need(stream.read() == b'', 'every gzip record read through CRC and EOF')
    need(len(rows) == len(recipes) == 48, 'complete fixed typed clone lifecycle population')
    counts = dict(cases=0, view_success=0, view_error=0, construction_success=0,
                  construction_error=0, backward_success=0, backward_error=0)
    snapshots = 0

    def visit(value):
        nonlocal snapshots
        if isinstance(value, dict):
            if 'physical_hex' in value and 'logical_hex' in value:
                validate(value)
                need(value['dtype'] in (5, 6) and value['width'] == 2 and len(value['shape']) in (5, 64),
                     'explicit observed typed dtype width and rank')
                snapshots += 1
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    for recipe,row in zip(recipes,rows):
        need(row['recipe']==recipe and row['id']==recipe['id'] and row['actual_torch_executed']
             and not row['native_executed'],'every whole ordered actual retained48 case')
        depth=recipe['clone_depth']
        need(row['view_constructions']==[] and len(row['constructions'])==depth
            and len(row['retentions'])==2*depth and len(row['backward'])==4,'all exact normal construction, retain and backward events')
        for index,event in enumerate(row['constructions']):
            need(event['index']==index and event['status']=='success' and event['kind']=='clone'
                and event['memory_format']=='preserve','each actual chain construction')
        for index,event in enumerate(row['retentions']):
            need(event['index']==index//2 and event['repeat']==index%2 and event['status']=='success'
                and event['after']['clones'][index//2]['identity']['retains_grad'],'actual repeated retained flag')
        for index,event in enumerate(row['backward']):
            need(event['index']==index and event['seed_index']==recipe['backward_seed_indices'][index]
                and event['retain_graph'] is True and event['create_graph'] is False and event['status']=='success',
                'every complete real backward normal argument and outcome')
            need(event['after']['leaf_gradient'] is not None and all(x is not None for x in event['after']['clone_gradients'])
                and len(event['after_hold']['held_gradients'])==(index+1)*(depth+1),'all real retained and saved gradient observations')
            need(('clear_gradients' in event)==(index in recipe['clear_after']),'exact planned real clear boundaries')
            if 'clear_gradients' in event:
                clear=event['clear_gradients']
                need(clear['status']=='success' and clear['after']['leaf_gradient'] is None
                    and all(x is None for x in clear['after']['clone_gradients']),'each actual bound gradient cleared')
        need(row['final']['leaf_gradient'] is None and all(x is None for x in row['final']['clone_gradients'])
            and row['released_held_gradients']['held_gradients']==[],'actual clear and saved wrapper release')
        need(row['releases']==dict(after_clones=dict(leaf=True,clones=[False]*depth,seeds=[True,True]),
            after_all=dict(leaf=False,clones=[False]*depth,seeds=[False,False])),'all actual wrapper release observations')
        counts['cases']+=1;counts['construction_success']+=depth;counts['backward_success']+=4
        visit(row)
    need(counts == report['counts'] and ORIGINAL_READER.read_bytes() == source and 'torch' not in sys.modules,
         'all actual outcome counters reconstructed with unchanged physical reader and no Torch execution')
    result = dict(status='PASS_COMPLETE_ACTUAL_TYPED_RETAINED_CLONE48_READBACK', counts=counts,
                  population_sha256=cases.digest(recipes), complete_snapshots=snapshots,
                  original_snapshot_reader=pin(ORIGINAL_READER), original_report=pin(args.actual / 'report.json'),
                  original_artifacts=report['artifacts'], actual_torch_executed=False, native_executed=False,
                  expected_gradient_arithmetic_computed=False, runtime_numerical_qualified=False)
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], counts=counts, complete_snapshots=snapshots), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
