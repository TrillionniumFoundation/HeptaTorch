#!/usr/bin/env python3
"""Execute all focused current-runtime suites and retain their original evidence.

This coordinator transports fixed observations and invokes independent native
readers and the fixed live Torch references for original35, base270, live32,
and the original Generator24 subset. Generator131 also builds and executes
separate current-object ABI and reordered-link probe images. It implements no
Tensor arithmetic, edits no old report, and grants no whole-project qualification
from these finite suites.
"""

import argparse
import hashlib
import io
import importlib.util
import json
import lzma
from pathlib import Path, PurePosixPath
import importlib.util as _successor_importlib
_successor_path = Path('/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/prepared-v1/candidate') / "tools/current_runtime/successor_admission/runtime.py"
_successor_spec = _successor_importlib.spec_from_file_location("canonical_current_admission", _successor_path)
current_admission = _successor_importlib.module_from_spec(_successor_spec)
_successor_spec.loader.exec_module(current_admission)
import stat
import sys
import tarfile
import time
import traceback


ROOT = Path('/home/qq/heptatorch-work/20261210-96be4b2d/original35-exact1247-three-source-domain-repair-v1/prepared-v1/candidate')
sys.path.insert(0, str(ROOT / "tests"))
import current_runtime_fixtures as fixed_fixtures
import current_runtime_generator_fixtures as generator_fixtures
import current_runtime_public_f64_logical192 as public_f64_logical192
import current_runtime_half_fixtures as half_fixtures
import current_runtime_f64_fixtures as f64_fixtures
from current_runtime_half_readback import qualify_half47, qualify_half12
from half_logical import reference as half_logical_reference
from half_logical.run import qualify as qualify_half_logical
from numeric_predicates.run import qualify as qualify_numeric_predicates
from signbit.run import qualify as qualify_signbit
from typed_index_select.run import qualify as qualify_typed_index_select
from indexed_f32.run import qualify as qualify_indexed_f32
from forward_nograd.run import qualify as qualify_forward_nograd
from join_forward.run import qualify as qualify_join_forward
from spatial_forward.run import qualify as qualify_spatial_forward
from bf16_copy.run import qualify as qualify_bf16_copy
from half_mul.run import qualify as qualify_half_mul, read_reference as read_half_mul_reference
from half_neg.run import qualify as qualify_half_neg, read_reference as read_half_neg_reference
from half_addsub.run import qualify as qualify_half_addsub, read_reference as read_half_addsub_reference
from wide_neg.run import qualify as qualify_wide_neg, read_reference as read_wide_neg_reference
from half_div.run import qualify as qualify_half_div, read_reference as read_half_div_reference
from public_f64_arithmetic.run import qualify as qualify_public_f64_arithmetic, read_reference as read_public_f64_arithmetic_reference
from same_f64_arithmetic.run import qualify as qualify_same_f64_arithmetic, read_reference as read_same_f64_arithmetic_reference
from typed_relu.run import qualify as qualify_typed_relu, read_reference as read_typed_relu_reference
from current_runtime_f64_readback import qualify_f64_48
from current_runtime_generator131 import qualify_generator131
from current_runtime_process import execute as execute_process
from current_runtime_admission import qualify_historical, qualify_f32, qualify_current35, qualify_current270
from current_runtime_live32 import qualify_live32
_asstrided_path = ROOT / "tests/current_runtime_asstrided/qualify.py"
_asstrided_spec = importlib.util.spec_from_file_location("current_runtime_asstrided_admission", _asstrided_path)
current_asstrided = importlib.util.module_from_spec(_asstrided_spec)
_asstrided_spec.loader.exec_module(current_asstrided)
qualify_asstrided16 = current_asstrided.qualify_asstrided16
_cat4_path = ROOT / "tests/current_runtime_cat4/qualify.py"
_cat4_spec = importlib.util.spec_from_file_location("current_runtime_cat4_admission", _cat4_path)
current_cat4 = importlib.util.module_from_spec(_cat4_spec)
_cat4_spec.loader.exec_module(current_cat4)
qualify_cat4 = current_cat4.qualify_cat4
_metadata10_path = ROOT / "tests/current_runtime_metadata10/qualify.py"
_metadata10_spec = importlib.util.spec_from_file_location("current_runtime_metadata10_admission", _metadata10_path)
current_metadata10 = importlib.util.module_from_spec(_metadata10_spec)
_metadata10_spec.loader.exec_module(current_metadata10)
qualify_metadata10 = current_metadata10.qualify_metadata10
_profile_path = ROOT / "tools/current_runtime/qualification.py"
_profile_spec = importlib.util.spec_from_file_location("current_runtime_build_admission", _profile_path)
current_profile = importlib.util.module_from_spec(_profile_spec)
_profile_spec.loader.exec_module(current_profile)
SOURCE, IMAGE = current_profile.SOURCE, current_profile.IMAGE
FUNCTIONS, UNITS = current_profile.FUNCTIONS, current_profile.UNITS
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
FUSION_RESOURCE_SHA = '4df494ba1d70cfb9c15899ab5818abc0f1bed9b2f1b3d471a77da7c10b60ca41'
BOOL_REFERENCE = "21dd75aeb86414818f7aa381f8b866d78b16f9bb3f5738e9a60d27ac3d15dd28"
BOOL_ARCHIVE = "353a8b2853773bc6678bb62fc9559d6f4244c571ba40c6b80f352b2649cd6edd"
SUM32_REFERENCE = "c14e4b18f657429ad5dac5498c3abcae303b6a7e7550db7d15a3c9179bdcd728"
INTEGRAL_REFERENCE = "6c9df4b579664c89c200b9d796367dd6d41f93f8260e8ff012f17d5041d2278b"
SHARED_ARCHIVE = "validation/current-runtime-references/complete.tar.xz"
SHARED_ARCHIVE_SHA = "3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea"
SHARED_MANIFEST_SHA = "666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e"
FORWARD_PROOFS = {'forward_nograd': {'Torch_executed_by_qualifier': False,
                    'actual_autograd_cases': 243,
                    'actual_environment_transition_verified': True,
                    'actual_mapped_torch_cpu_code_verified': True,
                    'actual_supervisor_intent_verified': True,
                    'additional_allocation_recoveries': 3,
                    'additional_failed_FE_transactions': 12,
                    'additional_protocol_controls': 37,
                    'additional_successful_FE_transactions': 3,
                    'all_actual_installed_inputs_unchanged': True,
                    'assertions': 48630,
                    'cases': 462,
                    'complete_ci_admission': True,
                    'complete_installed_raw_snapshot_verified': True,
                    'complete_official_wheel_archive_verified': True,
                    'frames': 12108,
                    'full_installation_provenance_verified': True,
                    'host_expected_values_computed': False,
                    'independent_official_wheel_member_anchor_verified': True,
                    'installed_wheel_bytes_verified': 751277549,
                    'installed_wheel_members_verified': 12567,
                    'mapping_snapshots': 30,
                    'native_executed_by_qualifier': False,
                    'native_resource_capacity_refusals': 2,
                    'native_sessions': 465,
                    'official_member_anchor_sha256': '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0',
                    'official_wheel_sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
                    'original_backward_functions_unchanged': True,
                    'original_eleven_checks_recomputed_from_raw_inputs': True,
                    'original_installation_checks': 11,
                    'original_installation_checks_passed': 11,
                    'original_reference_script_bytes_verified': True,
                    'original_requires_grad_dispatch_preserved': True,
                    'owner_snapshots': 3609,
                    'physical_replay': True,
                    'portable_reference_custody_replayed': True,
                    'production_oracle_qualified': True,
                    'raw_reference_entities': 15,
                    'torch_shared_libraries_verified': 12},
 'join_forward': {'Torch_executed_by_qualifier': False,
                  'actual_absent_gradients_checked': 194,
                  'actual_autograd_cases': 274,
                  'actual_environment_transition_verified': True,
                  'actual_mapped_torch_cpu_code_verified': True,
                  'actual_supervisor_intent_verified': True,
                  'additional_allocation_recoveries': 2,
                  'additional_failed_FE_transactions': 10,
                  'additional_protocol_controls': 58,
                  'additional_successful_FE_transactions': 2,
                  'all_actual_installed_inputs_unchanged': True,
                  'assertions': 53638,
                  'cases': 414,
                  'complete_ci_admission': True,
                  'complete_installed_raw_snapshot_verified': True,
                  'complete_official_wheel_archive_verified': True,
                  'frames': 14256,
                  'full_installation_provenance_verified': True,
                  'host_expected_values_computed': False,
                  'independent_official_wheel_member_anchor_verified': True,
                  'installed_wheel_bytes_verified': 751277549,
                  'installed_wheel_members_verified': 12567,
                  'mapping_snapshots': 24,
                  'native_executed_by_qualifier': False,
                  'native_rank_capacity_refusals': 2,
                  'native_sessions': 416,
                  'official_member_anchor_sha256': '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0',
                  'official_wheel_sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
                  'original_backward_functions_unchanged': True,
                  'original_eleven_checks_recomputed_from_raw_inputs': True,
                  'original_installation_checks': 11,
                  'original_installation_checks_passed': 11,
                  'original_reference_script_bytes_verified': True,
                  'original_requires_grad_dispatch_preserved': True,
                  'owner_snapshots': 4050,
                  'physical_replay': True,
                  'portable_reference_custody_replayed': True,
                  'production_oracle_qualified': True,
                  'raw_reference_entities': 15,
                  'torch_shared_libraries_verified': 12},
 'spatial_forward': {'Torch_executed_by_qualifier': False,
                     'actual_autograd_cases': 186,
                     'actual_environment_transition_verified': True,
                     'actual_gradient_tensors': 258,
                     'actual_mapped_torch_cpu_code_verified': True,
                     'actual_supervisor_intent_verified': True,
                     'additional_allocation_recoveries': 3,
                     'additional_failed_FE_transactions': 9,
                     'additional_protocol_controls': 28,
                     'additional_successful_FE_transactions': 3,
                     'all_actual_installed_inputs_unchanged': True,
                     'assertions': 62006,
                     'cases': 344,
                     'complete_ci_admission': True,
                     'complete_installed_raw_snapshot_verified': True,
                     'complete_official_wheel_archive_verified': True,
                     'frames': 11545,
                     'full_installation_provenance_verified': True,
                     'host_expected_values_computed': False,
                     'independent_official_wheel_member_anchor_verified': True,
                     'installed_wheel_bytes_verified': 751277549,
                     'installed_wheel_members_verified': 12567,
                     'mapping_snapshots': 24,
                     'native_executed_by_qualifier': False,
                     'native_sessions': 347,
                     'official_member_anchor_sha256': '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0',
                     'official_wheel_sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
                     'original_backward_functions_unchanged': True,
                     'original_eleven_checks_recomputed_from_raw_inputs': True,
                     'original_reference_script_bytes_verified': True,
                     'original_requires_grad_dispatch_preserved': True,
                     'owner_snapshots': 3477,
                     'physical_replay': True,
                     'portable_producer_path_roles': True,
                     'production_oracle_qualified': True,
                     'torch_shared_libraries_verified': 12}}

WHEEL_PROOF = {'official_wheel_sha256': '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3',
 'official_member_anchor_sha256': '0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0',
 'independent_official_wheel_member_anchor_verified': True,
 'complete_official_wheel_archive_verified': True,
 'installed_wheel_members_verified': 12567,
 'installed_wheel_bytes_verified': 751277549,
 'torch_shared_libraries_verified': 12,
 'actual_mapped_torch_cpu_code_verified': True,
 'all_actual_installed_inputs_unchanged': True,
 'complete_installed_raw_snapshot_verified': True}

GROUPS = ("bool27", "original76", "integral24", "sum_f32_17", "current35", "base270", "sum32", "live32", "logical147", "resource7", "asstrided16", "cat4", "metadata10", "generator131", "public_f64_logical192", "f64_48", "half47", "half_logical264", "half_transactions12", "numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward")
SUITE_TIMEOUT_SECONDS = {"bool27": 600, "original76": 900, "integral24": 900,
                         "sum_f32_17": 900, "current35": 1800, "base270": 1800, "sum32": 3600,
                         "live32": 1800, "logical147": 1200, "resource7": 1200, "asstrided16": 1200, "cat4": 600, "metadata10": 1200, "generator131": 600, "public_f64_logical192": 1200,
                         "f64_48": 1200, "half47": 1200, "half_logical264": 1200, "half_transactions12": 600,
                         "numeric_predicates": 1200, "bf16_copy": 1200, "half_mul": 1200, "half_neg": 1200, "half_addsub": 1800, "wide_neg": 1200, "half_div": 1800, "public_f64_arithmetic": 3600, "same_f64_arithmetic": 3600, "typed_relu": 1200, "signbit": 1200, "typed_index_select": 1800, "indexed_f32": 1800, "forward_nograd": 1800, "join_forward": 1800, "spatial_forward": 1800}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        require(not path.is_symlink(), "symlinked input: " + str(path))
        before = path.stat()
        require(stat.S_ISREG(before.st_mode), "nonregular input: " + str(path))
        raw = path.read_bytes()
        after = path.stat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        require(fields(before) == fields(after), "input changed while reading: " + str(path))
        row = {"bytes": len(raw), "sha256": sha(raw), "mode": stat.S_IMODE(after.st_mode)}
        require(expected is None or row["sha256"] == expected, "input SHA mismatch: " + str(path))
        require(str(path) not in self.records or self.records[str(path)] == row,
                "bound input changed: " + str(path))
        self.records[str(path)] = row
        return raw

    def recheck(self):
        errors = []
        for path, row in list(self.records.items()):
            try:
                self.bind(path, row["sha256"])
            except BaseException as error:
                errors.append({"path": path, "error": repr(error)})
        return errors


def build_binding(directory, inputs):
    current_profile.admit_build(directory, inputs.bind)
    return sha(inputs.bind(directory / "build.json"))


def cat_source_binding(directory, inputs):
    """Admit exact800 and three reviewed cat bodies; transfer no old result."""
    outer_path = ROOT / 'tools/current_runtime/fusion_source_transition.py'
    inputs.bind(outer_path, 'f6367a2fba18703e9d807f250e18d503c717969454369754166ee510640c7a40')
    outer_spec = importlib.util.spec_from_file_location('current_runtime778_source_transition', outer_path)
    outer = importlib.util.module_from_spec(outer_spec)
    outer_spec.loader.exec_module(outer)
    canonical, actual_current_inverse = current_admission.restore_canonical(inputs.bind(directory / 'runtime.hepta', SOURCE), inputs.bind)
    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)
    path = ROOT / 'tools/current_runtime/cat_source_transition.py'
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location('current_runtime_cat_source_transition', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    restored, proof = module.restore_source(historical700, inputs.bind)
    require(module.SOURCE == outer.PARENT_SOURCE == sha(historical700)
            and FUNCTIONS == 1247 and UNITS == 25 and sha(restored) == module.PARENT_SOURCE,
            'actual800 profile, exact historical700 and exact pre-cat source')
    return dict(schema='heptatorch.current800-cat.complete-source-inverse.v1',
        source_sha256=SOURCE, parent_source_sha256=module.PARENT_SOURCE,
        functions=1247, historical_functions=700, actual_current_source_inverse=actual_current_inverse, outer_source_inverse=outer_proof,
        cat_transition=proof, runtime_qualification_transferred=False)


def public_f64_arithmetic_observer_binding(inputs):
    """Bind the complete original negation observer behind its preparation interface."""
    path = ROOT / 'tools/current_runtime/public_f64_arithmetic_observer_transition.py'
    inputs.bind(path, 'aeeccf1923a5a964bbffac35c8d2bc68b0d6feeb20f73529aaf34498310b559e')
    spec = importlib.util.spec_from_file_location('current_public_f64_arithmetic_observer_inverse', path)
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    _, proof = observer.restore_negation_helper(
        inputs.bind(ROOT / 'tests/current_runtime_f64_neg_successor.py'), inputs.bind)
    return proof


def same_f64_arithmetic_observer_binding(inputs):
    """Recover the complete mixed773 observer while retaining every original comparison."""
    path = ROOT / 'tools/current_runtime/same_f64_arithmetic_observer_transition.py'
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location('current_same_f64_arithmetic_observer_inverse', path)
    observer = importlib.util.module_from_spec(spec); spec.loader.exec_module(observer)
    original, proof = observer.restore_observers(current_admission.historical_bind(inputs.bind))
    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)
    require(set(original) == set(observer.PATHS)
            and proof['original_mixed_reference_cases'] == 2541
            and proof['original_mixed_numerical_error_lifetime_and_allocation_predicates_retained'] is True
            and proof['original_fixed_Torch_arithmetic_observation_code_unchanged'] is True
            and proof['whole_observer_inverse_exact'] is True
            and proof['whole_observer_forward_round_trip_exact'] is True,
            'all2541 original mixed arithmetic comparisons remain mandatory on the new image')
    return proof


def half_mul_observer_binding(inputs):
    """Restore every original312 observer byte before explicit add/sub and division successors."""
    path = ROOT / 'tools/current_runtime/half_addsub_observer_transition.py'
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location('current_half_addsub_observer_inverse', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    original, proof = module.restore_mul_runner(current_admission.historical_bind(inputs.bind)(ROOT / module.PATH), current_admission.historical_bind(inputs.bind))
    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)
    require(sha(original) == module.PARENT
            and proof['whole_source_inverse_exact'] is True
            and proof['every_original_multiplication_numerical_predicate_retained'] is True,
            'exact original312 multiplication observer and unchanged371 negation inputs')
    return proof


def typed_relu_observer_binding(inputs):
    """Recover both complete old negation observers before four ReLU successors."""
    path = ROOT / 'tools/current_runtime/typed_relu_observer_transition.py'
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location('current_typed_relu_observer_inverse', path)
    observer = importlib.util.module_from_spec(spec); spec.loader.exec_module(observer)
    parents, proof = observer.restore_observers(current_admission.historical_bind(inputs.bind))
    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)
    require(set(parents) == {'tests/half_neg/run.py', 'tests/wide_neg/run.py'},
            'both complete original negation observers remain byte constrained')
    return proof


def half_addsub_observer_binding(inputs):
    """Recover all original1004 observer bytes before the exact FE and division successors."""
    path = ROOT / 'tools/current_runtime/half_addsub_fe_observer_transition.py'
    inputs.bind(path)
    spec = importlib.util.spec_from_file_location('current_half_addsub_FE_observer_inverse', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    parents, proof = module.restore_observers(current_admission.historical_bind(inputs.bind))
    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)
    require(set(parents) == set(module.PATHS)
            and proof['whole_source_inverse_exact'] is True
            and proof['all1004_original_numerical_error_resource_and_lifetime_predicates_retained'] is True,
            'all original1004 numerical and resource predicates precede the two explicit FE successors')
    return proof

def public_f64_view_binding(directory, build, build_sha, inputs):
    """Reapply the full same-build view reader before any old gate uses its reference."""
    import types
    from f64_view.legacy_binding import StrictInputs
    directory=Path(directory).resolve(strict=True)
    path=ROOT/'tests/f64_view/run.py'
    raw=inputs.bind(path)
    runner=types.ModuleType('coordinator_current_public_f64_view')
    runner.__file__=str(path)
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),runner.__dict__)
    report_raw=inputs.bind(directory/'report.json')
    report=json.loads(report_raw)
    proof=runner.qualify(report,ROOT,build,build_sha,directory,StrictInputs(inputs))
    saved_raw=inputs.bind(directory/'physical-qualification.json')
    require(proof==json.loads(saved_raw) and proof['status']=='PASS_PHYSICAL_F64_VIEW'
        and proof['source_sha256']==SOURCE and proof['native_sha256']==IMAGE
        and proof['actual_build_sha256']==build_sha and proof['cases']==1124
        and proof['native_sessions']==1175 and proof['original_cases']==188
        and proof['strict_reference_qualified'] is True
        and proof['original_eleven_provenance_checks_recomputed'] is True,
        'all old view successors require this same complete native build and strict original reference')
    binding=dict(root=directory/'reference',execution=directory/'reference-execution',
        build=build,build_sha=build_sha)
    evidence=dict(status=proof['status'],original_case_denominator=188,new_gate_case_denominator=1124,
        original35_case_denominator=16365,same_build_and_strict_reference_required=True,
        source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=build_sha,
        native_report=dict(path=str(directory/'report.json'),bytes=len(report_raw),sha256=sha(report_raw)),
        physical_qualification=dict(path=str(directory/'physical-qualification.json'),bytes=len(saved_raw),sha256=sha(saved_raw)),
        full_physical_proof=proof)
    return binding,evidence


class Fixtures:
    def __init__(self, output, inputs, torch_python):
        self.output, self.inputs = output, inputs
        self.torch_python = Path(torch_python).absolute()
        self.cache = {}

    def bool27(self):
        if "bool27" in self.cache:
            return self.cache["bool27"]
        original = ROOT / "validation/sum-bool27-reference"
        archive = self.inputs.bind(original / "report.json.xz", BOOL_ARCHIVE)
        raw = lzma.decompress(archive)
        require(len(archive) == 16332 and len(raw) == 3549617 and sha(raw) == BOOL_REFERENCE,
                "original Bool reference bytes changed")
        metadata = {}
        for name, pin in (
            ("manifest.json", "243b78143a0e008355ee3e31c77ac3713765e0b51af6463cef665c5b79ba90ba"),
            ("execution.json", "40ec5a8f5762e7aa5d2164e5eba5c41d09f6197e55fecceead78e20476ee36df"),
        ):
            metadata[name] = self.inputs.bind(original / name, pin)
        manifest = json.loads(metadata["manifest.json"])
        require(manifest["status"] == "OBSERVED" and manifest["original_torch_cases"] == 27
                and manifest["native_qualification"] is False, "Bool reference must remain an observation")
        require(manifest["source_report"]["sha256"] == BOOL_REFERENCE
                and manifest["source_report"]["bytes"] == len(raw)
                and manifest["source_report"]["mode"] == 0o600, "Bool source report identity changed")
        require(manifest["producer"]["exit_code"] == 0
                and manifest["producer"]["complete_stdout_and_stderr_EOF"] is True,
                "Bool reference execution was incomplete")
        output = self.output / "references/bool27"
        output.mkdir(parents=True, exist_ok=False)
        report = output / "report.json"
        report.write_bytes(raw); report.chmod(0o600)
        (output / "report.json.xz").write_bytes(archive)
        for name, payload in metadata.items():
            (output / name).write_bytes(payload)
        self.inputs.bind(report, BOOL_REFERENCE)
        self.cache["bool27"] = report
        return report

    def shared(self):
        if "shared" in self.cache:
            return self.cache["shared"]
        archive = ROOT / SHARED_ARCHIVE
        raw = self.inputs.bind(archive, SHARED_ARCHIVE_SHA)
        manifest_raw = self.inputs.bind(archive.with_name("manifest.json"), SHARED_MANIFEST_SHA)
        manifest = json.loads(manifest_raw)
        require(manifest["schema"] == "heptatorch.current-runtime.fixed-references.v1"
                and manifest["archive"] == {"path": archive.name, "bytes": len(raw), "sha256": sha(raw)}
                and len(raw) == 536900, "fixed reference archive identity changed")
        require(manifest["file_count"] == len(manifest["files"]) == 113
                and manifest["payload_bytes"] == 47548385, "fixed reference archive denominator changed")
        output = self.output / "references/original-sum-inputs"
        output.mkdir(parents=True, exist_ok=False)
        seen, rows, directories = set(), [], []
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as packet:
            for member in packet:
                name = PurePosixPath(member.name)
                require(not name.is_absolute() and ".." not in name.parts and "\\" not in member.name
                        and str(name) == member.name and name.parts, "unsafe fixture archive path")
                require(member.name not in seen, "duplicate fixture archive member")
                require(member.isdir() or member.isfile(), "fixture archive contains a link or special file")
                seen.add(member.name)
                path = output.joinpath(*name.parts)
                if member.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                    directories.append((path, member.mode))
                    continue
                payload = packet.extractfile(member).read()
                require(len(payload) == member.size, "incomplete fixture archive member")
                require(member.name in manifest["files"], "unexpected fixture archive member")
                pin = manifest["files"][member.name]
                require(len(payload) == pin["bytes"] and sha(payload) == pin["sha256"]
                        and member.mode == pin["mode"], "original fixture bytes or mode changed")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(payload)
                path.chmod(member.mode)
                self.inputs.bind(path, sha(payload))
                rows.append({"path": member.name, "bytes": len(payload), "mode": member.mode,
                             "sha256": sha(payload)})
        for path, mode in reversed(directories):
            path.chmod(mode)
        require({row["path"] for row in rows} == set(manifest["files"])
                and sum(row["bytes"] for row in rows) == manifest["payload_bytes"],
                "not every original fixture member was restored")
        dump(self.output / "references/original-sum-inputs.json",
             {"archive": SHARED_ARCHIVE, "sha256": SHARED_ARCHIVE_SHA,
              "manifest_sha256": SHARED_MANIFEST_SHA, "files": rows})
        self.cache["shared"] = output
        return output


    def baseline(self):
        if "baseline" not in self.cache:
            self.cache["baseline"] = fixed_fixtures.restore_baseline(
                ROOT, self.output / "references/frozen700", self.inputs)
        return self.cache["baseline"]

    def legacy(self):
        if "legacy_proof" not in self.cache:
            self.cache["legacy_proof"] = fixed_fixtures.verify_legacy_sources(ROOT, self.baseline(), self.inputs)
        return self.cache["legacy_proof"]

    def reference76(self):
        if "reference76" not in self.cache:
            self.cache["reference76"] = fixed_fixtures.restore_original76(
                ROOT, self.output / "references/original76", self.inputs)
        return self.cache["reference76"]

    def f32_reference(self):
        if "f32_reference" not in self.cache:
            root = fixed_fixtures.restore_f32_reference(ROOT, self.output / "references/f32_17", self.inputs)
            self.cache["f32_reference"] = root / "actual/report.json"
        return self.cache["f32_reference"]

    def f32_reader(self):
        if "f32_reader" not in self.cache:
            self.cache["f32_reader"] = fixed_fixtures.prepare_f32_reader(
                ROOT, self.output / "f32-reader", self.baseline(), self.inputs)
        return self.cache["f32_reader"]


    def generator(self):
        if "generator" not in self.cache:
            self.cache["generator"] = {
                "original26": generator_fixtures.restore_original26(
                    ROOT, self.output / "references/generator-original26", self.inputs),
                "candidate": generator_fixtures.restore_candidate(
                    ROOT, self.output / "references/generator-candidate", self.inputs),
                "package": generator_fixtures.restore_qualifier(
                    ROOT, self.output / "generator131-source", self.inputs),
            }
        return self.cache["generator"]


    def public_f64_view(self):
        require('public_f64_view' in self.cache,'same-run public view gate must be fully read before use')
        return self.cache['public_f64_view']

    def public_f64_logical192(self):
        if "public_f64_logical192" not in self.cache:
            self.cache["public_f64_logical192"] = public_f64_logical192.restore_reference(
                ROOT, self.output / "references/public-f64-logical192", self.inputs)
        return self.cache["public_f64_logical192"]


    def half_source(self):
        if "half_source" not in self.cache:
            self.cache["half_source"] = half_fixtures.restore_source(
                ROOT, self.output / "half47-source", self.inputs)
        return self.cache["half_source"]

    def half47(self):
        if "half47" not in self.cache:
            self.cache["half47"] = half_fixtures.restore_reference(
                ROOT, self.output / "references/half47", self.half_source(), self.inputs)
        return self.cache["half47"]

    def f64_48(self):
        if "f64_48" not in self.cache:
            source = f64_fixtures.restore_source(ROOT, self.output / "f64-48-source", self.inputs)
            self.cache["f64_48"] = f64_fixtures.restore_reference(
                ROOT, self.output / "references/f64-48", source, self.inputs)
        return self.cache["f64_48"]

    def half_logical(self):
        if "half_logical" not in self.cache:
            self.cache["half_logical"] = half_logical_reference.restore(
                ROOT, self.output / "references/half-logical264", self.inputs.bind)
        return self.cache["half_logical"]

    def half_mul(self):
        """Produce one fresh Torch observation shared by the exact22 transition and312 suite."""
        if "half_mul" not in self.cache:
            reference = self.output / "references/half-mul312"
            execution = self.output / "references/half-mul312-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_mul/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_mul_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared multiplication reference used the selected physical Torch interpreter")
            self.cache["half_mul"] = {"root": reference, "execution": execution}
        return self.cache["half_mul"]

    def half_neg(self):
        """Produce one fresh Torch observation shared by the exact2 transition and371 suite."""
        if "half_neg" not in self.cache:
            reference = self.output / "references/half-neg371"
            execution = self.output / "references/half-neg371-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_neg/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_neg_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared negation reference used the selected physical Torch interpreter")
            self.cache["half_neg"] = {"root": reference, "execution": execution}
        return self.cache["half_neg"]

    def wide_neg(self):
        """Produce one fresh Torch observation shared by the exact F64 transition and405 suite."""
        if "wide_neg" not in self.cache:
            reference = self.output / "references/wide-neg405"
            execution = self.output / "references/wide-neg405-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/wide_neg/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_wide_neg_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared I64/F64 negation reference used the selected physical Torch interpreter")
            self.cache["wide_neg"] = {"root": reference, "execution": execution}
        return self.cache["wide_neg"]

    def half_addsub(self):
        """Share one real1006-case Torch process across the original42, old312 and new1006 gates."""
        if "half_addsub" not in self.cache:
            reference = self.output / "references/half-addsub1006"
            execution = self.output / "references/half-addsub1006-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_addsub/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_addsub_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared addition/subtraction reference used the selected physical Torch interpreter")
            self.cache["half_addsub"] = {"root": reference, "execution": execution}
        return self.cache["half_addsub"]

    def half_div(self):
        """Share one actual1196-case Torch reference across original22, old312/1006 and new1196 gates."""
        if "half_div" not in self.cache:
            reference = self.output / "references/half-div1196"
            execution = self.output / "references/half-div1196-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_div/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_div_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared true-division reference used the selected physical Torch interpreter")
            self.cache["half_div"] = {"root": reference, "execution": execution}
        return self.cache["half_div"]


    def public_f64_arithmetic(self):
        """Share one actual2541-case Torch reference across original23 successors and the new gate."""
        if "public_f64_arithmetic" not in self.cache:
            reference = self.output / "references/public-f64-arithmetic2541"
            execution = self.output / "references/public-f64-arithmetic2541-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/public_f64_arithmetic/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 600, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_public_f64_arithmetic_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared mixed public F64 reference used the selected physical Torch interpreter")
            self.cache["public_f64_arithmetic"] = {"root": reference, "execution": execution}
        return self.cache["public_f64_arithmetic"]


    def same_f64_arithmetic(self):
        """Observe every original3288 and appended1800 case with the fixed live Torch wheel."""
        if "same_f64_arithmetic" not in self.cache:
            reference = self.output / "references/same-f64-arithmetic5088"
            execution = self.output / "references/same-f64-arithmetic5088-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/same_f64_arithmetic/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 600, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_same_f64_arithmetic_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "same public F64 reference used the selected physical Torch interpreter")
            self.cache["same_f64_arithmetic"] = {"root": reference, "execution": execution}
        return self.cache["same_f64_arithmetic"]


    def typed_relu(self):
        """Share one actual776 reference across four old requests and the new group."""
        if "typed_relu" not in self.cache:
            reference = self.output / "references/typed-relu776"
            execution = self.output / "references/typed-relu776-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/typed_relu/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_typed_relu_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "shared ReLU reference used the selected physical Torch interpreter")
            self.cache["typed_relu"] = {"root": reference, "execution": execution}
        return self.cache["typed_relu"]


def runner_command(name, build, build_sha, output, fixtures, inputs, torch_python):
    common = ["--build-directory", str(build), "--expected-build-sha256", build_sha]
    python = sys.executable
    flags = ["-I", "-S", "-B"]
    if name in ("bool27", "integral24"):
        script = ROOT / "tests/current_runtime_historical/run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        args = common + ["--suite", name, "--repository", str(ROOT),
            "--bool-reference", str(fixtures.bool27()),
            "--references-directory", str(fixtures.shared()),
            "--owner-directory", str(fixtures.f32_reader())]
    elif name == "original76":
        fixtures.legacy()
        script = ROOT / "tests/current_runtime_legacy/run.py"
        args = common + ["--references", str(fixtures.reference76())]
    elif name == "sum32":
        fixtures.legacy()
        script = ROOT / "tests/current_runtime_legacy/sum32.py"
        source = fixtures.shared()
        args = common + ["--original-source", str(source / "original32-source"),
            "--parent-source", str(source / "parent-native32-source"),
            "--reference-source", str(source / "reference32-source"),
            "--reference", str(source / "reference32/actual.json")]
    elif name == "sum_f32_17":
        script = ROOT / "tests/sum_f32_review/fusion.py"
        reader = fixtures.f32_reader()
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        flags = ["-E", "-S", "-B"]
        args = ["--repository", str(ROOT), "--binary", str(build / "heptatorch"),
            "--source", str(build / "runtime.hepta"), "--build-report", str(build / "build.json"),
            "--reference", str(fixtures.f32_reference()), "--expected-source-sha256", SOURCE,
            "--expected-native-sha256", IMAGE, "--expected-build-sha256", build_sha,
            "--expected-reference-sha256", "c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0",
            "--reader-directory", str(reader)]
    elif name == "current35":
        script = ROOT / "tests/current_runtime35.py"
        args = common + ["--torch-python", str(torch_python)]
    elif name == "base270":
        script = ROOT / "tests/current_runtime270.py"
        inputs.bind(torch_python.resolve())
        python, flags = str(torch_python), ["-B"]
        args = common
    elif name == "live32":
        script = ROOT / "tests/current_runtime_live32.py"
        args = common + ["--torch-python", str(torch_python)]
    elif name == "logical147":
        script = ROOT / "tests/logical_reductions/qualify.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        args = ["--build-directory", str(build)]
    elif name == "resource7":
        script = ROOT / "tests/current_runtime_resources/qualify.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "asstrided16":
        script = ROOT / "tests/current_runtime_asstrided/qualify.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "cat4":
        script = ROOT / "tests/current_runtime_cat4/run.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "metadata10":
        script = ROOT / "tests/current_runtime_metadata10/worker.py"
        for path in sorted(script.parent.rglob("*")):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "generator131":
        sources = fixtures.generator()
        script = sources["package"] / "run.py"
        tool_build, stack_build = fixtures.cache["generator_tool_paths"]
        inputs.bind(torch_python.resolve())
        python, flags = str(torch_python), ["-B"]
        tool_sha = sha(inputs.bind(tool_build / "build.json"))
        args = common + ["--repository", str(ROOT), "--candidate", str(sources["candidate"]),
            "--original-package-root", str(sources["original26"]),
            "--tool-build", str(tool_build), "--stack-build", str(stack_build),
            "--expected-native-sha256", IMAGE, "--expected-tool-build-sha256", tool_sha,
            "--group", "all"]
    elif name == "public_f64_logical192":
        source = fixtures.public_f64_logical192()
        script = ROOT / "tests/public_f64_logical/qualify736.py"
        for filename, expected in {**public_f64_logical192.READER_FILES, **public_f64_logical192.WRAPPER_FILES}.items():
            current_admission.historical_bind(inputs.bind)(script.parent / filename, expected)
        args = public_f64_logical192.reader_cli(ROOT, build, build_sha, source, fixtures.public_f64_view())
    elif name == "f64_48":
        source = fixtures.f64_48()
        script = ROOT / "tests/current_runtime_f64_fixtures.py"
        args = f64_fixtures.reader_cli(ROOT, build, build_sha, source, fixtures.wide_neg(),
                                       fixtures.public_f64_arithmetic(), fixtures.public_f64_view())
    elif name == "half47":
        source = fixtures.half47()
        script = ROOT / "tests/current_runtime_half_fixtures.py"
        args = half_fixtures.reader_cli(ROOT, build, build_sha, source, fixtures.half_mul(),
                                       fixtures.half_neg(), fixtures.half_addsub(), fixtures.half_div())
    elif name in ("half_logical264", "half_transactions12"):
        script = ROOT / "tests/half_logical/run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        source = fixtures.half_logical()
        args = common + ["--group", name, "--reference-directory", str(source["root"])]
    elif name in ("numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward"):
        script = ROOT / "tests" / name / "run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        inputs.bind(torch_python.resolve())
        args = common + ["--torch-python", str(torch_python.absolute())]
        if name in ("half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu"):
            reference = getattr(fixtures, name)()
            args += ["--reference-directory", str(reference["root"]),
                     "--reference-execution", str(reference["execution"])]
        if name == "half_mul":
            addition = fixtures.half_addsub()
            args += ["--addsub-reference-directory", str(addition["root"]),
                     "--addsub-reference-execution", str(addition["execution"])]
        if name in ("half_mul", "half_addsub"):
            division = fixtures.half_div()
            args += ["--half-div-reference-directory", str(division["root"]),
                     "--half-div-reference-execution", str(division["execution"]) ]
        if name in ("half_neg", "wide_neg"):
            rectification = fixtures.typed_relu()
            args += ["--typed-relu-reference-directory", str(rectification["root"]),
                     "--typed-relu-reference-execution", str(rectification["execution"])]
    else:
        raise ValueError("unknown mandatory suite")
    inputs.bind(script)
    # Bind the selected entity before execution while retaining argv[0],
    # including the original Torch virtual-environment invocation path.
    inputs.bind(Path(python).resolve(strict=True))
    return [python, *flags, str(script), *args, "--output", str(output)]





def qualify_legacy(report, build_sha):
    require(report["schema"] == "heptatorch.current-runtime.original76.v1" and report["status"] == "PASS",
            "original76 native report did not pass")
    require(report["expected_cases"] == report["cases"] == report["passed_cases"] == 76
            and report["failed_cases"] == 0, "all 76 original cases must pass")
    require(report["native_executed"] is True and report["all_inputs_unchanged"] is True
            and report["actual_build_sha256"] == build_sha, "original76 execution or build binding incomplete")
    suites = report["native_suites"]
    require([(r["name"], r["expected_cases"]) for r in suites] ==
            [("view26", 26), ("scalar32", 32), ("view14", 14), ("input4", 4)],
            "original suite order or count changed")
    require(all(r["status"] == "PASS" and r["qualified"] is True and r["exit_code"] == 0
            and r["stdout_EOF"] is True and r["stderr_EOF"] is True
            and r["cases"] == r["passed_cases"] == r["expected_cases"] for r in suites),
            "all original suites must finish with complete streams")
    require(report["old_pass_transferred"] is False and report["whole_pytorch_rewrite_complete"] is False,
            "old qualification must not transfer to this image or project")
    return {"cases": 76, "frames": report["frames"], "assertions": report["assertions"]}


def qualify_sum32(report, build_sha):
    require(report["schema"] == "heptatorch.current-runtime.original-sum32-comparison.v1"
            and report["status"] == "PASS", "original Sum32 native report did not pass")
    require(report["case_count"] == report["passed"] == len(report["cases"]) == 32
            and report["failed"] == report["blocked"] == 0, "all original Sum32 cases must pass")
    require(report["event_count"] == report["completed_reference_events"] == 626
            and [r["index"] for r in report["cases"]] == list(range(32))
            and all(r["status"] == "PASS" for r in report["cases"]), "all original Sum32 events are required")
    require(report["native_executed"] is True and report["Torch_executed"] is False
            and report["compiler_executed"] is False and report["all_inputs_unchanged"] is True
            and report["input_recheck_errors"] == [] and report["all_native_EOF"] is True,
            "Sum32 execution or input custody incomplete")
    require(report["actual_build_sha256"] == build_sha and report["reference_sha256"] == SUM32_REFERENCE,
            "Sum32 actual build or fixed reference binding changed")
    transports = report["transports"]
    require(len(transports) == 32 and all(t["exit_code"] == 0 and t["stdout_eof"] is True
            and t["stderr_eof"] is True and t["stderr_bytes"] == t["extra_stdout_bytes"] == 0
            and t["forced_cleanup"] is False and t["cleanup_errors"] == []
            and t["executable_sha256"] == IMAGE for t in transports), "all 32 Sum32 native EOFs are required")
    require(report["old_PASS_transferred"] is False and report["schema_closure"] is False
            and report["full_project_status"] == "HOLD", "finite Sum32 qualification must preserve project status")
    return {"cases": 32, "events": 626, "frames": report["frames"], "assertions": report["assertions"]}


def qualify_logical(report, build_sha, directory, inputs):
    require(report['schema'] == 'heptatorch.logical-reductions.qualification.v1'
            and report['status'] == 'PASS' and report['actual_build_sha256'] == build_sha
            and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE,
            'logical reductions must qualify the same complete current build')
    require(report['cases'] == 147 and report['packet_controls'] == 18
            and report['allocation_controls'] == 2 and report['native_children'] == 150
            and report['native_executed'] is True and report['torch_executed'] is False
            and report['all_native_EOF'] is True and report['all_inputs_unchanged'] is True,
            'all logical cases, packet controls, real allocation failures and children are required')
    runner = report['runner']
    require(runner['started'] is True and runner['exit_code'] == 0
            and runner['stdout_EOF'] is True and runner['stderr_EOF'] is True
            and runner['stderr_bytes'] == 0 and not runner.get('timed_out')
            and not runner.get('forced_cleanup'), 'complete actual logical runner process')
    raw = inputs.bind(directory / 'native/report.json', report['native_report_sha256'])
    native = json.loads(raw)
    require(native['status'] == 'PASS' and native['cases'] == native['expected_cases'] == 147
            and len(native['rows']) == 147 and all(row['status'] == 'PASS' for row in native['rows'])
            and native['native_sha256'] == IMAGE and native['source_sha256'] == SOURCE,
            'all actual native logical comparisons')
    reference = inputs.bind(directory / 'reference.json', report['reference_sha256'])
    require(json.loads(reference)['status'] == 'OBSERVED' and report['full_pytorch_rewrite_complete'] is False
            and report['schema_closure'] is False, 'independent logical reference and finite scope')
    return dict(cases=147, frames=report['frames'], assertions=report['total_checks'],
                native_sessions=150, packet_controls=18, allocation_controls=2)


def qualify_resource7(report, build_sha, directory, inputs):
    expected = {
        'r4': ['entry_guards_and_relative_tokens', 'saved_scalar_and_temporary_lifetime',
               'result_allocation_oom_recovery'],
        'backward': ['backward_private_preserve_allocation_oom_recovery'],
        'r3': ['tail_release_reuse', 'preserve_capacity_oom_recovery', 'tail_then_saved_error_prefix'],
    }
    require(report['schema'] == 'heptatorch.current800.resource7.v1'
            and report['status'] == 'PASS_CURRENT_RESOURCE7'
            and report['actual_build_sha256'] == build_sha
            and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
            and report['functions'] == FUNCTIONS and report['units'] == UNITS,
            'resource7 must qualify the same complete actual cold build')
    require(report['selected_suites'] == list(expected) and report['required_cases'] == expected
            and report['required_case_count'] == report['cases'] == 7
            and report['prepare_only'] is False and report['failures'] == []
            and report['native_executed'] is True and report['all_inputs_unchanged'] is True
            and report['Torch_executed'] is False and report['compiler_executed'] is False,
            'all seven original resource recipes must actually execute')
    require(report['old_pass_transferred'] is False and report['schema_closure'] is False
            and report['full_pytorch_rewrite_complete'] is False,
            'finite resource controls do not close a whole schema or project')
    require([row['suite'] for row in report['suites']] == list(expected), 'all three resource readers')
    helper_path = ROOT / 'tools/current_runtime/fusion_resource_transition.py'
    inputs.bind(helper_path, FUSION_RESOURCE_SHA)
    helper_spec = importlib.util.spec_from_file_location('qualified800_resource_source_paths', helper_path)
    helper = importlib.util.module_from_spec(helper_spec)
    helper_spec.loader.exec_module(helper)
    canonical, actual_current_inverse = current_admission.canonical_source(inputs.bind)
    historical_source_paths = helper.prove(canonical, inputs.bind)
    expected_source_paths = current_admission.resource_original_domain(inputs.bind)
    require(expected_source_paths['canonical800_source_paths'] == historical_source_paths
            and actual_current_inverse == report['actual_current_source_inverse'],
            'actual successor resource paths and complete canonical800 inverse agree with the executed report')
    frames = checks = children = restored_limits = 0
    for row in report['suites']:
        name = row['suite']
        folder = directory / name
        runner = row['process']
        require(row['status'] == 'PASS' and row['case_names'] == expected[name]
                and runner['started'] is True and runner['exit_code'] == 0
                and runner['stdout_EOF'] is True and runner['stderr_EOF'] is True
                and runner['stderr_bytes'] == 0 and not runner.get('timed_out')
                and not runner.get('forced_cleanup') and not runner.get('execution_error')
                and not runner.get('error') and not runner.get('cleanup_errors')
                and not runner.get('running_descendants_after_cleanup'), 'complete actual resource worker')
        for stream in ('stdout', 'stderr'):
            raw = inputs.bind(folder / ('runner.' + stream), runner[stream + '_sha256'])
            require(len(raw) == runner[stream + '_bytes'], 'complete original resource worker stream')
        actual = json.loads(inputs.bind(folder / 'actual/report.json', row['report_sha256']))
        proof = json.loads(inputs.bind(folder / 'adaptation/source-bindings.json'))
        require(proof['fusion_source_path_proof'] == expected_source_paths,
                'outer independent actual800 resource path proof differs')
        require(actual['status'] == 'PASS' and actual['native_executed'] is True
                and actual['source_sha256'] == SOURCE and actual['native_sha256'] == IMAGE
                and actual['all_inputs_unchanged'] is True
                and actual['case_count'] == actual['passed'] == row['cases'] == len(expected[name])
                and [case['name'] for case in actual['cases']] == expected[name], 'all original resource cases')
        require(proof['actual_build_sha256'] == build_sha and proof['source_sha256'] == SOURCE
                and proof['native_sha256'] == IMAGE and proof['functions'] == FUNCTIONS
                and proof['units'] == UNITS and proof['all_original_inputs_unchanged'] is True
                and proof['whole_file_inverse_exact'] is True and proof['original_pass_transferred'] is False
                and proof['numeric_expectations_modified'] is False
                and proof['resource_thresholds_modified'] is False
                and proof['owner_equations_modified'] is False, 'exact resource source and allocation obligations')
        transports = row['native_transports']
        require([item['case'] for item in transports] == expected[name], 'one native child per original recipe')
        for case, transport in zip(actual['cases'], transports):
            # The fixed original OwnerSession.finish requires waitpid exit 0,
            # then reads both output and error streams and asserts literal EOF.
            # Only after these checks does the original case set EOF_exit_code.
            require(case['status'] == 'PASS' and case['EOF_exit_code'] == transport['exit_code'] == 0,
                    'original native finish and both EOF checks must succeed')
            child = folder / 'actual' / case['name'] / 'transport'
            ledger = json.loads(inputs.bind(child / 'transport.json'))
            require(ledger['executable_sha256'] == IMAGE and ledger['exit_code'] == 0
                    and ledger['responses_before_stdin_eof'] is True
                    and ledger['frames'] == len(ledger['rows']) == case['frames_before_EOF'] == transport['frames'],
                    'actual native resource frame ledger')
            inputs.bind(child / 'requests.frames.bin', transport['requests_sha256'])
            inputs.bind(child / 'responses.frames.bin', transport['responses_sha256'])
            if 'oom' in case['name']:
                require(case['original_limit_restored'] is True, 'actual process allocation limit restored')
                restored_limits += 1
            children += 1
        require(row['frames'] == actual['frames_before_EOF'] and row['checks'] == actual['checks'],
                'original resource reader totals')
        frames += row['frames']
        checks += row['checks']
    require(children == 7 and restored_limits == 3 and report['frames'] == frames and report['checks'] == checks,
            'complete resource comparisons and all three actual limit recoveries')
    return dict(cases=7, frames=frames, assertions=checks, native_sessions=7,
                worker_sessions=3, allocation_controls=3)





def execute(command, directory, timeout_seconds):
    return execute_process(command, directory, timeout_seconds, cwd=ROOT)


def observer_intent(command, execution, inputs):
    interpreter = Path(command[0]).resolve(strict=True)
    inputs.bind(interpreter)
    value = dict(argv=command, observer_python=dict(path=str(interpreter),
                 **inputs.records[str(interpreter)]))
    path = execution / "intent.json"
    require(not path.exists(), "new pre-execution observer intent only")
    dump(path, value)
    raw = inputs.bind(path)
    return value, dict(path=execution.name + "/intent.json", bytes=len(raw), sha256=sha(raw))


def check_observer_intent(expected, receipt, execution, inputs):
    actual = json.loads(inputs.bind(execution / "intent.json"))
    require(actual == expected and actual["argv"] == receipt["argv"],
            "unchanged complete pre-execution argv and observer identity")
    interpreter = Path(actual["observer_python"]["path"])
    require(interpreter == Path(receipt["argv"][0]).resolve(strict=True),
            "actual requested observer route still resolves to the selected entity")
    inputs.bind(interpreter, actual["observer_python"]["sha256"])
    require(actual["observer_python"] == dict(path=str(interpreter), **inputs.records[str(interpreter)]),
            "complete pre-execution observer bytes and mode unchanged")


def save_physical_qualification(name, proof, build_sha, directory, inputs):
    expected = {"f64_48": (48, "PASS_PHYSICAL_F64_48"),
                "half47": (47, "PASS_PHYSICAL_HALF47"),
                "half_refusals12": (12, "PASS_PHYSICAL_HALF12")}
    count, status = expected[name]
    require(proof["status"] == status and proof["cases"] == count
            and proof["source_sha256"] == SOURCE and proof["native_sha256"] == IMAGE
            and proof["actual_build_sha256"] == build_sha
            and proof["all_physical_inputs_unchanged"] is True,
            "complete original physical qualification and current build binding")
    require(all(proof[key] is False for key in ("native_executed_by_qualifier",
                "Torch_executed_by_qualifier", "compiler_executed_by_qualifier")),
            "the physical qualifier cannot claim a second native or reference execution")
    successor = {}
    if name == "f64_48":
        successor = dict(original_refusal_recipes=87, retained_refusals=60,
                         actual_numeric_successors=25, actual_view_successors=2,
                         actual_sqrt_successors=1, actual_mixed_arithmetic_successors=23,
                         actual_FE_arithmetic_successors=1,
                         retained_bool_subtraction_refusals=2, original_OOM_controls=2)
        require(all(proof.get(key) == value for key, value in successor.items()),
                "the exact original87 requests require60 refusals,25 checked numeric results including1 sqrt, and2 checked views")
    elif name == "half47":
        successor = dict(original_entry_requests=239, original_refusals=239,
                         retained_refusals=145, accepted_sqrt_successors=2, accepted_view_successors=4,
                         accepted_new_semantic_successors=6, accepted_multiplication_successors=22,
                         accepted_division_successors=22,
                         accepted_negation_successors=2, accepted_addsub_successors=42,
                         accepted_single_command_addsub_successors=40, accepted_FE_addsub_successors=2,
                         accepted_addition_successors=24, accepted_subtraction_successors=18,
                         retained_actual_Bool_subtraction_errors=4,
                         retained_private3_addsub_protocol_refusals=8,
                         retained_private3_division_protocol_refusals=4)
        require(all(proof.get(key) == value for key, value in successor.items()),
                "the exact original239 requests require145 refusals,22 multiplication,2 negation,42 add/sub,22 division,2sqrt and4view successes, including the unchanged2 FE add and explicit2 FE view requests")
    path = directory / "physical-qualification.json"
    require(not path.exists(), "new physical qualification; original report remains unchanged")
    dump(path, proof)
    raw = inputs.bind(path)
    return dict(cases=count, frames=proof["frames"], assertions=proof["checks"], **successor,
                native_sessions=count, physical_qualification=dict(
                    path=name + "/physical-qualification.json", bytes=len(raw),
                    sha256=sha(raw), status=status))


def main(argv=None):
    support_path=Path(__file__).resolve().with_name("selected_support.py")
    support_raw=support_path.read_bytes()
    require(sha(support_raw)=="681a73160c1ef8a7082ce63398e11dd9ca115dad9f13b0ec5895762cad7cde71","whole selected continuation support")
    support_spec=importlib.util.spec_from_file_location("original35_selected_continuation_support",support_path)
    support=importlib.util.module_from_spec(support_spec)
    exec(compile(support_raw,str(support_path),"exec",dont_inherit=True,optimize=0),support.__dict__)
    return support.run(globals(),Path(__file__).resolve(),argv)


if __name__ == "__main__":
    raise SystemExit(main())
