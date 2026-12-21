export CURRENT_OUTPUT="${CURRENT_OUTPUT:-$RUNNER_TEMP/heptatorch-current}"
python3 -I -S -B - <<'SUMMARY'
from pathlib import Path
import hashlib
import json
import os
import stat
import sys

output = Path(os.environ['CURRENT_OUTPUT'])
output.mkdir(parents=True, exist_ok=True)
failures, qualification, binding = [], None, None
predicate_evidence = bf16_evidence = half_mul_evidence = half_neg_evidence = half_addsub_evidence = wide_neg_evidence = half_div_evidence = public_f64_arithmetic_evidence = same_f64_arithmetic_evidence = typed_relu_evidence = signbit_evidence = typed_index_select_evidence = indexed_f32_evidence = forward_nograd_evidence = join_forward_evidence = spatial_forward_evidence = None
for key in ('TOOLCHAIN_OUTCOME', 'ENTROPY_TOOL_OUTCOME', 'BUILD_OUTCOME', 'ADMISSION_OUTCOME', 'ORACLE_OUTCOME', 'QUALIFICATION_OUTCOME', 'F64_CONSUMER_OUTCOME', 'F64_VIEW_OUTCOME'):
    if os.environ.get(key) != 'success':
        failures.append(key + '=' + os.environ.get(key, 'missing'))
f64_view_evidence = None
preparation_evidence = {}
try:
    build_sha = hashlib.sha256((output / 'build/build.json').read_bytes()).hexdigest()
    controls_path = 'preparation/admission-controls.json'
    controls_raw = (output / controls_path).read_bytes()
    controls = json.loads(controls_raw)
    expected_control_names = {
        'direct_load_executes_bound_source_despite_valid_stale_pyc',
        'ordinary_import_executes_bound_source',
        'helper_spec_loader_executes_bound_source',
        'valid_physical_inventory_and_connected_workflow',
        'reject_actual_coordinator_wrong_case_map',
        'reject_actual_coordinator_wrong_total',
        'reject_workflow_dead_comparisons',
        'reject_workflow_missing_failure_append',
        'reject_workflow_unconditional_success_exit',
        'reject_workflow_and_guard',
        'valid_complete_required_extension_catalog_bindings',
        'reject_frozen_spatial320_digest_after_catalog_extension',
        'reject_special_permission_bit_mismatch',
        'production_frozen_reader_enters_exits_and_checks_both_identities',
    }
    if (controls['status'] != 'PASS_SYNTHETIC_ADMISSION_CONTROLS'
            or type(controls['executed_controls']) is not int or controls['executed_controls'] != 14
            or type(controls['required_controls']) is not int or controls['required_controls'] != 14
            or type(controls['controls']) is not list or len(controls['controls']) != 14
            or {row['name'] for row in controls['controls']} != expected_control_names
            or any(row['status'] != 'PASS' for row in controls['controls'])
            or controls['all_inputs_unchanged'] is not True
            or controls['runtime_executed'] is not False or controls['native_executed'] is not False
            or controls['Torch_executed'] is not False
            or controls['runtime_qualification_granted'] is not False
            or type(controls['numerical_cases_added']) is not int or controls['numerical_cases_added'] != 0):
        raise ValueError('the fourteen independent admission regression controls failed')
    repository = Path(os.environ['GITHUB_WORKSPACE']).resolve(strict=True)
    control_sources = tuple(repository / 'tests' / name for name in (
        'check_current_runtime_admission.py', 'check_current_runtime_admission_controls.py'))
    if (type(controls['inputs']) is not dict
            or set(controls['inputs']) != {str(path) for path in control_sources}):
        raise ValueError('admission controls must bind exactly their two actual checkout sources')

    def control_source_identity(path):
        if path.is_symlink():
            raise ValueError('symlinked admission control source')
        before = path.stat()
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('regular admission control source required')
        source_raw = path.read_bytes()
        after = path.stat()
        identity = lambda row: (row.st_dev, row.st_ino, row.st_mode, row.st_size,
                                row.st_mtime_ns, row.st_ctime_ns)
        if identity(before) != identity(after) or len(source_raw) != after.st_size:
            raise ValueError('admission control source changed while reading')
        return {'bytes': len(source_raw), 'sha256': hashlib.sha256(source_raw).hexdigest(),
                'mode': stat.S_IMODE(after.st_mode)}

    for path in control_sources:
        declared = controls['inputs'][str(path)]
        if (type(declared) is not dict or set(declared) != {'bytes', 'sha256', 'mode'}
                or type(declared['bytes']) is not int or type(declared['mode']) is not int
                or declared != control_source_identity(path)):
            raise ValueError('admission control source identity differs from its complete input binding')
    for path in control_sources:
        if controls['inputs'][str(path)] != control_source_identity(path):
            raise ValueError('admission control source changed after its first binding')
    preparation_evidence[controls_path] = {'bytes': len(controls_raw),
        'sha256': hashlib.sha256(controls_raw).hexdigest(), 'status': controls['status'],
        'runtime_qualification_granted': False}
    for relative, expected_status, native_field in (
            ('preparation/admission.json', 'PASS_SOURCE_ADMISSION_ONLY', 'runtime_executed'),
            ('preparation/owner-profile.json', 'PASS', 'runtime_executed'),
            ('preparation/asstrided/report.json', 'PREPARED_NOT_RUN', 'native_executed'),
            ('preparation/resources/report.json', 'PREPARED_NOT_RUN', 'native_executed')):
        preparation_raw = (output / relative).read_bytes()
        preparation = json.loads(preparation_raw)
        if (preparation['status'] != expected_status or preparation[native_field] is not False
                or preparation['source_sha256'] != 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
                or preparation['native_sha256'] != '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'):
            raise ValueError('current source preparation failed: ' + relative)
        if relative != 'preparation/owner-profile.json':
            if preparation['actual_build_sha256'] != build_sha or preparation['all_inputs_unchanged'] is not True:
                raise ValueError('current source preparation used another build or changed inputs')
        preparation_evidence[relative] = {'bytes': len(preparation_raw),
            'sha256': hashlib.sha256(preparation_raw).hexdigest(), 'status': preparation['status'],
            'runtime_qualification_granted': False}
except Exception as error:
    failures.append('missing or incomplete current source preparation: ' + repr(error))
try:
    raw = (output / 'review/qualification.json').read_bytes()
    qualification = json.loads(raw)
    binding = {'path': 'review/qualification.json', 'bytes': len(raw),
               'sha256': hashlib.sha256(raw).hexdigest()}
    if qualification['status'] != 'PASS_CURRENT_RUNTIME_FOCUSED':
        failures.append('the mandatory thirty-five-suite qualifier did not pass')
    if (qualification['required_cases_total'] != 16365
            or qualification['executed_cases_total'] != 16365
            or qualification['required_suites'] != [
            'bool27', 'original76', 'integral24', 'sum_f32_17', 'current35', 'base270', 'sum32', 'live32', 'logical147', 'resource7', 'asstrided16', 'cat4', 'metadata10', 'generator131', 'public_f64_logical192', 'f64_48', 'half47', 'half_logical264', 'half_transactions12', 'numeric_predicates', 'bf16_copy', 'half_mul', 'half_neg', 'half_addsub', 'wide_neg', 'half_div', 'public_f64_arithmetic', 'same_f64_arithmetic', 'typed_relu', 'signbit', 'typed_index_select', 'indexed_f32', 'forward_nograd', 'join_forward', 'spatial_forward']):
        failures.append('the mandatory case denominator or suite order changed')
    if (qualification['functions'] != 800 or qualification['units'] != 15
            or qualification['source_sha256'] != 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
            or qualification['native_sha256'] != '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'):
        failures.append('the same complete current800 source and image were not qualified')
    public_f64 = [row for row in qualification['suites'] if row['name'] == 'public_f64_logical192']
    if (len(public_f64) != 1 or public_f64[0]['status'] != 'PASS'
            or public_f64[0]['qualified'] is not True or public_f64[0]['cases'] != 192
            or public_f64[0]['native_sessions'] != 196
            or public_f64[0]['packet_controls'] != 18 or public_f64[0]['allocation_controls'] != 2
            or public_f64[0]['native_boundary_controls'] != 2
            or public_f64[0]['boundary_controls_counted_as_torch_compatibility'] is not False
            or public_f64[0]['outside_native_scope_torch_observations'] != 6
            or public_f64[0]['original147_replaced'] is not False
            or public_f64[0]['complete_original_reader_reapplied'] is not True
            or public_f64[0]['complete_raw_frames_reparsed'] is not True
            or public_f64[0]['full_owner_archives_rechecked'] is not True):
        failures.append('the complete public F64 comparisons, controls or scope binding differ')
    for name, cases in (('f64_48', 48), ('half47', 47)):
        rows = [row for row in qualification['suites'] if row['name'] == name]
        if (len(rows) != 1 or rows[0]['status'] != 'PASS'
                or rows[0]['qualified'] is not True or rows[0]['cases'] != cases
                or rows[0]['native_sessions'] != cases):
            failures.append(name + ': mandatory original case/process census differs')
            continue
        physical = rows[0]['physical_qualification']
        proof_path = output / ('review/' + name + '/physical-qualification.json')
        proof_raw = proof_path.read_bytes()
        if (physical['path'] != name + '/physical-qualification.json'
                or physical['bytes'] != len(proof_raw)
                or physical['sha256'] != hashlib.sha256(proof_raw).hexdigest()
                or physical['status'] != json.loads(proof_raw)['status']):
            failures.append(name + ': complete physical qualification binding differs')
        if name == 'f64_48' and (rows[0]['frames'] != 3285 or rows[0]['assertions'] != 18069):
            failures.append('f64_48: original complete frame/check census differs')
        if name == 'half47':
            expected_entry = dict(original_entry_requests=239, original_refusals=239,
                                  retained_refusals=151, accepted_multiplication_successors=22,
                                  accepted_negation_successors=2, accepted_addsub_successors=42,
                                  accepted_division_successors=22,
                                  accepted_single_command_addsub_successors=40, accepted_FE_addsub_successors=2,
                                  accepted_addition_successors=24, accepted_subtraction_successors=18,
                                  retained_actual_Bool_subtraction_errors=4,
                                  retained_private3_addsub_protocol_refusals=8,
                                  retained_private3_division_protocol_refusals=4)
            physical_proof = json.loads(proof_raw)
            if (rows[0]['frames'] != 3887 or rows[0]['assertions'] != 20133
                    or rows[0]['frames'] != physical_proof['frames']
                    or rows[0]['assertions'] != physical_proof['checks']
                    or any(rows[0].get(key) != value or physical_proof.get(key) != value
                           for key, value in expected_entry.items())):
                failures.append('half47: complete47 census or exact239-request successor partition differs')
    for name, cases, sessions, frames, checks, owners, packets, recoveries in (
            ('half_logical264', 264, 272, 5484, 23260, 1964, 52, 6),
            ('half_transactions12', 12, 12, 180, 666, 72, 0, 0)):
        rows = [row for row in qualification['suites'] if row['name'] == name]
        if (len(rows) != 1 or rows[0]['status'] != 'PASS' or rows[0]['qualified'] is not True):
            failures.append(name + ': mandatory current Half qualification did not pass')
            continue
        row = rows[0]
        expected = dict(cases=cases, native_sessions=sessions, frames=frames,
            assertions=checks, owner_snapshots=owners, mapping_snapshots=12 if name == 'half_transactions12' else 0,
            additional_packet_controls=packets,
            additional_allocation_recoveries=recoveries, physical_replay=True,
            native_executed_by_qualifier=False, Torch_executed_by_qualifier=False,
            historical_refusal12_rewritten=False,
            reference_sha256='891a2081ffe8df31eb016f51d9a57ffd1d7c588fb61173e2922f080aa33bfc33')
        if any(row.get(key) != value for key, value in expected.items()):
            failures.append(name + ': complete comparison, control and process census differs')
        physical = row['physical_qualification']
        proof_raw = (output / ('review/' + name + '/physical-qualification.json')).read_bytes()
        if (physical != dict(path=name + '/physical-qualification.json', bytes=len(proof_raw),
                             sha256=hashlib.sha256(proof_raw).hexdigest(),
                             status='PASS_PHYSICAL_HALF_LOGICAL')
                or json.loads(proof_raw) != expected):
            failures.append(name + ': independent complete frame and owner readback differs')
    # Check the exact original485 proof,496 native sessions,11244 frames,
    #42645 assertions,3615 full owners,10 mappings and every additional
    # control. Bind this run's actual Torch report/argv/streams/inputs;
    # no earlier reference-report SHA is substituted and no case is rerun.
    import importlib.util
    custody_path = Path('tools/seal_current_ci_evidence.py').resolve()
    custody_spec = importlib.util.spec_from_file_location('current_predicate_custody', custody_path)
    custody_module = importlib.util.module_from_spec(custody_spec)
    custody_spec.loader.exec_module(custody_module)
    predicate_evidence, predicate_inputs = custody_module.numeric_predicate_custody(
        Path.cwd().resolve(), output.resolve())
    bf16_evidence, bf16_inputs = custody_module.bf16_copy_custody(
        Path.cwd().resolve(), output.resolve())
    half_mul_evidence, half_mul_inputs = custody_module.half_mul_custody(
        Path.cwd().resolve(), output.resolve())
    half_neg_evidence, half_neg_inputs = custody_module.half_neg_custody(
        Path.cwd().resolve(), output.resolve())
    half_addsub_evidence, half_addsub_inputs = custody_module.half_addsub_custody(
        Path.cwd().resolve(), output.resolve())
    wide_neg_evidence, wide_neg_inputs = custody_module.wide_neg_custody(
        Path.cwd().resolve(), output.resolve())
    half_div_evidence, half_div_inputs = custody_module.half_div_custody(
        Path.cwd().resolve(), output.resolve())
    public_f64_arithmetic_evidence, public_f64_arithmetic_inputs = custody_module.public_f64_arithmetic_custody(
        Path.cwd().resolve(), output.resolve())
    same_f64_arithmetic_evidence, same_f64_arithmetic_inputs = custody_module.same_f64_arithmetic_custody(
        Path.cwd().resolve(), output.resolve())
    typed_relu_evidence, typed_relu_inputs = custody_module.typed_relu_custody(
        Path.cwd().resolve(), output.resolve())
    signbit_evidence, signbit_inputs = custody_module.signbit_custody(
        Path.cwd().resolve(), output.resolve())
    typed_index_select_evidence, typed_index_select_inputs = custody_module.typed_index_select_custody(
        Path.cwd().resolve(), output.resolve())
    indexed_f32_evidence, indexed_f32_inputs = custody_module.indexed_f32_custody(
        Path.cwd().resolve(), output.resolve())
    forward_nograd_evidence, forward_nograd_inputs = custody_module.forward_nograd_custody(
        Path.cwd().resolve(), output.resolve())
    join_forward_evidence, join_forward_inputs = custody_module.join_forward_custody(
        Path.cwd().resolve(), output.resolve())
    spatial_forward_evidence, spatial_forward_inputs = custody_module.spatial_forward_custody(
        Path.cwd().resolve(), output.resolve())
    f64_view_evidence, f64_view_inputs = custody_module.current_f64_view_custody(
        Path.cwd().resolve(), output.resolve())
    if (qualification['full_pytorch_rewrite_complete'] is not False
            or qualification['schema_closure'] is not False
            or qualification['full_project_status'] != 'HOLD'):
        failures.append('the finite current gate must preserve whole-project HOLD')
    if qualification['all_suites_executed'] is not True or qualification['all_inputs_unchanged'] is not True:
        failures.append('actual execution or input custody incomplete')
except Exception as error:
    failures.append('missing or incomplete qualification evidence: ' + repr(error))
entropy_binding = None
try:
    entropy_path = Path(os.environ['RUNNER_TEMP']) / 'hepta-current-entropy/build.json'
    raw = entropy_path.read_bytes()
    entropy = json.loads(raw)
    entropy_binding = {'path': 'toolchain/hepta-current-entropy/build.json',
                       'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
    if (entropy['schema'] != 'heptatorch.generator-entropy-linker.tool-only-build.v1'
            or entropy['status'] != 'PASS_NATIVE_ENTROPY_LINKER_BUILD_ONLY'
            or len(entropy['inputs']) != 40 or len(entropy['processes']) != 2
            or entropy['all_inputs_unchanged'] is not True
            or entropy['compiler_executed'] is not True or entropy['tool_linker_executed'] is not True
            or entropy['generator_session_linker_executed'] is not False
            or entropy['old_generator_application_built'] is not False
            or entropy['old_generator_application_executed'] is not False):
        failures.append('the complete original two-process entropy-tool receipt did not pass')
    if any(p['exit_code'] != 0 or not p['stdout_EOF'] or not p['stderr_EOF']
           or p['timed_out'] or p['stderr_bytes'] != 0 for p in entropy['processes']):
        failures.append('entropy tool compilation/linking streams did not close successfully')
    if (entropy['compiler_sha256'] != 'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
            or entropy['entropy_linker_sha256'] != '761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e'
            or entropy['entropy_linker_source_sha256'] != '7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34'):
        failures.append('the fixed native entropy tool source/compiler/product identities differ')
    if (qualification is not None
            and qualification['entropy_tool_build']['sha256'] != entropy_binding['sha256']):
        failures.append('Generator131 did not bind this actual entropy-tool build receipt')
except Exception as error:
    failures.append('missing or incomplete entropy tool evidence: ' + repr(error))
summary = {'schema': 'heptatorch.current-runtime.focused-ci.v1',
           'status': 'PASS_CURRENT_RUNTIME_FOCUSED' if not failures else 'FAIL',
           'commit': os.environ.get('GITHUB_SHA'),
           'hepta_commit': 'f33d8da316de8fdf27b504371f1a5310997ff548',
           'qualification': binding, 'entropy_tool_build': entropy_binding,
           'source_preparation_evidence': preparation_evidence,
           'numeric_predicates_evidence': predicate_evidence,
           'bf16_copy_evidence': bf16_evidence, 'half_mul_evidence': half_mul_evidence,
           'half_neg_evidence': half_neg_evidence, 'half_addsub_evidence': half_addsub_evidence,
           'wide_neg_evidence': wide_neg_evidence,
           'half_div_evidence': half_div_evidence,
           'public_f64_arithmetic_evidence': public_f64_arithmetic_evidence,
           'same_f64_arithmetic_evidence': same_f64_arithmetic_evidence,
           'typed_relu_evidence': typed_relu_evidence,
           'signbit_evidence': signbit_evidence,
           'typed_index_select_evidence': typed_index_select_evidence,
           'indexed_f32_evidence': indexed_f32_evidence,
           'forward_nograd_evidence': forward_nograd_evidence,
           'join_forward_evidence': join_forward_evidence,
           'spatial_forward_evidence': spatial_forward_evidence,
           'current_f64_view_evidence': f64_view_evidence,
           'failures': failures,
           'full_pytorch_rewrite_complete': False, 'full_project_status': 'HOLD'}
(output / 'qualification.json').write_text(json.dumps(summary, indent=2, sort_keys=True) + '\n')
print(json.dumps(summary, indent=2, sort_keys=True))
with Path(os.environ['GITHUB_STEP_SUMMARY']).open('a') as stream:
    stream.write('## Current HIA runtime\n\n' + summary['status'] + '\n\n')
    stream.write('The common local/CI gate requires one complete main cold build and all 16365 finite cases: '
                 'Bool27, view/scalar76, Integral24, explicit-F32 Sum17, lifecycle35, '
                 'base/NN270, original F32 Sum32, live Tensor/RNG/backward32, logical147, resource7, original AsStrided16, Cat4, cat metadata10, Generator131, public F64 logical192, original F64 48, Half47, Half logical264, Half transactions12, numeric predicates485, BF16 copy280, Half multiplication312, Half negation371, Half addition/subtraction1006, I64/F64 negation405, Half true division1196, mixed public F64 arithmetic2541, same public F64 arithmetic5088, typed ReLU776, signbit97, typed index_select866 indexed F32 forward331, no-gradient forward462, cat/stack forward414 and spatial/norm/linear forward344. '
                 'Every suite must execute and pass. Generator131 additionally links and executes separate '
                 'current-object ABI and reordered probe images; these are not the main executable.\n\n')
    stream.write('Signbit97 adds opcode126 across seven dtypes, exhaustive F16/BF16 encodings, thirteen packet controls, '
                 'six successful and six rolled-back FE transactions, and two real allocation recoveries. '
                 'Typed index_select866 checks six dtypes, scalars and noncontiguous storage, the corrected F32 no-gradient '
                 'row-selection path, five actual autograd comparisons, 78 protocol controls, two real allocation recoveries, '
                 'and the original three-command Bool packet as an explicit numerical successor. These groups require '
                 'all eleven original Torch installation provenance checks and replay complete native frames and owners.\n\n')
    stream.write('Indexed F32 forward331 corrects gather row geometry and scatter_add/index_add input access when no AD edges exist. '
                 'It retains the complete original requires-grad dispatch and backward functions, with193 actual autograd cases, '
                 '56 protocol controls, three successful and twelve failed same-frame transactions, and three real allocation recoveries. '
                 'All334 original native sessions,9,938 frames,37,094 assertions,2,918 full owners and30 mappings are replayed '
                 'against this run’s independent Torch observations with all eleven installation provenance checks.\n\n')
    stream.write('No-gradient forward462 and cat/stack forward414 use the same795-function main image and preserve all original backward functions. '
                 'Their465 and416 native sessions check243 and274 actual autograd cases,194 absent gradients,37 and58 protocol controls, '
                 'and three and two actual allocation recoveries. Every raw frame, full owner and mapping is replayed; '
                 'the fresh Torch references require all eleven original installation checks and independent raw reference custody.\n\n')
    stream.write('Spatial/norm/linear forward344 additionally checks186 actual backward cases and258 gradients,28 protocol controls, '
                 'three successful and nine failed FE transactions, and three actual allocation recoveries in323 native sessions. '
                 'All six current extension groups bind the complete official wheel,12567 immutable installed files and12 computation libraries '
                 'against an independent fixed member anchor and the actual before/after process mappings.\n\n')
    stream.write('Current controls include seven dtype cases, four axis errors, ten entry checks, '
                 'both F32 allocation stages, the original Bool allocation case, '
                 'four positive and nineteen negative owner controls, and fourteen real '
                 'same-process prefix/refusal pairs. Original Bool and Integral reports '
                 'retain their exact expected-refusal FAIL results; their explicit changes '
                 'are admitted separately and the current dtype contract is independently tested.\n\n')
    stream.write('Lifecycle35, base/NN270, live32 and the original Generator24 subset run the fixed live Torch reference. '
                 'Frozen-reference suites retain their original observed bytes; Cat4 consumes four fixed legacy packet fixtures. The new Half groups cover independent actual Torch results and successful/failed transactions. '
                 'Logical147 also requires nineteen packet controls and two actual '
                 'allocation/rollback/retry controls. Resource7 retains all original '
                 'R4 resource3, backward-private-cache1 and R3 preserve3 recipes, '
                 'including three actual allocation-limit restorations. AsStrided16 preserves all four original '
                 'suites and checks 1,920 observed frames, sixteen native process exits '
                 'and both output EOFs for every process. Cat4 independently rereads three complete original '
                 'successful response byte streams and one expanded-capacity control, with four native exits, '
                 'eight physical owner observations and both EOFs for every process. Its old overflow '
                 'refusal fixture remains an unqualified historical failure reference. Cat metadata10 retains the exact '
                 'fixed Torch recipes and unshifted gradient versions; its passive original-method observations '
                 'bind full physical owner bytes, all original command frames, ten actual exits and twenty native EOFs. '
                 'Generator131 preserves original24, native11, entry59 and dispatch37, complete Tensor/Generator owners, '
                 'real entropy, current-object ABI and reordered links, exact controls and actual process EOFs.\n\n')
    stream.write('Public F64 logical192 keeps all original 192 dense no-gradient comparisons, eighteen packet '
                 'controls, two actual allocation rollback/retry controls and 196 complete native exits. '
                 'Its two additional native scope controls and six outside-scope Torch observations are '
                 'retained separately and are not counted as Torch compatibility. Logical147 remains required.\n\n')
    stream.write('Original F64 48 preserves 33 numeric, twelve boundary, one entry and two allocation '
                 'recipes, including all 87 original requests:63 refusals, one exact negation and23 mixed arithmetic successors, including one original FE request. Half47 preserves 26 numeric recipes, '
                 'sixteen boundaries, all 239 original entry requests and four allocation rollback/retry recipes. '
                 'Exactly22 original multiplications, two negations,42 additions/subtractions and22 true divisions require fresh actual Torch result bytes, '
                 'including two same-frame FE operations; the other151 remain refusals and historical239 evidence remains unchanged. '
                 'Half logical264 retains 222 actual successes and 42 actual errors, all 65,536 encodings per dtype, '
                 '52 packet controls and six real allocation recoveries. Half transactions12 checks six direct '
                 'successes and six invalid-suffix rollback cases with full owner, RNG and mapping equality. '
                 'The original refusal12 records remain historical. Their physical qualifiers '
                 'reopen every raw frame, complete owner archive, source input and actual exit/EOF. '
                 'BF16 copy280 compares 1,312,796 result elements bit for bit against a fresh fixed-wheel Torch process, '
                 'then replays 6,088 physical frames, 23,096 assertions and 1,960 complete owner snapshots. '
                 'Half multiplication312 requires an explicit AVX2 single-thread pinned Torch reference, '
                 '1,313,608 bitwise elements, 9,696 physical frames, 37,314 assertions and 2,878 full owners; '
                 'four old arithmetic refusals use the same current1006 Torch reference, and two division controls use the shared1196 reference. '
                 'Half negation371 requires272,448 bitwise elements,11,415 physical frames,37,920 assertions,2,729 full owners, '
                 '46 packet controls and two real allocation failures with identical-request recovery. '
                 'Half addition/subtraction1006 requires an independent AVX2 single-thread fixed-wheel reference, '
                 '31,532 physical frames,120,134 assertions,9,186 full owners, four actual allocation recoveries and70 protocol controls. '
                 'Forty original single-command results, two same-frame FE results, four actual Bool subtraction errors '
                 'and eight private-dtype protocol refusals are kept distinct. '
                 'I64/F64 negation405 binds287,279 exact result elements,10,522 frames,37,490 assertions, '
                 '2,971 full owners,46 protocol controls and2 actual allocation recoveries. '
                 'The same actual405 reference also validates the original F64 negation request. '
                 'Half true division1196 binds2,250,592 exact result elements,38,348 frames,144,654 assertions, '
                 '10,816 full owners,32 protocol controls and2 actual allocation recoveries. The exact same newly executed1196 reference '
                 'validates its own cases,22 original Half47 requests, two multiplication controls and four addition/subtraction controls. '
                 'Mixed public F64 arithmetic2541 binds460,792 exact result elements,80,200 frames,304,449 assertions, '
                 '22,960 full owners,82 protocol controls and4 actual allocation recoveries. The same actual2541 reference '
                 'also validates22 original single commands and one original FE request; both Bool subtraction refusals remain. '
                 'Same-F645088 requires exact NaN payload and singleton stride/rank parity on this current image. '
                 'Historical reference argv/interpreter gaps remain explicit; the current CI interpreter '
                 'does not replace a historical reference producer.\n\n')
    stream.write('Typed ReLU776 uses the same current main image and one actual fixed-AVX2 reference. '
                 'It checks21,863 frames,75,060 assertions,5,672 full owners,559,719 element comparisons, '
                 '90 protocol controls and4 real allocation failures with identical-request recovery. '
                 'The two original Half-negation and two original wide-negation ReLU requests retain their input recipes '
                 'and consume this exact same776 reference. All other old numerical, error, owner and resource checks remain.\n\n')
    stream.write('Numeric predicates485 observes isnan/isinf/isfinite/isposinf/isneginf with a newly '
                 'executed fixed Torch reference. All496 native sessions and11244 frames retain42645 '
                 'assertions,3615 complete owner snapshots and10 complete mapping snapshots. '
                 'The56 packet controls, five successful and five failed same-frame transactions, '
                 'and five genuine allocation-refusal/restoration cases remain separate controls. '
                 'Its physical proof binds this run’s reference report, exact argv/interpreter, '
                 'both original process streams and every original reference input. This custody '
                 'check does not execute or numerically readmit cases.\n\n')
    stream.write('Full PyTorch rewrite: HOLD. This finite gate does not assert project closure.\n')
    if qualification:
        for suite in qualification.get('suites', []):
            stream.write('\n- ' + suite['name'] + ': ' + suite['status'] + '\n')
    for failure in failures:
        stream.write('\n- ' + failure + '\n')
sys.exit(1 if failures else 0)
SUMMARY
