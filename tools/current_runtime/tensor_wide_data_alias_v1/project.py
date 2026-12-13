#!/usr/bin/env python3
"""Compose the one-body public wide-float data-alias extension; execute no HIA."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SHA256 = "a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08"
CANDIDATE_SHA256 = "73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278"
SOURCE_BYTES = 4707552
FUNCTIONS = 1445
BEFORE = "before/data_alias.hepta"
AFTER = "after/data_alias.hepta"
OLD_GUARD = b"  branch v28 b3(v7) b4(v7,v8)\n"
NEW_GUARD = b"  branch v22 b3(v7) b4(v7,v8)\n"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"


def need(value, message):
    if not value:
        raise ValueError("wide data alias source: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw), git_blob_sha1=git_blob(raw))


def stable_read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mtime_ns,
                            row.st_ctime_ns, row.st_mode, row.st_nlink)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete unchanged source " + str(path))
    return raw


def definitions(raw):
    hits = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", raw, re.M))
    need(len(hits) == FUNCTIONS and raw[:hits[0].start()] == HEADER,
         "fixed complete HIA header and all 1445 definitions")
    rows = []
    for index, match in enumerate(hits):
        name = match.group(1).decode("ascii")
        end = hits[index + 1].start() if index + 1 < len(hits) else len(raw)
        body = raw[match.start():end]
        need(body.endswith(b"end\n"), "complete function boundary " + name)
        rows.append((name, body))
    need(len({name for name, _ in rows}) == FUNCTIONS, "unique complete function names")
    return rows


def verify_inputs(expected_contract_sha256, bind=None):
    need(isinstance(expected_contract_sha256, str)
         and re.fullmatch("[0-9a-f]{64}", expected_contract_sha256),
         "explicit whole source-contract SHA256")
    read = stable_read if bind is None else bind
    contract_raw = read(HERE / "source-contract.json")
    need(sha(contract_raw) == expected_contract_sha256, "whole fixed contract")
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.wide-data-alias1445.source-contract.v1"
         and contract["status"] == "INACTIVE_SOURCE_ONLY"
         and contract["functions"] == FUNCTIONS
         and contract["changed_functions"] == ["data_alias"]
         and contract["unchanged_functions"] == FUNCTIONS - 1,
         "fixed one-body source scope")
    need(contract["parent"]["sha256"] == PARENT_SHA256
         and contract["candidate"]["sha256"] == CANDIDATE_SHA256
         and contract["parent"]["bytes"] == contract["candidate"]["bytes"] == SOURCE_BYTES,
         "complete parent and candidate identities")
    files = {}
    for relative, expected in contract["local_inputs"].items():
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts, "local package path")
        raw = read(HERE / path)
        need(pin(raw) == expected, "whole source input " + relative)
        files[relative] = raw
    need(BEFORE in files and AFTER in files and "project.py" in files, "complete composition inputs")
    before, after = files[BEFORE], files[AFTER]
    need(before.count(OLD_GUARD) == 1 and NEW_GUARD not in before
         and after.count(NEW_GUARD) == 1 and OLD_GUARD not in after,
         "one original and one successor branch")
    need(before.replace(OLD_GUARD, NEW_GUARD, 1) == after
         and after.replace(NEW_GUARD, OLD_GUARD, 1) == before,
         "entire 981-byte body forward and inverse")
    return contract, files


def recover_previous(candidate, expected_contract_sha256, bind=None):
    contract, files = verify_inputs(expected_contract_sha256, bind)
    need(pin(candidate) == contract["candidate"], "whole exact candidate")
    before, after = files[BEFORE], files[AFTER]
    need(candidate.count(after) == 1, "one complete successor body")
    parent = candidate.replace(after, before, 1)
    need(pin(parent) == contract["parent"], "whole exact parent inverse")
    old_rows, new_rows = definitions(parent), definitions(candidate)
    need([name for name, _ in old_rows] == [name for name, _ in new_rows],
         "unchanged complete function order")
    changed = [left[0] for left, right in zip(old_rows, new_rows) if left != right]
    need(changed == ["data_alias"], "all other 1444 whole functions are identical")
    return parent


def compose(parent, expected_contract_sha256, bind=None):
    contract, files = verify_inputs(expected_contract_sha256, bind)
    need(pin(parent) == contract["parent"], "whole exact parent source")
    before, after = files[BEFORE], files[AFTER]
    need(parent.count(before) == 1, "one complete original data_alias")
    candidate = parent.replace(before, after, 1)
    need(recover_previous(candidate, expected_contract_sha256, bind) == parent,
         "complete parent byte inverse")
    return candidate


def verify_source(candidate, expected_contract_sha256, bind=None):
    parent = recover_previous(candidate, expected_contract_sha256, bind)
    need(compose(parent, expected_contract_sha256, bind) == candidate,
         "whole candidate forward replay")
    return dict(status="PASS_LOCAL_SOURCE_BYTES_ONLY", parent=pin(parent), candidate=pin(candidate),
                source_contract_sha256=expected_contract_sha256, functions=FUNCTIONS,
                changed_functions=["data_alias"], unchanged_functions=FUNCTIONS - 1,
                complete_source_inverse=True, whole_function_order_unchanged=True,
                HIA_parser_executed=False, compiler_executed=False, native_executed=False,
                Torch_executed=False, qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--candidate-out", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    parent = stable_read(args.parent)
    candidate = compose(parent, args.expected_contract_sha256)
    report = verify_source(candidate, args.expected_contract_sha256)
    with args.candidate_out.open("xb") as handle:
        handle.write(candidate)
    need(stable_read(args.candidate_out) == candidate, "whole create-only emitted candidate")
    encoded = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with args.report.open("xb") as handle:
        handle.write(encoded)
    need(stable_read(args.report) == encoded and stable_read(args.parent) == parent,
         "complete emitted report and unchanged parent")
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
