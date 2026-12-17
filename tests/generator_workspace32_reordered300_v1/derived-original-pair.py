#!/usr/bin/env python3
"""Read both actual ABI32 cold builds, every input and every native byte stream."""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import stat
import struct
import sys

PRODUCER_SHA = "a2579f922e145cdf24ce9a00e3783279855538737df0f134021ec70c5817d440"
PRODUCTS = {
    "runtime": (421888, "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89",
                "e822bff94e5ea46d1e8ca5a7bd46c1f42b1b91300d53774c308a937c75a1f900"),
    "session": (446464, "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb",
                "e1094d16a229b896e6579a59a3def35dd57fa513da5e253da24c1aecffc9f9a5"),
}
PROCESS_FIELDS = {
    "name", "argv", "tool_sha256", "input_bytes", "input_sha256", "directory",
    "timeout_seconds", "environment", "started", "stdout_EOF", "stderr_EOF",
    "timed_out", "descendant_processes_expected", "pid", "exit_code",
    "stdout_bytes", "stdout_sha256", "stderr_bytes", "stderr_sha256", "elapsed_seconds",
}
REPORT_FIELDS = {
    "ABI59_qualified", "Generator131_qualified", "all_inputs_unchanged",
    "application_executed", "application_image_limit", "bootstrap_source_proof",
    "full_pytorch_rewrite_complete", "input_bytes", "inputs",
    "loaded_authoring_modules", "native_tool_processes", "processes", "products",
    "schema", "source_proofs", "status", "tool_stack_bytes", "tool_workspace_bytes",
    "upstream_commit", "image16_derivation", "workspace32_derivation",
    "native_tool_identity_locked", "previous_failed_link_reclassified",
}

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "duplicate JSON member " + str(key))
        result[key] = value
    return result

def parsed(raw):
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

class Files:
    def __init__(self):
        self.rows = {}
    def read(self, path):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "ordinary canonical path " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular file")
        raw = path.read_bytes()
        after = path.lstat()
        attrs = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        identity = {key: getattr(after, key) for key in attrs}
        need(identity == {key: getattr(before, key) for key in attrs}, "stable whole read")
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode), physical=identity)
        need(self.rows.setdefault(str(path), row) == row, "same full bytes and physical identity")
        return raw
    def pin(self, path):
        self.read(path)
        return self.rows[str(Path(path).absolute())]
    def finish(self):
        for path in list(self.rows):
            self.read(path)

def content_pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def pin3(row):
    return {key: row[key] for key in ("bytes", "sha256", "mode")}

def load(raw, path, name):
    module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def bind_pair(first, second, *, producer, upstream, stack, support):
    files = Files()
    reader_sources = {str(path): files.pin(path) for path in (_PAIR_ORIGINAL, _PAIR_WRAPPER, _PAIR_EDITS)}
    need(reader_sources[str(_PAIR_ORIGINAL)]["sha256"] == _PAIR_ORIGINAL_SHA
         and reader_sources[str(_PAIR_WRAPPER)]["sha256"] == _PAIR_WRAPPER_SHA
         and reader_sources[str(_PAIR_EDITS)]["sha256"] == _PAIR_EDITS_SHA,
         "whole original and exact successor pair-reader source bytes")
    producer, upstream, stack, support = [Path(p).resolve(strict=True)
                                          for p in (producer, upstream, stack, support)]
    roots = [Path(p).resolve(strict=True) for p in (first, second)]
    need(roots[0] != roots[1] and not roots[0].is_relative_to(roots[1])
         and not roots[1].is_relative_to(roots[0]), "two distinct cold directories")
    producer_raw = files.read(producer)
    need(sha(producer_raw) == PRODUCER_SHA, "complete frozen native producer")
    W = load(producer_raw, producer, "generator131_frozen_workspace32_builder")
    need(sha(files.read(W.INPUT32)) == W.INPUT32_SHA
         and sha(files.read(W.IMAGE16)) == W.IMAGE16_SHA,
         "both complete predecessor producer sources")
    previous, derived_producer, workspace_proof = W.derive()
    need(sha(derived_producer) == "fa4d57d92bd80b72c3649e135a02687792254223c93442c4f7c179215348f969",
         "exact complete executed v2 derived producer")
    source_path = W.HERE / "source.py"
    source_raw = files.read(source_path)
    need(sha(source_raw) == "384e11dbe859d03adaad2f5dd3148274a3b5099b3ce91d272aef668011d8a7da",
         "complete nine-instruction workspace derivation")
    source = load(source_raw, source_path, "generator131_workspace32_source_derivation")
    B = load(derived_producer, W.INPUT32, "generator131_complete_workspace32_native_producer")

    official_raw = files.read(upstream / "docs/HIA_SELFHOST_CORE_SUPPORT.json")
    need(sha(official_raw) == B.CONTRACT, "whole official upstream source contract")
    official = parsed(official_raw)["source_identity"]["files"]
    expected_inputs = {str(producer), str(W.INPUT32), str(W.IMAGE16), str(source_path),
                       str(upstream / "docs/HIA_SELFHOST_CORE_SUPPORT.json"),
                       str(support / "tools/stack_budget/profile.json"),
                       str(support / "tools/stack_budget/startup.py"),
                       str(stack / "native/stack-module-compiler"),
                       str(stack / "native/stack-linker-linker")}
    for rel, wanted in official.items():
        if rel.startswith(("hepta/", "tools/")) and rel.endswith(".py"):
            path = upstream / rel
            need(sha(files.read(path)) == wanted, "whole fixed upstream source " + rel)
            expected_inputs.add(str(path))
    for label in ("runtime", "session"):
        expected_inputs.add(str(stack / ("native/stack-linker-" + label)))
        for name in ("source.hepta", "authoring.txt", "startup-prefix.bin", "startup-authoring.txt"):
            expected_inputs.add(str(stack / ("sources/linker-" + label) / name))
    for name in ("source.hepta", "authoring.txt", "startup-prefix.bin"):
        expected_inputs.add(str(stack / "sources/linker-linker" / name))
    for path in sorted(expected_inputs):
        files.read(path)
    profile = parsed(files.read(support / "tools/stack_budget/profile.json"))
    need(sha(files.read(support / "tools/stack_budget/profile.json")) == B.PROFILE
         and profile["upstream_commit"] == B.UPSTREAM, "entire old tool profile")
    startup_raw = files.read(support / "tools/stack_budget/startup.py")
    need(sha(startup_raw) == B.STARTUP, "frozen startup generator")
    startup = load(startup_raw, support / "tools/stack_budget/startup.py", "generator131_pair_startup")
    sys.path.insert(0, str(upstream))
    try:
        from tools import generate_hia_native_filter as filter_generator
        from tools.generate_hia_selfhost import compact_authoring_cfg, total_scalar_functions
        from tools.generate_hia_elf_linker import LinkerBuilder
        from hepta.hia_agent_assembly import render_assembly, assemble_program
        def render(authoring):
            nodes = ast.parse(authoring).body
            need(all(isinstance(n, ast.FunctionDef) for n in nodes), "only complete functions")
            names = {n.name: "f" + str(i) for i, n in enumerate(nodes)}
            sigs = {n.name: ([x.annotation.id for x in n.args.args], n.returns.id) for n in nodes}
            total = total_scalar_functions(nodes)
            functions = []
            for n in nodes:
                builder = LinkerBuilder(n, names, sigs, total)
                builder.statements(n.body)
                functions.append(dict(name=names[n.name], params=[builder.param(v) for v in builder.params],
                    returns=[builder.returns], effects=["read","write","trap"], entry="b0", blocks=builder.blocks))
            doc = compact_authoring_cfg(dict(schema="hepta.hia.program.v8", module="stack_budget_linker", functions=functions))
            raw = render_assembly(doc).encode()
            need(assemble_program(raw).as_dict() == doc, "whole HIA authoring roundtrip")
            return raw
        base = stack / "sources/linker-linker"
        authoring = files.read(base / "authoring.txt").decode()
        need(sha(authoring.encode()) == B.BOOT_AUTHORING
             and render(authoring) == files.read(base / "source.hepta")
             and sha(files.read(base / "source.hepta")) == B.BOOT_SOURCE, "whole original bootstrap source")
        old_prefix, _, _, _ = startup.filter_prefix(filter_generator, B.STACK_BYTES, 16 << 20, 8 << 20)
        need(old_prefix == files.read(base / "startup-prefix.bin"), "entire original bootstrap prefix")
        prefix, hole, layout, prefix_authoring = startup.filter_prefix(
            filter_generator, B.STACK_BYTES, B.WORK_BYTES, B.INPUT_BYTES)
        header = ["def headers(o:mutbuf, w:mutbuf) -> u64:"]
        for at in range(0, len(prefix), 8):
            block = prefix[at:at+8]
            header.append(f"    write(o, {at}, {int.from_bytes(block,'little')}, {len(block)})")
        header += ["    put(o, 96, get(w, 64))", "    put(o, 104, get(w, 64))",
                   f"    write(o, {hole}, get(w, 88) - {hole+4}, 4)", "    return 0"]
        old_header = ast.get_source_segment(authoring, next(n for n in ast.parse(authoring).body if n.name == "headers"))
        new_header = "\n".join(header)
        need(authoring.count(old_header) == 1, "one whole bootstrap function")
        new_authoring = authoring.replace(old_header, new_header, 1)
        need(new_authoring.replace(new_header, old_header, 1) == authoring, "complete bootstrap inverse")
        a = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(authoring).body}
        b = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(new_authoring).body}
        need(a.keys() == b.keys() and [n for n in a if a[n] != b[n]] == ["headers"],
             "sole bootstrap headers adaptation")
        sources = {"bootstrap-authoring.txt": new_authoring.encode(),
                   "bootstrap-prefix.bin": prefix,
                   "bootstrap-startup-authoring.txt": prefix_authoring.encode(),
                   "bootstrap.hepta": B.exported(render(new_authoring))}
        proofs = {}
        for label, (old_sha, old_image) in B.OLD.items():
            path = stack / ("sources/linker-" + label)
            old_source = files.read(path / "source.hepta")
            old_auth = files.read(path / "authoring.txt")
            need(sha(old_source) == old_sha and render(old_auth.decode()) == old_source,
                 "whole original ABI source and authoring " + label)
            wide, workspace32_scope = source.widen(old_source, label, previous.widen)
            need(sha(wide) == PRODUCTS[label][2], "fixed derived ABI source")
            sources[label + "-original.hepta"] = B.exported(old_source)
            sources[label + "-input32.hepta"] = B.exported(wide)
            need(sha(files.read(stack / ("native/stack-linker-" + label))) == old_image,
                 "original whole ABI executable")
            for filename, key in (("authoring.txt","authoring_sha256"),
                                  ("startup-prefix.bin","startup_prefix_sha256"),
                                  ("startup-authoring.txt","startup_authoring_sha256")):
                need(sha(files.read(path / filename)) == profile["linkers"][label][key], "original profile input")
            base_source_proof = dict(original_source_sha256=old_sha, original_native_sha256=old_image,
                derived_source_sha256=sha(wide),
                exported_original_source_sha256=sha(B.exported(old_source)),
                exported_derived_source_sha256=sha(B.exported(wide)),
                complete_source_inverse_exact=True, whole_original_authoring_roundtrip_exact=True)
            overlap = set(base_source_proof) & set(workspace32_scope)
            need(overlap == {"original_source_sha256", "derived_source_sha256"}
                 and all(base_source_proof[key] == workspace32_scope[key] for key in overlap),
                 "independent complete original and derived source pins agree")
            proofs[label] = {**base_source_proof, **workspace32_scope}
        loaded = {}
        for module in tuple(sys.modules.values()):
            filename = getattr(module, "__file__", None)
            if filename:
                p = Path(filename).resolve()
                if p.is_relative_to(upstream):
                    rel = str(p.relative_to(upstream))
                    need(rel in official and sha(files.read(p)) == official[rel], "every actual authoring module")
                    loaded[rel] = official[rel]
    finally:
        need(sys.path.pop(0) == str(upstream), "restore reader import path")
    bootstrap_proof = dict(original_source_sha256=B.BOOT_SOURCE,
        original_authoring_sha256=B.BOOT_AUTHORING, changed_functions=["headers"],
        whole_authoring_inverse_exact=True, source_sha256=sha(sources["bootstrap.hepta"]),
        emitted_input_bytes=B.INPUT_BYTES, emitted_workspace_bytes=B.WORK_BYTES,
        emitted_stack_bytes=B.STACK_BYTES, filter_layout=layout)
    compiler = stack / "native/stack-module-compiler"
    old_linker = stack / "native/stack-linker-linker"
    need(sha(files.read(compiler)) == B.COMPILER and sha(files.read(old_linker)) == B.TOOL_LINKER,
         "both complete native original tools")
    names = ["compile-bootstrap", "link-bootstrap"]
    for label in B.OLD:
        names += ["compile-original-" + label, "link-original-" + label,
                  "compile-input32-" + label, "link-input32-" + label]
    all_pids = set()
    results = []
    product_bytes = []
    for root in roots:
        report_raw = files.read(root / "build.json")
        report = parsed(report_raw)
        need(set(report) == REPORT_FIELDS and report["schema"] == "heptatorch.generator131.abi-linkers-input32-image16-workspace32.build.v2"
             and report["status"] == "PASS_TWO_UNPINNED_NATIVE_ABI_IMAGE16_WORKSPACE32_DISCOVERY_BUILDS", "exact completed native build schema")
        need(report["all_inputs_unchanged"] is True and report["upstream_commit"] == B.UPSTREAM
             and report["native_tool_processes"] == 10
             and report["input_bytes"] == B.INPUT_BYTES and report["application_image_limit"] == B.IMAGE_BYTES
             and report["tool_stack_bytes"] == B.STACK_BYTES and report["tool_workspace_bytes"] == B.WORK_BYTES,
             "complete tool scope")
        need(all(report[k] is False for k in ("application_executed", "ABI59_qualified",
             "Generator131_qualified", "full_pytorch_rewrite_complete")), "tool-only result remains limited")
        need(report["image16_derivation"] == previous._proof
             and report["workspace32_derivation"] == workspace_proof,
             "both entire producer derivations independently reproduced")
        need(report["native_tool_identity_locked"] is False
             and report["previous_failed_link_reclassified"] is False,
             "original discovery and previous failure boundaries retained")
        need(set(report["inputs"]) == expected_inputs and len(expected_inputs) == 425,
             "all422 original inputs plus three complete successor producer sources")
        for path, recorded in report["inputs"].items():
            need(pin3(files.pin(path)) == recorded, "all original input bytes and modes")
        need(report["source_proofs"] == proofs and report["bootstrap_source_proof"] == bootstrap_proof,
             "entire original and successor source proof")
        need(report["loaded_authoring_modules"] == loaded, "exact complete actual imported original module set")
        need(files.read(root / "upstream-head.stdout") == B.UPSTREAM.encode()+b"\n"
             and files.read(root / "upstream-head.stderr") == b"", "actual upstream identity result")
        expected_paths = {"build.json", "upstream-head.stdout", "upstream-head.stderr",
                          "native/stack-module-compiler", "native/stack-linker-runtime", "native/stack-linker-session"}
        for name, expected in sources.items():
            need(files.read(root / "sources" / name) == expected, "entire derived source " + name)
            expected_paths.add("sources/" + name)
        need([p["name"] for p in report["processes"]] == names, "all ten ordered actual native processes")
        outputs = {}
        for row in report["processes"]:
            name = row["name"]
            compile_step = name.startswith("compile-")
            directory = root / "processes" / name
            if compile_step:
                tool = compiler
                suffix = name[len("compile-"):]
                source_name = "bootstrap.hepta" if suffix == "bootstrap" else suffix.split("-",1)[1]+"-"+suffix.split("-",1)[0]+".hepta"
                payload = sources[source_name]
            else:
                suffix = name[len("link-"):]
                tool = root / "processes/link-bootstrap/executable" if suffix.startswith("input32-") else old_linker
                payload = B.link_request(outputs["compile-" + suffix])
            need(set(row) == PROCESS_FIELDS and row["argv"] == [str(tool)]
                 and row["directory"] == str(directory) and row["environment"] == {"PATH":""}
                 and row["timeout_seconds"] == 120 and row["descendant_processes_expected"] == 0,
                 "exact native argv, directory, environment, timeout and schema")
            need(row["started"] is True and row["exit_code"] == 0 and row["stdout_EOF"] is True
                 and row["stderr_EOF"] is True and row["timed_out"] is False, "actual clean native EOF and exit")
            pid = row["pid"]
            need(type(pid) is int and pid > 0 and pid not in all_pids, "twenty distinct native tool processes")
            all_pids.add(pid)
            need(type(row["elapsed_seconds"]) in (int,float) and math.isfinite(row["elapsed_seconds"])
                 and row["elapsed_seconds"] >= 0, "actual finite native duration")
            need(row["tool_sha256"] == sha(files.read(tool)), "complete actual executed tool identity")
            need(files.read(directory / "input.bin") == payload and row["input_bytes"] == len(payload)
                 and row["input_sha256"] == sha(payload), "whole compiler source or previous-object linker request")
            stdout, stderr = files.read(directory / "stdout.bin"), files.read(directory / "stderr.bin")
            for stream, raw in (("stdout", stdout), ("stderr", stderr)):
                need(row[stream+"_bytes"] == len(raw) and row[stream+"_sha256"] == sha(raw), "whole native stream")
            need(stderr == b"" and stdout[:6] == b"\x7fELF\x02\x01" and len(stdout) > 64
                 and struct.unpack_from("<HH", stdout, 16) == (1 if compile_step else 2,62),
                 "complete native ELF and empty stderr")
            product = "object.o" if compile_step else "executable"
            need(files.read(directory / product) == stdout, "complete native stdout is saved product")
            outputs[name] = stdout
            expected_paths.update("processes/"+name+"/"+s for s in ("input.bin","stdout.bin","stderr.bin",product))
        need(files.read(root / "native/stack-module-compiler") == files.read(compiler), "full compiler snapshot")
        need(set(report["products"]) == set(PRODUCTS), "both actual ABI tools only")
        for label, (size, image, source_sha) in PRODUCTS.items():
            product = files.read(root / ("native/stack-linker-" + label))
            need(outputs["link-original-"+label] == files.read(stack / ("native/stack-linker-" + label)),
                 "new actual original cold tool reproduction")
            need(product == outputs["link-input32-"+label] and len(product) == size and sha(product) == image,
                 "whole actual successor ABI tool")
            need(report["products"][label] == dict(path=str(root / ("native/stack-linker-" + label)),
                 bytes=size, sha256=image, source_sha256=source_sha, original_cold_reproduction_exact=True),
                 "exact native product report")
        actual_paths = set()
        for p in root.rglob("*"):
            need(not p.is_symlink(), "no hidden symlink in cold artifact tree")
            if p.is_file():
                actual_paths.add(str(p.relative_to(root)))
                files.read(p)
            else:
                need(p.is_dir(), "ordinary artifact directory")
        need(actual_paths == expected_paths and len(actual_paths) == 54, "all54 artifact files, none missing or extra")
        census = {name: files.pin(root / name) for name in sorted(actual_paths)}
        product_bytes.append({name: files.read(root/name) for name in sorted(actual_paths) if name != "build.json"})
        results.append(dict(path=str(root), build=content_pin(report_raw), artifacts=census,
                            processes=report["processes"], products=report["products"],
                            inputs=report["inputs"]))
    need(product_bytes[0] == product_bytes[1] and len(product_bytes[0]) == 53,
         "all53 non-report cold artifacts byte-identical")
    for name in results[0]["artifacts"]:
        a, b = [r["artifacts"][name] for r in results]
        need((a["physical"]["st_dev"], a["physical"]["st_ino"]) !=
             (b["physical"]["st_dev"], b["physical"]["st_ino"]), "independent cold artifact inodes")
        if name != "build.json":
            need(pin3(a) == pin3(b), "entire identical artifact bytes and modes")
    files.finish()
    return dict(schema="heptatorch.generator131.abi-linkers-input32-image16-workspace32.pair.v1",
        status="PASS_COMPLETE_NATIVE_TOOL_COLD_PAIR", producer=content_pin(producer_raw),
        builds=results, inputs={p: files.rows[p] for p in sorted(expected_inputs)},
        original_inputs=422, additional_inputs=3, total_input_files=len(expected_inputs),
        reader_sources=reader_sources, pair_source_derivation=_PAIR_DERIVATION,
        input_bytes=B.INPUT_BYTES, application_image_limit=B.IMAGE_BYTES,
        tool_workspace_bytes=B.WORK_BYTES, previous_failed_link_reclassified=False,
        total_artifacts=108, identical_nonreport_artifact_pairs=53,
        native_processes=20, all_full_streams_and_source_inverses_verified=True,
        all_inputs_and_artifacts_stable=True, application_executed=False,
        ABI59_qualified=False, Generator131_qualified=False, full_pytorch_rewrite_complete=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "producer", "upstream", "stack", "support", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated assertion-enabled reader")
    need(not args.output.exists(), "fresh independent pair report")
    report = bind_pair(args.first, args.second, producer=args.producer, upstream=args.upstream,
                       stack=args.stack, support=args.support)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps({k:report[k] for k in ("status","original_inputs","total_artifacts",
        "identical_nonreport_artifact_pairs","native_processes","application_executed","ABI59_qualified")},sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
