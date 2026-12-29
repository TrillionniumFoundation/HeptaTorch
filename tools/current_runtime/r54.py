#!/usr/bin/env python3
"""Restore or build the pinned current R54 HIA source package."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types

EXPECTED_INDEX = {"bytes": 20161, "sha256": "9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b"}
EXPECTED_COMPOSITION = {"bytes": 22939, "sha256": "c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"}
EXPECTED_LOADER = {"bytes": 13138, "sha256": "d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"}
PART_BYTES = 1000000

def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def require(value, message):
    if not value:
        raise ValueError(message)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    repository = Path(__file__).resolve().parents[2]
    parser.add_argument("--package", type=Path, default=repository / "runtime/current110_r54")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    args = parser.parse_args(argv)
    try:
        loader_path = Path(__file__).with_name("r50.py").absolute()
        require(all(not p.is_symlink() for p in (loader_path, *loader_path.parents)),
                "ordinary original loader path required")
        loader_raw = loader_path.read_bytes()
        require(identity(loader_raw) == EXPECTED_LOADER, "original loader identity mismatch")
        loader = types.ModuleType("_heptatorch_r54_original_loader")
        loader.__file__ = str(loader_path)
        exec(compile(loader_raw, str(loader_path), "exec"), loader.__dict__)
        package = loader.clean(args.package)
        target = loader.clean(args.output)
        require(not target.exists() and target != package and package not in target.parents,
                "output must be fresh and outside the original source package")
        index_raw = loader.read_regular(package / "SOURCE_INDEX.json")
        require(identity(index_raw) == EXPECTED_INDEX, "current R54 source index identity mismatch")
        index = loader.parse(index_raw)
        composition = loader.read_regular(package / "COMPOSITION_INDEX.json")
        require(identity(composition) == EXPECTED_COMPOSITION, "current R54 composition identity mismatch")
        require(loader.parse(composition)["files"] == index["files"], "all110 composition members differ")
        encoded_size = 4 * ((index["archive"]["bytes"] + 2) // 3) + 1
        names = ["SOURCE.tar.xz.base64.%03d" % i for i in range((encoded_size + PART_BYTES - 1) // PART_BYTES)]
        require({p.name for p in package.glob("SOURCE.tar.xz.base64.*")} == set(names),
                "complete exact archive part set required")
        parts = [loader.read_regular(package / name) for name in names]
        require(all(len(part) == min(PART_BYTES, encoded_size - i * PART_BYTES)
                    for i, part in enumerate(parts)), "complete archive part lengths required")
        encoded = b"".join(parts)
        require(encoded.endswith(b"\n"), "complete canonical archive transport required")
        archive = base64.b64decode(encoded[:-1], validate=True)
        require(base64.b64encode(archive) + b"\n" == encoded, "noncanonical archive base64")
        require(identity(archive) == {k: index["archive"][k] for k in ("bytes", "sha256")},
                "source archive identity mismatch")
        with tempfile.TemporaryDirectory(prefix="heptatorch-r54-package-") as temporary:
            unpacked = Path(temporary)
            for name, raw in (("SOURCE_INDEX.json", index_raw), ("SOURCE.tar.xz", archive)):
                with (unpacked / name).open("xb") as stream:
                    stream.write(raw)
            command = ["--package", str(unpacked), "--output", str(target)]
            if args.source_only:
                command.append("--source-only")
            for flag, path in (("--compiler", args.compiler), ("--linker", args.linker)):
                if path is not None:
                    command.extend([flag, str(path)])
            result = loader.main(command)
            if result:
                return result
        require(loader.read_regular(package / "SOURCE_INDEX.json") == index_raw
                and loader.read_regular(package / "COMPOSITION_INDEX.json") == composition
                and all(loader.read_regular(package / name) == raw for name, raw in zip(names, parts)),
                "original R54 package changed during execution")
        provenance = {
            "schema": "heptatorch.current110-r54.entry.v1",
            "source_index": identity(index_raw),
            "source_archive": identity(archive),
            "source_composition": identity(composition),
            "original_loader": identity(loader_raw),
            "all110_members_verified_by_original_loader": True,
            "full_pytorch_rewrite_complete": False,
        }
        with (target / "R54_ENTRY.json").open("x", encoding="utf-8") as stream:
            json.dump(provenance, stream, sort_keys=True, indent=2)
            stream.write("\n")
        return 0
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}, sort_keys=True), file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
