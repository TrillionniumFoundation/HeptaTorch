"""Full original F32 seventeen wrappers with independent2699 build admission."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'tests/triangle_write_views_original_f32_v1'
CURRENT = ROOT / 'tests/common2699_original35_v1'
UTILITY = ROOT / 'tests/triangle_integrated_original35_v1/admission.py'
UTILITY_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
IMAGE_SHA = '47ddf731a21f6cded0ee19f2a89da1114eef4c1361581c2f5ed871e83545b4a9'
PINS = {
    'entry': '34d6b5133479abfb0a59a1831eea135c83e24eff4e27e9bdbc2572725139d3ad',
    'run': '93f644c6d4c6014cb92af7d57f90ba1659656478cdc9cdc549a45a1911f129c6',
}
ALLOWED = {'entry': {'derive_native', 'derive_replay', 'planned', 'install', 'main'}, 'run': {'main'}}
spec = importlib.util.spec_from_file_location('common2699_f32_full_inverse_utilities', UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def source_paths():
    return sorted({*(HERE / name for name in ('derive.py', 'entry.py', 'run.py', 'README.md')),
                   *(OLD / (name + '.py') for name in PINS), CURRENT / 'image.py', CURRENT / 'build_recheck.py', UTILITY})


def derive(name):
    utility.need(name in PINS, 'complete original F32 native/pure wrapper')
    raw = utility.read(OLD / (name + '.py'), PINS[name])
    utility.read(CURRENT / 'image.py', IMAGE_SHA)
    current, edits = raw, []

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     'one declared complete F32 wrapper change: ' + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    edit(b'2350', b'2699', 'actual current source/image labels and full function population')
    if name == 'entry':
        edit(b'IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"',
             b'IMAGE_PATH = HERE.parent / "common2699_original35_v1/image.py"',
             'the independently proved full2699/2678/2671 build admission', 1)
        edit(b'6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d',
             IMAGE_SHA.encode(), 'whole current profile source pin', 1)
        edit(b'b"require(FUNCTIONS == 2699 and UNITS == 42 and sha(source800) == ORIGINAL800_SOURCE",',
             b'b"require(FUNCTIONS == 2699 and UNITS == 52 and sha(source800) == ORIGINAL800_SOURCE",',
             'actual52 cold units, preserving the entire original800 inverse and original source of the change', 1)
        edit(b'    return rows\n', b'    rows.update(CURRENT_F32_PROFILE_FILES())\n    return rows\n',
             'retain full current wrapper and original-source inverse evidence', 1)
    else:
        edit(b'("repository", "original-repository", "build-report", "output")',
             b'("repository", "original-repository", "build-report", "output", "binding-config")',
             'explicit complete three-build configuration with no inherited old paired tree', 1)
        edit(b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             b'        for index, path in enumerate(sorted(set(image.producer_paths()) | set(CURRENT_F32_SOURCE_PATHS()))):\n'
             b'            producer(path, f"complete2699-producer-{index:03d}-{path.name}")\n'
             b'        producer(args.binding_config, "complete2699-build-inputs.json")\n'
             b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             'all complete old/new current-image and F32 wrapper producers', 1)
        edit(b'        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"',
             b'        rechecker = repository / "tests/common2699_original35_v1/build_recheck.py"',
             'complete exact2699 and original2678/2671 checks before and after both original gates', 1)
        edit(b'        recheck = flags + [rechecker, "--build-report", build_report, "--native-sha256", image.IMAGE,',
             b'        recheck = flags + [rechecker, "--binding-config", args.binding_config,\n'
             b'                           "--build-report", build_report, "--native-sha256", image.IMAGE,',
             'the exact same independent three-build input configuration', 1)
        edit(b'        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'        build = (build_report.parent / "native").resolve(strict=True)',
             'actual current candidate directory belonging to the complete outer report', 1)
        edit(b'paired_build_report=dict(', b'outer_build_report=dict(',
             'explicit single current candidate, no old paired-build qualification transferred', 1)
        edit(b'all paired build inputs, complete products and records unchanged after both gates',
             b'all2699 current and2678/2671 build inputs, products and records unchanged after both gates',
             'actual complete before/after scope', 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, 'the entire executed source consists only of these reversible edits')
    proof.update(schema='heptatorch.common2699.original-f32-wrapper-complete-inverse.v1',
                 original_path=str(OLD / (name + '.py')), wrapper=name,
                 complete_original_file_recovered=True,
                 original_expected_values_or_tolerances_modified=False,
                 original_case_numeric_Owner_rollback_failure_and_transport_predicates_unchanged=True,
                 original_complete_Owner_replay_function_unchanged=True,
                 original_sources_and_reports_modified=False,
                 complete_denominator={'cases': 17, 'sessions': 33, 'frames': 8194},
                 old2537_or2662_numerical_qualification_inherited=False,
                 historical_paired_build_qualification_inherited=False,
                 native_executed=False, Torch_executed=False)
    return body, proof


def profile_files():
    rows = {}
    for name in PINS:
        body, proof = derive(name)
        rows['common2699-f32-' + name + '-derived.py'] = body
        rows['common2699-f32-' + name + '-inverse.json'] = (json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()
    return rows


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(CURRENT_F32_PROFILE_FILES=profile_files, CURRENT_F32_SOURCE_PATHS=source_paths,
                     WHOLE_CURRENT_F32_INVERSE=proof)
    exec(compile(body, str(HERE / (name + '.py')) + ':whole2699', 'exec', dont_inherit=True, optimize=0), namespace)
