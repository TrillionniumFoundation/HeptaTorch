#!/usr/bin/env python3
"""Read three exact failed SOURCE reports from one immutable Actions artifact."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys

SCHEMA = "heptatorch.failed-canonical-source-artifact.complete-readback.v1"
TAG = "CANONICAL_ARTIFACT"
STAT = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
MAXIMUM_FILE = 8 * 1024 * 1024
MAXIMUM_CONSOLE = 8 * 1024 * 1024
PART_BYTES = 24 * 1024
EXPECTED_RUN = 51485350830
EXPECTED_JOB = 159107710199
EXPECTED_HEAD = "5975148542fccd93741afceaaebda170d461bed3"
EXPECTED_ARTIFACT = 17728815695
EXPECTED_ROWS = [
    ("canonical-complete-source-report", "source-report.json", "FAIL_LOGICAL_CANONICAL_ADMISSION_SOURCE"),
    ("finite-complete-source-report", "finite-preflight/source-report.json", "FAIL_CURRENT_LOGICAL_COLLECTOR_SOURCE"),
    ("original55-complete-source-report", "finite-preflight/original-f58/source-report.json", "PASS_ACTUAL_CPYTHON_LOGICAL_COLLECTOR_SOURCE_ONLY"),
]


def need(condition, message):
    if not condition:
        raise ValueError("complete failed SOURCE readback: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate JSON field")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("non-finite JSON constant")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")


def physical(path, expected=None):
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete ordinary path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 < before.st_size <= MAXIMUM_FILE,
         "one bounded single-link complete report")
    first = {key: getattr(before, key) for key in STAT}
    with path.open("rb") as stream:
        opened = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT}
        raw = stream.read(before.st_size + 1)
        eof = stream.read(1)
        closed = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT}
    after = {key: getattr(path.lstat(), key) for key in STAT}
    need(first == opened == closed == after and len(raw) == before.st_size and eof == b"",
         "full EOF with unchanged physical report")
    got = identity(raw)
    if expected is not None:
        need(type(expected) is dict and set(expected) == {"blob_sha", "bytes", "sha256"}
             and type(expected["bytes"]) is int and got == expected,
             "all three original terminal-index content identities")
    return raw, dict(path=str(path), identity=got, physical=first)


def frame(role, raw):
    count = (len(raw) + PART_BYTES - 1) // PART_BYTES
    lines = [TAG + "-COMPLETE " + json.dumps(dict(role=role, parts=count, identity=identity(raw)), sort_keys=True)]
    for index in range(count):
        part = raw[index * PART_BYTES:(index + 1) * PART_BYTES]
        lines.append(TAG + "-PART " + json.dumps(dict(role=role, index=index, bytes=len(part),
            sha256=hashlib.sha256(part).hexdigest(), base64=base64.b64encode(part).decode("ascii")), sort_keys=True))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--artifact-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1 and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "actual isolated unoptimized CPython 3.12")
    need(os.environ.get("GITHUB_REPOSITORY") == "TrillionniumFoundation/HeptaTorch"
         and os.environ.get("GITHUB_REF") == "refs/heads/hia/continuation-20261215"
         and os.environ.get("GITHUB_JOB") == "source", "one actual repository diagnostic job")
    input_raw, input_fact = physical(args.input.absolute())
    need(input_fact["identity"]["sha256"] == args.input_sha256, "whole caller-bound diagnostic input")
    spec = decode(input_raw)
    need(spec["schema"] == SCHEMA + ".input" and spec["source_only"] is True
         and spec["actual_native"] is spec["qualification_granted"] is False
         and spec["run"] == EXPECTED_RUN and spec["job"] == EXPECTED_JOB
         and spec["head"] == EXPECTED_HEAD and spec["artifact"]["id"] == EXPECTED_ARTIFACT
         and len(spec["reports"]) == 3, "exact historical stopped SOURCE artifact scope")
    self_raw, self_fact = physical(Path(__file__).resolve(strict=True),
        {key: spec["program"][key] for key in ("blob_sha", "bytes", "sha256")})
    root = args.artifact_root.absolute()
    need(root.resolve(strict=True) == root and root.is_dir() and not root.is_symlink(),
         "exact downloaded artifact root")
    need(Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) in root.parents,
         "separate diagnostic artifact under runner temporary directory")
    output = args.output.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.exists()
         and not output.is_symlink() and root not in output.parents,
         "fresh complete diagnostic report outside original artifact")
    retained, rows = [], []
    for declaration, expected_row in zip(spec["reports"], EXPECTED_ROWS):
        role, relative, expected_status = expected_row
        need(declaration["role"] == role and declaration["path"] == relative
             and declaration["status"] == expected_status
             and str(PurePosixPath(relative)) == relative and not PurePosixPath(relative).is_absolute()
             and ".." not in PurePosixPath(relative).parts, "closed ordered complete report roles")
        raw, fact = physical(root / relative, declaration["identity"])
        value = decode(raw)
        need(type(value) is dict and value["status"] == expected_status
             and value["source_only"] is True and value["actual_native"] is False
             and value["actual_Torch"] is False and value["actual_HIA_compiler"] is False,
             "exact stopped SOURCE scope without native qualification")
        if role == "original55-complete-source-report":
            need(value["passed_controls"] == 55 and len(value["controls"]) == 55
                 and all(row["status"] == "PASS" for row in value["controls"])
                 and value["primary_present"] is False and value["complete_retention_errors"] == [],
                 "entire original 55 actual SOURCE result")
        else:
            need(value["primary_present"] is True and type(value["complete_primary"]) is dict,
                 "complete original failure record retained")
        retained.append((role, raw, fact))
        rows.append(dict(role=role, original_index_identity=declaration["identity"],
            complete_artifact_fact=fact, status=value["status"],
            complete_primary=value.get("complete_primary"), complete_retention_errors=value["complete_retention_errors"],
            actual_source_control_count=len(value.get("controls", [])),
            actual_method_control_count=len(value.get("method_controls", [])),
            actual_composition_control_count=len(value.get("composition_controls", []))))
    for role, raw, fact in retained:
        reread, current = physical(Path(fact["path"]), fact["identity"])
        need(reread == raw and current == fact, "every whole original report unchanged after parsing")
    need(physical(args.input.absolute())[0] == input_raw
         and physical(Path(__file__).resolve(strict=True))[0] == self_raw, "complete diagnostic inputs unchanged")
    result = dict(schema=SCHEMA, status="PASS_COMPLETE_STOPPED_SOURCE_ARTIFACT_READBACK",
        run=EXPECTED_RUN, job=EXPECTED_JOB, head=EXPECTED_HEAD, artifact=spec["artifact"],
        original_terminal_capture=spec["original_terminal_capture"],
        complete_input=input_fact, complete_program=self_fact,
        complete_reports=rows, complete_original_bytes=sum(len(raw) for role, raw, fact in retained),
        source_only=True, original_SOURCE_failed=True, qualification_granted=False,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        current_SOURCE_qualification_granted=False, prior_emitter_or_limits_modified=False,
        independent_artifact_transport_limit_bytes=MAXIMUM_CONSOLE)
    result_raw = encode(result)
    need(len(result_raw) <= MAXIMUM_FILE, "bounded complete diagnostic result")
    framed = "".join(frame(role, raw) for role, raw, fact in retained)
    framed += frame("complete-stopped-artifact-readback", result_raw)
    need(len(framed.encode("utf-8")) <= MAXIMUM_CONSOLE, "entire independent artifact transport fits before any emission")
    with output.open("xb") as stream:
        need(stream.write(result_raw) == len(result_raw), "whole diagnostic write")
        stream.flush()
        os.fsync(stream.fileno())
    need(physical(output)[0] == result_raw, "entire diagnostic readback")
    sys.stdout.write(framed)
    sys.stdout.flush()


if __name__ == "__main__":
    main()
