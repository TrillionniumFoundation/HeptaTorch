"""Exact file schemas for restored cold artifacts; original physical receipts are never rewritten."""
import json
from pathlib import PurePosixPath
import stat

COLD_STAT = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
INPUT_STAT = COLD_STAT + ("st_nlink",)
FACT_KEYS = {"bytes", "sha256", "mode", "stat"}
CONTENT_KEYS = {"bytes", "sha256", "mode"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def clone(value):
    return json.loads(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False))


def identity(value, label):
    need(type(value) is dict and set(value) == {"bytes", "sha256"}
         and type(value["bytes"]) is int and value["bytes"] >= 0
         and type(value["sha256"]) is str and len(value["sha256"]) == 64
         and all(char in "0123456789abcdef" for char in value["sha256"]),
         "exact whole byte identity: " + label)
    return dict(value)


def file_fact(value, fields, label):
    need(fields in (COLD_STAT, INPUT_STAT)
         and type(value) is dict and set(value) == FACT_KEYS,
         "exact declared physical file schema: " + label)
    identity({key:value[key] for key in ("bytes", "sha256")}, label)
    mode, row = value["mode"], value["stat"]
    need(type(mode) is int and 0 <= mode <= 0o7777
         and type(row) is dict and set(row) == set(fields)
         and all(type(row[key]) is int for key in fields)
         and row["st_dev"] >= 0 and row["st_ino"] > 0
         and stat.S_ISREG(row["st_mode"]) and row["st_size"] == value["bytes"]
         and stat.S_IMODE(row["st_mode"]) == mode
         and (fields == COLD_STAT or row["st_nlink"] == 1),
         "whole regular-file content/mode and original declared stat fields: " + label)
    return {key:value[key] for key in ("bytes", "sha256", "mode")}


def path_name(name, absolute, label):
    need(type(name) is str and name and "\x00" not in name,
         "nonempty physical path: " + label)
    path = PurePosixPath(name)
    need(path.is_absolute() is absolute and str(path) == name
         and all(part not in ("", ".", "..") for part in path.parts),
         "canonical unchanged physical path: " + label)
    return name


def file_map(rows, fields, absolute, label, expected_names=None):
    need(type(rows) is dict and rows, "complete nonempty physical map: " + label)
    if expected_names is not None:
        need(set(rows) == set(expected_names), "exact whole physical file population: " + label)
    return {path_name(name, absolute, label):file_fact(row, fields, label + "/" + name)
            for name,row in sorted(rows.items())}


def same_file_map(historical, current, fields, absolute, label, expected_names=None):
    left = file_map(historical, fields, absolute, label + ":historical", expected_names)
    right = file_map(current, fields, absolute, label + ":current", expected_names)
    need(left == right, "all historical/current file bytes, digest and mode agree: " + label)
    return left


def generated_files(value, label):
    need(type(value) is dict and set(value) == {
        "complete_source_check", "complete_source_admission", "complete_generated_source_files"},
        "exact complete generated-source binding schema: " + label)
    result = clone(value)
    identity(value["complete_source_check"], label + "/source-check")
    identity(value["complete_source_admission"], label + "/source-admission")
    result["complete_generated_source_files"] = file_map(
        value["complete_generated_source_files"], COLD_STAT, False, label + "/files")
    return result


def partition_files(value, label):
    need(type(value) is dict and set(value) == {"a", "b"},
         "exact two complete cold partitions: " + label)
    result = {}
    for side, rows in value.items():
        need(type(rows) is dict and len(rows) == 58
             and {"runtime.hepta", "manifest.json", "partition.json"} <= set(rows)
             and all(name in ("runtime.hepta", "manifest.json", "partition.json")
                     or (name.startswith("units/") and name.endswith(".hepta")
                         and len(PurePosixPath(name).parts) == 2) for name in rows),
             "all55 unit files plus all three original partition files: " + label)
        result[side] = file_map(rows, COLD_STAT, False, label + "/" + side)
    need(set(result["a"]) == set(result["b"]),
         "both complete partition populations are identical")
    return result


def build_files(value, label):
    need(type(value) is dict and set(value) == {"a", "b"},
         "exact two complete physical native populations: " + label)
    result = {}
    for side, row in value.items():
        need(type(row) is dict and set(row) == {"executable", "objects"}
             and type(row["objects"]) is dict and len(row["objects"]) == 55,
             "whole executable and all55 separately produced objects: " + label)
        result[side] = dict(executable=file_fact(row["executable"], COLD_STAT, label+"/"+side+"/ELF"),
            objects=file_map(row["objects"], COLD_STAT, False, label+"/"+side+"/objects"))
    need(set(result["a"]["objects"]) == set(result["b"]["objects"]),
         "both cold object populations are identical")
    return result


def tool_reports(value, label):
    need(type(value) is dict and set(value) == {"toolchain", "linker32", "linker16"},
         "all three complete original toolchain reports: " + label)
    result = clone(value)
    for name, row in value.items():
        need(type(row) is dict and set(row) == {"report", "physical_report"}
             and type(row["report"]) is dict,
             "whole original report and its separate actual physical file: " + label)
        result[name]["physical_report"] = file_fact(
            row["physical_report"], COLD_STAT, label + "/" + name)
        need(result[name]["report"] == row["report"],
             "original toolchain contents, processes and errors are never projected")
    return result


def cold_readback(value, label):
    need(type(value) is dict and set(value) == {
        "fixed_inputs", "generated_source_files", "partition_files", "build_files"},
        "exact explicit current cold readback fields: " + label)
    return dict(
        fixed_inputs=file_map(value["fixed_inputs"], COLD_STAT, False, label+"/fixed"),
        generated_source_files=generated_files(value["generated_source_files"], label+"/generated"),
        partition_files=partition_files(value["partition_files"], label+"/partitions"),
        build_files=build_files(value["build_files"], label+"/native"))


def history_matches(value, historical, label):
    need(type(historical) is dict and set(historical) == {
        "source_fixed_inputs", "native_fixed_inputs", "source_generated_files",
        "native_generated_files", "partition_files", "build_files"},
        "exact historical physical populations without rewriting: " + label)
    current = cold_readback(value, label + "/current")
    fixed = file_map(historical["source_fixed_inputs"], COLD_STAT, False, label+"/source-fixed")
    need(historical["source_fixed_inputs"] == historical["native_fixed_inputs"],
         "whole original source/native fixed physical snapshots remain equal")
    need(fixed == file_map(historical["native_fixed_inputs"], COLD_STAT, False,
                          label+"/native-fixed") == current["fixed_inputs"],
         "all fixed original/current bytes and modes remain equal")
    need(historical["source_generated_files"] == historical["native_generated_files"],
         "whole original source/native generated-file physical snapshots remain equal")
    need(generated_files(historical["source_generated_files"], label+"/source-generated")
         == generated_files(historical["native_generated_files"], label+"/native-generated")
         == current["generated_source_files"]
         and partition_files(historical["partition_files"], label+"/historical-partitions")
             == current["partition_files"]
         and build_files(historical["build_files"], label+"/historical-native")
             == current["build_files"],
         "every original/current generated source, partition, object and ELF byte/mode matches")
    return current
