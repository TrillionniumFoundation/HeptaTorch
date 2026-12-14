#!/usr/bin/env python3
"""Pure reader mutation controls; synthetic support inventories are not actual installations."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("private_inventory_controlled_reader", HERE / "private_inventory.py")
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)


def make(count):
    wheel = inventory.wheel_members(ROOT)
    copied = {}
    files = {}
    for number, (name, row) in enumerate(sorted(wheel.items()), 1000):
        files[name] = dict(row, device=11, inode=number, links=1, mtime_ns=1, ctime_ns=1)
    for number in range(count):
        name, data = f"lib/python3.12/support_{number}.py", f"literal-{number}".encode()
        copied[name] = dict(bytes=len(data), sha256=inventory.sha(data), mode=0o644,
                            source_device=7, source_inode=number + 1)
        files[name] = dict(bytes=len(data), sha256=inventory.sha(data), mode=0o644,
                           device=11, inode=20000 + number, links=1, mtime_ns=1, ctime_ns=1)
    files["strict-oracle.lock"] = dict(bytes=0, sha256=inventory.sha(b""), mode=0o600,
        device=11, inode=30000, links=1, mtime_ns=1, ctime_ns=1)
    raw = json.dumps(copied, sort_keys=True).encode()
    counts = dict(wheel_members=len(wheel), wheel_member_bytes=sum(row["bytes"] for row in wheel.values()),
        copied_dependency_and_python_files=count, installation_files=len(files))
    record = dict(schema="heptatorch.private-reference-inventory.v1", prefix="/synthetic-private",
        wheel_anchor_sha256=inventory.ANCHOR, copied_manifest_sha256=inventory.sha(raw), files=files, counts=counts)
    environment = dict(counts, prefix=record["prefix"], status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        wheel_member_inventory_sha256=inventory.sha(json.dumps(wheel, sort_keys=True, separators=(",", ":")).encode()),
        copied_manifest_sha256=inventory.sha(raw), original_custodian_sha256=inventory.CUSTODY,
        original_wheel_anchor_sha256=inventory.ANCHOR)
    for flag in ("all_regular_files", "all_single_link", "all_private_inodes_unique", "public_installation_not_reused",
                 "complete_wheel_member_bytes_and_modes_verified", "original_immutable_member_and_installed_mode_predicates_used"):
        environment[flag] = True
    return record, raw, environment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert __debug__
    positive = []
    for count in (2, 3):
        record, raw, environment = make(count)
        positive.append(inventory.validate(record, raw, environment, ROOT))
    base, raw, environment = make(2)
    wheel_name = next(name for name in base["files"] if name.startswith("lib/python3.12/site-packages/"))
    support_name = "lib/python3.12/support_0.py"
    cases = {
        "self-reported-count": lambda r, e: (r["counts"].update(installation_files=1), e.update(installation_files=1)),
        "self-reported-dependencies": lambda r, e: (r["counts"].update(copied_dependency_and_python_files=8399),
                                                   e.update(copied_dependency_and_python_files=8399)),
        "missing-wheel-file": lambda r, e: r["files"].pop(wheel_name),
        "unexplained-file": lambda r, e: r["files"].update(unexplained=dict(r["files"][support_name], inode=40000)),
        "wheel-bytes": lambda r, e: r["files"][wheel_name].update(sha256="0" * 64),
        "wheel-mode": lambda r, e: r["files"][wheel_name].update(mode=r["files"][wheel_name]["mode"] ^ 1),
        "copied-bytes": lambda r, e: r["files"][support_name].update(sha256="0" * 64),
        "copied-mode": lambda r, e: r["files"][support_name].update(mode=0o600),
        "reused-public-inode": lambda r, e: r["files"][support_name].update(device=7, inode=1),
        "shared-private-inode": lambda r, e: r["files"][support_name].update(
            device=r["files"][wheel_name]["device"], inode=r["files"][wheel_name]["inode"]),
        "hardlink": lambda r, e: r["files"][support_name].update(links=2),
        "boolean-link-count": lambda r, e: r["files"][support_name].update(links=True),
        "wheel-inventory-digest": lambda r, e: e.update(wheel_member_inventory_sha256="0" * 64),
        "unverified-original-environment": lambda r, e: e.update(all_regular_files=False),
    }
    refused = []
    for label, change in cases.items():
        row, env = copy.deepcopy(base), copy.deepcopy(environment)
        change(row, env)
        try:
            inventory.validate(row, raw, env, ROOT)
        except (AssertionError, ValueError, KeyError):
            refused.append(label)
        else:
            raise AssertionError("mutation unexpectedly admitted: " + label)
    bad_copy = inventory.document(raw)
    bad_copy[support_name].pop("mode")
    try:
        inventory.copied_members(json.dumps(bad_copy).encode())
    except (AssertionError, ValueError):
        refused.append("missing-copied-mode")
    else:
        raise AssertionError("missing mode unexpectedly admitted")
    report = dict(status="PASS_PRIVATE_INVENTORY_READER_CONTROLS", accepted_synthetic_populations=positive,
        refused=refused, rejected_mutations=len(refused), fixed_immutable_members=12567,
        helper_sha256=hashlib.sha256((HERE / "private_inventory.py").read_bytes()).hexdigest(),
        actual_reference_installation_observed=False, torch_executed=False, native_executed=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
