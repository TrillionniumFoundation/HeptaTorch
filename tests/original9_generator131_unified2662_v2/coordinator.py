#!/usr/bin/env python3
"""Whole-source migration of the original131 outer coordinator and pure reader.

Only the explicit image, source-stage, qualifier/tool location and result labels
change. The actual private interpreter, original cases, Owner/raw predicates,
process supervision, before/after custody and whole pure-reader body are retained.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import textwrap
import types

HERE = Path(__file__).resolve().parent
import importlib.util as _guard_importlib
import hashlib as _guard_hashlib
_guard_path=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_raw=_guard_path.read_bytes()
if _guard_hashlib.sha256(_guard_raw).hexdigest()!='7ad257e4d45362a212bc05f70eae345b52331191638c5f05b8fdab8a7fd256e7':raise ValueError('complete unchanged source-inverse guard')
_guard_spec=_guard_importlib.spec_from_file_location('generator2662_complete_source_guard',_guard_path)
_guard=_guard_importlib.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(_guard)
_SOURCE_INVERSE=_guard.verify(HERE)
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
ORIGINAL_RUN = "bb03896bd3e3782cec37e5931bfd0f0bd1e15b033708e9cdd0cc824f281b570b"
ORIGINAL_WORKER = "bba71dbb25eaec25ca59279b4633f2554bb374d3ef40a26667a50895ee2e6743"
COMPLETE_STATUS = "PASS_WRITE_VIEWS2662_ORIGINAL_GENERATOR131"
STAGE_SCHEMA = "heptatorch.write-views2662.generator131.executed-source-stage.v1"
EDITS = [
    {
        "before": "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
        "after": "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853",
        "count": 1,
        "reason": "exact complete2662 HIA source"
    },
    {
        "before": "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",
        "after": "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de",
        "count": 1,
        "reason": "exact complete2662 native ELF"
    },
    {
        "before": "heptatorch.common2019.generator131.executed-source-stage.v1",
        "after": "heptatorch.write-views2662.generator131.executed-source-stage.v1",
        "count": 1,
        "reason": "distinct complete immutable source-stage schema"
    },
    {
        "before": "package=root/\"qualifier2019-v1\";tool=root/\"abi32-pair\"",
        "after": "package=root/\"qualifier2662-v2\";tool=root/\"abi16-pair\"",
        "count": 1,
        "reason": "explicit current qualifier and independently built image16 ABI tools"
    },
    {
        "before": "from common2019_generator131_v1 import derive",
        "after": "from original9_generator131_unified2662_v2 import source as derive",
        "count": 1,
        "reason": "entire original qualifier through the checked2662 source inverse"
    },
    {
        "before": "only actual qualified2019 subject",
        "after": "only actual qualified2662 subject",
        "count": 1,
        "reason": "actual selected-image label"
    },
    {
        "before": "heptatorch.common2019.generator131.complete.v1",
        "after": "heptatorch.write-views2662.generator131.complete.v1",
        "count": 1,
        "reason": "independent successor coordinator schema"
    },
    {
        "before": "PASS_CURRENT2019_GENERATOR131",
        "after": "PASS_CURRENT2662_GENERATOR131",
        "count": 1,
        "reason": "exact actual successor native report label"
    },
    {
        "before": "PASS_COMMON2019_ORIGINAL_GENERATOR131",
        "after": "PASS_WRITE_VIEWS2662_ORIGINAL_GENERATOR131",
        "count": 1,
        "reason": "independent successor complete result label"
    },
    {'before': '        stage(label,command+[str(verifier),"--prefix",str(prefix),"--wheel",\n', 'after': '        alias_path=Path("/data/heptatorch-26f138-private-v2-wheel-alias4-v1/wheel_alias4.py")\n        need(sha(read(alias_path))=="871e3cb3471a23ed18a4d702abd14852d92e443b3cd8053bf8c989fe0243e047","whole exact four-wheel-alias custodian")\n        stage(label,command+[str(alias_path),"--original-source",str(verifier),"--prefix",str(prefix),"--wheel",\n', 'count': 1, 'reason': 'exact four actual wheel aliases with every original other installed file and ZIP predicate retained'}
]

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path.absolute() and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "ordinary canonical single-link full input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                         value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)
    need(key(before) == key(after) and len(raw) == before.st_size, "stable whole input")
    need(expected is None or sha(raw) == expected, "fixed complete source identity: " + str(path))
    return raw

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def write_json(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")

def _functions(raw):
    return {node.name: ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef))}

def derive_run(repository=None):
    repository = Path(repository).resolve(strict=True) if repository is not None else HERE.parents[1]
    parent = repository / "tests/common2019_generator131_v1"
    original = read(parent / "run.py", ORIGINAL_RUN)
    worker = read(parent / "worker.py", ORIGINAL_WORKER)
    need(read(HERE / "worker.py", ORIGINAL_WORKER) == worker, "entire original private worker is unchanged")
    text = original.decode("utf-8")
    for edit in EDITS:
        need(text.count(edit["before"]) == edit["count"] and edit["after"] not in text,
             "exact complete coordinator edit: " + edit["reason"])
        text = text.replace(edit["before"], edit["after"])
    result = text.encode("utf-8")
    inverse = text
    for edit in reversed(EDITS):
        need(inverse.count(edit["after"]) == edit["count"], "complete inverse occurrence count")
        inverse = inverse.replace(edit["after"], edit["before"])
    need(inverse.encode("utf-8") == original, "whole frozen coordinator is recovered byte for byte")
    before, after = _functions(original), _functions(result)
    changed = {name for name in before if before[name] != after[name]}
    need(before.keys() == after.keys() and changed == {"main", "source_census"},
         "only explicit source-stage and coordinator profile locations/identities differ")
    first = '        raw_report=json.loads(read(out/"native-original131/report.json"))\n'
    last = '        report["source_after"]=source_census(root)\n'
    need(text.count(first) == text.count(last) == 1, "one complete original pure-readback body")
    start, stop = text.index(first), text.index(last)
    block = text[start:stop]
    old_text = original.decode("utf-8")
    old_block = old_text[old_text.index(first):old_text.index(last)]
    need(block.replace("PASS_CURRENT2662_GENERATOR131", "PASS_CURRENT2019_GENERATOR131") == old_block,
         "every original numerical, complete Owner and source-domain pure predicate is unchanged")
    proof = dict(
        schema="heptatorch.write-views2662.generator131.outer-coordinator-inverse.v1",
        status="PASS_COMPLETE_ORIGINAL131_OUTER_COORDINATOR_SOURCE_INVERSE",
        original_run=dict(path=str(parent / "run.py"), **identity(original)),
        derived_run=identity(result), original_worker=dict(path=str(parent / "worker.py"), **identity(worker)),
        derived_worker=dict(path=str(HERE / "worker.py"), **identity(worker)),
        edits=EDITS, changed_function_ASTs=sorted(changed), whole_original_run_inverse_exact=True,
        worker_entire_original_bytes_equal=True, original_pure_block=identity(old_block.encode()),
        derived_pure_block=identity(block.encode()), whole_original_pure_block_inverse_exact=True,
        original_case_groups=dict(oracle24=24, native11=11, entry59=59, dispatch=37),
        original_persistent_sessions=37, original_total_frames=4035,
        actual_torch_private_interpreter_checks_modified=False,
        original_numerical_owner_error_case_or_process_predicates_modified=False,
        source_sha256=SOURCE, native_sha256=IMAGE, native_executed=False, Torch_executed=False,
        historical_runtime_PASS_transferred=False, full_pytorch_rewrite_complete=False)
    return result, proof, textwrap.dedent(block).encode("utf-8")

def module(repository=None):
    body, proof, pure = derive_run(repository)
    result = types.ModuleType("generator131_whole_original_outer2662")
    result.__file__ = str(HERE / "run.py")
    exec(compile(body, result.__file__, "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, proof, pure

def execute():
    original, unused_proof, unused_pure = module()
    return original.main()

def inventory(root):
    root = Path(root).resolve(strict=True)
    rows = {}
    for path in sorted(root.rglob("*")):
        mode = path.lstat().st_mode
        need(not path.is_symlink(), "no unrecorded symbolic evidence links")
        if stat.S_ISDIR(mode):
            continue
        need(stat.S_ISREG(mode), "ordinary complete evidence population")
        rows[str(path.relative_to(root))] = dict(**identity(read(path)), mode=stat.S_IMODE(mode))
    need(rows, "nonempty complete original evidence inventory")
    return rows

def read_existing(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled host pure reader")
    root, build, stack, records = (Path(value).resolve(strict=True) for value in
                                  (args.source_root, args.build, args.stack_build, args.records))
    destination = Path(args.output).absolute()
    need(not destination.exists() and all(not destination.is_relative_to(value)
         and not value.is_relative_to(destination) for value in (root, build, stack, records)),
         "fresh independent pure output separate from every original input")
    destination.mkdir(parents=True, exist_ok=False)
    repo = root / "repository"
    package, tool = root / "qualifier2662-v2", root / "abi16-pair"
    original, derivation, pure_body = module(repo)
    source_before = original.source_census(root)
    original_inventory = inventory(records)
    whole_report = json.loads(read(records / "report.json"))
    need(whole_report["schema"] == "heptatorch.write-views2662.generator131.complete.v1"
         and whole_report["status"] == COMPLETE_STATUS and whole_report["native_qualified"] is True
         and whole_report["source_sha256"] == SOURCE and whole_report["native_sha256"] == IMAGE
         and whole_report["independent_CI_qualified"] is False
         and whole_report["full_pytorch_rewrite_complete"] is False,
         "actual new complete131 coordinator result, with its finite original scope")
    need(whole_report["source_before"] == whole_report["source_after"] == source_before,
         "all original staged producer and fixture bytes still equal the actual execution")
    sys.path.insert(0, str(repo / "tests"))
    from original9_generator131_unified2662_v2 import source
    need(source.verify_qualifier(package) == whole_report["source_derivation"],
         "complete same-source qualifier derivation before independent raw readback")
    need(sha(read(build / "heptatorch")) == IMAGE and sha(read(build / "runtime.hepta")) == SOURCE,
         "same actual selected2662 source and native image")
    build_sha = sha(read(build / "build.json"))
    need([row["stage"] for row in whole_report["processes"]] ==
         ["installation-before", "private-interpreter", "original131", "installation-after"],
         "all four original coordinator process stages, without any subset")
    for row in whole_report["processes"]:
        directory = records / "processes" / row["stage"]
        need(Path(row["receipt"]) == directory / "runner.json", "exact actual coordinator process receipt")
        receipt = json.loads(read(directory / "runner.json"))
        need(original.identity(directory / "runner.stdout") == row["stdout"]
             and original.identity(directory / "runner.stderr") == row["stderr"]
             and read(directory / "runner.stderr") == b"", "whole original process streams and empty stderr")
        need(receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt.get("execution_error")
             and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
             and not receipt["running_descendants_after_cleanup"],
             "all original actual process, EOF and descendant-cleanup predicates")
    private = whole_report["private_custody"]
    need(private["wheel_members"] == 12567 and private["installation_files"] == 17482
         and private["full_before_after_equal"] is True and private["all_interpreter_paths_private"] is True,
         "original complete fixed private installation and private actual interpreter")
    before_private = json.loads(read(records / "installation-before.json"))
    after_private = json.loads(read(records / "installation-after.json"))
    need(before_private == after_private
         and original.identity(records / "installation-before.json") == private["before"]
         and original.identity(records / "installation-after.json") == private["after"]
         and before_private["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
         and before_private["wheel_members"] == 12567 and before_private["installation_files"] == 17482,
         "complete original before/after private custody reports remain exactly joined")
    written = []
    def retained_save(path, value):
        need(Path(path) == records / "pure-readback.json" and not written,
             "the exact whole pure-reader body produces its one original report")
        write_json(destination / "pure-readback.json", value)
        written.append(value)
    namespace = dict(original.__dict__)
    namespace.update(root=root, repo=repo, package=package, tool=tool, build=build, stack=stack,
                     out=records, build_sha=build_sha, save=retained_save)
    exec(compile(pure_body, str(HERE / "read.py") + ":whole-original-pure-block", "exec",
                 dont_inherit=True, optimize=0), namespace)
    need(len(written) == 1, "the complete original pure reader finished")
    pure = written[0]
    original_pure = json.loads(read(records / "pure-readback.json"))
    need(pure == original_pure, "every original pure result, input identity and exact predicate result reproduces")
    need(namespace["counts"] == whole_report["counts"]
         and len(namespace["domains"]) == whole_report["tensor_domain_observations"]
         and whole_report["original_case_groups"] == dict(oracle24=24, native11=11, entry59=59, dispatch=37),
         "whole original top report and all independent case/domain observations agree")
    need(original.identity(records / "native-original131/report.json") == whole_report["native_report"]
         and original.identity(records / "pure-readback.json") == whole_report["pure_report"],
         "complete original native and pure report identities remain bound")
    source_after = original.source_census(root)
    final_inventory = inventory(records)
    need(source_after == source_before and final_inventory == original_inventory,
         "every whole original source and complete raw evidence file is unchanged")
    report = dict(schema="heptatorch.write-views2662.generator131.independent-original-pure.v1",
        status="PASS_COMPLETE_ORIGINAL131_INDEPENDENT_PURE_READBACK",
        source_sha256=SOURCE, native_sha256=IMAGE, original_report=identity(read(records / "report.json")),
        counts=namespace["counts"], tensor_domain_observations=len(namespace["domains"]),
        source_derivation=derivation, original_source_before=source_before, original_source_after=source_after,
        original_inventory=original_inventory, complete_original_files=len(original_inventory),
        complete_original_bytes=sum(row["bytes"] for row in original_inventory.values()),
        original_private_custody=private, original_custody_reports_entirely_rejoined=True,
        all_original_numerical_owner_error_and_case_predicates_preserved=True,
        whole_original_pure_report_equal=True, all_original_inputs_unchanged=True,
        native_executed=False, Torch_executed=False, independent_CI_qualified=False,
        full_pytorch_rewrite_complete=False)
    write_json(destination / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "counts", "complete_original_files",
                                                "tensor_domain_observations")}, sort_keys=True))
    return 0

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh source-only coordinator proof output")
    unused_body, proof, unused_pure = derive_run(args.repository)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(args.output, proof)
    print(json.dumps(proof, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
