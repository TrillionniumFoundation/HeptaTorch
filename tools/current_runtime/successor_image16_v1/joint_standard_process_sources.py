"""Complete constructor inverses with predeclared separate F64/all35 captures.

The original single-domain adapter remains unchanged and is still the complete
process population reader. This adapter changes only its explicit constructor
observation path, after proving the whole original constructor and all methods.
"""
import copy
import hashlib
import json
from pathlib import Path
import types

ADAPTER = '7d022bad064b9371147671fbf920eca315fca4afbe62aed5cad7b5edd6515666'
DOMAINS = '75570f31070611d4f646e9277ee04e48f9b3371976257e3b6f7369aa0b6add5a'


def need(value, message):
    if not value:
        raise ValueError('joint standard source inverse: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_paths():
    here = Path(__file__).resolve().parent
    return [Path(__file__).resolve(), here / 'joint_capture_domains.py',
        here / 'full35_standard_process_sources.py', here / 'full35_standard_process_identity.py',
        here / 'resource_process_identity.py']


def load(path, expected, name):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, 'whole fixed helper source')
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module


def derive(raw, relative, rewrite, *, profile, identity_path, policy_path, policy_sha256):
    identity_path = Path(identity_path).absolute()
    here = identity_path.parent
    base = load(here / 'full35_standard_process_sources.py', ADAPTER,
                'joint_unchanged_standard_constructor_adapter')
    domain_path = here / 'joint_capture_domains.py'
    domains = load(domain_path, DOMAINS, 'joint_complete_domain_selector')
    policy_path = Path(policy_path).absolute()
    policy = domains.read_policy(policy_path, policy_sha256)
    need(policy['candidate'] == str(here.parents[2]),
         'the complete policy names this actual candidate source tree')
    single, original = base.derive(raw, relative, rewrite, profile=profile,
        identity_path=identity_path, capture_root=Path(policy['domains']['f64']['capture_root']))
    edits = copy.deepcopy(original['replacements'])
    need(len(edits) == 2 and edits[0]['before'] == 'from pathlib import Path\n'
         and len(original['changed_definitions']) == 2,
         'the complete original tested single-constructor adapter contract')
    loader = (
        '_original35_joint_domains_path = Path(' + repr(str(domain_path)) + ')\n'
        '_original35_joint_domains_raw = _original35_joint_domains_path.read_bytes()\n'
        'if hashlib.sha256(_original35_joint_domains_raw).hexdigest() != ' + repr(DOMAINS) + ':\n'
        "    raise ValueError('complete joint observation domain source changed')\n"
        '_original35_joint_domains = _original35_standard_types.ModuleType(\n'
        "    'actual_original35_joint_capture_domains')\n"
        '_original35_joint_domains.__file__ = str(_original35_joint_domains_path)\n'
        "exec(compile(_original35_joint_domains_raw, str(_original35_joint_domains_path), 'exec', "
        'dont_inherit=True, optimize=0), _original35_joint_domains.__dict__)\n')
    need(b'_original35_joint_' not in raw, 'new domain names cannot shadow original bindings')
    edits[0]['after'] += loader
    target = base.TARGETS[relative]
    transport = target['transport_expression']
    old_capture = ('Path(' + repr(policy['domains']['f64']['capture_root']) + ') / hashlib.sha256('
                   'str((' + transport + ').absolute()).encode()).hexdigest()')
    new_capture = ('_original35_joint_domains.capture_path(\n'
                   '                Path(' + repr(str(policy_path)) + '), ' + repr(policy_sha256) + ',\n'
                   '                ' + transport + ', bind=' + target['bind_expression'] + ')')
    need(edits[1]['after'].count(old_capture) == 1,
         'one complete original capture expression changes, no Session argument changes')
    edits[1]['after'] = edits[1]['after'].replace(old_capture, new_capture, 1)
    actual, proof = rewrite.derive(raw, edits, original['changed_definitions'])
    need(proof['whole_file_inverse_exact'] is True,
         'all original source bytes recovered after both explicit observations')
    old_defs, actual_defs = rewrite.definitions(raw), rewrite.definitions(actual)
    changed = set(original['changed_definitions'])
    need(set(old_defs) == set(actual_defs)
         and all(old_defs[name] == actual_defs[name] for name in old_defs if name not in changed),
         'every original method, numerical assertion, Owner predicate and finish body remains identical')
    need(actual.count(new_capture.encode()) == 1 and actual.count(loader.encode()) == 1,
         'the actual complete module contains the one declared source transformation')
    restored = actual
    for edit in reversed(edits):
        need(restored.count(edit['after'].encode()) == 1, 'one exact full-source inverse anchor')
        restored = restored.replace(edit['after'].encode(), edit['before'].encode(), 1)
    need(restored == raw, 'whole original file, including every nondefinition byte, restored exactly')
    return actual, dict(proof,
        complete_original_single_domain_adapter_sha256=ADAPTER,
        unexecuted_single_domain_source_template_sha256=sha(single),
        complete_original_constructor_sha256=original['original_constructor_sha256'],
        actual_joint_domain_selector_sha256=DOMAINS,
        actual_joint_policy_path=str(policy_path), actual_joint_policy_sha256=policy_sha256,
        complete_joint_policy=policy,
        whole_unchanged_method_sha256={name: sha(body) for name, body in old_defs.items() if name not in changed},
        original_Session_arguments_and_finish_methods_unchanged=True,
        numerical_assertions_modified=False, Owner_predicates_modified=False,
        native_executed=False, Torch_executed=False,
        new_original33_required=True, same_new_source_gate_for_F64_and_all35_required=True,
        prior_source_gate_transferred=False, original35_qualified=False)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def inverse_stage(raw, stage):
    need(stage['whole_file_inverse_exact'] is True and sha(raw) == stage['derived_sha256'],
         'complete actual source at the recorded stage')
    for edit in reversed(stage['replacements']):
        before, after = edit['before'].encode(), edit['after'].encode()
        need(type(edit['count']) is int and edit['count'] == 1 and raw.count(after) == 1,
             'one exact original whole-file replacement')
        raw = raw.replace(after, before, 1)
    need(sha(raw) == stage['original_sha256'], 'whole predecessor source identity')
    return raw


def verify_sources(candidate, bind):
    """Recreate all three derived modules and all original source inverses."""
    candidate = Path(candidate).resolve(strict=True)
    prefix = 'tools/current_runtime/successor_admission/'
    extra = 'tools/current_runtime/successor_image16_v1/'
    need(Path(__file__).resolve() == candidate / extra / 'joint_standard_process_sources.py',
         'the actual registered candidate checker is executing')
    domain_path = candidate / extra / 'joint_capture_domains.py'
    domains = load(domain_path, DOMAINS, 'readback_complete_joint_capture_domains')
    config = domains.strict(bind(candidate / prefix / 'run-config.json'))
    records = domains.strict(bind(candidate / prefix / 'derivations.json', config['derivations_sha256']))
    profile = domains.strict(bind(candidate / prefix / 'actual-profile.json', config['actual_profile_sha256']))
    inventory = domains.strict(bind(candidate / prefix / 'original-inputs.json',
        'a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78'))
    need(len(inventory['original_files']) == 205,
         'all original observer subjects remain independently declared')
    for path in source_paths():
        relative_name = path.relative_to(candidate).as_posix()
        bind(path, config['helper_inputs'][relative_name])
    policy_path = candidate / extra / 'joint-capture-policy.json'
    policy_sha = config['helper_inputs'][policy_path.relative_to(candidate).as_posix()]
    policy = domains.read_policy(policy_path, policy_sha, bind)
    need(policy['candidate'] == str(candidate), 'policy belongs to this exact candidate')
    rewrite_path = candidate / 'tools/current_runtime/canonical972_admission/metadata/rewrite.py'
    rewrite_raw = bind(rewrite_path, '0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df')
    rewrite = types.ModuleType('joint_original_full_file_rewrite')
    rewrite.__file__ = str(rewrite_path)
    exec(compile(rewrite_raw, str(rewrite_path), 'exec', dont_inherit=True, optimize=0), rewrite.__dict__)
    base = load(candidate / extra / 'full35_standard_process_sources.py', ADAPTER,
                'joint_frozen_standard_population_reader')
    source_rows = {}
    for relative in base.TARGETS:
        raw = bind(candidate / relative)
        ledger = records['files'][relative]
        need(ledger['stages'] and sha(raw) == ledger['derived_sha256'],
             'complete nonempty actual constructor derivation chain')
        stage = ledger['stages'][-1]
        prior = inverse_stage(raw, stage)
        regenerated, proof = derive(prior, relative, rewrite, profile=profile,
            identity_path=candidate / extra / 'full35_standard_process_identity.py',
            policy_path=policy_path, policy_sha256=policy_sha)
        need(regenerated == raw and encoded(proof) == encoded(stage),
             'complete source and every field of the actual joint constructor proof recomputed')
        original = raw
        for item in reversed(ledger['stages']):
            original = inverse_stage(original, item)
        expected = inventory['original_files'][relative]
        old_path = Path(config['original_repository']) / relative
        need(ledger['original_sha256'] == expected and sha(original) == expected
             and original == bind(old_path, expected), 'the entire fixed original observer recovered')
        source_rows[relative] = dict(original_sha256=expected, actual_sha256=sha(raw),
            prior_sha256=sha(prior), complete_actual_stage=proof,
            complete_whole_file_inverse_exact=True)
    for path in source_paths():
        bind(path, config['helper_inputs'][path.relative_to(candidate).as_posix()])
    need(sha(bind(policy_path, policy_sha)) == policy_sha,
         'whole policy unchanged after all complete source reconstructions')
    return dict(schema='heptatorch.full35.joint-standard-complete-source-readback.v1',
        status='PASS_ALL_THREE_JOINT_STANDARD_SOURCE_INVERSES_ONLY',
        policy_sha256=policy_sha, policy=policy, sources=source_rows,
        original_population_reader_sha256=ADAPTER,
        original_numerical_and_Owner_methods_unchanged=True,
        numerical_qualification_transferred=False, native_executed=False, Torch_executed=False,
        new_same_source_gate_required=True, original35_qualified=False)
