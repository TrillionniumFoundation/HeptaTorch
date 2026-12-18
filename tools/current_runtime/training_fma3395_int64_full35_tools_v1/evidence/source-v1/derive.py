import ast
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = ROOT / 'repository'
REL = 'tools/current_runtime/training_fma3395_int64_full35_tools_v1'
P = R / REL
P.mkdir(parents=True, exist_ok=True)
OLD = R / 'tools/current_runtime/generator131_full35_tools_v1'
FE = R / 'tools/current_runtime/training_fma3395_int64_full35_fe_v1'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def enc(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def write(name, raw):
    p = P / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        assert p.read_bytes() == raw
    else:
        p.write_bytes(raw)
        p.chmod(0o644)

old_source = (OLD / 'source.py').read_bytes()
assert pin(old_source) == dict(bytes=25521, sha256='a66d507decfe1381a2ea1409436466b555098318c5c53395e6bda88b6e3ef940')
spec = importlib.util.spec_from_file_location('original_complete_generator_source', OLD / 'source.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
new_source, source_inverse = module.edits(old_source, [
    ('current complete3395 profile schema with all original predicates',
     '    need(manifest["schema"] == "heptatorch.generator2831-original-qualification-source.v1"\n',
     '    need(manifest["schema"] == "heptatorch.generator3395-original-qualification-source.v1"\n'),
    ('current complete3395 observer schema before all original three inverses',
     '    need(b"heptatorch.generator2831-original-qualification-source.v1" in sources[fixture],\n',
     '    need(b"heptatorch.generator3395-original-qualification-source.v1" in sources[fixture],\n'),
    ('independent immutable helper path, original helper retained',
     'SOURCE_PATH = "tools/current_runtime/generator131_full35_tools_v1/source.py"\n',
     'SOURCE_PATH = "' + REL + '/generator_tool_source.py"\n'),
], ['_tools_portable', 'repository_sources'])
write('basis-generator_tool_source.py', old_source)
write('generator_tool_source.py', new_source)
write('generator-source-inverse.json', enc(source_inverse))
for name in ('process_births.py', 'process_population.py'):
    write(name, (OLD / name).read_bytes())
helper_inputs = {
    REL + '/generator_tool_source.py': pin(new_source),
    REL + '/process_births.py': pin((OLD / 'process_births.py').read_bytes()),
    REL + '/process_population.py': pin((OLD / 'process_population.py').read_bytes()),
    'tools/current_runtime/generator131_full35_tools_v1/common.py': pin((OLD / 'common.py').read_bytes()),
}
for value in helper_inputs.values():
    value['mode'] = 0o644
write('generator-helper-inputs.json', enc(helper_inputs))

old_prepare = (FE / 'prepare_execution.py').read_bytes()
assert pin(old_prepare) == dict(bytes=55041, sha256='9c1aabdc20ed4933a397c66d35359d5d3799a8847579f13bc7177d2392526b7e')
block = '''    # Keep the original complete three-tool adapter and every case/control.
    # Only its exact current profile label and physical helper path are derived.
    generator_tool_inputs = json.loads(%r)
    for relative, expected in sorted(generator_tool_inputs.items()):
        need(relative not in originals, "separate tools do not replace an original206 observer")
        raw = inputs.bind(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"]
             and (ROOT / relative).stat().st_mode & 0o777 == expected["mode"],
             "every complete independent Generator helper and original mode")
        if relative in extra_files:
            need(extra_files[relative] == raw, "one unchanged already declared tool helper")
        extra_files[relative] = raw
    generator_tool_relative = %r
    generator_tool = module(ROOT / generator_tool_relative, extra_files[generator_tool_relative],
                            "complete_original_Generator_tools_current3395_profile")
    generator_originals = {relative: derived[relative] for relative in generator_tool.REPOSITORY_CHANGED}
    generator_derived, generator_tool_proof = generator_tool.repository_sources(
        generator_originals, generator_tool_inputs[generator_tool_relative]["sha256"])
    for relative in generator_tool.REPOSITORY_CHANGED:
        before = generator_originals[relative]
        need(relative in records["files"]
             and records["files"][relative]["derived_sha256"] == sha(before),
             "all earlier complete Generator observer inverses retained")
        rows = [(row["label"], row["before"], row["after"])
                for row in generator_tool_proof["files"][relative]["edits"]]
        after, proof = edits(rewrite, before, rows)
        need(after == generator_derived[relative],
             "whole original adapter and original206 rewrite independently agree")
        derived[relative] = after
        records["files"][relative]["derived_sha256"] = sha(after)
        records["files"][relative]["stages"].append(proof)
    preparer.verify_derivations(originals, derived, records)
''' % (json.dumps(helper_inputs, sort_keys=True, separators=(',', ':')), REL + '/generator_tool_source.py')
tail_before = '    report["complete_generator_builder_admission_inverse"] = generator_proof\n'
tail_after = tail_before + '    report["complete_independent_generator_tool_source_inverse"] = generator_tool_proof\n'
new_prepare, prep_inverse = module.edits(old_prepare, [
    ('append all three complete original tool observer deltas before the full206 inverse',
     '    preparer.verify_derivations(originals, derived, records)\n', block),
    ('preserve complete separate-tool source proof in actual preparation', tail_before, tail_after),
], ['prepare'])
write('basis-prepare_execution.py', old_prepare)
write('prepare_execution.py', new_prepare)
write('prepare-inverse.json', enc(prep_inverse))
actual_before = {name: (ROOT / 'actual-v5-observers' / name).read_bytes()
                 for name in module.REPOSITORY_CHANGED}
for name, raw in actual_before.items():
    write('evidence/actual-H-v5-observers/' + name, raw)

spec = importlib.util.spec_from_file_location('current3395_generator_tools_source', P / 'generator_tool_source.py')
current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(current)
actual_after, actual_proof = current.repository_sources(actual_before, sha(new_source))
for name, raw in actual_after.items():
    compile(raw, name, 'exec', dont_inherit=True, optimize=0)
    write('evidence/actual-H-v5-observers/derived/' + name, raw)
write('evidence/actual-H-v5-observers/complete-three-observer-inverse.json', enc(actual_proof))
for filename in ('prepare_execution.py', 'generator_tool_source.py', 'process_births.py', 'process_population.py'):
    compile((P / filename).read_bytes(), str(P / filename), 'exec', dont_inherit=True, optimize=0)

report = dict(schema='heptatorch.I643395.original-generator-source.local.v1',
    status='PASS_WHOLE_ORIGINAL_PREPARER_AND_TOOL_SOURCE_INVERSES',
    source_adapter=source_inverse, preparer=prep_inverse,
    actual_three_original_observers={name: pin(raw) for name, raw in actual_before.items()},
    actual_three_derived_observers={name: pin(raw) for name, raw in actual_after.items()},
    complete_observer_inverse=actual_proof, original206_ledger_append_before_verify=True,
    unchanged_original_case_expectations_controls_30second_deadline=True,
    native_executed=False, Torch_executed=False, full35_qualified=False)
write('evidence/source-v1/local-report.json', enc(report))
print(json.dumps(dict(status=report['status'], source=pin(new_source), prepare=pin(new_prepare),
                     report=pin(enc(report))), sort_keys=True))
