"""Complete source inverses for the first two original35-group drivers.

Every original Bool27/Integral24 numerical, failure-classification, Owner,
transport, rollback and pure-reader predicate remains in the derived body.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'tests/triangle_write_views_original_historical_v2'
UTILITY = ROOT / 'tests/triangle_integrated_original35_v1/admission.py'
UTILITY_SHA = 'cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a'
IMAGE_SHA = '47ddf731a21f6cded0ee19f2a89da1114eef4c1361581c2f5ed871e83545b4a9'
PINS = {
    'entry': '2c18f216d7a9ffc8fffc02db5c2183da4edd7962a8d75f1dbae06bdd30f6625d',
    'run': 'b609c606be596866e8774defda3e080b1f0da8e40e3be7ac6afd422d353ad223',
    'read': '38e3da44dca58e8ab73bba3f5644619d2863579d3c9bb9503bf23e42e966fad9',
}
ALLOWED = {
    'entry': {'proof_fields', 'derive_profile', 'derive_driver', 'planned', 'install', 'final_qualifier'},
    'run': {'main'},
    'read': {'main'},
}
spec = importlib.util.spec_from_file_location('common2699_original_groups_inverse_utilities', UTILITY)
utility = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive(name):
    utility.need(name in PINS, 'one complete original historical wrapper')
    raw = utility.read(OLD / (name + '.py'), PINS[name])
    utility.read(HERE / 'image.py', IMAGE_SHA)
    edits, current = [], raw

    def edit(before, after, reason, count=None):
        nonlocal current
        count = current.count(before) if count is None else count
        utility.need(count > 0 and current.count(before) == count and after not in current,
                     'only this explicit whole-source change: ' + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after)

    if b'2350' in current:
        edit(b'2350', b'2699', 'actual current image labels and original-group function census')
    if name == 'entry':
        edit(b'IMAGE_PATH = HERE.parent / "triangle_write_views_original35_v1/image.py"',
             b'IMAGE_PATH = HERE / "image.py"', 'independent current build admission', 1)
        edit(b'6158beeb9bc2aec4b2c72ba6ee0e293e772bd2b59540ff6eec141f7fba34ad5d',
             IMAGE_SHA.encode(), 'complete fixed current admission producer', 1)
        edit(b'functions=2699, units=42', b'functions=2699, units=52', 'actual52-unit image', 1)
        edit(b'actual42', b'actual52', 'actual cold unit diagnostic')
        edit(b'    return rows\n', b'    rows.update(CURRENT_PROFILE_FILES())\n    return rows\n',
             'retain every complete wrapper inverse alongside the original derivations', 1)
    elif name == 'run':
        edit(b'("repository", "original-repository", "build-report", "output")',
             b'("repository", "original-repository", "build-report", "output", "binding-config")',
             'explicit current and two original build inputs, no inferred paired ancestry', 1)
        edit(b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             b'        for index, path in enumerate(image.producer_paths()):\n'
             b'            producer(path, f"complete2699-producer-{index:03d}-{path.name}")\n'
             b'        producer(args.binding_config, "explicit2699-build-inputs.json")\n'
             b'        producer(image.BASE_PATH, "frozen2322-admission.py", image.BASE_SHA)',
             'complete new and original producer bytes plus exact actual build-input config', 1)
        edit(b'        rechecker = repository / "tools/current_runtime/triangle_write_with_views_v1/recheck.py"',
             b'        rechecker = HERE / "build_recheck.py"',
             'explicit whole2699/2678/2671 build reader replacing old paired-build admission', 1)
        edit(b'        recheck = flags + [rechecker, "--build-report", build_report, "--native-sha256", image.IMAGE,',
             b'        recheck = flags + [rechecker, "--binding-config", args.binding_config,\n'
             b'                           "--build-report", build_report, "--native-sha256", image.IMAGE,',
             'carry the exact complete build input config to each independent recheck', 1)
        edit(b'        build = Path(top["builds"]["native-first"]["path"]).resolve(strict=True)',
             b'        build = (build_report.parent / "native").resolve(strict=True)',
             'actual current52-unit candidate selected by the original-report binding', 1)
        edit(b'paired_build_report=dict(', b'outer_build_report=dict(',
             'honest actual single candidate report without old paired-build qualification', 1)
        edit(b'whole same-image paired build proof unchanged after original gates',
             b'whole2699 current and2678/2671 build admission unchanged after original gates',
             'precise independent before/after build scope', 1)
    body, proof = utility.edited(raw, edits, allowed_functions=ALLOWED[name])
    utility.need(body == current, 'the entire executed wrapper consists only of these invertible edits')
    proof.update(schema='heptatorch.common2699.original-historical-wrapper-inverse.v1',
                 wrapper=name, original_path=str(OLD / (name + '.py')),
                 all_original_numeric_owner_failure_transport_and_replay_predicates_unchanged=True,
                 original_dtype_FAILURE_records_preserved=True,
                 original_denominators={'bool27': {'cases': 27, 'sessions': 36},
                                        'integral24': {'cases': 24, 'sessions': 29, 'reference_events': 260}},
                 original_sources_modified=False, prior_qualification_transferred=False,
                 historical_paired_build_qualification_inherited=False,
                 numerical_execution_by_derivation=False)
    return body, proof


def profile_files():
    import json
    result = {}
    for name in PINS:
        body, proof = derive(name)
        result['common2699-' + name + '-derived.py'] = body
        result['common2699-' + name + '-inverse.json'] = (json.dumps(proof, indent=2, sort_keys=True) + '\n').encode()
    return result


def execute(name, namespace):
    body, proof = derive(name)
    namespace.update(CURRENT_PROFILE_FILES=profile_files, WHOLE_CURRENT_WRAPPER_INVERSE=proof)
    exec(compile(body, str(HERE / (name + '.py')) + ':whole2699', 'exec', dont_inherit=True, optimize=0), namespace)
