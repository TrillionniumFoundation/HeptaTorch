#!/usr/bin/env python3
"""Restore all 19 original reports and check the retained FAIL/new PASS boundary."""
import argparse, hashlib, json, lzma, stat
from pathlib import Path
MANIFEST_SHA = "fd4e09a9179dd41c57a189b43b7ecf5472c8b4cc672514a6cc43f2f17a8ec2d4"
def need(ok, message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def restore(source, output):
    source = Path(source).resolve(strict=True)
    output = Path(output)
    manifest_raw = (source / "manifest.json").read_bytes()
    need(sha(manifest_raw) == MANIFEST_SHA, "whole original manifest identity")
    manifest = json.loads(manifest_raw)
    need(manifest["complete_original_files"] == 19 and
         manifest["complete_original_bytes"] == 271045738 and
         not manifest["old_FAIL_reclassified"] and
         not manifest["raw_runtime_dirs_included"], "complete original scope")
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    for item in manifest["originals"]:
        name = item["name"]
        need(name == Path(name).name and item["file"] == name + ".xz", "flat exact archive names")
        path = source / item["file"]
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary archive input")
        packed = path.read_bytes()
        after = path.stat()
        physical = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(physical(before) == physical(after), "stable complete archive input")
        need(len(packed) == item["bytes"] and sha(packed) == item["sha256"], "whole compressed identity")
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        raw = decoder.decompress(packed)
        need(decoder.eof and not decoder.unused_data, "complete single XZ stream EOF")
        need(len(raw) == item["original_bytes"] and sha(raw) == item["original_sha256"], "whole original identity")
        with (output / name).open("xb") as stream: stream.write(raw)
        need((output / name).read_bytes() == raw, "complete restored file readback")
        rows.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
    old = json.loads((output / "old-numerical-fail.json").read_bytes())
    old_pure = json.loads((output / "old-pure-preserved-fail.json").read_bytes())
    new = json.loads((output / "new-native.json").read_bytes())
    pure = json.loads((output / "new-pure.json").read_bytes())
    need(old["status"] == "FAIL" and len(old["numerical_failures"]) == 12,
         "retain original 12-case numerical FAIL")
    need(old["summary"]["sqrt"]["mismatch_elements"] == 6251 and
         old["summary"]["sqrt"]["ulp_histogram"]["1"] == 6251,
         "retain every original finite 1-ULP difference")
    need(old_pure["numerical_qualified"] is False and
         old_pure["summary"] == old["summary"], "pure replay reproduces original FAIL")
    need(new["status"] == "PASS_COMPLETE_ACTUAL_F64_SQRT51" and
         pure["status"] == "PASS_COMPLETE_F64_SQRT51_RAW_REPLAY" and
         pure["numerical_qualified"] is True, "new native and complete pure PASS")
    need(new["cases"] == pure["cases"] == old["cases"] == 51 and
         new["summary"] == pure["summary"], "same complete population and independent result")
    summary = new["summary"]["sqrt"]
    need(summary["elements"] == 236978 and summary["mismatch_elements"] == 0 and
         summary["bitwise_histogram"] == dict(equal=236978, different=0),
         "all observed words exactly equal")
    need(pure["complete_files_read"] == 723 and
         pure["complete_owner_observation_bytes"] == 1810300864 and
         pure["counts"] == dict(checks=4296, frames=1077, mapping_reads=0, owner_reads=2511),
         "whole original raw replay scope")
    for report in (new, pure):
        need(not report["failures"] and not report["numerical_failures"] and
             not report["structural_failures"] and report.get("error") is None,
             "no omitted new failure")
    result = dict(schema="heptatorch.f64-sqrt-l9.restored-originals.v1",
                  status="PASS_COMPLETE_19_ORIGINALS_AND_RETAINED_FAIL_NEW_PASS",
                  files=rows, original_files=len(rows), original_bytes=sum(x["bytes"] for x in rows),
                  old_failed_cases=12, old_finite_1ulp_differences=6251,
                  new_cases=51, new_words=236978, new_word_differences=0,
                  raw_runtime_dirs_included=False, old_FAIL_reclassified=False,
                  full_pytorch_rewrite_complete=False)
    (output / "restore-proof.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--output", type=Path, required=True)
    a=p.parse_args(); result=restore(a.source,a.output)
    print(json.dumps({k:v for k,v in result.items() if k!="files"}, sort_keys=True))
if __name__=="__main__": main()
