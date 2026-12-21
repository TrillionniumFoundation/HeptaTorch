#!/usr/bin/env python3
"""Original supervised fixed-wheel process and complete native/reference join."""
import argparse
import json
import sys
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PACKAGE = HERE
_common = (PACKAGE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "8bf5c465f79e37dbd39cf3a7908e12d696e727f304b6c54fc03c22f0302cbec2":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_reference_common")
C.__file__ = str(PACKAGE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def read_reference_custody(H,repository,directory,execution,report,bind,script_relative,allow=False):
    """Strict state-copy roles; original installation, process and EOF predicates."""
    require,normalized_absolute,sha=H.require,H.normalized_absolute,H.sha
    read_reference,read_wheel_entities=H.read_reference,H.read_wheel_entities
    BASE_ENVIRONMENT,SUPERVISOR=H.BASE_ENVIRONMENT,H.SUPERVISOR
    PurePosixPath,stat=H.PurePosixPath,H.stat
    repo,out,execution=map(Path,(repository,directory,execution));capsule=out/'reference-custody'
    require(script_relative=='tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/state_copy_reference.py'
            and allow is False,'exact state-copy reference script role and strict mode')
    context=json.loads(bind(capsule/'context.json'))
    require(context['schema']=='heptatorch.pinned-reference.context.v1'
            and context['local_observed_oracle'] is allow and type(allow) is bool
            and set(context['paths'])=={'repository','output','script'}
            and all(normalized_absolute(value) for value in context['paths'].values()),
            'complete original reference producer labels and explicit mode')
    paths=context['paths'];initial=context['initial_process'];actual=context['initialized_process']
    expected_environment=dict(BASE_ENVIRONMENT,ATEN_CPU_CAPABILITY='avx2',
        TORCHINDUCTOR_CACHE_DIR=paths['output']+'/reference-custody/torchinductor-cache')
    require(initial['environment']==BASE_ENVIRONMENT
            and actual==dict(initial,environment=expected_environment),
            'only the two exact declared child environment initializations are permitted')
    require(actual['schema']=='heptatorch.pinned-reference.actual-process.v1'
            and actual['name']=='fixed_reference' and actual['cwd']==paths['repository']
            and actual['flags']==dict(isolated=0,no_site=0,no_user_site=0,ignore_environment=0,dont_write_bytecode=1,optimize=0)
            and type(actual['pid']) is int and actual['pid']>0
            and type(actual['ppid']) is int and actual['ppid']>0,
            'complete exact actual non-optimized reference process')
    intent=json.loads(bind(execution/'reference-intent.json'))
    argv=intent['argv']
    signbit=script_relative=='tests/signbit/reference.py'
    expected=[argv[0],'-B',paths['repository']+'/'+script_relative]
    if signbit:expected+=['--repository',paths['repository']]
    expected+=['--output',paths['output']]
    if allow:expected.append('--local-observed-oracle' if signbit else '--allow-unverified-local')
    require(argv==expected==actual['argv'] and normalized_absolute(argv[0])
            and paths['script']==expected[2] and intent['schema']=='heptatorch.pinned-reference.intent.v1'
            and intent['cwd']==paths['repository'] and intent['environment']==BASE_ENVIRONMENT
            and intent['started'] is False and intent['stdout_EOF'] is False and intent['stderr_EOF'] is False
            and intent['python']==actual['python'] and intent['timeout_seconds']==300,
            'exact pre-spawn reference argv cwd interpreter environment timeout and mode')
    source=bind(repo/script_relative,actual['script']['sha256'])
    require(actual['script']==dict(path=paths['script'],bytes=len(source),sha256=sha(source),mode=stat.S_IMODE((repo/script_relative).stat().st_mode)),
            'actual reference script equals complete current source entity')
    helper=bind(Path(H.__file__))
    require(context['helper']==dict(path=paths['repository']+'/tests/pinned_reference_custody.py',
        bytes=len(helper),sha256=sha(helper),mode=stat.S_IMODE(Path(H.__file__).stat().st_mode)),
        'same complete reference custody implementation entity')
    parent=intent['supervisor'];parent_python=bind(execution/'supervisor-python.bin',parent['python']['sha256'])
    parent_script=bind(execution/'supervisor-script.py',parent['script']['sha256'])
    require(parent['schema']=='heptatorch.pinned-reference.actual-process.v1' and parent['name']=='supervisor'
            and parent['environment'] is None and parent['pid']==actual['ppid']
            and type(parent['ppid']) is int and parent['ppid']>0 and parent['flags']['optimize']==0
            and len(parent_python)==parent['python']['bytes'] and parent_python[:4]==b'\x7fELF'
            and parent['python']['mode']&0o111 and len(parent_script)==parent['script']['bytes']
            and parent_script==bind(repo/PurePosixPath(script_relative).with_name('state_copy_join.py'))
            and parent['script']['path']==paths['repository']+'/'+str(PurePosixPath(script_relative).with_name('state_copy_join.py')),
            'actual supervising Python process and complete runner executable/source entities')
    supervisor_source=bind(repo/'tests/current_runtime_process.py',SUPERVISOR)
    require(intent['source_supervisor']==dict(path=paths['repository']+'/tests/current_runtime_process.py',
        bytes=len(supervisor_source),sha256=SUPERVISOR,mode=stat.S_IMODE((repo/'tests/current_runtime_process.py').stat().st_mode)),
        'exact unchanged process-tree supervisor implementation')
    process=json.loads(bind(execution/'process.json'))
    require(process==json.loads(bind(execution/'runner.json')) and process['argv']==argv
            and process['pid']==actual['pid'] and process['timeout_seconds']==intent['timeout_seconds']
            and process['started'] is True and process['exit_code']==0
            and process['stdout_EOF'] is True and process['stderr_EOF'] is True
            and process['forced_cleanup'] is False and not process.get('timed_out')
            and not process.get('error') and not process.get('execution_error')
            and process['cleanup_errors']==[] and process['running_descendants_after_cleanup']==[]
            and process['terminated_process_groups']==[],
            'same actual child exited normally with both complete EOF streams')
    for channel in ('stdout','stderr'):
        stream=bind(execution/('runner.'+channel),process[channel+'_sha256'])
        require(len(stream)==process[channel+'_bytes'],'complete actual reference '+channel)
        if channel=='stderr':require(stream==b'','clean actual reference process stderr')
    require(report['actual_process']==dict(pid=actual['pid'],argv=argv,python=actual['python']),
            'original actual numerical-reference receipt matches full process custody')
    def read_raw(relative,expected=None):
        if relative.startswith('pytorch76/'):
            path=capsule/relative.removeprefix('pytorch76/')
        elif relative=='inputs/runtime/python.bin':path=capsule/'reference-inputs/python.bin'
        elif relative.startswith('inputs/repository/'):
            label=relative.removeprefix('inputs/repository/')
            aliases={'build/pytorch-install.json':'pip-install.json',
                     'build/pytorch-reference-support-install.json':'numpy-pip-install.json'}
            path=capsule/'reference-inputs'/aliases[label] if label in aliases else repo/label
        else:raise ValueError('unknown fixed reference raw-input role: '+relative)
        return bind(path,expected)
    core_context=dict(local_observed_oracle=allow,paths=dict(repository=paths['repository']),script_relative=script_relative)
    core_report=dict(oracle_provenance=report['oracle_provenance'],allow_unverified_local=allow)
    result=read_reference(read_raw,core_report,core_context,actual)
    installed=read_wheel_entities(repo,capsule,bind,actual)
    receipt=json.loads(bind(capsule/'reference-inputs.json'))
    require(receipt['distribution']['root']==json.loads(bind(capsule/'installed-before.json'))['distribution_root'],
            'the original core entities and every complete installed member came from the same actual distribution')
    result.update(installed)
    receipt_raw=bind(capsule/'reference-inputs.json')
    require(report['reference_custody']==dict(path='reference-custody/reference-inputs.json',sha256=sha(receipt_raw),
        original_eleven_checks_recomputed_from_raw_inputs=True,
        full_installation_provenance_verified=not allow,production_oracle_qualified=not allow),
        'numerical report binds the same complete original raw reference custody receipt')
    result.update(actual_supervisor_intent_verified=True,actual_environment_transition_verified=True,
        original_reference_script_bytes_verified=True,portable_producer_path_roles=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False)
    return result



def join(native, reference):
    C.need(native["status"] == "PASS_STATE_COPY_NATIVE55_ONLY"
           and len(native["cases"]) == len(native["sessions"]) == 55
           and reference["status"] == "PASS_STATE_COPY_FIXED_REFERENCE41_ONLY"
           and len(reference["cases"]) == 41, "complete distinct native/reference populations")
    left = {row["id"]: row for row in native["cases"]}
    C.need(len(left) == 55, "unique original native cases")
    rows = []
    for expected in reference["cases"]:
        actual = left[expected["id"]]
        ordinary = expected["kind"] in ("copy", "views")
        before = actual["before"] if ordinary else actual["before_destination"]
        after = actual["after"] if ordinary else actual["after_destination"]
        for phase, value in (("before", before), ("after", after)):
            source = expected[phase]
            for key in ("shape", "strides", "numel", "offset", "requires_grad", "physical_hex"):
                C.need(value[key] == source[key], "complete actual shared reference field: " + key)
        C.need(after["version"] == before["version"] + 1
               and expected["after"]["version"] == expected["before"]["version"] + 1
               and before["storage"] == after["storage"]
               and before["version_handle"] == after["version_handle"]
               and before["token"] == after["token"],
               "both actual executions preserve handles and increment shared Version for every copy")
        if ordinary:
            C.need(set(actual["all_named_actual_tensors"]) == set(expected["all_named_tensors"]),
                   "all shared alias targets are retained")
            for name, target in actual["all_named_actual_tensors"].items():
                wanted = expected["all_named_tensors"][name]
                for key in ("shape", "strides", "numel", "offset", "requires_grad", "physical_hex"):
                    C.need(target[key] == wanted[key], "complete shared alias field: " + name + "/" + key)
        rows.append({"id": expected["id"], "complete_native": actual,
                     "complete_reference": expected, "matched_exactly": True})
    C.need(len(rows) == 41 and len(native["cases"]) - len(rows) == 14,
           "14 primitive-specific refusals remain native-only, not silently discarded")
    return rows


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--contract-sha256", required=True)
    for name in ("python", "native-a", "native-b", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    C.need(spec["native_execution_enabled"] is True, "fixed reference execution remains disabled")
    for pin in spec["reference_inputs"].values():
        inputs.bind(C.relative(ROOT, pin["path"]), pin)
    helper_pin = spec["dependencies"]["reference_custody"]
    helper = inputs.module(C.relative(ROOT, helper_pin["path"]), helper_pin, "state_copy_join_custody")
    supervisor_pin = spec["dependencies"]["supervisor"]
    supervisor = inputs.module(C.relative(ROOT, supervisor_pin["path"]), supervisor_pin,
                               "state_copy_join_original_supervisor")
    python = a.python.resolve(strict=True)
    inputs.bind(python)
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh complete reference output")
    out.mkdir(parents=True)
    child, execution = out / "reference", out / "execution"
    child.mkdir(); execution.mkdir()
    report = {"schema": "heptatorch.state-copy60200.native-reference-join.v1", "status": "FAIL",
              "full_copy_or_load_state_dict": False, "native_Owner_claimed_from_Torch": False}
    try:
        native = [C.decode(inputs.bind(root / "report.json")) for root in (a.native_a, a.native_b)]
        C.need(native[0]["native"] == native[1]["native"]
               and native[0]["candidate_source"] == native[1]["candidate_source"] == spec["candidate_source"],
               "both actual cold images match this source")
        argv = [str(python), "-B", str(HERE / "state_copy_reference.py"), "--output", str(child)]
        receipt = helper.supervise(supervisor, argv, execution, 300, ROOT, inputs.bind)
        C.write(execution / "process.json", receipt)
        reference = C.decode(inputs.bind(child / "report.json"))
        report["complete_actual_reference"] = reference
        report["complete_actual_process"] = receipt
        report["complete_reference_custody"] = read_reference_custody(
            helper, ROOT, child, execution, reference, inputs.bind,
            "tools/current_runtime/main3908_unified_f64_mse_scalar_broadcast_native_v1/state_copy_reference.py", False)
        report["complete_comparisons"] = [join(value, reference) for value in native]
        C.need(len(report["complete_comparisons"]) == 2
               and all(len(rows) == 41 for rows in report["complete_comparisons"]),
               "all82 exact cross-execution common semantic comparisons")
        report.update(status="PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY",
                      complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(out / "report.json", report)
    print(json.dumps({"status": report["status"], "exact_common_comparisons": 82}, sort_keys=True))


if __name__ == "__main__":
    main()
