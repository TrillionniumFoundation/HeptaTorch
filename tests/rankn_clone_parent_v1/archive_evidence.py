#!/usr/bin/env python3
"""Archive the complete clone-parent run, selected build, and reused references."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile
import types

HERE = Path(__file__).resolve().parent
SUPERVISOR = "4dde3ae45c3a8e46d488679fb1bb9dfc80e724918e509c8d7706937bc08b3e61"


def need(condition, label):
    if not condition:
        raise AssertionError(label)


def digest_stream(stream):
    digest, count = hashlib.sha256(), 0
    for block in iter(lambda: stream.read(1 << 20), b""):
        digest.update(block)
        count += len(block)
    return dict(bytes=count, sha256=digest.hexdigest())


def identity(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode), "ordinary canonical original")
    with path.open("rb") as stream:
        observed = digest_stream(stream)
    after = path.lstat()
    attrs = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in attrs)
         and observed["bytes"] == before.st_size, "complete stable original while hashed")
    return dict(observed, mode=stat.S_IMODE(before.st_mode))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build", "relu-reference", "half-reference", "float-reference-root", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    for name, path in vars(args).items():
        setattr(args, name, path.resolve(strict=name not in ("output", "report")))
    raw_checker = (HERE / "check_supervisor.py").read_bytes()
    need(hashlib.sha256(raw_checker).hexdigest() == SUPERVISOR, "complete fixed supervisor replay")
    checker = types.ModuleType("clone_parent_packager_supervisor")
    checker.__file__ = str(HERE / "check_supervisor.py")
    exec(compile(raw_checker, checker.__file__, "exec"), checker.__dict__)
    verified = checker.verify(args.execution)
    prior = checker.document((args.execution / "supervisor-replay.json").read_bytes())
    need(prior == verified, "unchanged complete eighteen-child supervision receipts and streams")
    target = verified["target"]
    need(identity(args.build / "native/heptatorch")["sha256"] == target["native_sha256"]
         and identity(args.build / "native/runtime.hepta")["sha256"] == target["source_sha256"],
         "exact complete selected native/source bytes")
    refs = {"relu": args.relu_reference, "half": args.half_reference}
    for family in ("f32_binary", "f64_binary", "f32_div", "f64_div"):
        refs[family] = args.float_reference_root / ("f64_binary-portable" if family == "f64_binary" else family)
    for family, path in refs.items():
        record = checker.document((args.execution / (family + "-native") / "inputs.json").read_bytes())             if family in ("relu", "half") else checker.document((args.execution / (family + "-verification.json")).read_bytes())
        need(record["provided_reference"]["path"] == str(path), "same complete provided reference tree")
    need(args.output.name.endswith(".tar.xz"), "explicit xz archive output")
    sidecar = args.output.with_name(args.output.name.removesuffix(".tar.xz") + ".manifest.json.xz")
    roots = [("execution", args.execution), ("selected-build", args.build),
             ("repository/tests/rankn_clone_parent_v1", HERE)]
    roots.extend(("reference/" + name, path) for name, path in refs.items())
    need(all(not args.output.is_relative_to(path) and not sidecar.is_relative_to(path) for _, path in roots),
         "archive output outside all retained originals")
    def collect():
        result = {}
        for prefix, root in roots:
            for path in sorted(root.rglob("*")):
                if path == args.report:
                    continue
                if path.is_dir():
                    need(not path.is_symlink(), "ordinary original directories")
                    continue
                name = prefix + "/" + str(path.relative_to(root))
                need(name not in result and not Path(name).is_absolute() and ".." not in Path(name).parts,
                     "unique safe complete original archive name")
                result[name] = path
        return result
    originals = collect()
    inventory = {}
    for index, (name, path) in enumerate(sorted(originals.items()), 1):
        inventory[name] = identity(path)
        if index % 10000 == 0:
            print(json.dumps(dict(stage="hash-originals", files=index)), flush=True)
    manifest = dict(schema="heptatorch.rankn-clone-parent.raw-evidence.v1", target=target,
        files=inventory, original_files=len(inventory),
        original_bytes=sum(value["bytes"] for value in inventory.values()),
        original_roots={name: str(path) for name, path in roots},
        all_new_parent_execution_originals_included=True,
        complete_selected_cold_build_included=True,
        all_six_complete_reused_reference_trees_included=True,
        no_original_reference_native_or_build_record_rewritten=True,
        reference_collection_performed_by_this_entry=False,
        original_reference_wheel_included=False,
        original_reference_wheel_sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
        reference_installation_binaries_included=False,
        full_pytorch_rewrite_complete=False)
    manifest_raw = (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n").encode()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as destination, lzma.LZMAFile(destination, "wb", preset=3) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as archive:
            first = tarfile.TarInfo("MANIFEST.json")
            first.size, first.mode, first.mtime = len(manifest_raw), 0o644, 0
            archive.addfile(first, io.BytesIO(manifest_raw))
            for index, (name, path) in enumerate(sorted(originals.items()), 1):
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.mtime = inventory[name]["bytes"], inventory[name]["mode"], 0
                with path.open("rb") as stream:
                    archive.addfile(info, stream)
                if index % 10000 == 0:
                    print(json.dumps(dict(stage="archive-originals", files=index)), flush=True)
    seen = set()
    with lzma.open(args.output, "rb") as compressed, tarfile.open(fileobj=compressed, mode="r|") as archive:
        for member in archive:
            need(member.isfile() and member.name not in seen, "unique ordinary archive member")
            seen.add(member.name)
            stream = archive.extractfile(member)
            if member.name == "MANIFEST.json":
                need(stream.read() == manifest_raw, "full original manifest byte roundtrip")
                continue
            need(member.name in inventory, "no extra archive payload")
            observed = digest_stream(stream)
            need(observed == {key: inventory[member.name][key] for key in ("bytes", "sha256")}
                 and member.mode == inventory[member.name]["mode"], "entire original member byte and mode roundtrip")
    need(seen == set(inventory) | {"MANIFEST.json"}, "all original members independently read back")
    need(collect() == originals, "same entire original name inventory after archive readback")
    for name, path in originals.items():
        need(identity(path) == inventory[name], "all complete originals unchanged after archival")
    sidecar.open("xb").write(lzma.compress(manifest_raw, preset=3))
    need(lzma.decompress(sidecar.read_bytes()) == manifest_raw, "complete separate manifest roundtrip")
    receipt = dict(schema="heptatorch.rankn-clone-parent.raw-evidence-readback.v1",
        status="PASS_ALL_CLONE_PARENT_ORIGINALS_ARCHIVED_AND_READ_BACK",
        target=target, artifact=dict(name=args.output.name, **identity(args.output)),
        manifest_file=dict(name=sidecar.name, **identity(sidecar)),
        manifest_raw=dict(bytes=len(manifest_raw), sha256=hashlib.sha256(manifest_raw).hexdigest()),
        original_files=len(inventory), original_bytes=manifest["original_bytes"], archive_members=len(seen),
        every_original_byte_sha256_verified=True, every_original_mode_verified=True,
        full_original_name_inventory_verified=True, all_originals_unchanged_after_readback=True,
        complete_selected_build_included=True, six_complete_reused_reference_trees_included=True,
        source_sha256=identity(Path(__file__).resolve())["sha256"],
        supervisor_replay_sha256=identity(args.execution / "supervisor-replay.json")["sha256"],
        compression="xz preset 3; sequential bounded streaming",
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.open("x").write(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps(receipt, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

