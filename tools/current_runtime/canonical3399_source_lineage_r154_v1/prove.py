"""Independent complete 3399 source lineage and physical cold-product readback.

Only source modules, immutable reports and completed files are read. This proof
does not compile or execute a native application, run Torch, attach to a process,
or claim a runtime calling-convention/observer qualification.
"""
import argparse
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import sys
import types
import zlib

AUDIT = {"process_attempts": 0, "network_attempts": 0}
SOURCE = dict(bytes=11141987, sha256="41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c")
PARENT = dict(bytes=11133315, sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")
NATIVE = dict(bytes=12550144, sha256="262adf3c7f3a2e68fd1bc0fa5b9960809470dfd1a2068528c8b8ce9e79ea40d3")
CHANGED = {"binary", "f64binaryad_node_valid", "f64binaryad_saved_check", "f64binaryad_backward"}
ADDED = {"f64divad_divide_tensor"}
OWNERS = dict(bytes=21232, sha256="deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67")


def need(value, why):
    if not value:
        raise ValueError(why)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def file_read(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1,
         "regular single-link complete input: " + str(path))
    raw = path.read_bytes()
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == first.st_size and all(getattr(first, k) == getattr(last, k) for k in fields),
         "entire unchanged input read")
    return raw


def function(raw, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def audit(event, values):
    if event.startswith("subprocess.") or event in (
            "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.posix_spawnp", "os.exec"):
        AUDIT["process_attempts"] += 1
        raise RuntimeError("source/data-only proof forbids child execution")
    if event.startswith("socket."):
        AUDIT["network_attempts"] += 1
        raise RuntimeError("source/data-only proof forbids network execution")


def exact_edits(before, after, edits):
    forward, backward = before, after
    for row in edits:
        a, b = row["before"].encode(), row["after"].encode()
        need(forward.count(a) == row["count"], "every complete forward replacement census")
        forward = forward.replace(a, b, row["count"])
    for row in reversed(edits):
        a, b = row["before"].encode(), row["after"].encode()
        need(backward.count(b) == row["count"], "every complete inverse replacement census")
        backward = backward.replace(b, a, row["count"])
    need(forward == after and backward == before, "all original bytes restored in both directions")


def elf_container(raw):
    need(pin(raw) == NATIVE and len(raw) >= 64, "entire fixed actual ELF bytes")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", raw, 0)
    ident, typ, machine, version, entry, phoff, shoff, flags, ehsize, phsize, phnum, shsize, shnum, shstr = header
    need(ident[:7] == b"\x7fELF\x02\x01\x01" and typ == 2 and machine == 62 and version == 1,
         "actual little-endian ELF64 x86-64 executable container")
    need(ehsize == 64 and phsize == 56 and 1 <= phnum <= 64
         and phoff + phsize * phnum <= len(raw), "complete program-header table")
    loads = []
    for i in range(phnum):
        kind, permissions, offset, virtual, physical, files, memory, alignment = struct.unpack_from(
            "<IIQQQQQQ", raw, phoff + i * phsize)
        need(offset + files <= len(raw), "every full file-backed segment")
        if kind == 1:
            need(files <= memory and alignment in (0, 1) or
                 kind == 1 and files <= memory and alignment & (alignment - 1) == 0,
                 "complete load extent and power-of-two alignment")
            loads.append((permissions, virtual, files, memory))
    need(loads and any(permissions & 1 and virtual <= entry < virtual + files
                       for permissions, virtual, files, memory in loads),
         "ELF entry is within a complete executable file-backed segment")
    return dict(format="ELF64", endian="little", machine="x86_64", object_type="executable",
        program_headers=phnum, load_segments=len(loads),
        section_headers=shnum, complete_header_and_file_extents_checked=True,
        actual_runtime_call_ABI_proved=False, process_or_debugger_used=False)


def prove(root, freeze_sha256, output):
    root = Path(root).resolve(strict=True)
    output = Path(output).absolute()
    need(not output.exists(), "fresh independent proof output")
    frozen_raw = file_read(root / "freeze.json")
    need(pin(frozen_raw)["sha256"] == freeze_sha256, "whole immutable input manifest")
    frozen = json.loads(frozen_raw)
    observed = {}
    def read(name):
        need(name in frozen["files"] and not Path(name).is_absolute()
             and ".." not in Path(name).parts, "declared complete relative input")
        path = root / name
        need(path.resolve(strict=True) == path, "no input path aliases")
        raw = file_read(path)
        need(pin(raw) == frozen["files"][name], "entire frozen input: " + name)
        observed[name] = pin(raw)
        return raw
    for name in frozen["files"]:
        read(name)
    def obj(name):
        return json.loads(read(name))
    def module(name):
        raw = read(name)
        key = "owner154_lineage_" + hashlib.sha256(name.encode()).hexdigest()
        value = types.ModuleType(key)
        value.__file__ = str(root / name)
        sys.modules[key] = value
        exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
        return value
    sys.addaudithook(audit)
    archives = obj("inputs/source-archives.json")
    def source(name):
        item = archives[name]
        encoded_source = b"".join(read("inputs/" + p["path"]) for p in item["parts"])
        need(pin(encoded_source) == item["base64"], "whole source transport text")
        packed = base64.b64decode(encoded_source.strip(), validate=True)
        need(pin(packed) == item["gzip"], "whole source gzip")
        decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
        raw = decoder.decompress(packed, item["source"]["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
             "single whole source gzip, CRC and EOF")
        raw += decoder.flush()
        need(pin(raw) == item["source"], "every complete decoded source byte")
        return raw
    current = source("actual3399.hepta")
    parent = source("actual3398.hepta")
    canonical = source("canonical800.hepta")
    need(pin(current) == SOURCE and pin(parent) == PARENT, "exact whole source and parent")
    original = module("inputs/original-transition.py")
    previous = module("inputs/parent-transition.py")
    transition = module("transition3399.py")
    restore_body = function(read("inputs/original-transition.py"), "restore")
    for name in ("inputs/parent-a38-transition.py", "inputs/parent-transition.py", "transition3399.py"):
        need(function(read(name), "restore") == restore_body, "all original restore bytes unchanged")
    own_inverse = obj("whole-helper-inverse.json")
    before, after = read("inputs/parent-transition.py"), read("transition3399.py")
    need(own_inverse["original"] == pin(before) and own_inverse["effective"] == pin(after)
         and own_inverse["original_text"].encode() == before
         and own_inverse["effective_text"].encode() == after,
         "complete new helper source relation")
    exact_edits(before, after, own_inverse["edits"])
    old_inverse = obj("inputs/parent-helper-inverse.json")
    need(old_inverse["previous29"] == pin(read("inputs/parent-a38-transition.py"))
         and old_inverse["effective"] == pin(before), "whole previous helper lineage")
    exact_edits(read("inputs/parent-a38-transition.py"), before, old_inverse["edits"])
    oldest_inverse = obj("inputs/parent-a38-helper-inverse.json")
    exact_edits(read("inputs/original-transition.py"), read("inputs/parent-a38-transition.py"),
                oldest_inverse["replacements"])
    old = transition.bodies(parent, 3398)
    new = transition.bodies(current, 3399)
    need({n for n in old if old[n] != new[n]} == CHANGED
         and set(new) - set(old) == ADDED
         and sum(old[n] == new[n] for n in old) == 3394,
         "exact four replacements, one addition and all3394 other whole bodies")
    inverse_raw = read("inputs/whole-function-inverses.json")
    inverse = json.loads(inverse_raw)
    admission = obj("inputs/new-source-admission.json")
    need(pin(inverse_raw) == admission["whole_function_inverses"]
         and set(inverse) == CHANGED | ADDED, "all complete function inverses")
    restored = dict(new)
    for name, row in inverse.items():
        before, after = row["original_text"].encode(), row["effective_text"].encode()
        need(pin(before) == row["original"] and pin(after) == row["effective"]
             and new[name] == after and row["complete_inverse"] is True,
             "complete immediate source relation: " + name)
        exact_edits(before, after, row["edits"])
        if name in ADDED:
            need(row["added"] is True and before == old["half_div_tensor"],
                 "new helper is derived from the complete original division body")
            del restored[name]
        else:
            need(row["added"] is False and before == old[name], "entire original parent body")
            restored[name] = before
    need(list(restored) == list(old) and transition.HEADER + b"".join(restored.values()) == parent,
         "whole current source inverses to the exact complete parent in order")
    helper_calls = set(x.decode() for x in re.findall(
        rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', new["f64divad_divide_tensor"]))
    need(helper_calls <= set(old) and all(old[n] == new[n] for n in helper_calls),
         "every new division-helper callee remains byte-identical")
    preserved = ("record_body", "ranknmmad3128_previous_tensor_row_release",
                 "ranknmmad3128_previous_dtype_original_graph_node_release", "f64subad_negate_seed")
    for name in preserved:
        need(old[name] == new[name], "complete existing recording/release/negation body unchanged")
    S = module("inputs/gates/basis-source-checker.py")
    V = module("inputs/gates/basis-ssa-slot-checker.py")
    P = module("inputs/gates/basis-dense-parser.py")
    A = module("inputs/gates/basis-call-checker.py")
    provenance = []
    for name, body in new.items():
        S.check_function(name, body)
        maximum = V.highest_slot(body)
        need(maximum <= 2047, "original complete SSA slot limit")
        provenance.append(dict(function=name, before=pin(old[name]) if name in old else None,
            after=pin(body), changed=name not in old or old[name] != body, highest_ssa_slot=maximum))
    parsed = P.parse_source(current)
    need(parsed["definitions"] == new and not parsed["imports"] and not parsed["exports"],
         "entire original strict dense parser")
    metrics = {key: parsed[key] for key in ("functions", "blocks", "instructions")}
    call_abi = A.check_calls({n: b.decode() for n, b in old.items()},
                             {n: b.decode() for n, b in new.items()})
    need(metrics == admission["strict_original_parser"]
         and call_abi == admission["original_call_ABI_and_DAG"]
         and len(provenance) == admission["all_original_SSA_function_checks"] == 3399
         and max(x["highest_ssa_slot"] for x in provenance) == admission["highest_SSA_slot"],
         "all original whole-source SSA, call ABI, DAG and dense obligations")
    need(encoded(provenance) == read("inputs/original-function-provenance.json")
         and pin(encoded(provenance)) == admission["function_provenance"],
         "every complete original per-function provenance record")
    pair_raw = read("inputs/local-paired-report.json")
    pair = json.loads(pair_raw)
    need(pair["status"] == "PASS_COMPLETE_PAIRED_COLD_BUILD"
         and pair["source"] == SOURCE and pair["native"] == NATIVE
         and pair["functions"] == 3399 and pair["partition_units"] == 29
         and pair["product_count"] == 94 and pair["complete_products_identical"] is True,
         "exact actual completed local paired build")
    cold_root = Path(frozen["external_cold_root"])
    first, second = obj("inputs/local-first-build.json"), obj("inputs/local-second-build.json")
    product_sets = {}
    physical_products = {}
    cold_report_records = {}
    for label, suffix, build in (("native-first", "first", first), ("native-second", "second", second)):
        build_raw = read("inputs/local-" + suffix + "-build.json")
        products_raw = read("inputs/local-" + suffix + "-products.json")
        products = json.loads(products_raw)
        need(pair["builds"][label]["build"] == pin(build_raw)
             and pair["builds"][label]["products"] == pin(products_raw)
             and build["status"] == "PASS_NATIVE_BUILD_ONLY"
             and build["source_sha256"] == SOURCE["sha256"]
             and build["native_sha256"] == NATIVE["sha256"]
             and build["native_bytes"] == NATIVE["bytes"]
             and build["functions"] == 3399
             and build["units_planned"] == len(build["units"]) == 29
             and build["link_exit"] == 0 and len(products) == 94,
             "both complete actual source/object/link build records")
        need(all(row["compiler_exit"] == row["compiler_stderr_bytes"] == 0
                 for row in build["units"]), "all29 original object compilation records")
        directory = cold_root / label
        need(file_read(directory / "build.json") == build_raw,
             "actual original physical build report equals archived bytes")
        cold_report_records[str(directory / "build.json")] = pin(build_raw)
        actual = {}
        for name, expected in products.items():
            p = PurePosixPath(name)
            need(not p.is_absolute() and str(p) == name and ".." not in p.parts,
                 "exact relative physical product path")
            path = directory / name
            need(path.resolve(strict=True) == path, "physical product is not an alias")
            raw = file_read(path)
            row = dict(**pin(raw), mode=stat.S_IMODE(path.lstat().st_mode))
            need(row == expected, "each complete physical product bytes and mode")
            actual[name] = row
            physical_products[str(path)] = row
        need(file_read(directory / "runtime.hepta") == current
             and pin(file_read(directory / "owners.hepta")) == OWNERS
             and pin(file_read(directory / "heptatorch")) == NATIVE,
             "entire actual aggregate, Owner and ELF inputs")
        for row in build["units"]:
            need(products[row["name"] + ".o"]["sha256"] == row["object_sha256"]
                 and products[row["name"] + ".o"]["bytes"] == row["object_bytes"]
                 and products[row["name"] + ".hepta"]["sha256"] == row["source_sha256"],
                 "all actual object units bind full physical source and object bytes")
        product_sets[label] = actual
    need(first["units"] == second["units"] and product_sets["native-first"] == product_sets["native-second"],
         "all29 units and all94 physical product bytes/modes equal")
    need(len(physical_products) == 188, "all products of both independent cold builds")
    elf = elf_container(file_read(cold_root / "native-first/heptatorch"))
    manifest_raw = read("inputs/local-manifest.json")
    partition_raw = read("inputs/local-partition.json")
    need(pin(manifest_raw)["sha256"] == first["manifest_sha256"] == second["manifest_sha256"]
         and pin(partition_raw) == pair["partition"], "whole source partition and manifest")
    order = [x["name"] for x in first["units"]]
    need(len(set(order)) == 29, "all complete distinct object units")
    profile = dict(schema="heptatorch.source-lineage.actual-local-paired-build-profile.r154.v1",
        source_sha256=SOURCE["sha256"], functions=3399, units=29, native_sha256=NATIVE["sha256"],
        object_order=order, object_sha256={r["name"]: r["object_sha256"] for r in first["units"]},
        build_directory=str(cold_root / "native-first"), second_build_directory=str(cold_root / "native-second"),
        build_sha256=pin(read("inputs/local-first-build.json"))["sha256"],
        second_build_sha256=pin(read("inputs/local-second-build.json"))["sha256"],
        source_manifest=str(cold_root / "partition/manifest.json"),
        manifest_sha256=pin(manifest_raw)["sha256"],
        source_partition_proof_path=str(cold_root / "partition/partition.json"),
        source_partition_proof_sha256=pin(partition_raw)["sha256"],
        paired_native_report_sha256=pin(pair_raw)["sha256"],
        source_inverse_sha256=pin(read("inputs/new-source-admission.json"))["sha256"],
        physical_build_products_reverified_here=True,
        historical_native_PASS_transferred=False, numerical_qualification_granted=False)
    parent_contract = obj("inputs/parent-contract.json")
    parent_delta = transition.HEADER + b"".join(old[n] for n in old
        if n in set(parent_contract["changed"]) | set(parent_contract["added"]))
    parent_restored, parent_proof = original.restore(parent, canonical, parent_delta, parent_contract)
    need(parent_restored == canonical and parent_proof == obj("inputs/parent-complete-canonical800-inverse.json"),
         "complete parent canonical800 inverse actually reexecuted unchanged")
    contract, delta, current_inverse = transition.create(canonical, current, profile, admission)
    recovered, original_inverse = original.restore(current, canonical, delta, contract)
    need(recovered == canonical and original_inverse == current_inverse,
         "whole original restore executed on the new complete source and contract")
    cpp = read("inputs/fixed215-FunctionsManual.cpp")
    yaml = read("inputs/fixed215-derivatives.yaml")
    need(pin(cpp) == admission["fixed215_source"]["manual"]
         and pin(yaml) == admission["fixed215_source"]["derivatives"],
         "whole actual fixed215 derivative source bytes")
    need(b"auto result = grad / other.conj();" in cpp
         and b"auto result = -grad * ((self / other) / other).conj();" in cpp,
         "recorded actual real-F64 no-rounding derivative order remains present")
    for name, expected in physical_products.items():
        path = Path(name)
        need(dict(**pin(file_read(path)), mode=stat.S_IMODE(path.lstat().st_mode)) == expected,
             "every whole physical product and mode independently reread")
    for name, expected in cold_report_records.items():
        need(pin(file_read(Path(name))) == expected, "both complete original build reports reread")
    for name, expected in list(observed.items()):
        need(pin(read(name)) == expected, "every whole frozen source input reread")
    need(AUDIT == {"process_attempts": 0, "network_attempts": 0},
         "no external execution or network attempts")
    output.mkdir(mode=0o700, parents=True)
    outputs = {}
    def save(name, raw):
        path = output / name
        with path.open("xb") as stream:
            stream.write(raw)
        need(file_read(path) == raw, "entire proof output reread")
        outputs[name] = pin(raw)
    save("source-transition.json", encoded(contract))
    save("complete-canonical800-inverse.json", encoded(current_inverse))
    save("source-delta.hepta.gz.b64", base64.b64encode(gzip.compress(delta, compresslevel=9, mtime=0)) + b"\n")
    save("actual-build-profile.json", encoded(profile))
    save("complete-physical-products.json", encoded(physical_products))
    save("complete-function-provenance.json", encoded(provenance))
    source_relation = dict(source=SOURCE, parent=PARENT, changed_functions=sorted(CHANGED),
        added_functions=sorted(ADDED), unchanged_parent_functions=3394,
        whole_parent_order_and_bytes_restored=True, original_new_helper_template="half_div_tensor",
        complete_new_helper_callees_unchanged=sorted(helper_calls),
        complete_recording_release_and_negation_bodies_unchanged=list(preserved),
        complete_immediate_inverses=pin(inverse_raw),
        whole_original_restore_source=pin(restore_body),
        fixed_actual_reference_derivative_sources=dict(manual=pin(cpp), derivatives=pin(yaml)),
        independently_measured_numerical_equivalence=False)
    save("complete-source-relation.json", encoded(source_relation))
    report = dict(current_inverse, status="PASS_CANONICAL3399_WHOLE_SOURCE_AND_ALL188_COLD_PRODUCTS",
        whole_parent_canonical_inverse_reexecuted=True,
        whole_original_helper_inverse_chain_preserved=True,
        complete_original_restore_source=pin(restore_body),
        complete_immediate_parent_inverse=pin(inverse_raw),
        all_original_SSA_function_checks=3399, strict_original_parser=metrics,
        original_call_ABI_and_DAG=call_abi, highest_SSA_slot=max(x["highest_ssa_slot"] for x in provenance),
        complete_unchanged_parent_functions=3394,
        physical_cold_products_reverified=188, products_per_build=94, partition_units=29,
        complete_both_product_sets_and_modes_identical=True,
        complete_actual_ELF=NATIVE, ELF_container=elf,
        actual_runtime_call_ABI_proved=False,
        actual_component_admission=pin(read("inputs/new-source-admission.json")),
        frozen_inputs=pin(frozen_raw), all_complete_inputs=observed,
        outputs=dict(outputs), audit=dict(AUDIT), all_inputs_reread_unchanged=True,
        native_compiler_or_application_executed_here=False, Torch_executed_here=False,
        process_attached_or_debugger_used=False, independent_remote_build_qualified_here=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    save("report.json", encoded(report))
    save("output-index.json", encoded(outputs))
    return report


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated checked source/data-only process")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = prove(Path(__file__).resolve().parent, args.freeze_sha256, args.output)
    print(json.dumps({k: result[k] for k in (
        "status", "source_sha256", "functions", "canonical_functions",
        "unchanged_functions", "all_original_SSA_function_checks",
        "strict_original_parser", "physical_cold_products_reverified", "audit")}, sort_keys=True))


if __name__ == "__main__":
    main()

