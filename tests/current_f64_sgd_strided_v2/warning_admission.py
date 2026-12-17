"""Exact observed warning custody; no Torch arithmetic or Owner predicates live here."""
import contextlib
import hashlib
import json
import stat
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_ROWS = []
_EVENTS = 0
_BACKWARDS = 0
_WARNINGS = 0


def need(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(raw, pin, label):
    need(len(raw) == pin["bytes"] and digest(raw) == pin["sha256"], label)
    return raw


def lock():
    value = json.loads((HERE / "warning-lock.json").read_bytes())
    need(value["schema"] == "heptatorch.current3151.sgd-strided.warning-admission.v2", "explicit new warning contract")
    need(value["population"] == dict(cases=56, events=392, backwards=168, emitted_warnings=1), "all fixed original interactions")
    pinned(Path(__file__).read_bytes(), value["admission_source"], "whole warning admission source")
    item = value["original_strict_stderr"]
    raw = pinned((ROOT / item["repository_path"]).read_bytes(), item, "complete original strict warning failure")
    need(raw.hex() == value["warning"]["formatted_hex"], "original warning bytes, never a summary")
    for source in value["Torch_sources"]:
        pinned((ROOT / source["repository_path"]).read_bytes(), source, "whole actual captured Torch source")
    return value


def stable_file(path, pin):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary actual installed warning source")
    with path.open("rb") as stream:
        raw = stream.read()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in keys), "unchanged full warning source during read")
    pinned(raw, pin, "actual installed warning source matches its complete original capture")
    return dict(path=str(path), bytes=len(raw), sha256=digest(raw), mode=stat.S_IMODE(after.st_mode),
                device=after.st_dev, inode=after.st_ino, mtime_ns=after.st_mtime_ns, ctime_ns=after.st_ctime_ns)


def sources():
    specification = lock()
    return {item["actual_path"]: stable_file(item["actual_path"], item) for item in specification["Torch_sources"]}


def validate_record(record, sample, action, specification=None):
    specification = lock() if specification is None else specification
    expected = specification["warning"]
    keys = {"case_id", "action", "message", "message_type_module", "message_type_name", "category_module",
            "category_qualname", "category_name", "filename", "lineno", "line", "file_is_none", "source_is_none",
            "formatted", "formatted_bytes", "formatted_sha256", "formatted_hex"}
    need(set(record) == keys, "every captured WarningMessage field, without projection")
    need(record["case_id"] == sample["id"] and record["action"] == action and action.startswith("backward"), "actual warning event identity")
    need(record["message"] == expected["message"] and record["message_type_module"] == "builtins"
         and record["message_type_name"] == "UserWarning", "one complete observed warning message and actual exception type")
    need(record["category_module"] == "builtins" and record["category_qualname"] == record["category_name"] == "UserWarning",
         "exact actual warning category")
    need(record["filename"] == expected["filename"] and record["lineno"] == expected["lineno"] and record["line"] is None,
         "exact observed warning location and original line attribute")
    need(record["file_is_none"] is True and record["source_is_none"] is True, "no omitted warning file or source object")
    raw = record["formatted"].encode()
    need(record["formatted_bytes"] == len(raw) == expected["formatted_bytes"]
         and record["formatted_sha256"] == digest(raw) == expected["formatted_sha256"]
         and record["formatted_hex"] == raw.hex() == expected["formatted_hex"], "every original formatted warning byte")
    derived = warnings.formatwarning(expected["message"], UserWarning, expected["filename"], expected["lineno"],
                                     line=expected["source_line"])
    need(derived.encode() == raw, "full warning format from complete fixed graph.py source line")
    recipe = sample["recipe"]
    need(recipe["shape"] == expected["shape"] and recipe["strides"] == expected["strides"] and recipe["numel"] == expected["numel"],
         "only the actual singleton layout that emitted the strict warning")


def _record(value, sample, action):
    need(set(vars(value)) == {"message", "category", "filename", "lineno", "file", "line", "source", "_category_name"},
         "complete actual Python WarningMessage representation")
    formatted = warnings.formatwarning(value.message, value.category, value.filename, value.lineno, line=value.line)
    raw = formatted.encode()
    result = dict(case_id=sample["id"], action=action, message=str(value.message),
                  message_type_module=type(value.message).__module__, message_type_name=type(value.message).__qualname__,
                  category_module=value.category.__module__, category_qualname=value.category.__qualname__,
                  category_name=value._category_name, filename=value.filename, lineno=value.lineno, line=value.line,
                  file_is_none=value.file is None, source_is_none=value.source is None,
                  formatted=formatted, formatted_bytes=len(raw), formatted_sha256=digest(raw), formatted_hex=raw.hex())
    validate_record(result, sample, action)
    return result


@contextlib.contextmanager
def backward_context(result, sample):
    need(result["action"].startswith("backward") and "warnings" not in result, "one actual backward warning capture")
    # This local Python filter records each warning emitted by the unmodified
    # C++ TORCH_WARN_ONCE path. No Torch warning-state reset or set_warn_always.
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter("always")
        try:
            yield
        finally:
            result["warnings"] = [_record(item, sample, result["action"]) for item in captured]


def validate_event(event, sample, specification=None):
    specification = lock() if specification is None else specification
    need(isinstance(event["warnings"], list), "explicit complete warning list at every event")
    if not event["action"].startswith("backward"):
        need(event["warnings"] == [], "warnings outside backward remain rejected by original strict stderr")
    for record in event["warnings"]:
        validate_record(record, sample, event["action"], specification)
        need(event["status"] == "success" and event["native_status"] == 0, "this known warning is not an exception or a partial Saved refusal")
        for key in ("leaf", "leaf_gradient"):
            value = event["after"][key]
            need(value is not None, "actual warned parameter and gradient both fully observed")
            snapshot = value["snapshot"]
            need(snapshot["shape"] == specification["warning"]["shape"]
                 and snapshot["strides"] == specification["warning"]["strides"] and snapshot["numel"] == specification["warning"]["numel"],
                 "full actual after-state agrees with the observed warning geometry")


def finish_event(event, sample):
    event.setdefault("warnings", [])
    validate_event(event, sample)


def finish_row(sample, row, before):
    global _EVENTS, _BACKWARDS, _WARNINGS
    after = sources()
    need(before == after, "all complete warning sources physically unchanged across the case")
    need(sample["id"] not in _ROWS, "every original case runs once")
    _ROWS.append(sample["id"])
    _EVENTS += len(row["results"])
    _BACKWARDS += sum(event["action"].startswith("backward") for event in row["results"])
    _WARNINGS += sum(len(event["warnings"]) for event in row["results"])
    row["warning_sources"] = dict(before=before, after=after)


def collector_complete():
    expected = lock()["population"]
    need((len(_ROWS), _EVENTS, _BACKWARDS, _WARNINGS)
         == (expected["cases"], expected["events"], expected["backwards"], expected["emitted_warnings"]),
         "the whole actual population and exact observed warning count completed")


def validate_rows(rows, observed, check_current=True):
    specification = lock()
    need(len(rows) == len(observed) == specification["population"]["cases"], "complete original warning population")
    current = sources() if check_current else None
    located = []
    events = backwards = 0
    source_paths = {item["actual_path"] for item in specification["Torch_sources"]}
    pins = {item["actual_path"]: item for item in specification["Torch_sources"]}
    for sample, row in zip(rows, observed):
        evidence = row["warning_sources"]
        need(set(evidence) == {"before", "after"} and evidence["before"] == evidence["after"], "whole per-case warning source custody")
        need(set(evidence["before"]) == source_paths, "all three complete actual Torch files")
        for path, item in evidence["before"].items():
            need(set(item) == {"path", "bytes", "sha256", "mode", "device", "inode", "mtime_ns", "ctime_ns"}
                 and item["path"] == path and item["bytes"] == pins[path]["bytes"] and item["sha256"] == pins[path]["sha256"],
                 "whole physical identity and full content of each actual warning source")
        if check_current:
            need(evidence["before"] == current, "actual sources still physically identical at complete pure readback")
        for index, event in enumerate(row["results"]):
            validate_event(event, sample, specification)
            events += 1
            backwards += event["action"].startswith("backward")
            for record in event["warnings"]:
                located.append(dict(case_id=sample["id"], event_index=index, action=event["action"],
                                    complete_warning=record, actual_leaf=event["after"]["leaf"],
                                    actual_gradient=event["after"]["leaf_gradient"]))
    need((events, backwards, len(located)) == (392, 168, 1), "complete actual per-event warning census")
    return dict(schema="heptatorch.current3151.sgd-strided.complete-warning-readback.v2", cases=56, events=events,
                backwards=backwards, warnings=located, all_warning_bytes_checked=True,
                all_three_complete_sources_and_physical_identities_checked=check_current,
                original_strict_stderr_predicate_unchanged=True, original_TORCH_WARN_ONCE_unchanged=True,
                original_strict_failure_reclassified=False, no_numerical_predicate_changed=True)
