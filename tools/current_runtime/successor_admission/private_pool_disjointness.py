#!/usr/bin/env python3
"""Read complete immutable private inventories and prove cross-pool physical separation."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

BLOCK = 1024 * 1024
LABELS = ("HeptaTorch", "python-base", "oracle")


def need(value, message):
    if not value:
        raise ValueError("private pool separation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def ident(st):
    return dict(device=st.st_dev, inode=st.st_ino, mode=st.st_mode, links=st.st_nlink,
        bytes=st.st_size, mtime_ns=st.st_mtime_ns, ctime_ns=st.st_ctime_ns)


def physical(path):
    path = Path(path).absolute()
    need(path == path.resolve(strict=True), "physical path: " + str(path))
    return path


def stream_hash(path, expected=None):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular file: " + str(path))
    if expected is not None:
        need(ident(before) == expected, "unchanged complete physical identity: " + str(path))
    value = hashlib.sha256()
    size = 0
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as stream:
        need(ident(os.fstat(stream.fileno())) == ident(before), "same opened inode")
        while True:
            block = stream.read(BLOCK)
            if not block:
                break
            value.update(block)
            size += len(block)
        need(ident(os.fstat(stream.fileno())) == ident(before), "stable open file")
    need(ident(path.lstat()) == ident(before) and size == before.st_size, "complete stable read")
    return dict(bytes=size, sha256=value.hexdigest(), physical=ident(before))


def bind(path, expected=None):
    proof = stream_hash(path)
    raw = path.read_bytes()
    need(sha(raw) == proof["sha256"] and len(raw) == proof["bytes"]
        and ident(path.lstat()) == proof["physical"], "bound whole input remains unchanged")
    need(expected is None or proof["sha256"] == expected, "fixed complete input SHA256: " + str(path))
    return raw, proof


def census(pool):
    result = {}
    for label in LABELS:
        root = physical(pool / label)
        stack = [(root, Path("."))]
        while stack:
            directory, relative = stack.pop()
            for entry in sorted(os.scandir(directory), key=lambda entry: entry.name, reverse=True):
                child = relative / entry.name
                path = Path(entry.path)
                st = path.lstat()
                row = dict(physical=ident(st), mode=stat.S_IMODE(st.st_mode))
                if stat.S_ISREG(st.st_mode):
                    row["kind"] = "file"
                elif stat.S_ISDIR(st.st_mode):
                    row["kind"] = "directory"
                    stack.append((path, child))
                elif stat.S_ISLNK(st.st_mode):
                    target = path.resolve(strict=True)
                    need(target == root or root in target.parents, "link remains private")
                    row.update(kind="symlink", target=os.readlink(path),
                        resolved_relative=target.relative_to(root).as_posix())
                else:
                    raise ValueError("unsupported private entity: " + str(path))
                result[label + "/" + child.as_posix()] = row
    return dict(sorted(result.items()))


def check_pool(pool):
    report_raw, report_input = bind(pool / "report.json")
    report = json.loads(report_raw)
    need(report["status"] == "PREPARED_PRIVATE_ORACLE_AND_ACTUAL_TWO_COLD_SOURCE_ONLY"
        and report["old_and_private_regular_inode_sets_disjoint"] is True
        and report["all_private_regular_files_single_link"] is True
        and report["complete_source_inverse_project_admission_executed"] is True
        and report["new_numerical_execution_performed"] is False, "full copy/source preparation")
    inventory_path = pool / "preparation/private-physical-inventory.json"
    inventory_raw, inventory_input = bind(inventory_path, report["private_inventory_sha256"])
    inventory = json.loads(inventory_raw)
    profile_raw, profile_input = bind(pool / "profile-admission/profile.json")
    admission_raw, admission_input = bind(pool / "profile-admission/admission.json")
    profile, admission = json.loads(profile_raw), json.loads(admission_raw)
    need(admission["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
        and admission["profile"] == profile
        and admission["profile_sha256"] == sha(profile_raw)
        and admission["private_oracle_preparation"]["sha256"] == sha(report_raw)
        and profile["functions"] == report["functions"]
        and profile["source_sha256"] == report["source_sha256"]
        and profile["native_sha256"] == report["native_sha256"]
        and admission["numerical_qualification_transferred"] is False
        and len(admission["full_byte_comparisons"]) == 2 * profile["units"] + 2,
        "actual complete unchanged common two-cold source admission")
    before = census(pool)
    need(before.keys() == inventory.keys(), "entire current private entity census equals original preparation")
    inodes = {}
    total_bytes = 0
    for relative, old in inventory.items():
        current = before[relative]
        need(current["kind"] == old["kind"] and current["mode"] == old["mode"],
            "every original private kind and mode retained: " + relative)
        if old["kind"] == "file":
            need(current["physical"] == old["physical"], "private file identity retained: " + relative)
            proof = stream_hash(pool / relative, old["physical"])
            need(proof["sha256"] == old["sha256"], "whole private bytes retained: " + relative)
            inode = (proof["physical"]["device"], proof["physical"]["inode"])
            need(inode not in inodes, "no internal regular inode sharing")
            inodes[inode] = relative
            total_bytes += proof["bytes"]
        elif old["kind"] == "symlink":
            need(current["target"] == old["target"]
                and current["resolved_relative"] == old["resolved_relative"],
                "same private relative symlink")
    need(census(pool) == before, "whole private census and physical identities unchanged after all reads")
    for path, previous in ((pool / "report.json", report_input),
            (inventory_path, inventory_input), (pool / "profile-admission/profile.json", profile_input),
            (pool / "profile-admission/admission.json", admission_input)):
        need(stream_hash(path) == previous, "all full proof inputs unchanged after physical replay")
    return dict(path=str(pool), preparation=report_input, inventory=inventory_input,
        profile=profile_input, admission=admission_input, functions=profile["functions"],
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        regular_files=len(inodes), complete_file_bytes=total_bytes, entities=len(inventory),
        complete_original_inventory_byte_and_mode_replay=True,
        no_private_regular_inode_sharing=True, all_single_link=True), inodes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", action="append", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and not sys.flags.optimize and __debug__, "isolated source-only replay with all assertions")
    pools = [physical(path) for path in args.pool]
    need(len(pools) >= 2 and len(pools) == len(set(pools)), "multiple distinct explicit private pools")
    need(not any(left in right.parents for left in pools for right in pools if left != right),
        "no nested pool")
    output = args.output.absolute()
    need(not any(output == pool or pool in output.parents for pool in pools),
        "result outside every private pool")
    output.mkdir(parents=True, exist_ok=False)
    own = stream_hash(Path(__file__).resolve())
    result = dict(schema="heptatorch.successor.private-oracle-cross-pool-physical-proof.v1",
        status="FAIL_PRIVATE_POOL_PHYSICAL_SEPARATION", helper=own,
        native_executed=False, Torch_executed=False,
        historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    try:
        rows, indices = [], []
        for pool in pools:
            row, index = check_pool(pool)
            rows.append(row)
            indices.append(index)
            print(json.dumps(dict(stage="pool-complete-physical-readback", path=str(pool),
                regular_files=row["regular_files"], bytes=row["complete_file_bytes"]),sort_keys=True),flush=True)
        comparisons = []
        for left in range(len(pools)):
            for right in range(left + 1, len(pools)):
                intersection = set(indices[left]).intersection(indices[right])
                need(not intersection, "pairwise physical inode sets disjoint")
                comparisons.append(dict(first=str(pools[left]), second=str(pools[right]),
                    shared_regular_inode_count=len(intersection)))
        need(stream_hash(Path(__file__).resolve()) == own, "reader unchanged after replay")
        result.update(status="PASS_PRIVATE_POOLS_ALL_BYTES_AND_INODES_DISJOINT",
            pools=rows, pairwise_comparisons=comparisons,
            all_original_private_bytes_modes_and_entity_censuses_replayed=True,
            all_private_regular_file_inode_sets_pairwise_disjoint=True)
    except BaseException:
        result["error"] = traceback.format_exc()
    raw = encoded(result)
    (output / "report.json").write_bytes(raw)
    packed = gzip.compress(raw, compresslevel=9, mtime=0)
    need(gzip.decompress(packed) == raw, "exact report compression")
    (output / "report.json.gz").write_bytes(packed)
    print(json.dumps(dict(status=result["status"], report_sha256=sha(raw), output=str(output)),sort_keys=True),flush=True)
    if result["status"] != "PASS_PRIVATE_POOLS_ALL_BYTES_AND_INODES_DISJOINT":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
