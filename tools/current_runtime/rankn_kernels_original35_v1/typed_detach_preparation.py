"""Install exact typed-detach proofs without replacing an original gate."""
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
INTEGRATION = "b8745c041aefa28ed337f910b975aecf5d0e06741b1afd2a7e66ea3ccdbb1790"
MODULE = "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py"
REFERENCE = "tests/rankn_kernels_original35/typed_detach_reference"
OBSERVERS = ("tests/current_runtime_f64_readback.py", "tests/current_runtime_half_readback.py",
             "tests/qualify_current_runtime.py")
HELPERS = ("tools/current_runtime/original35_activation1247_exact_dtype_bound_c234e40d5ee5/f64_sqrt_successor.py",
           "tools/current_runtime/canonical927_integration/semantic_half47.py",
           "tools/current_runtime/canonical927_integration/canonical35_semantic_preflight.py")
UNCHANGED = ("tests/f64_view/legacy_successors.py", "tests/current_runtime_half_div_successor.py",
             "tools/current_runtime/canonical927_integration/semantic_half47_terminal.py")
SOURCE_FILES = {'tools/current_runtime/rankn_kernels_original35_v1/typed_detach_successors.py': {'sha256': 'c01590c17cc50b259182379e4394b6d354e959ca8df6f3bd19b313c3cbee570e', 'bytes': 24846, 'mode': 420}, 'tests/rankn_kernels_original35/typed_detach_readback.py': {'sha256': 'f527bf6df69a3be7d11cef4149555d046b608b0dbfd7c1d0c5d80402bd9ec2b1', 'bytes': 11231, 'mode': 420}, 'tests/rankn_kernels_original35/typed_detach_cases.py': {'sha256': 'f4d7ad52452281731cd8ca3dc243daccc88147c3089c2774a28a139a655bff71', 'bytes': 1279, 'mode': 420}, 'tests/rankn_kernels_original35/typed_detach_reference.py': {'sha256': 'bc7d10fbc5846d60e401144f99f7a2fdbc75d6dff48d44ebc03dfc68fb75a914', 'bytes': 11363, 'mode': 420}, 'tests/rankn_kernels_original35/typed_detach_collect.py': {'sha256': '36fa67c06fecfd72c89ceb2ba6fb8f36391fa97988c3cfb69d867dbdd15bb640', 'bytes': 3126, 'mode': 420}, 'tests/rankn_kernels_original35/typed_detach_physical_probe.py': {'sha256': 'd9bb60026687979061fd44bc00a7e4de5b496414849f32dc42a6e35eb1db0cd4', 'bytes': 5980, 'mode': 420}, 'tests/rankn_views/cases.py': {'sha256': '3b904c98c92fbc28c2849d8df8836b2e11ea3e42f67f6a8e365df37f441d3ea1', 'bytes': 3805, 'mode': 420}, 'tests/rankn_views/reference.py': {'sha256': '4eee98a5af944408ecbfc31c866d908d8304c11c69bdc5307b8ba522fa42015e', 'bytes': 14525, 'mode': 420}, 'tests/rankn_views/reference_identity.py': {'sha256': 'df7c32d2fd12d515c479ae0d44988b96ea8385e9d5c6e12d20cb0ef6da75577a', 'bytes': 5258, 'mode': 420}, 'tests/rankn_views/collect_reference.py': {'sha256': 'b750fe0edc63a38d18266a9d45bdd605f8a2ba2e02d0fba95344acdb834c3947', 'bytes': 3494, 'mode': 420}, 'tests/rankn_tensor/cases.py': {'sha256': '9b816817a214ec2f9af90d106e213bdffa03f608578282cdab49aaa3206fd432', 'bytes': 3736, 'mode': 420}}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("complete typed-detach preparation: " + message)


def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def loaded(path, raw, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value


def unique_edits(original, declared):
    """Separate the two repeated census sites using their complete source lines."""
    current, result = original.decode(), []
    for before,after,label,count in declared:
        need(type(count) is int and count >= 1 and current.count(before) == count,
             "exact declared source-site population: " + label)
        expected = current.replace(before,after)
        if count == 1:
            need(after not in current,"unique new inverse site")
            result.append((label,before,after))
            current = expected
            continue
        lines = [line for line in current.splitlines(keepends=True) if before in line]
        need(len(lines) == count and len(set(lines)) == count
             and all(line.count(before) == current.count(line) == 1 for line in lines),
             "separate complete unique lines for each repeated census site")
        for index,line in enumerate(lines):
            replacement = line.replace(before,after,1)
            need(replacement not in current and current.count(line) == 1,"one complete line inverse")
            result.append((label + " / physical site " + str(index+1),line,replacement))
            current = current.replace(line,replacement,1)
        need(current == expected,"single-anchor edits equal the entire frozen declared transformation")
    return result


def prepare(candidate_repository, candidate, output, inputs, derived, records, helper_edit):
    candidate_repository, candidate, output = map(Path,(candidate_repository,candidate,output))
    module_path = candidate_repository / MODULE
    module_raw = inputs.bind(module_path,INTEGRATION)
    integration = loaded(module_path,module_raw,"original35_typed_detach_complete_source_integration")
    need(set(integration.BASE_PINS) == set(OBSERVERS+HELPERS+UNCHANGED),"all nine fixed source subjects")
    copies, pins, proofs = {}, {}, {}

    def copy(relative, raw, mode):
        target = candidate / relative
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            need(target.is_file() and not target.is_symlink() and target.read_bytes() == raw,
                 "supplement never overwrites an existing different candidate input")
        else:
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(mode)
        need(target.stat().st_nlink == 1 and stat.S_ISREG(target.stat().st_mode)
             and stat.S_IMODE(target.stat().st_mode) == mode,"independent exact-mode supplement copy")
        need(inputs.bind(target,sha(raw)) == raw,"independently reread every copied byte")
        copies[relative] = dict(bytes=len(raw),sha256=sha(raw),mode=mode)
        pins[relative] = sha(raw)

    copy(MODULE,module_raw,stat.S_IMODE(module_path.stat().st_mode))
    need(len(SOURCE_FILES) == 11,"complete frozen source package")
    for relative,row in SOURCE_FILES.items():
        path = candidate_repository / relative
        raw = inputs.bind(path,row["sha256"])
        need(len(raw) == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"],
             "complete unchanged source package member: " + relative)
        copy(relative,raw,row["mode"])
    root = candidate_repository / REFERENCE
    physical = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    need(physical == set(integration.REFERENCE_FILES),"all nineteen actual reference files")
    for relative,row in integration.REFERENCE_FILES.items():
        path = root / relative
        raw = inputs.bind(path,row["sha256"])
        need(len(raw) == row["bytes"],"complete extra reference extent")
        copy(REFERENCE+"/"+relative,raw,stat.S_IMODE(path.stat().st_mode))

    for relative in OBSERVERS+HELPERS+UNCHANGED:
        if relative in derived:
            original = derived[relative]
            if relative in OBSERVERS:
                need(relative in records["files"],"existing original206 complete derivation record")
                need(records["files"][relative]["derived_sha256"] == sha(original),"actual current observer stage")
        elif relative in HELPERS:
            # Bind a separate old physical copy, never an about-to-change path.
            path = candidate / relative
            before = path.lstat()
            original = path.read_bytes()
            after = path.lstat()
            identity = lambda s: (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
            need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                 and identity(before) == identity(after) and sha(original) == integration.BASE_PINS[relative],
                 "stable complete fixed helper before derivation")
            previous = output / "rankn-typed-detach-original-helpers" / relative
            previous.parent.mkdir(parents=True,exist_ok=True)
            with previous.open("xb") as stream:
                stream.write(original)
            previous.chmod(stat.S_IMODE(before.st_mode))
            need(inputs.bind(previous,integration.BASE_PINS[relative]) == original,"complete retained fixed helper")
        else:
            original = inputs.bind(candidate / relative,integration.BASE_PINS[relative])
        changed, proof = integration.derive(relative,original)
        restored, checked = integration.restore(relative,changed)
        need(restored == original and checked == proof,"entire forward and reverse source bytes")
        proofs[relative] = proof
        if relative in OBSERVERS:
            need(relative in derived,"typed observer belongs to original206 inventory")
            normalized = unique_edits(original,integration.edits(relative))
            current, stage = helper_edit(original,normalized)
            need(current == changed,"unchanged metadata verifier sees the identical full transformation")
            stage["typed_detach_whole_V6_inverse"] = proof
            records["files"][relative]["stages"].append(stage)
            records["files"][relative]["derived_sha256"] = sha(current)
            derived[relative] = current
        elif relative in HELPERS:
            need(relative not in derived,"additional helper remains separate from original206 inventory")
            (candidate / relative).write_bytes(changed)
            pins[relative] = sha(changed)
        else:
            need(changed == original and not proof["sites"],"entire old inner wrapper remains unchanged")
    report = dict(status="PASS_TYPED_DETACH_PREPARATION_SOURCE_ONLY",source_inverses=proofs,
        changed_original_observers=list(OBSERVERS),changed_additional_helpers=list(HELPERS),
        unchanged_complete_files=list(UNCHANGED),extra_reference_files=19,fixed_reference_files_retained=12570,
        source_package_files=11,source_copies=copies,actual_f64_entry=dict(requests=87,refusals=59,successes=28,detaches=1),
        actual_half_entry=dict(requests=239,refusals=143,successes=96,detaches=2),
        original_numeric_resource_Owner_predicates_modified=False,original_numerical_budgets_modified=False,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    path = output / "rankn-typed-detach-source-inverses.json"
    with path.open("xb") as stream:
        stream.write(encoded(report))
    inputs.bind(path,sha(encoded(report)))
    return pins, report


def bind_preflight(candidate, build, build_sha, inputs, output):
    path = Path(candidate) / MODULE
    integration = loaded(path,inputs.bind(path,INTEGRATION),"original35_actual_typed_detach_source_preflight")
    installed = integration.install(candidate,build,build_sha,inputs)
    need(installed.proof["completed"] == [],"no numerical or native execution in source preparation")
    report = dict(status="PASS_TYPED_DETACH_REFERENCE_AND_SOURCE_ONLY",contract=integration.source_contract(installed),
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    target = Path(output) / "rankn-typed-detach-source-admission.json"
    with target.open("xb") as stream:
        stream.write(encoded(report))
    inputs.bind(target,sha(encoded(report)))
    return report
