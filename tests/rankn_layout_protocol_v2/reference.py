"""Reuse the complete fixed layout reference reader and check its process capture."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_strided_chained_layout_v1/reference_rows.py"
ORIGINAL_SHA = "97af2c3b5ef733a496c003d07f908c60b12a22730f32aa5de2ea6ec5c8c23b4e"
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
    raise ValueError("complete frozen original layout actual-reference reader")
spec = importlib.util.spec_from_file_location("layout60021_original_reference_reader", ORIGINAL)
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
if ORIGINAL.read_bytes() != raw:
    raise ValueError("original layout reader unchanged during import")
SOURCE_NAMES = original.SOURCE_NAMES
identity, digest, need = original.identity, original.digest, original.need
stream_spec = importlib.util.spec_from_file_location("layout60021_bounded_reference", HERE / "stream_reference.py")
streaming = importlib.util.module_from_spec(stream_spec)
stream_spec.loader.exec_module(streaming)
bounded_read, DERIVATION = streaming.derive(original)


def read(directory, recipes):
    directory = Path(directory).resolve(strict=True)
    rows, provenance = bounded_read(directory, recipes)
    process = json.loads((directory / "process.json").read_bytes())
    for name in ("stdout", "stderr"):
        raw = (directory / ("process." + name)).read_bytes()
        need(len(raw) == process[name + "_bytes"] and hashlib.sha256(raw).hexdigest() == process[name + "_sha256"]
             and process[name + "_EOF"] is True, "entire actual layout reference process stream: " + name)
    need(process["exit_code"] == 0 and process["stderr_bytes"] == 0,
         "successful actual layout reference process")
    collector = ROOT / "tests/rankn_strided_chained_layout_v1/reference.py"
    need(hashlib.sha256(collector.read_bytes()).hexdigest() == process["collector_sha256"],
         "entire unchanged original actual collector")
    terminal = json.loads((directory / "process.stdout").read_bytes().splitlines()[-1])
    report = json.loads((directory / "report.json").read_bytes())
    need(all(report[key] == value for key, value in terminal.items()), "literal terminal agrees with complete actual report")
    provenance = dict(provenance, process_capture=identity(directory / "process.json"),
                      process_stdout=identity(directory / "process.stdout"),
                      process_stderr=identity(directory / "process.stderr"),
                      bounded_reader_derivation=DERIVATION,
                      complete_expanded_row_bytes=rows.expanded_bytes)
    return rows, provenance
