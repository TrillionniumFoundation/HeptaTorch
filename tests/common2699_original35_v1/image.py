"""Independent exact2699 build admission for unchanged original baseline readers.

The new profile has a complete inverse to the original2322 profile. Its build
boundary is explicitly replaced by the complete2699 ->2678 ->2671 reader; no
old paired-build or numerical PASS is inherited.
"""
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMON = ROOT / 'tests/triangle_integrated_original35_v1'
BASE_PATH = COMMON / 'admission.py'
BASE_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
BINDER_PATH = ROOT / 'tests/unified_retained_leaf_layout_v1/binding.py'
BINDER_SHA = '5a8e08d596b6ced75d3d4f8c0416f6ea2980bd4586c7e0aa99514811467e1faf'
SOURCE = '0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503'
IMAGE = '021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5'
PARENT_SOURCE = '828bf589d544ed5a8480402de209ae98d34ff333e16f17682457a84787fb15b7'
COMMON_SOURCE = '86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8'
DONOR_SOURCE = '4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d'
FUNCTIONS, UNITS = 2699, 52
MODE = 'actual2699_with_complete2678_and2671_admission'
KIND = 'common2699-original35-independent-build-admission-v1'
CONFIG_SCHEMA = 'heptatorch.common2699.original35-admission-config.v1'
BUILD_CONFIG_SCHEMA = 'heptatorch.common2699.original35-build-inputs.v1'
RECHECK_SCHEMA = 'heptatorch.common2699.original35-complete-build-recheck.v1'
RECHECK_STATUS = 'PASS_COMPLETE2699_2678_2671_BUILD_ADMISSION_AND_WHOLE800_INVERSE'

spec = importlib.util.spec_from_file_location('common2699_original35_complete_utilities', BASE_PATH)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.read(BASE_PATH, BASE_SHA)


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def method_bytes(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == 'Profile')
    method = next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b''.join(raw.splitlines(keepends=True)[method.lineno - 1:method.end_lineno])


def derive():
    raw = base.read(BASE_PATH, BASE_SHA)
    edits = [
        (base.SOURCE.encode(), SOURCE.encode(), 1, 'entire actual2699 HIA source'),
        (base.IMAGE.encode(), IMAGE.encode(), 1, 'entire actual2699 native executable'),
        (b'FUNCTIONS, UNITS = 2322, 42', b'FUNCTIONS, UNITS = 2699, 52', 1,
         'all2699 functions and52 actually compiled native units'),
        (b'heptatorch.integrated2322.original35-admission-config.v1', CONFIG_SCHEMA.encode(), 1,
         'new independent configuration, without inherited old image qualification'),
        (method_bytes(raw, 'admit_build'),
         b'    def admit_build(self, directory, bind, expected=None):\n'
         b'        return EXACT_IMAGE.admit_build(self, directory, bind, expected)\n', 1,
         'explicitly replace only build admission with complete actual2699/2678/2671 checks'),
        (b'len(same) == 715 and len(changed) == 85', b'len(same) == 710 and len(changed) == 90', 1,
         'actual entire2699-to800 unchanged and changed function populations'),
        (b'len(added) == 1522', b'len(added) == 1899', 1,
         'all1899 actual added functions, with no original function removed'),
        (b'exact entire integrated2322 to original800 delta', b'exact entire common2699 to original800 delta', 1,
         'precise source-inverse diagnostic'),
        (b'original800 source recovered using715 actual bodies', b'original800 source recovered using710 actual bodies', 1,
         'correct actual shared-body population'),
        (b'heptatorch.integrated2322.original800-complete-source-inverse.v1',
         b'heptatorch.common2699.original800-complete-source-inverse.v1', 1,
         'actual whole-source inverse subject'),
    ]
    body, proof = base.edited(raw, edits, allowed_functions={'Profile'})
    def methods(value):
        cls = next(n for n in ast.parse(value).body if isinstance(n, ast.ClassDef) and n.name == 'Profile')
        return {n.name: ast.dump(n, include_attributes=False) for n in cls.body if isinstance(n, ast.FunctionDef)}
    original, current = methods(raw), methods(body)
    changed = {name for name in original if original[name] != current[name]}
    base.need(original.keys() == current.keys() and changed == {'__init__', 'admit_build', 'restore_800'},
              'only new configuration, explicit build boundary and entire HIA inverse census differ')
    proof.update(schema='heptatorch.common2699.original35-profile-complete-inverse.v1',
                 source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
                 unchanged_original800_functions=710, changed_original800_functions=90,
                 added_functions=1899, removed_original800_functions=0,
                 changed_class_methods=sorted(changed),
                 complete_original_profile_recovered=True,
                 original_numeric_owner_error_or_case_predicates_modified=False,
                 semantic_compatibility_inferred_from_inverse=False,
                 old2537_or2662_numerical_qualification_inherited=False,
                 historical_paired2414_or2662_build_qualification_inherited=False,
                 exact_current_and_prior_build_chain_required=[2699, 2678, 2671])
    return body, proof


def checked(bind, path, pin):
    raw = bind(Path(path), pin['sha256'])
    base.need(base.identity(raw) == {k: pin[k] for k in ('bytes', 'sha256')},
              'entire independent current build input: ' + str(path))
    return raw


def validate(proof, outer_path, bind):
    outer_path = Path(outer_path).resolve(strict=True)
    directory = outer_path.parent / 'native'
    base.need(proof['schema'] == RECHECK_SCHEMA and proof['status'] == RECHECK_STATUS
              and proof['source_sha256'] == SOURCE and proof['native_sha256'] == IMAGE
              and proof['functions'] == FUNCTIONS and proof['units'] == UNITS
              and proof['all_inputs_unchanged'] is True
              and proof['native_executed'] is False and proof['Torch_executed'] is False
              and proof['historical_paired_build_qualification_inherited'] is False
              and proof['numerical_qualification_transferred'] is False
              and Path(proof['candidate_outer_report']).resolve(strict=True) == outer_path,
              'fresh complete2699 build admission with the complete2678/2671 checks')
    for path, pin in proof['inputs'].items():
        checked(bind, path, pin)
    base.need(proof['complete_files_rechecked'] == len(proof['inputs']) > 0
              and str(outer_path) in proof['inputs'], 'entire current/prior input census')
    for root, names in proof['complete_build_file_censuses'].items():
        paths = sorted(str(p.relative_to(root)) for p in Path(root).rglob('*') if p.is_file())
        base.need(paths == names, 'all complete immutable build-tree members remain present: ' + root)
        for name in names:
            base.need(str(Path(root) / name) in proof['inputs'], 'every captured build-tree file is fully bound')
    bound = proof['complete_original2699_admission']
    parent = bound['complete_original_common2678_admission']
    common = parent['complete_original_common2671_admission']
    expected = [(bound, SOURCE, IMAGE, 2699, 52, 53, 60),
                (parent, PARENT_SOURCE, '738b48ed5b68539c019540e8bdf890e65c6121ff54389c4c99309d4c014f3c23', 2678, 51, 52, 59),
                (common, COMMON_SOURCE, '94f77adff46fb74192f3754e0195b6f0bdb68d50be1e8ad8a7fc6589b414eeb8', 2671, 51, 52, 59)]
    for value, source, native, count, units, processes, inputs in expected:
        custody = value['common_build_custody']
        base.need(value['source_sha256'] == source and value['native_sha256'] == native
                  and value['functions'] == count and value['objects'] == units
                  and custody['native_units'] == units and custody['native_processes'] == processes
                  and len(custody['complete_native_inputs']) == inputs
                  and custody['original_artifact_predicates_unchanged'] is True,
                  'each full original source/native/artifact/stream predicate remains required')
    base.need(bound['all_original_common2671_admission_preserved'] is True
              and bound['parent_numerical_qualification_transferred'] is False
              and bound['native_qualification_granted'] is False
              and parent['parent_numerical_qualification_transferred'] is False,
              'complete nested original admissions without inherited numerical qualification')
    native = json.loads(bind(directory / 'build.json'))
    base.need(native['status'] == 'PASS_NATIVE_BUILD_ONLY'
              and native['functions'] == native['complete_core_bodies_matched'] == FUNCTIONS
              and native['source_sha256'] == SOURCE and native['native_sha256'] == IMAGE
              and len(native['units']) == native['units_planned'] == UNITS
              and len(native['processes']) == UNITS + 1
              and native['objects_reused'] is False and native['all_inputs_unchanged'] is True
              and native['link_exit'] == 0, 'same actual full52-unit candidate executable')
    base.need(bind(directory / 'runtime.hepta', SOURCE) == bind(outer_path.parent / 'aggregate.hepta', SOURCE),
              'all actual complete native source bytes equal the admitted aggregate')
    bind(directory / 'heptatorch', IMAGE)
    inverse = proof['complete_original800_source_inverse']
    base.need(inverse['whole_inverse_exact'] is True and inverse['complete_successor_roundtrip'] is True
              and len(inverse['unchanged_functions']) == 710 and len(inverse['modified_functions']) == 90
              and len(inverse['added_functions']) == 1899 and inverse['removed_functions'] == []
              and inverse['semantic_compatibility_inferred_from_inverse'] is False
              and inverse['previous_PASS_transferred'] is False,
              'all800 old function bytes and all2699 current function bytes independently round trip')
    return dict(source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS,
                accepted_parent_mode=MODE, complete_files_rechecked=len(proof['inputs']),
                complete_admission_sha256=base.sha(json_bytes(bound)),
                all_three_original_build_admissions_reexecuted=True,
                historical_paired_build_qualification_inherited=False,
                source_inverse_exact=True, runtime_qualification_transferred=False,
                all35_groups_qualified=False, native_executed=False)


def producer_paths():
    own = ('image.py', 'build_recheck.py', 'derive.py', 'entry.py', 'run.py', 'read.py')
    return sorted({BASE_PATH, BINDER_PATH, *(HERE / name for name in own),
                   *(ROOT / 'tests/triangle_write_views_original_historical_v2' / name
                     for name in ('entry.py', 'run.py', 'read.py'))})


def admit_build(profile, directory, bind, expected=None):
    directory = Path(directory).resolve(strict=True)
    base.need(directory == profile.build_directory, 'only this explicit2699 native build')
    body, inverse = derive()
    profile.retain('exact2699-derived-profile.py', body)
    profile.retain('exact2699-profile-inverse.json', json_bytes(inverse))
    profile.bind_producers(bind)
    config = profile.config
    base.need(config['image_admission'] == KIND, 'new independent2699 original-group admission')
    pin = config['complete_build_recheck']
    proof = json.loads(checked(bind, pin['path'], pin))
    outer = config['outer_build_report']
    checked(bind, outer['path'], outer)
    contract = validate(proof, outer['path'], bind)
    base.need(directory == Path(outer['path']).resolve(strict=True).parent / 'native',
              'the selected image belongs to its complete actual build report')
    built = json.loads(bind(directory / 'build.json', expected))
    profile.retain('exact2699-complete-build-contract.json', json_bytes(contract))
    profile.bind_producers(bind)
    return built


def install(config_path):
    config = json.loads(base.read(config_path))
    base.need(config['schema'] == CONFIG_SCHEMA and config['image_admission'] == KIND,
              'explicit current admission before any original worker import')
    body, unused = derive()
    return base.module(body, BASE_PATH, 'admission', dict(EXACT_IMAGE=sys.modules[__name__]))
