#!/usr/bin/env python3
"""Copy independent CPython and installed-reference trees for parallel producers.

This prepares an interpreter, not a numerical result. Each later producer must
still perform its complete original live reference and source/build admission.
The existing repository wheel snapshots are only read, never republished.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COPY_HELPER = "a884b23b5d298f6feb9bb12927102bfc7664864245ace25b469cdd228865719b"
CUSTODY = "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def need(value, message):
    if not value:
        raise ValueError("independent oracle replica: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, expected, name):
    raw = path.read_bytes()
    need(sha(raw) == expected, "complete unchanged dependency " + str(path))
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


VALIDATE = '''
import hashlib, importlib.metadata as metadata, json, sys, types
from pathlib import Path
repository, base, oracle, output = map(Path, sys.argv[1:])
assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert Path(sys.prefix) == oracle and Path(sys.base_prefix) == base
assert Path(sys.executable) == oracle / "bin/python" and not Path(sys.executable).is_symlink()
assert all(Path(p) == base or base in Path(p).parents or Path(p) == oracle or oracle in Path(p).parents for p in sys.path)
assert "include-system-site-packages = false" in (oracle / "pyvenv.cfg").read_text()
assert "torch" not in sys.modules
path = repository / "tests/pinned_reference_custody.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
custody = types.ModuleType("independent_oracle_original_custodian")
custody.__file__ = str(path)
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),custody.__dict__)
anchor = custody.wheel_anchor(repository)
distribution = metadata.distribution("torch")
actual = Path(distribution.locate_file("")).resolve(strict=True)
assert actual == oracle / "lib/python3.12/site-packages"
assert Path(distribution._path).resolve() == actual / anchor["dist_info"]
observed = custody._installation_observation(repository, actual, anchor)
assert len(observed) == 12567 and sum(row["bytes"] for row in observed.values()) == 751277549
assert "torch" not in sys.modules
report = dict(status="PASS_ALL_ORIGINAL_INSTALLED_BYTES_WITHOUT_TORCH_IMPORT",
    python=sys.executable, python_version=sys.version, prefix=sys.prefix,
    base_prefix=sys.base_prefix, sys_path=sys.path, members=observed,
    installed_members=12567, installed_bytes=751277549,
    reference_snapshot_shared_read_only=True, Torch_imported=False, native_executed=False)
with output.open("x") as stream:
    stream.write(json.dumps(report,indent=2,sort_keys=True)+"\\n")
print(json.dumps({key:report[key] for key in ("status","python","installed_members","installed_bytes")}),flush=True)
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("python-base", "oracle", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "use CPython3.12 -I -S -B")
    own = Path(__file__).read_bytes()
    helper_path = HERE / "isolated_original35_oracle.py"
    helper = load(helper_path, COPY_HELPER, "oracle_replica_original_physical_copy")
    supervisor = load(ROOT / "tests/current_runtime_process.py", SUPERVISOR,
                      "oracle_replica_original_process_supervisor")
    original_base = helper.physical(args.python_base)
    original_oracle = helper.physical(args.oracle)
    original_site = helper.physical(original_oracle / "lib/python3.12/site-packages")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists()
         and not any(output == p or output.is_relative_to(p)
                     for p in (ROOT, original_base, original_oracle)),
         "new physical output outside the repository and original runtime trees")
    output.mkdir(parents=True)
    evidence = output / "preparation"
    evidence.mkdir()
    result = dict(schema="heptatorch.independent-oracle-replica.v1", status="RUNNING",
        source_copy_helper_sha256=COPY_HELPER, producer_sha256=sha(own),
        Torch_executed=False, native_executed=False,
        historical_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    try:
        base, oracle = output / "python-base", output / "oracle"
        base_tree, base_raw = helper.copy_tree(original_base, base, "python-base", evidence)
        created = helper.execute([str(base / "bin/python3.12"), "-I", "-B", "-m", "venv",
            "--copies", "--without-pip", str(oracle)], evidence / "create-venv", ROOT, supervisor)
        site_tree, site_raw = helper.copy_tree(original_site,
            oracle / "lib/python3.12/site-packages", "site-packages", evidence)
        need(helper.hash_file(oracle / "bin/python") == helper.hash_file(original_base / "bin/python3.12"),
             "the actual replica interpreter is the complete fixed original ELF")
        validation = evidence / "installed-members.json"
        validated = helper.execute([str(oracle / "bin/python"), "-I", "-B", "-c", VALIDATE,
            str(ROOT), str(base), str(oracle), str(validation)], evidence / "validate-installed", ROOT, supervisor)
        validated_raw = validation.read_bytes()
        observed = json.loads(validated_raw)
        need(observed["status"] == "PASS_ALL_ORIGINAL_INSTALLED_BYTES_WITHOUT_TORCH_IMPORT",
             "complete original installed-member and process-prefix admission")
        original_inodes = {(row["source_physical"]["device"], row["source_physical"]["inode"])
            for tree in (base_tree, site_tree) for row in tree["entries"].values() if row["kind"] == "file"}
        original_interpreter = (original_oracle / "bin/python").stat()
        original_inodes.add((original_interpreter.st_dev, original_interpreter.st_ino))
        inventory, private_inodes = {}, set()
        for label, tree in (("python-base", base), ("oracle", oracle)):
            before = helper.census(tree)
            for relative, row in before.items():
                if row["kind"] == "file":
                    physical = row["physical"]
                    inode = physical["device"], physical["inode"]
                    need(physical["links"] == 1 and inode not in original_inodes
                         and inode not in private_inodes, "all private regular inodes are independent")
                    private_inodes.add(inode)
                    row = dict(row, sha256=helper.hash_file(tree / relative, physical))
                inventory[label + "/" + relative] = row
            need(helper.census(tree) == before, "entire replica census unchanged through full readback")
        raw = helper.dump(evidence / "physical-inventory.json", inventory)
        packed = gzip.compress(raw, compresslevel=9, mtime=0)
        need(gzip.decompress(packed) == raw, "complete physical inventory compression")
        (evidence / "physical-inventory.json.gz").write_bytes(packed)
        need(Path(__file__).read_bytes() == own and sha(helper_path.read_bytes()) == COPY_HELPER,
             "all preparation implementations remain unchanged")
        lock = output / "strict-oracle.lock"
        with lock.open("xb"):
            pass
        result.update(status="PREPARED_PHYSICALLY_INDEPENDENT_ORACLE_ONLY", python=str(oracle / "bin/python"),
            python_base=str(base), oracle_lock=str(lock), original_python_base=str(original_base),
            original_oracle=str(original_oracle), private_regular_files=len(private_inodes),
            original_and_replica_regular_inodes_disjoint=True, all_private_regular_files_single_link=True,
            complete_cpython_and_site_byte_copies=True, repository_snapshot_read_only=True,
            physical_inventory_sha256=sha(raw), python_copy_sha256=sha(base_raw), site_copy_sha256=sha(site_raw),
            installed_members=12567, installed_bytes=751277549, installed_observation_sha256=sha(validated_raw),
            creation_receipt=created, validation_receipt=validated,
            later_numerical_producer_requires_all_original_live_reference_checks=True)
    except BaseException:
        result.update(status="FAIL_ORACLE_REPLICA_PREPARATION", error=traceback.format_exc())
    helper.dump(output / "report.json", result)
    print(json.dumps({key:result[key] for key in ("status", "Torch_executed", "native_executed")}), flush=True)
    return 0 if result["status"] == "PREPARED_PHYSICALLY_INDEPENDENT_ORACLE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
