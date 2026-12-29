#!/usr/bin/env python3
"""Package all 110 integrated R53 sources with their actual cold-build identity."""
import argparse
import collections
import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path
import tarfile


def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}


def main():
    if sys.flags.optimize:
        raise ValueError("source packaging requires assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("assembly","composition-index","build","binary","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    loader_path=Path(__file__).with_name("r50.py")
    spec=importlib.util.spec_from_file_location("r53_original_loader",loader_path)
    loader=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loader)
    assert pin(loader_path.read_bytes())["sha256"]=="d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"
    index_raw=loader.read_regular(args.composition_index)
    composition=loader.parse(index_raw)
    assert composition["status"]=="PASS_INTEGRATED_SOURCE_ONLY"
    assert composition["limits"]==loader.LIMITS and composition["unit_count"]==64
    files,payloads=composition["files"],{}
    assert len(files)==110
    for name,identity in files.items():
        loader.relative_name(name)
        raw=loader.read_regular(args.assembly/name)
        assert pin(raw)==identity,name
        payloads[name]=raw
    assert dict(collections.Counter(Path(name).parts[0] for name in files))==loader.GROUP_COUNTS
    build_raw,native_raw=loader.read_regular(args.build),loader.read_regular(args.binary)
    build,native=loader.parse(build_raw),pin(native_raw)
    assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["limits"]==loader.LIMITS
    assert not build["objects_reused"] and build["all_inputs_unchanged"]
    assert len(build["units"])==64 and len(build["processes"])==65
    for process in build["processes"]:
        assert process["started"] and process["exit_code"]==0
        assert process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"]==0
    assert native=={"bytes":build["native_bytes"],"sha256":build["native_sha256"]}
    assert native["bytes"]<=loader.LIMITS["image_bytes"]
    assert build["source_sha256"]==files["source82/tools/current_runtime/source/runtime.hepta"]["sha256"]
    assert build["manifest_sha256"]==files["source82/tools/current_runtime/source/manifest.json"]["sha256"]
    for unit in build["units"]:
        name="source82/tools/current_runtime/source/units/"+unit["name"]+".hepta"
        assert unit["source_sha256"]==files[name]["sha256"]
    output=loader.clean(args.output)
    assert not output.exists() and output!=args.assembly.resolve()
    output.mkdir(parents=True)
    archive_path=output/"SOURCE.tar.xz"
    with tarfile.open(archive_path,"x:xz",preset=6) as archive:
        for name,raw in sorted(payloads.items()):
            member=tarfile.TarInfo(name)
            member.size,member.mode,member.mtime=len(raw),0o644,0
            archive.addfile(member,io.BytesIO(raw))
    result_index={"schema":loader.SCHEMA,"archive":{"path":"SOURCE.tar.xz",**pin(archive_path.read_bytes())},
                  "files":files,"native":native}
    loader.write_json(output/"SOURCE_INDEX.json",result_index)
    (output/"COMPOSITION_INDEX.json").write_bytes(index_raw)
    (output/"COLD_BUILD.json").write_bytes(build_raw)
    recovered,recovered_index,recovered_archive,recovered_files=loader.load_package(output)
    assert recovered==result_index and recovered_files==payloads
    assert all(loader.read_regular(args.assembly/name)==raw for name,raw in payloads.items())
    assert loader.read_regular(args.build)==build_raw and loader.read_regular(args.binary)==native_raw
    assert loader.read_regular(args.composition_index)==index_raw
    report={"schema":"heptatorch.integrated-compat.source-package.r53.v1",
            "status":"PASS_COMPLETE_SOURCE_PACKAGE","source_files":110,"groups":loader.GROUP_COUNTS,
            "source_bytes":sum(map(len,payloads.values())),"source_index":pin(recovered_index),
            "source_archive":pin(recovered_archive),"composition_index":pin(index_raw),
            "cold_build":pin(build_raw),"native":native,"original_limits":loader.LIMITS,
            "original_loader":pin(loader_path.read_bytes()),"all110_member_payloads_equal":True,
            "all_inputs_rechecked":True,"native_build_processes":65,
            "numerical_qualification":"separate integrated test report",
            "full_pytorch_rewrite_complete":False}
    loader.write_json(output/"PACKAGE_REPORT.json",report)
    print(json.dumps(report,sort_keys=True))


if __name__=="__main__":
    main()
