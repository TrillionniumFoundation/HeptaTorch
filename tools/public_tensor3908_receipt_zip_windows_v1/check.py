#!/usr/bin/env python3
"""Finite controls of the new fixed-window wiring; no original artifact download."""
import argparse
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    lock_raw = (HERE / "source-lock.json").read_bytes()
    assert hashlib.sha256(lock_raw).hexdigest() == args.source_lock_sha256
    lock = json.loads(lock_raw)
    body = (HERE / "receive.py").read_bytes()
    assert dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest()) == lock["files"]["receive.py"]
    M = types.ModuleType("fixed_tensor3908_window_controls_target")
    M.__file__ = str(HERE / "receive.py")
    exec(compile(body, M.__file__, "exec", dont_inherit=True, optimize=0), M.__dict__)
    R, D, Z, contract, parent, sources, source_lock, source_state = M.source_inputs(args.source_lock_sha256)
    output = args.output.absolute()
    assert output == Path(os.environ["RUNNER_TEMP"]).resolve(strict=True) / (
        "hia-tensor3908-receipt-window-controls-" + os.environ["RECEIPT_WINDOW"])
    assert not output.exists()
    output.mkdir()
    results = []
    def accepted(label, fn):
        result = fn()
        results.append(dict(label=label, accepted=True, complete_result=result, synthetic_control=True))
    def rejected(label, fn):
        try:
            fn()
        except (ValueError, AssertionError, KeyError) as error:
            results.append(dict(label=label, rejected=True, exception_type=type(error).__name__,
                message=str(error), complete_traceback=traceback.format_exc(), synthetic_control=True))
        else:
            raise AssertionError("new finite control did not reject " + label)
    def exact_layout():
        rows = M.layout(4757234, 675000)
        assert len(rows) == 8 and rows == [
            dict(index=i, start=i * 675000, end=min((i + 1) * 675000, 4757234))
            for i in range(8)]
        assert rows[3]["end"] == rows[4]["start"] == 2700000 and rows[-1]["end"] == 4757234
        assert sum(row["end"] - row["start"] for row in rows) == 4757234
        return rows
    accepted("eight exact whole-ZIP byte intervals and two nonoverlapping four-part windows", exact_layout)
    accepted("zero-byte original stream remains represented", lambda: M.layout(0, 675000))
    rejected("negative original extent", lambda: M.layout(-1, 675000))
    rejected("boolean is not an integer extent", lambda: M.layout(True, 675000))
    rejected("zero part size", lambda: M.layout(1, 0))
    assert M.expected_names(parent, contract) == contract["complete_expected_ZIP_names"]
    assert len(contract["complete_expected_ZIP_names"]) == 188
    originals = {
        "run": D.parse_json(sources["original-run.json"]),
        "jobs": D.parse_json(sources["original-jobs.json"]),
        "artifacts": D.parse_json(sources["original-artifacts.json"])}
    def official_case(label, mutation=None):
        values = copy.deepcopy(originals)
        if mutation:
            mutation(values)
        target = output / label
        target.mkdir()
        class FixtureAPI:
            parse_json = staticmethod(D.parse_json)
            @staticmethod
            def api_json(c, suffix, token, destination):
                assert c == contract and token == "synthetic-no-network-token"
                key = "jobs" if "/jobs?" in suffix else "artifacts" if "/artifacts?" in suffix else "run"
                value = values[key]
                R.write_raw(destination, M.json_raw(value))
                return value
        return M.official(R, FixtureAPI, contract, target, "fixture", "synthetic-no-network-token")
    accepted("actual generated official function with all complete frozen objects", lambda: official_case("official-positive"))
    rejected("missing exact artifact", lambda: official_case("missing-artifact",
        lambda value: value["artifacts"].update(total_count=0, artifacts=[])))
    rejected("extra artifact is not silently ignored", lambda: official_case("extra-artifact",
        lambda value: value["artifacts"].update(total_count=2,
            artifacts=value["artifacts"]["artifacts"] + [copy.deepcopy(value["artifacts"]["artifacts"][0])])))
    rejected("replacement artifact identity", lambda: official_case("replacement-artifact",
        lambda value: value["artifacts"]["artifacts"][0].update(id=1)))
    rejected("wrong original source head", lambda: official_case("wrong-original-head",
        lambda value: value["run"].update(head_sha="0" * 40)))
    rejected("changed complete original job", lambda: official_case("changed-job",
        lambda value: value["jobs"]["jobs"][0].update(conclusion="success")))
    def exporter_positive():
        target = output / "export-positive"
        target.mkdir()
        R.write_raw(target / "bytes.bin", b"\x00\xff\x80complete arbitrary bytes\n")
        R.write_raw(target / "empty.bin", b"")
        captured = io.StringIO()
        with contextlib.redirect_stdout(captured):
            result = R.export_complete(D, contract, target)
        rows = [json.loads(line) for line in captured.getvalue().splitlines()]
        chunks = rows[:-1]
        assert rows[-1] == result and result["complete_file_count"] == 2
        assert all(len(row) == 12 and len(row["encoded"]) <= contract["limits"]["chunk_characters"]
                   for row in chunks)
        assert result["complete_encoded_characters_including_inventory"] <= 4194304
        assert result["complete_raw_bytes_including_inventory"] <= contract["limits"]["maximum_export_raw_bytes"]
        inv = D.parse_json(R.stable(target / "transport-inventory.json")[0])
        assert inv["files"][1]["complete_identity"]["bytes"] == 0 and len(inv["files"][1]["complete_parts"]) == 1
        return dict(complete_result=result, complete_chunk_rows=chunks, complete_inventory=inv)
    accepted("unchanged original exporter receives complete byte and empty streams", exporter_positive)
    def exporter_rejection():
        target = output / "export-rejection"
        target.mkdir()
        R.write_raw(target / "bytes.bin", b"all proposed bytes must survive rejection")
        restricted = copy.deepcopy(contract)
        restricted["limits"]["maximum_encoded_characters"] = 1
        captured = io.StringIO()
        try:
            with contextlib.redirect_stdout(captured):
                R.export_complete(D, restricted, target)
        except ValueError:
            assert captured.getvalue() == ""
            assert (target / "transport-inventory.json").is_file()
            assert R.stable(target / "bytes.bin")[0] == b"all proposed bytes must survive rejection"
            raise
    rejected("actual original total guard refuses before any chunk and retains complete proposed inventory",
             exporter_rejection)
    for name, row in source_state.items():
        assert R.stable(HERE / name, row["identity"])[1] == row["physical"]
    result = dict(schema="heptatorch.public.tensor3908.receipt-window-finite-controls.v1",
        status="PASS_ACTUAL_CPYTHON_GENERATED_WINDOW_INTERFACES_ONLY", complete_controls=results,
        control_count=len(results), complete_generated_source=M.identity(body),
        fixed188_original_names=contract["complete_expected_ZIP_names"],
        original_artifact_downloaded=False, original_ZIP_decoded=False,
        native_executed=False, Torch_executed=False, original_codec_controls_reexecuted=False)
    R.save(output / "result.json", result)
    print(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return result

if __name__ == "__main__":
    main()
