"""Whole original Sum32 source inverses with independent current build admission."""
import ast
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'tests/rankn_extensions_legacy_v4'
CURRENT = ROOT / 'tests/common2699_original35_v1'
UTILITY = ROOT / 'tests/triangle_integrated_original35_v1/admission.py'
UTILITY_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
PINS = {
    'binding.py': '0830205bd727f6c1fb0bb27a5c62b33098aa4332dde391d6e2af251fb722af37',
    'derive.py': '2d1081ad7eaac3a2dd44b8951ad020cc7becee3713abcbb191c1dc9e9086e3ee',
    'getter.py': '564f0fce5863a38f222d397c3fdd2c631abf5176ee786e8cbc989dabfc8e96b3',
    'check.py': '683154fcb7515f18e56e70d46d3770aaeed5bdc7054adfa8564b8754da606afd',
}
CURRENT_PINS = {
    'image.py': '47ddf731a21f6cded0ee19f2a89da1114eef4c1361581c2f5ed871e83545b4a9',
    'build_recheck.py': '97e3103e27b1bd94b7872ab752efd8a899121554e07cc25bba015002b429a8f6',
    'derive.py': '35ed18f89e4109ec5dcb6f7ba6f3291971c594fac339b849e9656cde70b9e776',
    'entry.py': '8cd7c35c2c5d588767614b24705568a550df7d6f5e8126523225921343374ba0',
    'run.py': '3ce738da7f6137bc9a4b4cbbb0af127be25a384a820e522666287370cdf2c32a',
    'read.py': '0032926e2b6419078d9379d553c96815d57fe2851d8e49bf383b67e6a60d9644',
    'audit.py': 'ad773e104568a7d518c86da83fd07710d296ac59348e0eea9ddbbd701b7a88a1',
    'prepare.py': '5d829d90bcd03e75c57140c75f1aa89b42d65d9b6df3916a72ca8c4230275742',
    'README.md': 'a724593c96187bcaaf0c25cbb6393d975eab32f856cc5dd1fc40ea8dd4898f6c',
}
OWN = ('binding.py', 'derive.py', 'getter.py', 'source.py', 'worker.py', 'read.py',
       'suite.py', 'check.py', 'README.md')
spec = importlib.util.spec_from_file_location('common2699_sum32_complete_inverse_utilities', UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def source_paths():
    return sorted({UTILITY, *(OLD / name for name in PINS),
                   *(CURRENT / name for name in CURRENT_PINS), *(HERE / name for name in OWN)})


def assignment(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def original_generator():
    raw = utility.read(OLD / 'derive.py', PINS['derive.py'])
    edits = [(b'2537', b'2699', raw.count(b'2537'),
              'the original full generator applies only current function-count and identity labels')]
    body, inverse = utility.edited(raw, edits, allowed_functions={'derive'})
    module = utility.module(body, OLD / 'derive.py', 'common2699_sum32_original_complete_generator')
    return module, body, inverse


def derive(name):
    utility.need(name in ('binding.py', 'source.py', 'worker.py', 'read.py',
                         'suite.py', 'getter.py', 'check.py'), 'one whole Sum32 producer')
    for filename, pin in CURRENT_PINS.items():
        utility.read(CURRENT / filename, pin)
    previous_inverse = None
    generator_inverse = None
    if name in ('source.py', 'worker.py', 'read.py', 'suite.py'):
        generator, unused_body, generator_inverse = original_generator()
        raw, previous_inverse = generator.derive(name)
    else:
        raw = utility.read(OLD / name, PINS[name])
    current, edits = raw, []

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     'one full reversible Sum32 source change: ' + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if name in ('binding.py', 'getter.py', 'check.py'):
        edit(b'2537', b'2699', 'actual current image identity labels and function denominator')
    if name == 'binding.py':
        edit(b'PREVIOUS = HERE.with_name("rankn_extensions_legacy_v2")',
             b'PREVIOUS = HERE.with_name("common2699_original35_v1")',
             'full independent current Profile and complete actual three-build reader', 1)
        edit(assignment(current, 'FROZEN_V2'), ('FROZEN_V2 = ' + repr(CURRENT_PINS) + '\n').encode(),
             'all nine exact current core producers', 1)
        edit(b'FROZEN_V2', b'FROZEN_CURRENT', 'honest current producer identities')
        edit(b'image.UNITS == 45', b'image.UNITS == 52', 'all52 actual compilation units', 1)
        edit(b'actual.UNITS == 45', b'actual.UNITS == 52', 'same full52-unit Profile for native and pure', 1)
        edit(b'a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a',
             b'0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503',
             'complete current HIA source identity', 1)
        edit(b'1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42',
             b'021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5',
             'complete current executable identity', 1)
        edit(b'''    checker = utility.module(utility.read(RECHECKER, FROZEN_CURRENT["build_recheck.py"]),
                             RECHECKER, "sum32_frozen2699_build_recheck")
    body, inverse = checker.derive()
    rows.update({"exact2699-build-rechecker.py": body,
                 "exact2699-build-rechecker-inverse.json": image.json_bytes(inverse)})''',
             b'''    body = utility.read(RECHECKER, FROZEN_CURRENT["build_recheck.py"])
    rows.update({"exact2699-build-rechecker.py": body,
                 "exact2699-build-rechecker-source.json": image.json_bytes(dict(
                     schema="heptatorch.common2699.complete-build-rechecker-source.v1",
                     path=str(RECHECKER), **utility.identity(body),
                     complete_current_rechecker_captured=True,
                     full_actual_build_admissions_required=[2699, 2678, 2671],
                     old_eleven_stage_or_paired_build_qualification_inherited=False,
                     native_or_Torch_executed=False))})''',
             'capture the entire actual new rechecker; do not invent an inverse to the retired old paired admission', 1)
        edit(b'    paths.update(path for path in HERE.iterdir()\n'
             b'                 if path.is_file() and path.suffix in (".py", ".json", ".md"))',
             b'    paths.update(current_derivation().source_paths())',
             'fixed whole old/new producer census, independent of future evidence appendices', 1)
        edit(b'    # Keep the ten immutable v2 producers; its later execution and Library\n'
             b'    # receipts are evidence, never inherited numerical qualification here.',
             b'    # Capture the complete current producers and all original source inverses.\n'
             b'    # Qualification requires this actual image execution and complete pure replay.',
             'accurate source-custody boundary', 1)
    elif name == 'suite.py':
        edit(b'("repository", "original-repository", "build-report", "output")',
             b'("repository", "original-repository", "build-report", "output", "binding-config")',
             'explicit actual three-build configuration', 1)
        edit(b'        for index, path in enumerate(binding.source_paths()):',
             b'        inputs.bind(args.binding_config)\n'
             b'        for index, path in enumerate(binding.source_paths()):',
             'whole binding configuration included in original complete input custody', 1)
        edit(b'rechecker = repository / "tests/rankn_extensions_legacy_v2/build_recheck.py"',
             b'rechecker = repository / "tests/common2699_original35_v1/build_recheck.py"',
             'full actual2699/2678/2671 before/after admission', 1)
        edit(b'            "--source-sha256", image.SOURCE, "--native-sha256", image.IMAGE,',
             b'            "--binding-config", args.binding_config,\n'
             b'            "--source-sha256", image.SOURCE, "--native-sha256", image.IMAGE,',
             'both complete original before/after invocations use the selected binding inputs', 2)
    elif name == 'check.py':
        edit(b'top["schema"] == "heptatorch.rankn-extensions.build.v6"',
             b'top["schema"] == "heptatorch.common2699.build.v1"',
             'actual current outer build schema', 1)
        edit(b'== helper.UNITS == 45', b'== helper.UNITS == 52', 'all52 actual native units', 1)
        edit(b'len(native["processes"]) == 46', b'len(native["processes"]) == 53',
             'all52 compile processes and one link', 1)
        edit(b'top["source"] == base.identity(runtime) and top["native"] == base.identity(elf)',
             b'{key: top["source"][key] for key in ("bytes", "sha256")} == base.identity(runtime)\n'
             b'                  and {key: top["native"][key] for key in ("bytes", "sha256")} == base.identity(elf)\n'
             b'                  and Path(top["source"]["path"]).resolve(strict=True) == outer.parent / "aggregate.hepta"\n'
             b'                  and Path(top["native"]["path"]).resolve(strict=True) == build / "heptatorch"',
             'complete path plus whole bytes/SHA current source and ELF records', 1)
        for before, after, reason in (
            (b'len(inverse["unchanged_functions"]) == 715', b'len(inverse["unchanged_functions"]) == 710', 'all unchanged original800 bodies'),
            (b'len(inverse["modified_functions"]) == 85', b'len(inverse["modified_functions"]) == 90', 'all modified original800 bodies'),
            (b'len(inverse["added_functions"]) == 1737', b'len(inverse["added_functions"]) == 1899', 'all added current bodies'),
            (b'functions=2699, units=45,', b'functions=2699, units=52,', 'exact current source-check dimensions')):
            edit(before, after, reason, 1)
    changed = ({'current_derivation', 'planned', 'source_paths', 'install'} if name == 'binding.py'
               else {'derive'} if name == 'getter.py'
               else {'main'} if name in ('suite.py', 'check.py') else set())
    body, proof = utility.edited(raw, edits, allowed_functions=changed)
    utility.need(body == current, 'entire executed Sum32 source equals only these declared edits')
    if name == 'read.py':
        start, end = b'        wire_path =', b'    report["inputs"] ='
        utility.need(raw[raw.index(start):raw.index(end)] == body[body.index(start):body.index(end)],
                     'complete original wire loop, both Owner endpoints and final reader report unchanged')
    proof.update(schema='heptatorch.common2699.original-sum32-whole-inverse.v1',
                 wrapper=name, complete_previous_file_recovered=True,
                 full_original_generator_inverse=generator_inverse,
                 full_original_source_inverse=previous_inverse,
                 cases=32, reference_events=626, full_actual_build_chain_required=[2699, 2678, 2671],
                 original_case_numerical_reference_Owner_rollback_or_lifetime_predicates_modified=False,
                 complete_original_two_endpoint_reader_unchanged=True,
                 exact_original_SumCase_body_unchanged=True,
                 original_gradfn_transport_queries=2, original_gradfn_mode=1, original_metadata_mode=0,
                 historical_paired_build_qualification_inherited=False,
                 old2537_or2662_numerical_qualification_inherited=False,
                 native_executed=False, Torch_executed=False)
    return body, proof


def files():
    rows = {}
    for name in ('binding.py', 'source.py', 'worker.py', 'read.py', 'suite.py', 'getter.py', 'check.py'):
        body, proof = derive(name)
        rows['common2699-sum32-' + name] = body
        rows['common2699-sum32-' + name.removesuffix('.py') + '-inverse.json'] = (
            json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()
    unused, body, proof = original_generator()
    rows['common2699-sum32-original-generator.py'] = body
    rows['common2699-sum32-original-generator-inverse.json'] = (
        json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()
    return rows


def execute(name, namespace):
    body, proof = derive(name)
    namespace['WHOLE_CURRENT_SUM32_INVERSE'] = proof
    exec(compile(body, str(HERE / name) + ':whole2699', 'exec',
                 dont_inherit=True, optimize=0), namespace)
