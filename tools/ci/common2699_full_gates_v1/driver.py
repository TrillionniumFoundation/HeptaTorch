"""Complete-source inverses for unchanged731/2193 native and pure gates."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
UNARY = ROOT / 'tests/unified_retained_leaf_layout_regression_v1'
TYPED = ROOT / 'tests/unified_typed_classify_successor_v1'
EFFECTIVE = {
    'logical_native': '12fe73ae58ec40b479cbd6ba516496235c423f60325d9dbd9706b2ca423f3f51',
    'logical_pure': '200e53ceb3cb9ef7f209fc4f18e8d9ec50a324c69b46a848697aca23ee8202c9',
    'typed_native': '44b7cc858c31b7ce3c371b9b19a517437bdbf93ef8360302245ad8008fdf959f',
    'typed_pure': '4f0db9147f385b5b80b68789170cbcc9425ae327a884a6eef24738b79b9f039b',
}


def need(value, message):
    if not value: raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def rewrite(name, text, edits, inherited):
    need(sha(text.encode()) == EFFECTIVE[name], 'entire frozen effective source: ' + name)
    result = text
    for before, after, count in edits:
        need(result.count(before) == count and after not in result, ('complete original edit', name, before))
        result = result.replace(before, after)
    inverse = result
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, ('complete source inverse site', name, after))
        inverse = inverse.replace(after, before)
    need(inverse == text, 'every frozen original gate byte restores: ' + name)
    proof = dict(schema='heptatorch.common2699.hosted-complete-gate-path-inverse.v1', component=name,
        original_effective_sha256=EFFECTIVE[name], derived_effective_sha256=sha(result.encode()),
        complete_original_source_inverse=True, inherited_complete_derivation=inherited,
        edits=[dict(before=a, after=b, occurrences=n) for a,b,n in edits],
        original_reference_process_report_and_row_bytes_unchanged=True,
        all_original_numeric_graph_Owner_CAS_OOM_EOF_predicates_unchanged=True,
        entire_original_workspace_memory_and_output_guards_unchanged=True,
        complete_source_census_extended_without_removing_original_producers=True,
        original_typed12567_installation_RECORD_maps_reader_unchanged=True,
        fresh_Torch_reference_claimed=False, prior_numerical_qualification_transferred=False)
    return result, proof


def native(kind):
    need(kind in ('logical', 'typed'), 'one entire frozen native population')
    if kind == 'logical':
        adapter = load(UNARY / 'adapter.py', 'hosted2699_entire_unary_adapter')
        old, text, inherited = adapter.native_source()
        scope = dict(adapter.native_module()['scope'])
    else:
        old = load(TYPED / 'run.py', 'hosted2699_entire_typed_native')
        text, inherited, scope = old.derived, old.DERIVATION, dict(old.scope)
    extra = ' + installation_proof["actual_arguments"]' if kind == 'typed' else ''
    original_invocation = (
        '    s.need(process["argv"][1:] == ["-I", "-B", str(HERE / "reference.py"), "--output", str(directory.absolute())]' + extra + '\n'
        '           and Path(process["argv"][0]).resolve() == Path(report["interpreter"]),\n'
        '           "actual isolated collector invocation and interpreter")')
    arguments = ', installation_proof["actual_arguments"]' if kind == 'typed' else ''
    edits = [
        (original_invocation,
         '    HOSTED_REFERENCE_CONTEXT["proof"] = HOSTED_VALIDATE_REFERENCE(' + repr(kind)
         + ', process, report, directory, HERE, ROOT' + arguments + ')', 1),
        ('"common-build-report"):', '"common-build-report", "official-wheel", "reference-inputs"):', 1),
        ('    configure_workspace(args.temporary_root, args.output)',
         '    configure_workspace(args.temporary_root, args.output)\n'
         '    HOSTED_CONFIGURE_REFERENCE(args.official_wheel, args.reference_inputs)', 1),
        ('    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}',
         '    names |= {str(path.relative_to(ROOT)) for path in binder.source_paths()}\n'
         '    names |= {str(path.relative_to(ROOT)) for path in HOSTED_SOURCE_PATHS()}', 1),
        ('dict(build=bound, sources=sources, initial_resources=initial_resources, derivations=',
         'dict(build=bound, sources=sources, initial_resources=initial_resources, hosted_reference_mapping=HOSTED_REFERENCE_CONTEXT["proof"], derivations=', 1),
    ]
    derived, proof = rewrite(kind + '_native', text, edits, inherited)
    portable = load(HERE / 'reference_portable.py', 'hosted2699_' + kind + '_reference_mapping')
    context = {}
    scope.update(__name__='hosted2699_complete_' + kind + '_native', DERIVATION=proof,
                 HOSTED_REFERENCE_CONTEXT=context, HOSTED_VALIDATE_REFERENCE=portable.verify_original_invocation,
                 HOSTED_CONFIGURE_REFERENCE=portable.configure_reference, HOSTED_SOURCE_PATHS=portable.source_paths)
    exec(compile(derived, str(HERE / ('derived-' + kind + '-native.py')), 'exec'), scope)
    return dict(scope=scope, main=scope['main'], read_reference=scope['read_reference'],
                DERIVATION=proof, REFERENCE_CONTEXT=context, derived=derived,
                configure_reference=portable.configure_reference)


def pure_source(kind):
    need(kind in ('logical', 'typed'), 'one entire frozen pure population')
    if kind == 'logical':
        adapter = load(UNARY / 'adapter.py', 'hosted2699_entire_unary_pure_adapter')
        old, text, inherited = adapter.replay_source()
        old_load = "    gate = load(ADAPTER / 'run.py', 'common2671_complete_original_gate')"
        new_load = "    gate = load(CI_PACKAGE / 'logical_native.py', 'common2671_complete_original_gate')"
    else:
        old = load(TYPED / 'replay.py', 'hosted2699_entire_typed_pure')
        text, inherited = old.derive()
        old_load = "    gate = load(SUCCESSOR / 'run.py', 'common2699_complete_classification_gate')"
        new_load = "    gate = load(CI_PACKAGE / 'typed_native.py', 'common2699_complete_classification_gate')"
    edits = [
        ("'common-build-report'):", "'common-build-report', 'official-wheel', 'reference-inputs'):", 1),
        (old_load, new_load, 1),
        ("    source_before = {str(p): identity(p) for p in sorted(source_paths)}",
         "    source_paths.update(HOSTED_SOURCE_PATHS())\n"
         "    source_before = {str(p): identity(p) for p in sorted(source_paths)}", 1),
        ("    samples, references, reference_report = gate.read_reference(REFERENCE)",
         "    gate.configure_reference(args.official_wheel, args.reference_inputs)\n"
         "    samples, references, reference_report = gate.read_reference(REFERENCE)\n"
         "    need(gate.REFERENCE_CONTEXT['proof'] == captured_inputs['hosted_reference_mapping']\n"
         "         and gate.DERIVATION == captured_inputs['derivations']['run']\n"
         "         and gate.DERIVATION['complete_original_source_inverse'] is True,\n"
         "         'native and pure retain identical full reference mappings and entire executed sources')\n"
         "    save('hosted-reference-path-inverse.json', HOSTED_REPLAY_DERIVATION)\n"
         "    save('hosted-reference-path-mapping.json', gate.REFERENCE_CONTEXT['proof'])", 1),
    ]
    source, proof = rewrite(kind + '_pure', text, edits, inherited)
    return source, proof, old, inherited


def pure_main(kind):
    source, proof, old, inherited = pure_source(kind)
    portable = load(HERE / 'reference_portable.py', 'hosted2699_' + kind + '_pure_reference_mapping')
    if kind == 'logical':
        scope = dict(__name__='__main__', __file__=str(old.ORIGINAL), ADAPTER=UNARY,
                     PREDECESSOR=ROOT / 'tests/unified_isfinite_logical_not_v1',
                     WORKSPACE=old.workspace, COMMON_REPLAY_DERIVATION=inherited)
    else:
        previous = old.original()
        scope = dict(__name__='__main__', __file__=str(ROOT / 'tests/rankn_logical_not_v2/replay.py'),
            ADAPTER=ROOT / 'tests/unified_typed_classify_v1', SUCCESSOR=TYPED,
            CLASSIFICATION_PACKAGE=ROOT / 'tests/rankn_typed_classify_v1',
            WORKSPACE=previous.original().previous().workspace, COMMON_REPLAY_DERIVATION=inherited,
            PURE_REPAIR_PATH=old.ORIGINAL)
    scope.update(CI_PACKAGE=HERE, HOSTED_SOURCE_PATHS=portable.source_paths, HOSTED_REPLAY_DERIVATION=proof)
    exec(compile(source, str(HERE / ('derived-' + kind + '-pure.py')), 'exec'), scope)
