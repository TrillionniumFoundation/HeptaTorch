#!/usr/bin/env python3
"""Apply one fixed experimental empty-page entry replacement to exact joint source70."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-source-v1/"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
SOURCE_ROOT = "tools/current_runtime/source/"
RUNTIME = SOURCE_ROOT + "runtime.hepta"
MANIFEST = SOURCE_ROOT + "manifest.json"
UNIT = SOURCE_ROOT + "units/scan3920v1_28.hepta"
BUILDER = "tools/current_runtime/build.py"
FUNCTION = "ua2019_entry"
UNIT_NAME = "scan3920v1_28"
CHANGED_FILES = (MANIFEST, RUNTIME, UNIT)
SOURCE_SCHEMA = "heptatorch.empty-page-reclaim.production-source.v1"
SOURCE_STATUS = "PASS_COMPLETE_EXPERIMENTAL_EMPTY_PAGE_RECLAIM_SOURCE_ONLY"
READ_STATUS = "PASS_COMPLETE_STOPPED_EMPTY_PAGE_RECLAIM_SOURCE_ONLY"
REPORT_LIMIT = 64 << 20
AUTHORITY = dict(actual_HIA_compilation=False, actual_HIA_execution=False,
                 actual_Torch_execution=False, physical_relocation_verification=False,
                 native_numeric_qualification=False, public_frontend_qualification=False,
                 compatibility_qualification=False, full_PyTorch_qualification=False)
FIXED_ROLES = ("after_function", "after_manifest", "after_unit", "before_function",
               "before_manifest", "before_unit", "builder", "handoff",
               "original_contract", "original_source_proof", "parent_helper", "parent_input")
BEFORE_RUNTIME = dict(blob_sha="6fa07727fc7e885894116b6521361646363eee58",
                      bytes=14593108,
                      sha256="fb2ebdcbb20c661ef14749d835cd3b27fcbbf852f3f8ff297baac1fcd7852dbb")
AFTER_RUNTIME = dict(blob_sha="d34e2b86e8bf1ffc942ca73155d19c6a5c59570f",
                     bytes=14627661,
                     sha256="d3832c6569c0a74bd4488a56d657cfb33604756c3d6ca38abb9b9396d2091d0d")
BEFORE_COUNTS = dict(functions=4211, blocks=43199, instructions=198499)
AFTER_COUNTS = dict(functions=4211, blocks=43237, instructions=198838)
EXPECTED_BEHAVIOR_CHANGES = [
    "Object statistics nextnode-minus-one becomes zero after eligible reclamation.",
    "The first implicit zero-boundary reset adds one to the reset counter compared with an old execution that has not reset.",
    "Certain dead positive reset requests change from error6 to error7; existing nonzero-boundary states are not reclaimed.",
    "Fresh-node raw IDs differ after reclamation; public handle generations and creation counter120 are preserved.",
]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique(pairs):
    value = {}
    for key, item in pairs:
        need(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))


def same(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "relative path")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and ".." not in p.parts, "normalized relative path")
    return root.joinpath(*p.parts)


def no_links(path):
    need(path.is_absolute() and ".." not in path.parts, "normalized absolute path required")
    for parent in (path, *path.parents):
        need(not parent.is_symlink(), "symlinked path")


def fields(st):
    return {name: str(getattr(st, name)) for name in STAT_FIELDS}


class Custody:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None, limit=32 << 20):
        path = Path(path)
        no_links(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular file required")
        need(0 <= before.st_size <= limit, "complete file exceeds fixed byte bound")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(fd, "rb") as stream:
            need(fields(os.fstat(stream.fileno())) == fields(before), "file changed before open")
            raw = stream.read(limit + 1)
            after = os.fstat(stream.fileno())
        need(len(raw) == before.st_size and fields(before) == fields(after)
             == fields(path.lstat()), "file changed during whole read")
        actual = identity(raw)
        if expected is not None:
            need(type(expected) is dict and type(expected.get("bytes")) is int, "typed expected identity")
            for key in ("bytes", "sha256"):
                need(type(expected[key]) is type(actual[key]) and expected[key] == actual[key],
                     "whole file identity mismatch")
            if "blob_sha" in expected:
                need(type(expected["blob_sha"]) is str and expected["blob_sha"] == actual["blob_sha"],
                     "whole Git identity mismatch")
        fact = dict(path=str(path), identity=actual, stat=fields(after))
        need(str(path) not in self.files or same(self.files[str(path)], fact), "input custody changed")
        self.files[str(path)] = fact
        return raw

    def stable(self):
        before = dict(self.files)
        for path, fact in before.items():
            self.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        need(same(before, self.files), "complete input custody changed")


def inventory(root):
    root = Path(root)
    no_links(root)
    need(root.is_dir(), "source directory required")
    files = []
    def walk(directory):
        entries = sorted(directory.iterdir(), key=lambda p: p.name)
        for path in entries:
            st = path.lstat()
            if stat.S_ISDIR(st.st_mode):
                walk(path)
            else:
                need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "unexpected source tree node")
                files.append(path.relative_to(root).as_posix())
    walk(root)
    return sorted(files)


def whole_tree(custody, root, expected):
    need(type(expected) is dict and inventory(root) == sorted(expected), "exact source file roster")
    raw = {name: custody.read(relative(root, name), pin) for name, pin in expected.items()}
    need(inventory(root) == sorted(expected), "source roster changed during read")
    return raw


def put(path, raw, mode=0o600):
    path = Path(path)
    no_links(path.parent)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short output write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw)) == raw, "whole output write/readback")
    return dict(path=str(path), **identity(raw))


def load_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def bind_input(repository, input_path, input_sha256, custody, caller_file):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "actual isolated CPython3.12 -I -S -B")
    repository, input_path = Path(repository).absolute(), Path(input_path).absolute()
    no_links(repository)
    need(repository.is_dir() and input_path == relative(repository, PREFIX + "input.json"),
         "fixed checkout and complete input path")
    raw = custody.read(input_path, limit=2 << 20)
    need(type(input_sha256) is str and identity(raw)["sha256"] == input_sha256,
         "complete fixed input SHA")
    I = decode(raw)
    need(I["schema"] == "heptatorch.empty-page-reclaim.production-input.v1"
         and same(I["authority"], AUTHORITY)
         and same(I["changed_source_files"], list(CHANGED_FILES))
         and I["changed_function"] == FUNCTION and I["changed_owner_unit"] == UNIT_NAME
         and same(I["before_runtime"], BEFORE_RUNTIME)
         and same(I["after_runtime"], AFTER_RUNTIME)
         and same(I["before_counts"], BEFORE_COUNTS)
         and same(I["after_counts"], AFTER_COUNTS)
         and type(I["source_report_limit_bytes"]) is int
         and I["source_report_limit_bytes"] == REPORT_LIMIT,
         "exact single-function experimental SOURCE contract")
    own = I["programs"]["apply"]
    need(own["path"] == PREFIX + "apply_repair.py"
         and relative(repository, own["path"]) == Path(caller_file).absolute(),
         "fixed current production program")
    custody.read(Path(caller_file).absolute(), own, 1 << 20)
    need(tuple(sorted(I["fixed"])) == FIXED_ROLES, "exact direct dependency roles")
    paths = {}
    for role in FIXED_ROLES:
        pin = I["fixed"][role]
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int and 0 < pin["bytes"] <= (1 << 20),
             "complete typed direct input identity")
        need(pin["path"] not in paths, "one direct input per physical path")
        paths[pin["path"]] = pin
    expected = [paths[name] for name in sorted(paths)]
    need(same(I["fixed_dependencies"], expected)
         and own["path"] not in paths and str(input_path) != str(relative(repository, own["path"])),
         "exact ordered direct dependency closure")
    for pin in expected:
        custody.read(relative(repository, pin["path"]), pin, 1 << 20)
    return repository, I, dict(path=str(input_path), **identity(raw))


def fixed(repository, I, custody, role):
    pin = I["fixed"][role]
    return custody.read(relative(repository, pin["path"]), pin, 1 << 20)


def source_contract(repository, I, custody):
    C = decode(fixed(repository, I, custody, "original_contract"))
    J = decode(fixed(repository, I, custody, "parent_input"))
    H = decode(fixed(repository, I, custody, "handoff"))
    proof = decode(fixed(repository, I, custody, "original_source_proof"))
    need(same(J["original_contract"], I["fixed"]["original_contract"])
         and same(J["original_source_proof"], I["fixed"]["original_source_proof"])
         and same(J["programs"]["apply"], I["fixed"]["parent_helper"])
         and same(J["expected_composed_runtime"], BEFORE_RUNTIME)
         and same(J["composed_runtime_counts"], BEFORE_COUNTS)
         and J["composed_external_call_sites"] == 22177,
         "exact pre-existing joint6fa source contract; original family verifiers are not retargeted")
    handoff_files = {pin["path"]: pin for pin in H["fixed_files"]}
    for role in ("before_function", "after_function", "after_unit"):
        pin = I["fixed"][role]
        need(same(handoff_files.get(pin["path"]), pin), "exact frozen candidate from complete handoff")
    need(same(H["original_unit"], I["fixed"]["before_unit"])
         and same(H["original_source_proof"], I["fixed"]["original_source_proof"])
         and same({key: H["complete_original_runtime"][key] for key in BEFORE_RUNTIME}, BEFORE_RUNTIME)
         and H["candidate_change"]["function"] == FUNCTION
         and H["candidate_change"]["owner_unit"] == UNIT_NAME
         and same(H["explicit_behavior_changes"], EXPECTED_BEHAVIOR_CHANGES)
         and all(H[key] is False for key in ("actual_CPython", "actual_HIA_compilation",
                                            "actual_HIA_execution", "native_numeric_qualification",
                                            "publication_ready")),
         "experimental handoff identities, explicit behavior changes, and absence of runtime qualification")
    parent = copy.deepcopy(C["after_source70"])
    parent.update(copy.deepcopy(J["expected_support_files"]))
    parent[MANIFEST] = copy.deepcopy(J["expected_composed_manifest"])
    parent[RUNTIME] = copy.deepcopy(J["expected_composed_runtime"])
    for name, pin in J["expected_composed_runtime_units"].items():
        parent[SOURCE_ROOT + "units/" + name + ".hepta"] = copy.deepcopy(pin)
    need(len(parent) == 70 and same(parent, I["parent_source70"])
         and same(parent[BUILDER], {key: I["fixed"]["builder"][key]
                                   for key in ("blob_sha", "bytes", "sha256")})
         and same(parent[MANIFEST], {key: I["fixed"]["before_manifest"][key]
                                    for key in ("blob_sha", "bytes", "sha256")}),
         "all70 parent identities derived from the fixed original contract and exact joint overlay")
    need(len(proof["ownership"]) == 4211 and proof["ownership"][FUNCTION] == UNIT_NAME,
         "complete original4211 ownership")
    need(len(C["products"]) == 56
         and {name for name in C["products"] if not name.endswith(".o")}
         == {"heptatorch", "link.request.bin", "manifest.json", "runtime.hepta"}
         and len([name for name in C["products"] if name.endswith(".o")]) == 52,
         "unchanged original52 object plus4 product roster, not observed build results")
    return C, J, H, proof, parent


def check_source(builder, source_root, source, custody):
    root = relative(source_root, SOURCE_ROOT.rstrip("/"))
    manifest = decode(source[MANIFEST])

    def bind(path, expected=None):
        path = Path(path)
        name = path.relative_to(source_root).as_posix()
        need(name in source, "builder requested a file outside the complete source70")
        raw = custody.read(path, identity(source[name]))
        if expected is not None:
            need(type(expected) is str and identity(raw)["sha256"] == expected,
                 "builder expected SHA equals whole physical input")
        return raw

    runtime, units, summary = builder.check_sources(manifest, root, bind)
    need(runtime == source[RUNTIME] and len(units) == summary["units_planned"] == 52
         and summary["functions"] == summary["complete_core_bodies_matched"] == 4211,
         "all52 physical units and4211 complete aggregate bodies checked by the original builder")
    return runtime, units, summary


def external_calls(builder, units):
    return sum(sum(target.decode("ascii") in parsed["imports"] for target in builder.CALL.findall(raw))
               for _, raw, parsed in units)


def unit_records(builder, units):
    return {entry["name"]: dict(
        identity=identity(raw), functions=parsed["functions"], blocks=parsed["blocks"],
        instructions=parsed["instructions"], signatures=len(parsed["signatures"]),
        imports=len(parsed["imports"]), exports=parsed["exports"],
        external_call_sites=external_calls(builder, [(entry, raw, parsed)]))
        for entry, raw, parsed in units}


def compare_complete_sources(builder, proof, before, after, before_units, after_units,
                             before_summary, after_summary):
    old, new = builder.parse_source(before[RUNTIME]), builder.parse_source(after[RUNTIME])
    need(old["definitions"].keys() == new["definitions"].keys()
         and len(old["definitions"]) == 4211
         and same(old["signatures"], new["signatures"])
         and old["imports"] == new["imports"] == {}
         and old["exports"] == new["exports"] == [],
         "complete4211 function set, signatures/effects, and aggregate envelope retained")
    changed = [name for name in old["definitions"] if old["definitions"][name] != new["definitions"][name]]
    need(changed == [FUNCTION], "exactly one changed complete aggregate function")
    need(same({key: old[key] for key in BEFORE_COUNTS}, BEFORE_COUNTS)
         and same({key: new[key] for key in AFTER_COUNTS}, AFTER_COUNTS),
         "complete runtime function/block/instruction counts")
    old_units = {entry["name"]: (raw, parsed) for entry, raw, parsed in before_units}
    new_units = {entry["name"]: (raw, parsed) for entry, raw, parsed in after_units}
    need(old_units.keys() == new_units.keys() and len(old_units) == 52,
         "same complete52 source-unit roster")
    ownership = {}
    for name in old_units:
        old_raw, a = old_units[name]
        new_raw, b = new_units[name]
        need(a["definitions"].keys() == b["definitions"].keys()
             and same(a["signatures"], b["signatures"])
             and same(a["imports"], b["imports"]) and a["exports"] == b["exports"],
             "every complete unit retains its declarations, ABI, imports, and exports")
        if name == UNIT_NAME:
            need(len(b["signatures"]) == 256 and b["functions"] == 94
                 and b["blocks"] == 1462 and b["instructions"] == 7010
                 and [function for function in a["definitions"]
                      if a["definitions"][function] != b["definitions"][function]] == [FUNCTION],
                 "only ua2019_entry changes in the exact full unit28; all original limits retained")
        else:
            need(old_raw == new_raw, "all other51 complete units byte-for-byte unchanged")
        for function, body in b["definitions"].items():
            if name not in builder.SUPPORT:
                need(function not in ownership and new["definitions"][function] == body,
                     "each aggregate body equals its unique full unit body")
                ownership[function] = name
    need(same(ownership, proof["ownership"])
         and before_summary["module_dependencies"] == after_summary["module_dependencies"]
         and before_summary["global_exports"] == after_summary["global_exports"],
         "all original function owners, complete module DAG, and global export population")
    old_calls, new_calls = external_calls(builder, before_units), external_calls(builder, after_units)
    need(old_calls == 22177 and new_calls == 22242 and new_calls - old_calls == 65,
         "all52 units' actual external source call-sites, distinct from physical relocations")
    old_records, new_records = unit_records(builder, before_units), unit_records(builder, after_units)
    need(old_records[UNIT_NAME]["external_call_sites"] == 1285
         and new_records[UNIT_NAME]["external_call_sites"] == 1350,
         "the sole changed unit accounts for the complete65 external call-site delta")
    for name in old_units:
        if name != UNIT_NAME:
            need(same(old_records[name], new_records[name]), "unchanged complete unit facts")
    return dict(
        changed_functions=changed, unchanged_functions=4210,
        complete_function_ownership=ownership,
        complete_unchanged_function_identities={name: identity(raw) for name, raw in old["definitions"].items()
                                              if name != FUNCTION},
        before_function=identity(old["definitions"][FUNCTION]),
        after_function=identity(new["definitions"][FUNCTION]),
        before52_unit_facts=old_records, after52_unit_facts=new_records,
        source_external_calls_before=old_calls, source_external_calls_after=new_calls,
        source_external_calls_delta=65, unchanged_unit_count=51,
        all_complete_signatures_imports_exports_and_module_dependencies_equal=True)


def calculate(repository, I, parent_source, custody):
    parent_source = Path(parent_source).absolute()
    C, J, handoff, proof, expected_parent = source_contract(repository, I, custody)
    parent = whole_tree(custody, parent_source, expected_parent)
    need(identity(parent[RUNTIME]) == BEFORE_RUNTIME
         and parent[UNIT] == fixed(repository, I, custody, "before_unit")
         and parent[MANIFEST] == fixed(repository, I, custody, "before_manifest")
         and parent[BUILDER] == fixed(repository, I, custody, "builder"),
         "complete original aggregate, unit28, manifest, and unchanged current builder")
    builder = load_module(parent[BUILDER], relative(parent_source, BUILDER), "empty_page_original_builder")
    need(same(builder.LIMITS, C["limits"]) and len(builder.LIMITS) == 14,
         "all14 original builder and native capacity/stack limits remain unchanged")
    _, units, summary = check_source(builder, parent_source, parent, custody)
    need(same({key: summary[key] for key in BEFORE_COUNTS}, BEFORE_COUNTS)
         and summary["source_sha256"] == BEFORE_RUNTIME["sha256"]
         and external_calls(builder, units) == 22177,
         "complete exact original joint6fa population")
    before = fixed(repository, I, custody, "before_function")
    after = fixed(repository, I, custody, "after_function")
    need(builder.parse_source(parent[RUNTIME])["definitions"][FUNCTION] == before
         and builder.parse_source(parent[UNIT], unit=True)["definitions"][FUNCTION] == before
         and before.split(b"\n", 1)[0] == after.split(b"\n", 1)[0],
         "same complete function preimage and full signature/effect/entry header")
    candidate = dict(parent)
    for name in (RUNTIME, UNIT):
        raw = parent[name]
        need(raw.count(before) == 1 and raw.count(after) == 0,
             "one exact full function preimage and no candidate body already present")
        changed = raw.replace(before, after, 1)
        need(changed.count(after) == 1 and changed.replace(after, before, 1) == raw,
             "complete forward and inverse replacement equals every original byte")
        candidate[name] = changed
    need(identity(candidate[RUNTIME]) == AFTER_RUNTIME
         and candidate[UNIT] == fixed(repository, I, custody, "after_unit"),
         "complete independently fixed candidate aggregate and unit28 identities")
    manifest = decode(parent[MANIFEST])
    derived = copy.deepcopy(manifest)
    derived["name"] += "-empty-page-reclaim-experimental-v1"
    derived["runtime"].update(AFTER_COUNTS)
    derived["runtime"]["sha256"] = AFTER_RUNTIME["sha256"]
    rows = [row for row in derived["units"] if row["name"] == UNIT_NAME]
    need(len(rows) == 1, "unique original unit28 manifest record")
    rows[0]["sha256"] = identity(candidate[UNIT])["sha256"]
    candidate[MANIFEST] = encode(derived)
    need(candidate[MANIFEST] == fixed(repository, I, custody, "after_manifest"),
         "complete fixed derived manifest")
    inverse = copy.deepcopy(derived)
    inverse["name"] = manifest["name"]
    inverse["runtime"] = copy.deepcopy(manifest["runtime"])
    for row in inverse["units"]:
        if row["name"] == UNIT_NAME:
            row["sha256"] = identity(parent[UNIT])["sha256"]
    need(encode(manifest) == parent[MANIFEST] and encode(inverse) == parent[MANIFEST],
         "complete canonical manifest inverse; every other record and expectation retained")
    need([name for name in sorted(parent) if parent[name] != candidate[name]] == list(CHANGED_FILES),
         "only runtime, unit28, and manifest change; all other67 complete source files retained")
    embedded = [name for name in parent if name.startswith("client/heptatorch/")]
    need(len(embedded) == 13 and all(parent[name] == candidate[name] for name in embedded),
         "all13 original embedded client files remain byte-identical")
    final_pins = copy.deepcopy(expected_parent)
    for name in CHANGED_FILES:
        final_pins[name] = identity(candidate[name])
    need(same(final_pins, I["candidate_source70"]), "exact declared final70 identities")
    remaining = copy.deepcopy(J["future_unchanged_object_expectations"])
    need(len(remaining) == 48 and UNIT_NAME + ".o" in remaining,
         "exact pre-existing48 original object expectations")
    del remaining[UNIT_NAME + ".o"]
    need(len(remaining) == 47 and same(remaining, I["future_unchanged_original_objects"])
         and all(same(pin, C["products"][name]) for name, pin in remaining.items()),
         "all47 surviving original object expectations retained solely as future compile gates")
    custody.stable()
    return C, parent, candidate, builder, units, summary, dict(
        fixed_handoff=I["fixed"]["handoff"],
        behavior_changes=copy.deepcopy(handoff["explicit_behavior_changes"]),
        handoff_remaining=copy.deepcopy(handoff["remaining"]),
        future_unchanged_original_objects=remaining,
        original_family_SOURCE_controls_reexecuted=False,
        original_family_native_or_oracle_populations_changed=False)


def selected_custody(repository, I, input_pin, parent_source, candidate, custody):
    paths = {str(relative(repository, pin["path"])) for pin in I["fixed_dependencies"]}
    paths.add(str(relative(repository, I["programs"]["apply"]["path"])))
    paths.add(input_pin["path"])
    paths.update(str(relative(parent_source, name)) for name in I["parent_source70"])
    paths.update(str(relative(candidate, name)) for name in I["candidate_source70"])
    need(paths <= custody.files.keys(), "complete selected physical dependency and source-output facts")
    return {path: copy.deepcopy(custody.files[path]) for path in sorted(paths)}


def verify_candidate(repository, I, input_pin, parent_source, candidate, custody):
    parent_source, candidate = Path(parent_source).absolute(), Path(candidate).absolute()
    C, parent, expected, builder, old_units, old_summary, scope = calculate(
        repository, I, parent_source, custody)
    actual = whole_tree(custody, candidate, I["candidate_source70"])
    need(actual == expected, "all70 physical candidate files equal the complete exact derivation")
    proof = decode(fixed(repository, I, custody, "original_source_proof"))
    runtime, units, summary = check_source(builder, candidate, actual, custody)
    need(identity(runtime) == AFTER_RUNTIME and same(builder.LIMITS, C["limits"]),
         "exact physically read candidate aggregate and unchanged14 builder limits")
    complete = compare_complete_sources(builder, proof, parent, actual, old_units, units,
                                       old_summary, summary)
    before = fixed(repository, I, custody, "before_function")
    after = fixed(repository, I, custody, "after_function")
    need(runtime.replace(after, before, 1) == parent[RUNTIME]
         and actual[UNIT].replace(after, before, 1) == parent[UNIT],
         "complete physical aggregate and unit28 inversion")
    custody.stable()
    return dict(
        schema=SOURCE_SCHEMA, status=SOURCE_STATUS, authority=AUTHORITY,
        actual_CPython_source_execution=True, input=copy.deepcopy(input_pin),
        parent_source=str(parent_source), candidate_source=str(candidate),
        parent_source70={name: identity(raw) for name, raw in parent.items()},
        after_source70={name: identity(raw) for name, raw in actual.items()},
        summary=summary, parent_summary=old_summary, all14_limits=copy.deepcopy(C["limits"]),
        changed_source_files=list(CHANGED_FILES), changed_owner_units=[UNIT_NAME],
        unchanged_source_files=67, unchanged_complete_source_units=51,
        aggregate_function_before=identity(before), aggregate_function_after=identity(after),
        complete_structural_comparison=complete, scope=scope,
        source_build_capacity_checks_complete=True,
        native_object_image_link_stack_limits_preserved_but_not_executed=True,
        physical_source_output_population=70,
        future_build_plan=dict(source_units=52, compiler_processes=52, linker_processes=1,
                               total_tool_processes=53, compared_products=56,
                               original_objects_with_retained_expectations=47,
                               no_physical_build_products_observed=True),
        no_external_client14_input_or_output=True, all13_embedded_client_files_unchanged=True,
        original_joint_producer_and_frozen_suites_unchanged=True,
        protocol_inputs_or_stale_handle_tests_added=False,
        all_selected_bytes_and_nine_fields_unchanged=True,
        complete_selected_custody=selected_custody(repository, I, input_pin, parent_source,
                                                 candidate, custody))


def put_report(path, value):
    raw = encode(value)
    need(len(raw) <= REPORT_LIMIT, "complete SOURCE report exceeds its fixed64MiB contract")
    path = Path(path)
    no_links(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "short complete report write")
        stream.flush()
        os.fsync(stream.fileno())
    check = Custody()
    need(check.read(path, identity(raw), REPORT_LIMIT) == raw, "complete report write/readback")
    return dict(path=str(path), **identity(raw))


def read_source_report(repository, I, input_pin, parent_source, output, custody):
    output = Path(output).absolute()
    candidate = output / "candidate"
    names = ["REPORT.json"] + ["candidate/" + name for name in I["candidate_source70"]]
    need(inventory(output) == sorted(names), "exact70 candidate files plus one complete report")
    path = output / "REPORT.json"
    raw = custody.read(path, limit=REPORT_LIMIT)
    saved = decode(raw)
    reread = verify_candidate(repository, I, input_pin, parent_source, candidate, custody)
    need(same(saved, reread) and raw == encode(reread),
         "complete original SOURCE report equals independent full physical rederivation")
    custody.read(path, identity(raw), REPORT_LIMIT)
    custody.stable()
    need(inventory(output) == sorted(names), "complete stopped SOURCE output roster unchanged")
    return dict(schema="heptatorch.empty-page-reclaim.stopped-source.v1", status=READ_STATUS,
                report=dict(path=str(path), **identity(raw)), value=saved,
                complete_source70={name: dict(path=str(relative(candidate, name)), **pin)
                                   for name, pin in saved["after_source70"].items()},
                all71_output_files_whole_read=True, authority=AUTHORITY)


def run(repository, I, input_pin, parent_source, output, custody):
    parent_source, output = Path(parent_source).absolute(), Path(output).absolute()
    no_links(output.parent)
    need(not output.exists() and not output.is_symlink(), "fresh SOURCE output root")
    for root in (repository, parent_source):
        need(output != root and output not in root.parents and root not in output.parents,
             "disjoint checkout, original source, and output trees")
    output.mkdir(parents=True, mode=0o700)
    try:
        _, _, expected, _, _, _, _ = calculate(repository, I, parent_source, custody)
        candidate = output / "candidate"
        for name, raw in expected.items():
            put(relative(candidate, name), raw)
        report = verify_candidate(repository, I, input_pin, parent_source, candidate, custody)
        put_report(output / "REPORT.json", report)
        return read_source_report(repository, I, input_pin, parent_source, output, custody)
    except BaseException as error:
        failure = dict(schema=SOURCE_SCHEMA, status="FAIL", authority=AUTHORITY,
                       error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc(), input=copy.deepcopy(input_pin),
                       parent_source=str(parent_source), output=str(output),
                       partial_output_files=inventory(output))
        try:
            put_report(output / "FAILURE.json", failure)
        except BaseException as retention_error:
            print("failure retention error: " + repr(retention_error), file=sys.stderr, flush=True)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "source", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args(argv)
    custody = Custody()
    repository, I, input_pin = bind_input(args.repository, args.input, args.input_sha256,
                                        custody, __file__)
    operation = run if args.mode == "run" else read_source_report
    result = operation(repository, I, input_pin, Path(args.source).absolute(),
                       Path(args.output).absolute(), custody)
    print(json.dumps(dict(schema=result["schema"], status=result["status"],
                          report=result["report"], source_files=len(result["complete_source70"]),
                          summary=result["value"]["summary"], authority=AUTHORITY),
                     sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
