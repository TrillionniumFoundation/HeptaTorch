"""Complete reversible original76 wrappers using actual2699/2678/2671 admission."""
import ast
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'tests/rankn_extensions_legacy_v3'
F32 = ROOT / 'tests/common2699_original_f32_v1'
CURRENT = ROOT / 'tests/common2699_original35_v1'
UTILITY = ROOT / 'tests/triangle_integrated_original35_v1/admission.py'
UTILITY_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
PINS = {
    'binding.py': '15961f75d80bb1f0f63372e3f08514ce473aa8661b54d45c40d4f7e4349cd61f',
    'derive.py': '5b9d27958edcfaec7cc337d28fd06fc03c00611c28c8c2e3cf760c0abe16779e',
    'check.py': '413bee884e5abacd84cdf8de3ef44f702ff8109c27057c412909d68b13c00315',
}
F32_PINS = {
    'README.md': 'f650a7af6a1a432614149fd3285fc719787a610f2d8832e8408203a5be3d63fd',
    'derive.py': '94591f9c55482660f6f02f399deaabfa2bc7918ca2b8b4623e3b7936bc148c0d',
    'entry.py': '8cd7c35c2c5d588767614b24705568a550df7d6f5e8126523225921343374ba0',
    'run.py': '3ce738da7f6137bc9a4b4cbbb0af127be25a384a820e522666287370cdf2c32a',
}
OWN = ('derive.py', 'binding.py', 'entry.py', 'run.py', 'check.py', 'README.md')
spec = importlib.util.spec_from_file_location('common2699_original76_inverse_utilities', UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def source_paths():
    return sorted({UTILITY, *(OLD / name for name in PINS),
                   *(F32 / name for name in F32_PINS), *(HERE / name for name in OWN),
                   CURRENT / 'image.py', CURRENT / 'build_recheck.py'})


def assignment(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive(name):
    utility.need(name in ('binding', 'entry', 'run', 'check'), 'one complete original76 producer')
    for filename, pin in F32_PINS.items():
        utility.read(F32 / filename, pin)
    utility.read(CURRENT / 'image.py', '47ddf731a21f6cded0ee19f2a89da1114eef4c1361581c2f5ed871e83545b4a9')
    utility.read(CURRENT / 'build_recheck.py', '97e3103e27b1bd94b7872ab752efd8a899121554e07cc25bba015002b429a8f6')
    original_inverse = None
    if name in ('entry', 'run'):
        old = utility.module(utility.read(OLD / 'derive.py', PINS['derive.py']),
                             OLD / 'derive.py', 'complete_old_original76_derivation')
        raw, original_inverse = old.derive(name)
    else:
        raw = utility.read(OLD / (name + '.py'), PINS[name + '.py'])
    current, edits = raw, []

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     'one declared original76 whole-source edit: ' + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if name != 'entry':
        edit(b'2537', b'2699', 'actual independently admitted image labels and function denominator')
    if name == 'binding':
        edit(b'PREVIOUS = HERE.with_name("rankn_extensions_legacy_v2")',
             b'PREVIOUS = HERE.with_name("common2699_original_f32_v1")',
             'execute the complete new F32 structural profile, with no old runtime qualification', 1)
        edit(b'RECHECKER = PREVIOUS / "build_recheck.py"',
             b'RECHECKER = HERE.with_name("common2699_original35_v1") / "build_recheck.py"',
             'complete actual2699/2678/2671 build reader', 1)
        old_assignment = assignment(current, 'FROZEN_V2')
        new_assignment = ('FROZEN_V2 = ' + repr(F32_PINS) + '\n').encode()
        edit(old_assignment, new_assignment, 'all four fixed complete current F32 profile producers', 1)
        edit(b'FROZEN_V2', b'FROZEN_CURRENT_F32', 'the source pins identify the new profile, not old v2')
        edit(b'dict(LEGACY_PROFILE_FILES=_old_derive.profile_files, WHOLE_F32_WRAPPER_INVERSE=_inverse)',
             b'dict(CURRENT_F32_PROFILE_FILES=_old_derive.profile_files,\n'
             b'         CURRENT_F32_SOURCE_PATHS=_old_derive.source_paths, WHOLE_CURRENT_F32_INVERSE=_inverse)',
             'the exact globals required by the fully derived current F32 entry', 1)
        edit(b'image.UNITS == 45', b'image.UNITS == 52', 'all52 actual native units', 1)
        edit(b'admission.UNITS == 45', b'admission.UNITS == 52', 'same actual units for native and pure', 1)
        edit(b'a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a',
             b'0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503',
             'entire current HIA source identity', 1)
        edit(b'1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42',
             b'021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5',
             'entire actual current executable identity', 1)
        edit(b'    paths.update(path for path in HERE.iterdir()\n'
             b'                 if path.is_file() and path.suffix in (".py", ".json", ".md"))',
             b'    paths.update(current_derivation().source_paths())',
             'fixed complete producer set includes every old/new inverse source, without future evidence drift', 1)
        edit(b'    # The ten pre-execution v2 sources are immutable inputs. Its subsequent\n'
             b'    # qualification/Library receipts are evidence, not executable producers or\n'
             b'    # inherited runtime qualification, and are deliberately not inputs here.',
             b'    # Complete fixed source derivations are inputs. Runtime qualifications are\n'
             b'    # established only by this actual image execution and complete pure replay.',
             'accurate current producer-custody description', 1)
    elif name == 'run':
        edit(b'("repository", "original-repository", "build-report", "output")',
             b'("repository", "original-repository", "build-report", "output", "binding-config")',
             'explicit complete three-build input configuration', 1)
        edit(b'        for index, path in enumerate(binding.source_paths()):',
             b'        inputs.bind(args.binding_config)\n'
             b'        for index, path in enumerate(binding.source_paths()):',
             'the full binding configuration participates in original before/after input custody', 1)
        edit(b'            "--build-report", build_report, "--source-sha256", image.SOURCE,',
             b'            "--binding-config", args.binding_config,\n'
             b'            "--build-report", build_report, "--source-sha256", image.SOURCE,',
             'both complete before/after readers receive the actual full three-build configuration', 2)
        edit(b'PASS_COMPLETE_EXTENSIONS2699_BUILD_RECHECK',
             b'PASS_COMPLETE2699_2678_2671_BUILD_ADMISSION_AND_WHOLE800_INVERSE',
             'require the exact current complete reader outcome', 1)
        edit(b'all_eleven_source_inverses_and_original_native_predicates_rechecked=True,',
             b'all_three_original_build_admissions_and_native_predicates_rechecked=True,\n'
             b'            historical_paired_build_qualification_inherited=False,',
             'truthful current binding scope, without claiming old eleven-stage ancestry', 1)
    elif name == 'check':
        edit(b'top["schema"] == "heptatorch.rankn-extensions.build.v6"',
             b'top["schema"] == "heptatorch.common2699.build.v1"',
             'actual current outer-build schema', 1)
        edit(b'== driver.UNITS == 45', b'== driver.UNITS == 52', 'actual52-unit source check', 1)
        edit(b'len(native["processes"]) == 46', b'len(native["processes"]) == 53',
             'all actual52 compile plus one link processes', 1)
        edit(b'top["source"] == base.identity(source) and top["native"] == base.identity(elf)',
             b'{key: top["source"][key] for key in ("bytes", "sha256")} == base.identity(source)\n'
             b'                  and {key: top["native"][key] for key in ("bytes", "sha256")} == base.identity(elf)\n'
             b'                  and Path(top["source"]["path"]).resolve(strict=True) == outer.parent / "aggregate.hepta"\n'
             b'                  and Path(top["native"]["path"]).resolve(strict=True) == build / "heptatorch"',
             'complete actual source/ELF records include exact paths plus full bytes and SHA', 1)
        edit(b'len(inverse["unchanged_functions"]) == 715',
             b'len(inverse["unchanged_functions"]) == 710', 'all actual unchanged original800 bodies', 1)
        edit(b'len(inverse["modified_functions"]) == 85',
             b'len(inverse["modified_functions"]) == 90', 'all actual modified original800 bodies', 1)
        edit(b'len(inverse["added_functions"]) == 1737',
             b'len(inverse["added_functions"]) == 1899', 'all actual added2699 bodies', 1)
        edit(b'functions=2699, units=45,', b'functions=2699, units=52,',
             'precise source-only report dimensions', 1)
    changed_definitions = ({'current_derivation', 'source_paths', 'install'} if name == 'binding'
                           else set() if name == 'entry' else {'main'})
    body, proof = utility.edited(raw, edits, allowed_functions=changed_definitions)
    utility.need(body == current, 'only declared reversible entire-source changes')
    proof.update(schema='heptatorch.common2699.original76-full-wrapper-inverse.v1',
                 wrapper=name, previous_source_package=str(OLD),
                 complete_previous_source_recovered=True,
                 complete_original_source_inverse=original_inverse,
                 original76_case_population=[26, 32, 14, 4], actual_original_getter_query_sites=5,
                 original_case_expected_value_numeric_Owner_rollback_or_lifetime_predicates_modified=False,
                 complete_original_captured_Owner_reader_modified=False,
                 per_frame_two_endpoint_capture_claimed=False,
                 missing_intermediate_Owner_states_reconstructed=False,
                 historical_unadapted_61PASS_15FAIL_reclassified=False,
                 historical_paired_build_qualification_inherited=False,
                 old2537_or2662_numerical_qualification_inherited=False,
                 actual_build_chain_required=[2699, 2678, 2671],
                 native_executed=False, Torch_executed=False)
    return body, proof


def files():
    rows = {}
    for name in ('binding', 'entry', 'run', 'check'):
        body, proof = derive(name)
        rows['common2699-original76-' + name + '-derived.py'] = body
        rows['common2699-original76-' + name + '-inverse.json'] = (
            json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()
    return rows


def execute(name, namespace):
    body, proof = derive(name)
    namespace['COMPLETE_CURRENT_ORIGINAL76_INVERSE'] = proof
    exec(compile(body, str(HERE / (name + '.py')) + ':whole2699',
                 'exec', dont_inherit=True, optimize=0), namespace)
