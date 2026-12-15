#!/usr/bin/env python3
"""Retain the complete source/cold/input boundaries of one inherited270 CI run.

No producer is executed here. The after phase rereads original frames, Owner
snapshots, full cold artifacts and the unchanged original270 result predicates.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PACKAGE = "tests/successor2090_inherited270_v1"
WORKFLOW = ".github/workflows/inherited270-saved2090.yml"
SELF = "tools/ci/inherited270_saved2090_v1/verify_ci.py"
TOOL = "tools/ci/inherited270_saved2090_v1"
CONFIG_PIN = {"bytes":32160,"sha256":"8064e29b36fd9a9a15092dd14aac4410abc55aefa1dfbd9f49315a453b8d67e1","git_blob_sha1":"441c083a5de893432355fdf8351a4185c58d15f9"}
EXTRA = {
    "tools/strict_private_reference_v1/capture.py": {
        "bytes": 3894, "sha256": "86b2246d7bdd2c80252f7530268485bd8a13473ddb1e5c00f74fc48c16dbb914",
        "git_blob_sha1": "68798fe9373591b55b13ee77861098f5b32eb59f"},
    "tests/check_stage_capture.py": {
        "bytes": 4658, "sha256": "db7358f99bd0eeedbac530b1e905125be73e20bc3aae87614f119cd2a73ee265",
        "git_blob_sha1": "d21f8cf5eef1da266d739b890b47e9edc1b5a7da"},
    "tools/archive_evidence.py": {
        "bytes": 10190, "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796",
        "git_blob_sha1": "4419019b27ec187040e0252e89b864539e2b5a37"},
}


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)


def read(path, expected=None, *, single_link=True):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and (not single_link or before.st_nlink == 1),
         "canonical ordinary whole source or result with declared link policy: " + str(path))
    with path.open("rb") as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), "same source file descriptor")
        raw = stream.read()
        need(stream.read(1) == b"" and signature(os.fstat(stream.fileno())) == signature(before),
             "complete unchanged opened bytes")
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         "unchanged pathname after complete read")
    result = pin(raw)
    if expected is not None:
        need(all(result[key] == value for key, value in expected.items() if key in result),
             "exact independently frozen source: " + str(path))
    return raw, dict(**result, mode=stat.S_IMODE(before.st_mode), physical=list(signature(before)))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(raw)
    reread, receipt = read(path)
    need(reread == raw, "complete exclusive result readback")
    return receipt


def initial_inputs(repository, own_sha256):
    config_raw,config_record=read(repository/TOOL/'config.json',CONFIG_PIN)
    config=json.loads(config_raw)
    need(config['schema']=='heptatorch.inherited270.saved2090.preparation-config.v1'
         and len(config['repository_inputs'])==67 and len(config['entry_tools'])==7,
         'complete67 original270/formal input union and seven exact entry helpers')
    expected=dict(config['repository_inputs'])
    expected.update({TOOL+'/'+name:row for name,row in config['entry_tools'].items()})
    expected[TOOL+'/config.json']=CONFIG_PIN;expected[SELF]={'sha256':own_sha256}
    need(len(expected)==76 and WORKFLOW not in expected,'all76 fixed inputs before workflow')
    workflow_raw,workflow_record=read(repository/WORKFLOW)
    expected[WORKFLOW]=pin(workflow_raw)
    records,parsed={},[]
    for name,wanted in sorted(expected.items()):
        p=Path(name)
        need(not p.is_absolute()and '..'not in p.parts and p.as_posix()==name,'exact source role')
        raw,records[name]=read(repository/p,wanted)
        if p.suffix=='.py':
            ast.parse(raw,filename=name);compile(raw,name,'exec',dont_inherit=True,optimize=0)
            parsed.append(name)
    need(len(records)==77 and records[WORKFLOW]==workflow_record
         and records[TOOL+'/config.json']==config_record,'all77 complete original/new sources')
    return dict(schema='heptatorch.inherited270.saved2090.initial-ci-inputs.v1',
        source_count=77,complete_records=records,Python_AST_and_compile_only=parsed,
        actual_original270=None,native_executed=False,Torch_executed=False)


def reproduce_complete_entry(repository):
    config_raw,_=read(repository/TOOL/'config.json',CONFIG_PIN);config=json.loads(config_raw)
    for name,wanted in config['entry_tools'].items():read(repository/TOOL/name,wanted)
    prepare=load(repository/TOOL/'prepare.py','inherited270_saved2090_complete_preparer')
    binding=load(repository/TOOL/'binding.py','inherited270_saved2090_complete_actual_pair')
    bridge=load(repository/TOOL/'source_bridge.py','inherited270_complete800_2044_2090')
    bound=json.loads(read(repository/PACKAGE/'candidate-binding.json')[0])
    actual=binding.context(repository,bound['formal_source'],bound['first'],bound['second'],
        bound['pair_path'],bound['complete_receipts']['pair']['sha256'])
    need(binding.activation(actual)==bound,'entire original actual SOURCE/dual-cold activation')
    def capture(path,expected=None):
        return read(path,{'sha256':expected}if isinstance(expected,str)else expected)[0]
    proof,bodies=bridge.verify(repository,capture)
    parent={name:read(repository/prepare.OLD/name,wanted)[0]for name,wanted in config['parent_package'].items()}
    generated,derivation=prepare.derive(parent,config,CONFIG_PIN,dict(context=actual,activation=bound))
    need(len(generated)==10 and len(bodies)==2090 and proof['actual_original270']is None,
         'complete original source ancestry and new unexecuted entry reconstruction')
    for name,raw in generated.items():
        need(read(repository/PACKAGE/name)[0]==raw,'whole original actual-bound source '+name)
    return generated,derivation


def source_inputs(repository, contract_sha256, own_sha256):
    initial=initial_inputs(repository,own_sha256)
    generated,derivation=reproduce_complete_entry(repository)
    raw,_=read(repository/PACKAGE/'source-contract.json',{'sha256':contract_sha256})
    table=json.loads(raw)
    need(table['schema']=='heptatorch.successor2090.inherited-base270-source.v1'
         and len(table['runtime_files'])==8 and len(table['repository_inputs'])==75,
         'all original270/whole-formal sources and noncircular generated entry')
    expected=dict(table['repository_inputs'])
    expected.update({PACKAGE+'/'+n:p for n,p in table['runtime_files'].items()})
    expected[PACKAGE+'/source-contract.json']=pin(raw)
    expected[PACKAGE+'/README.md']=pin(generated['README.md'])
    expected[SELF]={'sha256':own_sha256}
    need(len(expected)==86 and WORKFLOW not in expected,'all86 fixed generated/source records before workflow')
    wf,wr=read(repository/WORKFLOW);expected[WORKFLOW]=pin(wf)
    population=set()
    for path in (repository/PACKAGE).rglob('*'):
        s=path.lstat();need(not stat.S_ISLNK(s.st_mode),'no generated source alias')
        if stat.S_ISDIR(s.st_mode):continue
        need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'single-link regular generated source')
        population.add(path.relative_to(repository/PACKAGE).as_posix())
    need(population==set(generated),'entire actual ten-member entry, no undeclared files')
    records,parsed={},[]
    for name,wanted in sorted(expected.items()):
        p=Path(name);need(not p.is_absolute()and '..'not in p.parts and p.as_posix()==name,'exact source role')
        data,records[name]=read(repository/p,wanted)
        if p.suffix=='.py':
            ast.parse(data,filename=name);compile(data,name,'exec',dont_inherit=True,optimize=0)
            parsed.append(name)
    need(len(records)==87 and records[WORKFLOW]==wr
         and all(records[name]==row for name,row in initial['complete_records'].items()),
         'all87 complete initial/generated sources remain actual and unchanged')
    sys.path.insert(0,str(repository/PACKAGE))
    gate=load(repository/PACKAGE/'qualify270.py','inherited270_generated_contract_reader')
    inputs=gate.Inputs()
    need(gate.contract(contract_sha256,inputs)==table and inputs.recheck()==[],
         'full original270 contract predicates')
    return dict(schema='heptatorch.inherited270.saved2090.complete-ci-source-inputs.v1',
        source_count=87,source_contract=pin(raw),complete_records=records,
        original_initial_inputs=initial,exact_generated_derivation=derivation,
        Python_AST_and_compile_only=parsed,actual_original270=None,
        native_executed=False,Torch_executed=False)


def load(path, name):
    raw, _ = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository',type=Path,required=True)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--expected-contract-sha256')
    parser.add_argument('--expected-self-sha256',required=True)
    parser.add_argument('--phase',choices=('initial','before','after'),required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2]==(3,12),'original isolated CPython3.12 source/record reader')
    repository=args.repository.absolute();output=args.root.absolute()
    need(repository.resolve(strict=True)==repository and output.parent.resolve(strict=True)==output.parent
         and not output.is_relative_to(repository),'canonical source and independent evidence root')
    current_initial=initial_inputs(repository,args.expected_self_sha256)
    if args.phase=='initial':
        need(args.expected_contract_sha256 is None and not os.path.lexists(output)
             and not os.path.lexists(repository/PACKAGE),'fresh original270 actual2090 namespaces')
        output.mkdir();save(output/'initial-inputs.json',current_initial)
        print(json.dumps(dict(status='PASS77_INITIAL_SOURCE_AST_ONLY',source_count=77,
            native_executed=False,Torch_executed=False),sort_keys=True));return 0
    need(args.expected_contract_sha256 is not None,'actual newly generated contract required')
    need(json.loads(read(output/'initial-inputs.json')[0])==current_initial,
         'all initial77 full source identities unchanged through SOURCE/cold/preparation')
    inputs=source_inputs(repository,args.expected_contract_sha256,args.expected_self_sha256)
    if args.phase=='before':
        for name in ('oracle','qualification','source-inputs-before.json','postcheck.json'):
            need(not os.path.lexists(output/name),'unmaterialized qualification phase '+name)
        prepared=json.loads(read(output/'entry-preparation.json')[0])
        need(prepared['status']=='PASS_ACTUAL_SOURCE_AND_DUAL_COLD_ENTRY_PREPARATION_ONLY'
             and prepared['target']==str(repository/PACKAGE)
             and prepared['derivation']==inputs['exact_generated_derivation'],'same full original preparation')
        save(output/'source-inputs-before.json',inputs)
        print(json.dumps(dict(status='PASS87_SOURCE_INPUTS_AND_PYTHON_PARSE_ONLY',source_count=87,
            python_count=len(inputs['Python_AST_and_compile_only']),native_executed=False,Torch_executed=False),
            sort_keys=True));return 0
    before_raw, _ = read(output / "source-inputs-before.json")
    before = json.loads(before_raw)
    source_equal = inputs == before
    errors, result = [], dict(
        schema="heptatorch.successor2090.original270-ci-after.v1",
        status="RUNNING", source_inputs_unchanged=source_equal,
        source_count=87, native_groups=["base270"], all35_groups_qualified=False,
        separate_F64_view1124_qualified=False, default_runtime_changed=False,
        old_numeric_qualification_transferred=False,
        expected=dict(cases=270, frames=284, native_sessions=270,
                      refusal_pairs=14, oracle_provenance_checks=11))
    if not source_equal:
        errors.append(dict(stage="source-inputs", error="complete content, mode or physical identity changed"))
    sys.path.insert(0, str(repository / PACKAGE))
    try:
        gate = load(repository / PACKAGE / "qualify270.py", "original270_final_physical_reader")
        bound = gate.Inputs()
        directory = output / "formal/first/native"
        build_raw = bound.bind(directory / "build.json")
        build_sha = hashlib.sha256(build_raw).hexdigest()
        built, bodies = gate.bind_build(directory, build_sha, bound)
        need(len(bodies) == 2090 and built["functions"] == 2090 and built["units_planned"] == 38,
             "same complete actual38-object successor")
        result["cold"] = dict(source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
                              build_sha256=build_sha, objects=38, tool_processes=39, dual_tool_processes=78, full_artifacts=120)
        qualifier_raw = bound.bind(output / "qualification/qualification.json")
        qualifier = json.loads(qualifier_raw)
        need(qualifier["status"] == "PASS_SUCCESSOR_ORIGINAL270_ONLY"
             and qualifier["admission_before"] == built and qualifier["groups"] == ["base270"]
             and qualifier["cases"] == 270 and qualifier["frames"] == 284
             and qualifier["native_sessions"] == 270 and qualifier["original_refusal_pairs"] == 14
             and qualifier["oracle_provenance_checks"] == 11 and qualifier["changed_inputs"] == []
             and qualifier["error"] is None and qualifier["all_bound_inputs_unchanged"] is True
             and qualifier["all35_groups_qualified"] is False
             and qualifier["f64_view1124_qualified"] is False
             and qualifier["default_runtime_changed"] is False,
             "exact separately scoped270 actual result with all inherited conditions")
        command = qualifier["command"]
        need(command == [str(output / "oracle/bin/python3"), "-B",
                         str(repository / PACKAGE / "current270.py"),
                         "--build-directory", str(directory), "--expected-build-sha256", build_sha,
                         "--output", str(output / "qualification/base270")],
             "actual original270 execution from the explicitly selected private reference interpreter")
        gate.read_runner(output / "qualification/execution", qualifier["runner"], command, bound)
        result["complete_original_record_replay"] = gate.read_adapter(
            output / "qualification/base270", bound, build_sha)
        need(result["complete_original_record_replay"] == qualifier["physical_readback"],
             "independently repeated physical predicate results")
        need(bound.recheck() == [], "all post-execution cold/source/native/reference records unchanged")
        result["physical_inputs"] = bound.records
        result["qualification_sha256"] = hashlib.sha256(qualifier_raw).hexdigest()
    except BaseException as caught:
        traceback.print_exc(file=sys.stderr)
        errors.append(dict(stage="whole-current-cold-and-original270-replay",
                           type=type(caught).__name__, error=str(caught), traceback=traceback.format_exc()))
    final_inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if final_inputs != inputs:
        errors.append(dict(stage="final-source-inputs", error="input changed during complete physical replay"))
    result["errors"] = errors
    result["status"] = "PASS_ORIGINAL270_SAME_SUCCESSOR_ONLY" if not errors else "FAIL_ORIGINAL270_POSTCHECK"
    save(output / "postcheck.json", result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("physical_inputs", "complete_original_record_replay")},
                     sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
