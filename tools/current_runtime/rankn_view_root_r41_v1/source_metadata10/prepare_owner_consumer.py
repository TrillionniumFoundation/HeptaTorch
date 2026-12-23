#!/usr/bin/env python3
"""Copy the verified active consumer to a new owner-binding generation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def read(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        after = os.fstat(fd)
        assert physical(before) == physical(after) == physical(path.lstat())
    finally:
        os.close(fd)
    return raw, dict(pin(raw), mode=stat.S_IMODE(before.st_mode), physical9=physical(before))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("basis", "basis-index", "output", "evidence"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    assert sys.flags.isolated and not sys.flags.optimize and __debug__
    assert all(p.is_absolute() for p in vars(args).values())
    assert not args.output.exists() and not args.evidence.exists()
    assert not args.output.is_relative_to(args.basis)
    args.evidence.mkdir(parents=True)
    here = Path(__file__).absolute().parent
    binding_raw, binding_pin = read(here / "bind_owner.py")
    spec = importlib.util.spec_from_file_location("_root64_owner_generation_binding", here / "bind_owner.py")
    binding = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = binding
    exec(compile(binding_raw, str(here / "bind_owner.py"), "exec"), binding.__dict__)
    fragment, fragment_pin = read(here / "owner_header_fragment.py")
    original, original_pin = read(here / "originals/current_runtime270.py")
    adapter, proof = binding.derive_adapter(original, fragment)
    inventory_raw, inventory_pin = read(args.basis_index)
    inventory = json.loads(inventory_raw)
    assert len(inventory) == 2362
    basis_adapter = args.basis / "tests/current_runtime270.py"
    assert inventory[str(basis_adapter)]["bytes"] == binding.ADAPTER[0]
    assert inventory[str(basis_adapter)]["sha256"] == binding.ADAPTER[1]
    args.output.mkdir()
    current, origins = {}, {}
    report = dict(schema="heptatorch.root64.metadata10.owner-consumer-generation.v1",
                  status="RUNNING", basis=str(args.basis), output=str(args.output),
                  consumer_files=len(inventory), only_changed_relative="tests/current_runtime270.py",
                  new_generation_new_physical_identities=True, old_consumer_modified=False,
                  source_or_native_modified=False, native_executed=False)
    try:
        for name, expected in sorted(inventory.items()):
            source = Path(name)
            relative = source.relative_to(args.basis)
            assert relative.parts and ".." not in relative.parts
            raw, observed = read(source)
            assert observed == expected, "accepted active generation changed: " + name
            content = adapter if source == basis_adapter else raw
            target = args.output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(content)
            target.chmod(expected["mode"])
            result, target_pin = read(target)
            assert result == content
            current[str(target)] = target_pin
            origins[str(target)] = dict(source=name, original=expected, current=target_pin,
                                        changed=content != raw)
        assert sum(row["changed"] for row in origins.values()) == 1
        for name, expected in inventory.items():
            _, observed = read(Path(name))
            assert observed == expected, "original active generation changed during copy"
        for name, expected in current.items():
            _, observed = read(Path(name))
            assert observed == expected, "new owner generation changed during copy"
        for path, expected in ((here / "bind_owner.py", binding_pin),
                               (here / "owner_header_fragment.py", fragment_pin),
                               (here / "originals/current_runtime270.py", original_pin),
                               (args.basis_index, inventory_pin)):
            assert read(path)[1] == expected
        save(args.evidence / "current-files.json", current)
        save(args.evidence / "copy-origins.json", origins)
        save(args.evidence / "adapter-binding.json", proof)
        report.update(status="PASS_NEW_GENERATION_COMPLETE_INVERSE",
                      all_basis_files_bytes_and_nine_fields_unchanged=True,
                      all_output_files_bytes_and_nine_fields_unchanged=True,
                      original_adapter=pin(original), actual_adapter=pin(adapter),
                      basis_index=inventory_pin, binding=binding_pin, fragment=fragment_pin,
                      whole_original_adapter_inverse_exact=True,
                      original_owner_predicates_unchanged=True)
    except BaseException:
        report.update(status="FAIL_PRESERVED", error=traceback.format_exc())
    save(args.evidence / "report.json", report)
    print(json.dumps(report), flush=True)
    return 0 if report["status"] == "PASS_NEW_GENERATION_COMPLETE_INVERSE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
