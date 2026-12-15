#!/usr/bin/env python3
"""Fetch one required historical HIA source from the exact qualified commit.

The isolated Git store fetches commit metadata with blob:none. Only the required
1572-function text is materialized. No historical archive or executable is read.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

COMMIT = "89917308c0df1b0de215e500de9d4cfbadfd5d58"
PATH = "tools/current_runtime/tensor_rankn_transpose_copy168_source_v2/runtime.hepta"
PIN = dict(bytes=5143093, sha256="50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102",
           git_blob_sha1="59cf8d9914b685e96337543e5c84ed505d313164")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ca-bundle", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    store = output / "git-read"
    records = []

    def run(arguments):
        result = subprocess.run(arguments, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, check=False)
        number = len(records)
        (output / (str(number) + ".stdout")).write_bytes(result.stdout)
        (output / (str(number) + ".stderr")).write_bytes(result.stderr)
        records.append(dict(argv=arguments, exit_code=result.returncode))
        result.check_returncode()
        return result.stdout

    run(["git", "init", "--bare", str(store)])
    git = ["git", "-C", str(store)]
    run([*git, "config", "remote.origin.url", "https://github.com/TrillionniumFoundation/HeptaTorch.git"])
    run([*git, "config", "remote.origin.promisor", "true"])
    run([*git, "config", "remote.origin.partialclonefilter", "blob:none"])
    if args.ca_bundle is not None:
        run([*git, "config", "http.sslCAInfo", str(args.ca_bundle.resolve(strict=True))])
    run([*git, "fetch", "--depth=1", "--filter=blob:none", "--no-tags", "origin", COMMIT])
    raw = run([*git, "show", COMMIT + ":" + PATH])
    actual = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                  git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())
    if actual != PIN:
        raise ValueError("complete historical source identity differs")
    with (output / "original1572.hepta").open("xb") as stream:
        stream.write(raw)
    report = dict(status="PASS_EXACT_HISTORICAL_SOURCE_FETCH_ONLY", commit=COMMIT, upstream_path=PATH,
                  source=actual, processes=records, archive_imported=False, native_executed=False)
    with (output / "report.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "commit", "source", "archive_imported")}, sort_keys=True))


if __name__ == "__main__":
    main()
