#!/usr/bin/env python3
"""Restore one complete frozen2830 HIA source; transfer no ELF or runtime qualification."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAPSULE = ROOT / "validation/current-generator131-frontier2830"
SOURCE_BYTES = 9251174
SOURCE = "c084af1fc758538d153687f74d5b7c83cf3a5e6dd673e1d4f5b95a740f03c202"
COMPRESSED_BYTES = 713084
COMPRESSED = "e33dbbddabd3ccb097cb535fae4963fd00e1a240e0b271be6589341cce2aab7b"

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "entire ordinary fixed source capsule input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "entire input physical identity stable throughout read")
    return raw, dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                    physical={key:getattr(before,key) for key in fields})

def restore(output):
    output = Path(output).absolute()
    need(not output.exists() and output == output.resolve()
         and not output.is_relative_to(ROOT) and not ROOT.is_relative_to(output),
         "fresh source restore outside the immutable repository")
    before = {}
    for path in (Path(__file__).resolve(), CAPSULE / "manifest.json", CAPSULE / "runtime.hepta.xz"):
        raw, pin = identity(path)
        before[str(path)] = pin
    compressed, compressed_pin = identity(CAPSULE / "runtime.hepta.xz")
    need(compressed_pin["bytes"] == COMPRESSED_BYTES and compressed_pin["sha256"] == COMPRESSED,
         "entire fixed compressed source")
    manifest = json.loads((CAPSULE / "manifest.json").read_bytes())
    need(manifest == dict(
        schema="heptatorch.generator131.fixed-full2830-source-capsule.v1",
        source=dict(bytes=SOURCE_BYTES,sha256=SOURCE,mode=0o644,functions=2830),
        compressed=dict(bytes=COMPRESSED_BYTES,sha256=COMPRESSED,format="xz",check="CRC64"),
        full_compression_inverse_actual=True,source_only=True,
        ELF_or_objects_included=False,native_qualification_transferred=False),
        "all and only the fixed full-source capsule fields")
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 * (1 << 20))
    restored = decoder.decompress(compressed, max_length=SOURCE_BYTES + 1)
    need(decoder.eof and decoder.unused_data == b"" and decoder.check == lzma.CHECK_CRC64
         and len(restored) == SOURCE_BYTES and hashlib.sha256(restored).hexdigest() == SOURCE,
         "whole single XZ stream, complete CRC and exact original source")
    output.mkdir(parents=True, exist_ok=False)
    destination = output / "aggregate.hepta"
    with destination.open("xb") as stream:
        stream.write(restored)
    destination.chmod(0o644)
    delivered, delivered_pin = identity(destination)
    need(delivered == restored and stat.S_IMODE(destination.stat().st_mode) == 0o644,
         "entire restored source bytes and explicit mode")
    need(before == {path:identity(Path(path))[1] for path in before},
         "all complete source capsule and producer inputs unchanged")
    result = dict(schema="heptatorch.generator131.fixed-full2830-source-restoration.v1",
        status="PASS_COMPLETE_FIXED2830_SOURCE_CAPSULE_ONLY", source=delivered_pin,
        full_single_XZ_EOF_CRC_and_source_SHA_verified=True, source_mode=0o644,
        all_complete_inputs=before, all_complete_inputs_unchanged=True,
        source_only=True, ELF_or_objects_restored=False, native_executed=False,
        Torch_executed=False, historical_numerical_qualification_transferred=False,
        full_Generator131_qualified=False)
    with (output / "restore-report.json").open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "assertion-enabled isolated Python -I -S -B")
    result=restore(args.output)
    print(json.dumps({key:result[key] for key in ("status","source","full_Generator131_qualified")},sort_keys=True))

if __name__ == "__main__":
    main()
