#!/usr/bin/env python3
"""Reconstruct the shared parent and project the complete original Intel L9 sqrt donor."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
KEYS = {'parent-source', 'predecessor-package', 'predecessor-configuration',
        'sqrt-parent-source', 'sqrt-source', 'sqrt-package', 'base-package',
        'envelope-package', 'native-parser'}
STATUS = 'PASS_COMPLETE_UNIFIED_SQRT_L9_SOURCE_INVERSES'

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    sys.modules[name] = loaded
    spec.loader.exec_module(loaded)
    return loaded

def compose(configuration, output):
    need(isinstance(configuration, dict) and set(configuration) == KEYS,
         'complete explicit shared L9 source configuration')
    need(isinstance(configuration['predecessor-configuration'], dict),
         'whole nested predecessor configuration')
    paths = {name:Path(value).resolve(strict=True) for name,value in configuration.items()
             if name != 'predecessor-configuration'}
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = {}
    report = dict(schema='heptatorch.unified-sqrt-l9.source-admission.v1',
                  status='FAIL_INCOMPLETE_COMPOSITION', native_executed=False, Torch_executed=False,
                  runtime_qualified=False, default_runtime_changed=False,
                  full_pytorch_rewrite_complete=False, previous_numerical_results_transferred=False,
                  original_failures_preserved=True,
                  complete_configuration={**{k:str(v) for k,v in paths.items()},
                    'predecessor-configuration':configuration['predecessor-configuration']})
    def capture(path, expected=None):
        path = Path(path)
        need(not path.is_symlink(), 'ordinary source input')
        path = path.resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), 'regular source input')
        raw = path.read_bytes()
        after = path.stat()
        fields = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
        need(len(raw) == before.st_size and all(getattr(before,key)==getattr(after,key) for key in fields),
             'stable complete source input: ' + str(path))
        pin = identity(raw)
        need(expected is None or pin == expected, 'fixed complete source input: ' + str(path))
        need(inputs.setdefault(str(path), pin) == pin, 'one complete source identity')
        return raw
    try:
        for path in sorted(HERE.iterdir()):
            need(path.is_file() and not path.is_symlink(), 'flat complete source package')
            capture(path)
        lock = json.loads(capture(HERE/'source-lock.json'))
        for label in ('predecessor', 'sqrt', 'base', 'envelope'):
            package = paths[label+'-package']
            pins = lock['packages'][label]
            need({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()} == set(pins),
                 'complete frozen producer census: ' + label)
            for name,pin in pins.items():
                raw = capture(package/name, pin)
                if name.endswith('.py'):
                    ast.parse(raw); compile(raw, str(package/name), 'exec')
        parent = capture(paths['parent-source'], lock['parent_source'])
        sqrt_parent = capture(paths['sqrt-parent-source'], lock['sqrt_parent_source'])
        donor = capture(paths['sqrt-source'], lock['sqrt_source'])
        need(identity(sqrt_parent)['sha256'] == '13697c1c0314010b4b54f5db1616b3bc882e15026032212b662d6f61b31d0cbc'
             and identity(donor)['sha256'] == 'e2002ecbe0bbfa316b3faa5a07f0575c8d74277474aa9452ce6dfed72385c660',
             'complete original qualified explicit L9 donor identities')
        predecessor = module(paths['predecessor-package']/'compose.py', 'shared_l9_complete_predecessor')
        base = module(paths['base-package']/'compose.py', 'shared_l9_fixed_source_base')
        checker = module(paths['base-package']/'source-checker.py', 'shared_l9_fixed_source_checker')
        contract = module(HERE/'contract.py', 'shared_l9_complete_projection_contract')
        rebuilt, previous = predecessor.compose(configuration['predecessor-configuration'],
                                                 output/'predecessor-reconstruction')
        need(rebuilt == parent and previous['source'] == identity(parent) and
             previous['functions'] == 2632 and previous['source_composition_stages'] == 19 and
             previous['status'] == lock['predecessor_status'] and
             previous['complete_parent_inverse'] and previous['all_complete_inputs_unchanged'] and
             previous['original_partition_parser_full_source_admission'],
             'complete nineteen-stage shared parent actually reconstructed')
        report['predecessor_reconstruction'] = previous
        for path,pin in previous['inputs'].items():
            capture(path,pin)
        capture(output/'predecessor-reconstruction/source-admission.json')
        producer = module(paths['sqrt-package']/'compose.py', 'shared_l9_original_donor_producer')
        reproduced,kernels,original = producer.compose(paths['sqrt-parent-source'])
        need(reproduced == donor and original['functions'] == 2505 and
             original['parent_functions'] == 2475 and original['status'] == 'PASS_COMPLETE_SOURCE_INVERSE' and
             original['complete_parent_inverse'] and original['original_table_namespace_inverse'] and
             original['changed_parent_functions'] == ['native_f64_sqrt'] and
             original['profile'] == 'explicit_intel_l9_avx2_vml_ha' and
             not original['automatic_cpu_dispatch'] and not original['host_numeric_runtime'],
             'entire original L9 emission, original primitive generation and complete inverse executed')
        for path,pin in original['inputs'].items():
            capture(path,pin)
        report['original_sqrt_producer'] = original
        (output/'reconstructed-sqrt2505.hepta').write_bytes(reproduced)
        (output/'original-sqrt-source-admission.json').write_bytes(encoded(original))
        source, projected_kernels = contract.project(parent, sqrt_parent, donor, original, checker)
        need(projected_kernels == kernels, 'whole original thirty-function kernel suffix')
        admission = contract.admit(parent, source, sqrt_parent, donor, original, checker)
        before, after = checker.functions(parent), checker.functions(source)
        for name in admission['changed_functions'] + admission['added_functions']:
            base.check_ssa_and_calls(name, after[name], after, checker)
        envelope = module(paths['envelope-package']/'compose.py', 'shared_l9_original_native_envelope')
        capture(paths['native-parser'], lock['native_parser'])
        parsed, native_preflight = envelope.strict_envelope_preflight(source, paths['native-parser'])
        need(parsed['definitions'] == after and parsed['functions'] == 2662,
             'whole original native parser agrees on the complete aggregate')
        for path,pin in native_preflight['fixed_support_inputs'].items():
            capture(path,pin)
        negative = []
        name = admission['added_functions'][0]
        missing = source.replace(after[name],b'',1)
        wrong_call = source.replace(after['native_f64_sqrt'],before['native_f64_sqrt'],1)
        for label, private in [('missing_original_sqrt_function',missing),
                               ('wrong_public_sqrt_call_target',wrong_call)]:
            error = None
            try:
                contract.admit(parent, private, sqrt_parent, donor, original, checker)
            except ValueError as failure:
                error = str(failure)
            need(error is not None, 'private corrupted source rejected: ' + label)
            negative.append(dict(name=label,status='PASS_EXPECTED_REJECTION',error=error))
        report.update(admission)
        report.update(status=STATUS, source=identity(source), source_sha256=identity(source)['sha256'],
                      source_bytes=len(source), functions=2662, source_composition_stages=20,
                      parent=identity(parent), sqrt_donor=identity(donor),
                      original_sqrt_donor_producer_actually_reexecuted=True,
                      explicit_sqrt_profile='intel_l9_avx2_vml_ha', automatic_cpu_dispatch=False,
                      shared_VML_tanh_and_all_other_math_functions_unchanged=True,
                      clone_opcode=60020, layout_opcode=60021, logical_opcode=60024,
                      retained_opcode=60025, retained_actions=list(range(1,10)), new_wire_opcodes=[],
                      all_parent_routing_functions_unchanged=True,
                      native_source_preflight=native_preflight,
                      original_partition_parser_full_source_admission=True,
                      private_source_negative_controls=negative,
                      new_same_image_numerical_and_lifecycle_qualification_pending=True)
        (output/'aggregate.hepta').write_bytes(source)
        (output/'sqrt-kernels.hepta').write_bytes(kernels)
        for path,pin in list(inputs.items()):
            capture(path,pin)
        report['all_complete_inputs_unchanged'] = True
    except BaseException as error:
        report.update(status='FAIL_UNIFIED_SQRT_L9_COMPOSITION',
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        report['inputs'] = inputs
        (output/'source-admission.json').write_bytes(encoded(report))
    return source, report

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--configuration', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated whole-source reconstruction without producer cache writes')
    _,report = compose(json.loads(args.configuration.read_bytes()), args.output)
    print(json.dumps({key:report[key] for key in ('status','source','functions','source_composition_stages',
          'complete_parent_inverse','complete_sqrt_donor_inverse','native_executed')},sort_keys=True),flush=True)

if __name__ == '__main__':
    main()
