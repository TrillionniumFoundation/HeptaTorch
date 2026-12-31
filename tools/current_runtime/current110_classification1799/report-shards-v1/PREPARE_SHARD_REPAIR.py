#!/usr/bin/env python3
import ast, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTROLS = ROOT / 'repo/tools/current_runtime/current110_classification1799'
ORIGINAL = ROOT / 'original'
def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def enc(value): return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()
def body(raw, name):
    lines = raw.decode().splitlines(keepends=True)
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ''.join(lines[node.lineno-1:node.end_lineno]).encode()
def change(raw, old, new, purpose, edits):
    old, new = old.encode(), new.encode()
    assert raw.count(old) == 1, (purpose, raw.count(old))
    pos = raw.index(old)
    after = raw[:pos] + new + raw[pos+len(old):]
    edits.append({'offset': pos, 'before_utf8': old.decode(), 'after_utf8': new.decode(),
                  'purpose': purpose, 'whole_before': pin(raw), 'whole_after': pin(after)})
    return after
def finish(name, inverse, original_subdir, raw, edits):
    before = (ORIGINAL/original_subdir/name).read_bytes()
    relation = json.loads((ORIGINAL/original_subdir/inverse).read_bytes())
    assert relation['after']['whole_utf8'].encode() == before
    assert edits and edits[0]['whole_before'] == pin(before)
    relation['edits'].extend(edits)
    relation['after'] = dict(pin(raw), whole_utf8=raw.decode())
    check = relation['before']['whole_utf8'].encode()
    for step in relation['edits']:
        a,b,p = step['before_utf8'].encode(),step['after_utf8'].encode(),step['offset']
        assert pin(check) == step['whole_before'] and check[p:p+len(a)] == a
        check = check[:p]+b+check[p+len(a):]
        assert pin(check) == step['whole_after']
    assert check == raw
    for step in reversed(relation['edits']):
        a,b,p = step['before_utf8'].encode(),step['after_utf8'].encode(),step['offset']
        assert check[p:p+len(b)] == b
        check = check[:p]+a+check[p+len(b):]
        assert pin(check) == step['whole_before']
    assert check == relation['before']['whole_utf8'].encode()
    destination = ROOT/'repo/.github/workflows'/name if name.endswith('.yml') else CONTROLS/name
    destination.write_bytes(raw)
    (CONTROLS/inverse).write_bytes(enc(relation))
    return {'name': name, 'before': pin(before), 'after': pin(raw), 'new_steps': len(edits),
            'complete_original_to_repaired_steps': len(relation['edits']), 'whole_inverse_replayed': True}

helper = (CONTROLS/'BOUNDED_CLASSIFICATION_INVENTORIES.py').read_bytes()
helper_pin = pin(helper)
name = 'RUN_CI_CLASSIFICATION1799.py'
original = raw = (ORIGINAL/'controls'/name).read_bytes(); edits=[]
tree = ast.parse(raw)
node = next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='NATIVE_CONTROLS' for t in n.targets))
lines=raw.decode().splitlines(keepends=True); old=''.join(lines[node.lineno-1:node.end_lineno])
value=ast.literal_eval(node.value); value['BOUNDED_CLASSIFICATION_INVENTORIES.py']=(helper_pin['bytes'],helper_pin['sha256'])
raw=change(raw,old,'NATIVE_CONTROLS = '+repr(value)+'\n','bind exact new bounded collection source',edits)
raw=change(raw,'    started, failure = time.monotonic(), None\n    try:\n        bind(Path(__file__).resolve(strict=True))',
    '    started, failure = time.monotonic(), None\n    inventory_tools = None\n    try:\n        bind(Path(__file__).resolve(strict=True))','retain early failed-stage reporting',edits)
raw=change(raw,'        factory = load_pinned_module(factory_raw, factory_path, "_classification1799_exact_current_factory")',
    '        inventory_path = controls / "BOUNDED_CLASSIFICATION_INVENTORIES.py"\n'
    '        inventory_tools = load_pinned_module(bind(inventory_path, NATIVE_CONTROLS[inventory_path.name]),\n'
    '            inventory_path, "_classification1799_complete_inventory_shards")\n'
    '        factory = load_pinned_module(factory_raw, factory_path, "_classification1799_exact_current_factory")',
    'load only whole committed bounded inventory implementation',edits)
raw=change(raw,'        report["complete_output_readback"] = {\n',
    '        inventory = dict(inventory,\n'
    '            schema="heptatorch.classification1799.ci-classification1799.complete-output-readback.v2",\n'
    '            files=inventory_tools.write_collection(output, "complete-numerical-files", inventory["files"]))\n'
    '        report["complete_output_readback"] = {\n','retain every numerical file identity in bounded shards',edits)
raw=change(raw,'    report["input_files"] = list(watched.values())\n',
    '    try:\n'
    '        if inventory_tools is None:\n'
    '            report["input_files"] = list(watched.values())\n'
    '        else:\n'
    '            report["input_files"] = inventory_tools.write_collection(\n'
    '                output, "complete-input-files", list(watched.values()))\n'
    '            report["inventory_format"] = "complete-bounded-shards-v1"\n'
    '            if report["status"] == "PASS_ORIGINAL731_ADDITIONAL1068_GENUINE_CI_NATIVE_TORCH_COMPARISON":\n'
    '                report["complete_inventory_readback"] = inventory_tools.verify_stage(output, report, inventory)\n'
    '    except BaseException:\n'
    '        failure = (failure or "") + traceback.format_exc()\n'
    '        report.update(status="FAIL", error=failure, input_files=None,\n'
    '                      incomplete_inventory_directory=str(output / "complete-input-files"),\n'
    '                      original_input_record_count=len(watched))\n',
    'complete input inventory with explicit terminal failure on any incomplete shard',edits)
worker_helpers=['need','identity','plain_path','version','read','parse','save','duration_seconds','observe_limits','child',
    'load_pinned_module','replay_reference_binding','validate_reference_arguments','pure_readback_guard','complete_tree',
    'reference_readback','complete_numerical_outputs']
assert all(body(original,n)==body(raw,n) for n in worker_helpers)
reviews=[finish(name,'CLASSIFICATION1799_RUNNER_COMPLETE_INVERSE.json','controls',raw,edits)]
worker_pin=pin(raw)

name='RUN_CI_CLASSIFICATION1799_PIPELINE.py'
original=raw=(ORIGINAL/'controls'/name).read_bytes();edits=[]
raw=change(raw,'import traceback\n','import traceback\nimport types\n','load pinned collection implementation without importing local paths',edits)
node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='NATIVE_CONTROLS' for t in n.targets))
lines=raw.decode().splitlines(keepends=True);old=''.join(lines[node.lineno-1:node.end_lineno]);value=ast.literal_eval(node.value)
value['RUN_CI_CLASSIFICATION1799.py']=worker_pin;value['BOUNDED_CLASSIFICATION_INVENTORIES.py']=helper_pin
raw=change(raw,old,'NATIVE_CONTROLS = '+repr(value)+'\n','exact worker and new collection source pins',edits)
raw=change(raw,'    reference_raw = whole(reference_path, (args.reference_bytes, args.reference_sha256))',
    '    inventory_path = controls / "BOUNDED_CLASSIFICATION_INVENTORIES.py"\n'
    '    inventory_pin = NATIVE_CONTROLS[inventory_path.name]\n'
    '    inventory_raw = committed(inventory_path, (inventory_pin["bytes"], inventory_pin["sha256"]))\n'
    '    inventory_tools = types.ModuleType("_classification1799_pipeline_inventories")\n'
    '    inventory_tools.__file__ = str(inventory_path)\n'
    '    exec(compile(inventory_raw, str(inventory_path), "exec", dont_inherit=True, optimize=0), inventory_tools.__dict__)\n'
    '    reference_raw = whole(reference_path, (args.reference_bytes, args.reference_sha256))',
    'same exact committed collection reader in live pipeline',edits)
raw=change(raw,'        process = result["process"]\n',
    '        item = result["complete_output_readback"]\n'
    '        inventory = inventory_tools.parse(whole(Path(item["path"]), (item["bytes"], item["sha256"])))\n'
    '        report["complete_inventory_readback"] = inventory_tools.verify_stage(output, result, inventory, whole)\n'
    '        process = result["process"]\n','read every bounded shard under the original16MiB per-file guard before PASS',edits)
pipeline_helpers=['need','identity','whole','save','read_result','invoke']
assert all(body(original,n)==body(raw,n) for n in pipeline_helpers)
reviews.append(finish(name,'CLASSIFICATION1799_NATIVE_PIPELINE_COMPLETE_INVERSE.json','controls',raw,edits))

name='READ_CLASSIFICATION1799_REPORTS.py'
original=raw=(ORIGINAL/'integration'/name).read_bytes();edits=[]
raw=change(raw,'import traceback\n','import traceback\nimport types\n','load exact collection implementation for artifact verification',edits)
extra='''
INVENTORY_SOURCE_PIN = %r


def complete_inventory_reports(copied_root, copied):
    source = clean(Path(__file__).parent / "BOUNDED_CLASSIFICATION_INVENTORIES.py")
    before = source.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and before.st_size == INVENTORY_SOURCE_PIN[0], "ordinary exact inventory reader source")
    source_raw = source.read_bytes()
    need(version(before) == version(source.lstat())
         and (len(source_raw), hashlib.sha256(source_raw).hexdigest()) == INVENTORY_SOURCE_PIN,
         "complete fixed inventory reader source")
    module = types.ModuleType("_classification1799_artifact_inventories")
    module.__file__ = str(source)
    exec(compile(source_raw, str(source), "exec", dont_inherit=True, optimize=0), module.__dict__)
    documents = {}
    for name in ("classification1799/REPORT.json", "classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"):
        item = copied[name]
        need(item["bytes"] <= REPORT_LIMIT, "original8MiB status metadata bound retained")
        documents[name] = parse(module.read_file(clean(copied_root / name),
            (item["bytes"], item["sha256"])))
    worker = documents["classification1799/REPORT.json"]
    inventory = documents["classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"]
    item = copied["classification1799/COMPLETE_NUMERICAL_OUTPUTS.json"]
    need({k: worker["complete_output_readback"][k] for k in ("bytes", "sha256")}
         == {k: item[k] for k in ("bytes", "sha256")}, "worker binds its complete preserved numerical index")
    return module.verify_stage(copied_root / "classification1799", worker, inventory, copied=copied)


''' % ((helper_pin['bytes'],helper_pin['sha256']),)
raw=change(raw,'def collect(root, evidence, head, run_id, attempt):\n',extra+'def collect(root, evidence, head, run_id, attempt):\n',
    'bind compact reports to complete transported input and numerical shards',edits)
raw=change(raw,'        report.update(actual_report_observations=statuses, missing_reports=missing, invalid_reports=invalid,\n',
    '        if not missing and not invalid:\n'
    '            try:\n'
    '                report["complete_inventory_readback"] = complete_inventory_reports(copied_root, report["complete_files"])\n'
    '            except Exception as exc:\n'
    '                invalid.append({"name": "classification1799/complete-inventory-shards",\n'
    '                                "error_type": type(exc).__name__, "error": str(exc)})\n'
    '        report.update(actual_report_observations=statuses, missing_reports=missing, invalid_reports=invalid,\n',
    'incomplete corrupt or extra shard prevents complete artifact status',edits)
reader_helpers=['need','pin','version','clean','save','full_version','enc','parse','relative_name','inventory',
    'stream_hash','numerical_inventory_check','required_reports','main']
assert all(body(original,n)==body(raw,n) for n in reader_helpers)
reviews.append(finish(name,'CLASSIFICATION_NATIVE_READBACK_COMPLETE_INVERSE.json','integration',raw,edits))

name='current110-classification1799.yml'
raw=(ORIGINAL/'integration'/name).read_bytes();edits=[];workflow=json.loads(raw)
steps=workflow['jobs']['reference-environment']['steps'];position=next(i for i,s in enumerate(steps) if s.get('id')=='classification1799-regression')+1
steps.insert(position,{'id':'classification1799-shards',
    'name':'Verify complete bounded inventory shards and original oversized-report regressions',
    'if':"${{ !cancelled() && steps.classification1799-regression.outcome == 'success' }}",
    'timeout-minutes':2,
    'run':'set -euo pipefail\npython3 -I -S -B "$GITHUB_WORKSPACE/tools/current_runtime/current110_classification1799/CHECK_CLASSIFICATION1799_SHARDS.py" --controls "$GITHUB_WORKSPACE/tools/current_runtime/current110_classification1799" --output "$HT_REFERENCE_STREAMS/classification1799-shards"\n'})
for step in steps:
    if step.get('id') in ('references','classification1799'):
        step['if']=step['if'].replace(' }}'," && steps.classification1799-shards.outcome == 'success' }}")
raw=change(raw,raw.decode(),enc(workflow).decode(),'add bounded full-collection regression gate without changing any original case or execution budget',edits)
reviews.append(finish(name,'CLASSIFICATION_WORKFLOW_COMPLETE_INVERSE.json','integration',raw,edits))

review={'schema':'heptatorch.classification1799.report-shard-source-repair.v1','status':'PASS_COMPLETE_SOURCE_INVERSES_ONLY',
    'original_run':52918443892,'original_worker_report_bytes':17761467,'original_numerical_index_bytes':20896317,
    'original_pipeline_metadata_limit':16777216,'original_artifact_status_report_limit':8388608,
    'limits_raised':False,'original_1799_cases_5397_calls_unchanged':True,
    'worker_functions_unchanged':worker_helpers,'pipeline_functions_unchanged':pipeline_helpers,
    'artifact_reader_functions_unchanged':reader_helpers,'complete_repairs':reviews,'bounded_collection_source':helper_pin,
    'new_native_execution':False,'new_formal_pipeline_qualification':None,'full_pytorch_rewrite_complete':False}
(ROOT/'SOURCE_REPAIR_REPORT.json').write_bytes(enc(review))
print(json.dumps({'status':review['status'],'files':len(reviews),'source':helper_pin},sort_keys=True))
