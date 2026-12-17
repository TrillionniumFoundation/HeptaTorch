"""Whole original8/240 engines with explicitly relocated immutable references."""
import ast
import hashlib
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD_SUPPORT = ROOT / 'tests/unified_retained_unary_coexistence_v1/support.py'
OLD_SUPPORT_SHA = 'aa3aa708540ed69fc7ceeab3e4331995b3e48e87eae879b39d962ae724aefca8'
PACKAGES = {
    'retained': ('tests/unified_retained_leaf_layout_v1', 'f15e63ac7cdab8005a6110555ebe87de92a09944ee9bc7d5993c9c3d25c535a6'),
    'layout': ('tests/unified_retained_layout_population_v2', '4777d7025e4ea4610180b37d4fadf4085145ae4efaaa95c2787a8b28c17e2657'),
}
EFFECTIVE = {
    'retained_run': 'af1935913994b753d37a01fcbebe27afa2646760c92cf4260e3a1ffa497e6419',
    'retained_replay': 'eecef7c8ae818540d6b28c64d837a0f4339f7fbc5b076f4fbefd2b32ad31c74d',
    'layout_run': 'e4431195a1c802684bde7556b9f3f472c90602edbdf4cd657c390ef27766a8c3',
    'layout_replay': '2702d64fcb00ad5d6bc8eeacf6bacb393c51120ad6756f541e2cdc4a9094e561',
}


def need(value, message):
    if not value: raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def original(kind):
    package, expected = PACKAGES[kind]
    path = ROOT / package / 'adapter.py'
    need(sha(path.read_bytes()) == expected, 'entire frozen original retained/layout adapter')
    return load(path, 'common2699_hosted_complete_' + kind + '_adapter')


def rewrite(text, edits, label):
    derived = text
    for before, after, count in edits:
        need(derived.count(before) == count and after not in derived, ('whole path adaptation', label, before))
        derived = derived.replace(before, after)
    inverse = derived
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, ('whole path inverse site', label, after))
        inverse = inverse.replace(after, before)
    need(inverse == text, 'every original retained/layout source byte restores')
    return derived, dict(schema='heptatorch.common2699.hosted-retained-layout-path-inverse.v1', component=label,
        original_sha256=sha(text.encode()), derived_sha256=sha(derived.encode()),
        complete_original_source_inverse=True, edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits],
        entire_original_numerical_retained_gradient_Owner_lifetime_rollback_and_EOF_predicates_unchanged=True,
        original_observed_warning_and_strict_failure_custody_retained=True,
        original_resource_and_OOM_predicates_unchanged=True, original_reports_rewritten=False,
        current_host_full_installation_or_actual_Torch_execution_claimed=False)


def warning_reader(parent, portable):
    text = (ROOT / PACKAGES['layout'][0] / 'adapter.py').read_text()
    derived, proof = rewrite(text, [
        ('actual_pin = identity(pin["path"])', 'actual_pin = HOSTED_WARNING_SOURCE(name, pin)', 1),
        ('identity(failed["path"])', 'identity(HOSTED_FAILURE_PATH(failed))', 1),
        ('Path(failed["path"]).read_bytes()', 'HOSTED_FAILURE_PATH(failed).read_bytes()', 1),
    ], 'entire original exact-warning reader')
    node = next(row for row in ast.parse(derived).body if isinstance(row, ast.FunctionDef) and row.name == 'read_warning')
    environment = dict(parent.__dict__, HOSTED_WARNING_SOURCE=portable.warning_source,
                       HOSTED_FAILURE_PATH=portable.failure_path)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(HERE / 'derived-warning-reader.py'), 'exec'), environment)
    return environment['read_warning'], proof


def engine(kind):
    parent = original(kind)
    result = parent.engine()
    support = result.support
    portable = load(HERE / 'reference_portable.py', 'common2699_hosted_' + kind + '_reference_map')
    raw = OLD_SUPPORT.read_bytes()
    need(sha(raw) == OLD_SUPPORT_SHA, 'entire original retained8 reference-support source')
    text = raw.decode()
    inherited = []
    if kind == 'layout':
        closures = {name: cell.cell_contents for name, cell in zip(
            support.read_reference.__code__.co_freevars, support.read_reference.__closure__)}
        need(set(closures) == {'original_reader', 'proof'}, 'entire original warning wrapper closure remains explicit')
        environment = dict(closures['original_reader'].__globals__)
        for key in ('reference', 'warning_admission'):
            proof = result.POPULATION_SUPPORT_PROOF[key]
            expected = proof.get('original_sha256')
            if expected is not None: need(sha(text.encode()) == expected, 'entire original inherited support body')
            before = text
            for edit in proof['edits']:
                need(text.count(edit['before']) == edit['occurrences'], 'every original whole population/warning source edit')
                text = text.replace(edit['before'], edit['after'])
            need(sha(text.encode()) == proof['derived_sha256'], 'entire original derived population/warning support')
            inverse = text
            for edit in reversed(proof['edits']): inverse = inverse.replace(edit['after'], edit['before'])
            need(inverse == before, 'every inherited original support byte restores')
            inherited.append(proof)
    else:
        environment = dict(support.read_reference.__globals__)
    old_invocation = '''    need(len(argv) == 6 and argv[1:3] == ["-I", "-B"]
         and Path(argv[3]).resolve() == (HERE / "reference.py").resolve()
         and argv[4] == "--output" and Path(argv[5]).resolve() == directory.resolve()
         and Path(argv[0]).resolve() == Path(report["interpreter"]).resolve(),
         "exact actual isolated reference interpreter, complete collector and output arguments")'''
    edits = [
        ('    report = json.loads((directory / "report.json").read_bytes())',
         '    report = json.loads((directory / "report.json").read_bytes())\n'
         '    HOSTED_BEGIN_REFERENCE(directory)', 1),
        ('actual = identity(Path(record["path"]))', 'actual = HOSTED_LOADED_MEMBER(name, record, directory)', 1),
        (old_invocation,
         '    HOSTED_REFERENCE_CONTEXT["proof"] = HOSTED_VALIDATE_REFERENCE(' + repr(kind)
         + ', process, report, directory, HERE, ROOT)', 1),
        ('full_wheel_and_installation_custody=False, torch_executed_here=False)',
         'full_wheel_and_installation_custody=False, torch_executed_here=False,\n'
         '                                hosted_reference_mapping=HOSTED_REFERENCE_CONTEXT["proof"],\n'
         '                                hosted_reference_reader_derivation=HOSTED_REFERENCE_DERIVATION)', 1),
    ]
    derived, proof = rewrite(text, edits, kind + ' complete original reference reader')
    proof['complete_inherited_population_and_warning_inverses'] = inherited
    context = {}
    environment.update(HOSTED_BEGIN_REFERENCE=portable.begin_reference,
                       HOSTED_LOADED_MEMBER=portable.loaded_member,
                       HOSTED_VALIDATE_REFERENCE=portable.verify_original_invocation,
                       HOSTED_REFERENCE_CONTEXT=context, HOSTED_REFERENCE_DERIVATION=proof)
    node = next(row for row in ast.parse(derived).body if isinstance(row, ast.FunctionDef) and row.name == 'read_reference')
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(HERE / ('derived-' + kind + '-reference.py')), 'exec'), environment)
    complete_reader = environment['read_reference']
    warning, warning_proof = warning_reader(parent, portable) if kind == 'layout' else (None, None)

    def reader(directory):
        rows, actual, receipt = complete_reader(directory)
        if warning is not None:
            receipt['complete_observed_warning'] = warning(directory, rows, actual)
            receipt['warning_reader_derivation'] = result.POPULATION_SUPPORT_PROOF['warning_admission']
            receipt['hosted_warning_reader_derivation'] = warning_proof
        return rows, actual, receipt

    original_configure = support.configure
    def configure(args, output):
        original_configure(args, output)
        portable.configure_reference(args.official_wheel, args.reference_inputs)

    original_paths = support.source_paths
    support.source_paths = lambda: sorted(set(original_paths() + portable.source_paths()))
    support.configure = configure
    support.read_reference = reader
    result.HOSTED_REFERENCE_DERIVATION = proof
    result.HOSTED_WARNING_DERIVATION = warning_proof
    result.HOSTED_CONFIGURE_REFERENCE = portable.configure_reference
    return result


def derive(kind, phase):
    parent = original(kind)
    driver = parent.previous() if kind == 'layout' else parent
    text, inherited = driver.derive(phase)
    need(sha(text.encode()) == EFFECTIVE[kind + '_' + phase], 'entire frozen actual8/240 gate body')
    derived, proof = rewrite(text, [
        ('"reference", "output", "temporary-root"):',
         '"reference", "output", "temporary-root", "official-wheel", "reference-inputs"):', 1),
    ], kind + '_' + phase + ' explicit reference paths')
    proof['inherited_complete_gate_derivation'] = inherited
    return derived, proof


def native(kind):
    source, proof = derive(kind, 'run')
    result = types.ModuleType('common2699_hosted_' + kind + '_native')
    result.__file__ = str(ROOT / 'tests/unified_retained_unary_coexistence_v1/run.py')
    result.__dict__.update(_load_complete_original_engine=lambda: engine(kind))
    exec(compile(source, str(HERE / ('derived-' + kind + '-native.py')), 'exec'), result.__dict__)
    result.DERIVATION = proof
    return result


def replay(kind):
    source, proof = derive(kind, 'replay')
    result = types.ModuleType('common2699_hosted_' + kind + '_pure')
    result.__file__ = str(ROOT / 'tests/unified_retained_unary_coexistence_v1/replay.py')
    result.__dict__.update(_load_complete_current_native=lambda: native(kind))
    exec(compile(source, str(HERE / ('derived-' + kind + '-pure.py')), 'exec'), result.__dict__)
    result.DERIVATION = proof
    return result
