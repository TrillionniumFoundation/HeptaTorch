#!/usr/bin/env python3
"""Bind two independent cold2191 builds, every artifact and every original compile stream."""
import argparse, hashlib, json, stat, sys, traceback
from pathlib import Path

SOURCE = "e2b12e49e87003c589273d0649976d02c10ed267cb635949dc3925a141ee315d"
NATIVE = "7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "8f3da261f5ef3924460897031a23ed1eb4d69cac9537e8da87a6cea738cf4417"
STAGING = "82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), "ordinary singly linked input")
    raw = path.read_bytes()
    b = path.lstat()
    need(all(getattr(a,k) == getattr(b,k) for k in
             ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")), "stable whole artifact")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), mode=stat.S_IMODE(b.st_mode))

def inventory(root):
    rows, inodes = {}, set()
    for p in sorted(root.rglob("*")):
        s = p.lstat()
        if stat.S_ISDIR(s.st_mode):
            need(not p.is_symlink(), "ordinary directory")
            continue
        inode = (s.st_dev, s.st_ino)
        need(inode not in inodes, "independent physical artifact")
        inodes.add(inode)
        rows[p.relative_to(root).as_posix()] = identity(p)
    return rows, inodes

def admit(root):
    outer = json.loads((root / "report.json").read_bytes())
    native = root / "native"
    build = json.loads((native / "build.json").read_bytes())
    need(outer["status"] == "PASS_UNIFIED_NATIVE_BUILD_ONLY" and build["status"] == "PASS_NATIVE_BUILD_ONLY",
         "completed whole cold build")
    need(outer["functions"] == build["functions"] == build["complete_core_bodies_matched"] == 2191 and
         outer["units"] == build["units_planned"] == len(build["units"]) == 40, "entire2191/40 partition")
    need(build["source_sha256"] == SOURCE and build["native_sha256"] == NATIVE and
         identity(native / "runtime.hepta")["sha256"] == SOURCE and
         identity(native / "heptatorch")["sha256"] == NATIVE, "whole source and ELF")
    need(build["compiler_sha256"] == COMPILER and build["linker_sha256"] == LINKER, "fixed rebuilt toolchain")
    need(build["objects_reused"] is False and build["all_inputs_unchanged"] is True and
         outer["all_inputs_unchanged"] is True, "fresh unreused build artifacts")
    need(outer["native_application_executed"] is False and outer["tests_executed"] is False and
         outer["repeat_symint_guard_applied"] is True and outer["final_source_stage"] == "repeat_guard2191",
         "original guarded build scope")
    need(outer["source2077_mode"] == "reconstructed" and
         outer["historical1572_mode"] == "provided_exact_source", "whole original2077 reconstruction")
    need(outer["sources"]["unfold2191"]["sha256"] ==
         "8e7e82e4afb7c3b7ad501ea654b72fb1a203ea7a5a157f8db3262912f1b1b4cf", "complete unguarded parent")
    for name, row in outer["sources"].items():
        actual = identity(Path(row["path"]))
        need(all(actual[k] == row[k] for k in ("bytes","sha256")), "whole composed ancestor: " + name)
    for record in (outer, build):
        for name, row in record["inputs"].items():
            actual = identity(Path(name))
            need(all(actual[k] == row[k] for k in ("bytes","sha256")), "complete bound build input")
    units = {row["name"]: row for row in build["units"]}
    need(len(units) == 40 and len(build["processes"]) == 41, "all40 compiler processes and one linker")
    seen, complete_streams = set(), []
    for row in build["processes"]:
        name = row["name"]
        need(name not in seen and name in set(units) | {"link"}, "unique original process")
        seen.add(name)
        need(row["started"] and row["exit_code"] == 0 and row["stdout_EOF"] and row["stderr_EOF"]
             and row["stderr_bytes"] == 0 and not row.get("timed_out"), "successful process with both EOF")
        input_path = native / ("link.request.bin" if name == "link" else name + ".hepta")
        stdout_path = native / ("heptatorch" if name == "link" else name + ".o")
        stderr_path = native / (name + ".stderr")
        for channel, path in (("input",input_path),("stdout",stdout_path),("stderr",stderr_path)):
            actual = identity(path)
            need(actual["bytes"] == row[channel + "_bytes"] and
                 actual["sha256"] == row[channel + "_sha256"], "whole original process " + channel)
        if name != "link":
            unit = units[name]
            need(identity(input_path)["sha256"] == unit["source_sha256"] and
                 identity(stdout_path)["sha256"] == unit["object_sha256"] and
                 identity(stdout_path)["bytes"] == unit["object_bytes"], "complete unit source/object binding")
        complete_streams.append(dict(name=name, stdout=identity(stdout_path), stderr=identity(stderr_path)))
    need(seen == set(units) | {"link"}, "entire recorded compile population")
    rows, inodes = inventory(root)
    need(len(rows) == 527, "all527 cold construction artifacts")
    return dict(root=str(root), files=rows, original_streams=complete_streams,
                native_sha256=NATIVE, source_sha256=SOURCE), inodes

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("first","second","source","output"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--baseline", type=Path)
    a = p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    first, second, source = (getattr(a,k).resolve(strict=True) for k in ("first","second","source"))
    need(first != second and not first.is_relative_to(second) and not second.is_relative_to(first),
         "two independent cold output trees")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    need(not a.output.exists(), "new binding report")
    report = dict(schema="heptatorch.unified2191.ci.cold-pair.v1",status="RUNNING",
                  native_executed=False, ci_runtime_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        stage_path = source / "unified2191-layout-staging.json"
        need(identity(stage_path)["sha256"] == STAGING, "complete frozen source staging manifest")
        stage = json.loads(stage_path.read_bytes())
        need(len(stage["files"]) == 491, "entire491 source population")
        sources = {}
        for name, row in stage["files"].items():
            sources[name] = identity(source / name)
            need(sources[name] == {k:row[k] for k in ("bytes","sha256","mode")}, "whole fixed source")
        one, inodes1 = admit(first)
        two, inodes2 = admit(second)
        need(not (inodes1 & inodes2), "no shared physical artifacts between cold builds")
        comparable = {name for name in one["files"] if
                      Path(name).suffix in (".hepta",".o") or Path(name).name in ("heptatorch","link.request.bin")}
        need(comparable == {name for name in two["files"] if
                            Path(name).suffix in (".hepta",".o") or Path(name).name in ("heptatorch","link.request.bin")},
             "identical complete code artifact population")
        for name in comparable:
            need(one["files"][name] == two["files"][name], "complete independent cold code equality: " + name)
        data = dict(first=one, second=two, source_files=sources, staging=identity(stage_path),
                    identical_code_artifacts=sorted(comparable), final_original_compile_streams=164)
        if a.baseline:
            before = json.loads(a.baseline.read_bytes())
            need(before["status"] == "PASS_COMPLETE_UNIFIED2191_COLD_PAIR" and before["binding"] == data,
                 "every whole source and build file unchanged after execution")
            report["baseline"] = identity(a.baseline)
        report.update(status="PASS_COMPLETE_UNIFIED2191_COLD_PAIR", binding=data,
                      source_files=491, cold_builds=2, artifacts_per_build=527,
                      final_compile_link_processes=82, runtime_source_sha256=SOURCE, runtime_native_sha256=NATIVE)
    except BaseException as error:
        report.update(status="FAIL_COLD_PAIR",error_type=type(error).__name__,error=str(error),
                      traceback=traceback.format_exc())
        raise
    finally:
        a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source_files","cold_builds","artifacts_per_build",
          "final_compile_link_processes")},sort_keys=True))

if __name__ == "__main__":
    main()
