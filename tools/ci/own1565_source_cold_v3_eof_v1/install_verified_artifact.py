#!/usr/bin/env python3
"""Install only the two tools from the already verified original CI artifact."""
import argparse
import base64
import binascii
import hashlib
import io
import os
from pathlib import Path
import sys
import traceback
import types
import zipfile

_COMMON_SHA = "0d734d24f8f7f56bfe4efdcf12b5c5612331fc107256a2708998e998150f95f3"
HERE = Path(__file__).resolve().parent
raw_common = (HERE / "ci_common.py").read_bytes()
if hashlib.sha256(raw_common).hexdigest() != _COMMON_SHA:
    raise RuntimeError("complete independent CI utility identity")
C = types.ModuleType("heptatorch_ci_common")
exec(compile(raw_common, str(HERE / "ci_common.py"), "exec"), C.__dict__)

CARRIER = dict(bytes=626432, sha256="a33353cb1c158c6bc3b635cf218952a1465a9cb24c0bb746e425b8006eb8b27f",
               git_blob_sha1="1abb1b58f612805713490f7fb25ab13146019bf6")
MANIFEST = dict(bytes=12131, sha256="fcc9e82eaac8b63259dd7cb5f9b0050a1736fba919414103ac4033db9b40a8ce",
                git_blob_sha1="5ed631598c33f115babe86de53e453c0f676eadc")
ZIP = dict(bytes=469824, sha256="9289b8bf0640d06fc95b9f0f3cff46c609376ea1999e00adb43dfbfba12573b9",
           git_blob_sha1="e6ed0f9dee2cf394985f5df641818e2d242aae75")
TOOLS = {
    "compiler": dict(member="after/tools/compiler",
                     relative="hepta-stack-budget/native/stack-module-compiler",
                     bytes=729088, sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
                     git_blob_sha1="01d3813aa24ccd16f3892956aee27f532477df8b"),
    "linker": dict(member="after/tools/linker",
                   relative="hepta-current-entropy/generator-session-linker",
                   bytes=450560, sha256="761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
                   git_blob_sha1="f7013daa6a316cbe4fe3c84eb6699efab1b53ad6")
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--carrier", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--temporary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    C.need(sys.platform == "linux" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and sys.flags.optimize == 0, "isolated independent CPython3.12")
    output = C.fresh_directory(args.output)
    result = dict(schema="heptatorch.own1565.ci-original-tool-artifact-install.v1",
                  status="STARTED", original_run_id=49317312621, artifact_id=16767308444,
                  original_commit="1feedc6ff713694c5da8d633010cff816b3a6c61",
                  original_artifact_readback_master="acb6142bf5659de52c4000c30a540cdbdf6569a4",
                  no_network=True, witness_rerun=False, SOURCE=False, cold=False, native=False, Torch=False)
    C.save(output, "initial-install.json", result)
    try:
        carrier, carrier_info = C.regular(args.carrier, CARRIER, keep=True, single_link=True, maximum=1048576)
        archive = base64.b64decode(carrier, validate=True)
        C.need(C.pin(archive) == ZIP, "entire fixed original artifact ZIP")
        manifest_raw, manifest_info = C.regular(args.manifest, MANIFEST, keep=True, single_link=True)
        manifest = C.decode(manifest_raw)
        C.need(manifest["whole"] == ZIP and manifest["directories"] == []
               and manifest["total_bytes"] == 2074596 and len(manifest["files"]) == 23,
               "original complete artifact census")
        expected = {row["path"]: row for row in manifest["files"]}
        C.need(len(expected) == 23, "unique fixed artifact paths")
        extracted = {}
        bodies = {}
        with zipfile.ZipFile(io.BytesIO(archive), "r") as source:
            infos = source.infolist()
            C.need(len(infos) == 23 and len({row.filename for row in infos}) == 23
                   and {row.filename for row in infos} == set(expected), "all original ZIP members")
            total = 0
            for row in infos:
                name = row.filename
                C.relative(name)
                spec = expected[name]
                C.need(not row.is_dir() and not row.flag_bits & 1
                       and row.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                       and row.file_size == spec["bytes"] and row.compress_size == spec["zip_compressed_bytes"]
                       and row.CRC == spec["zip_crc32"] and row.flag_bits == spec["flags"]
                       and row.header_offset == spec["local_header_offset"]
                       and (row.external_attr >> 16) == spec["zip_mode"],
                       "complete original ZIP member header")
                C.need(0 <= row.file_size <= 1048576, "bounded original artifact member")
                with source.open(row, "r") as member:
                    body = member.read(row.file_size + 1)
                    C.need(len(body) == row.file_size and member.read(1) == b"", "whole original member EOF")
                C.need(C.pin(body) == C.content_projection(spec)
                       and binascii.crc32(body) & 0xffffffff == row.CRC, "whole original member bytes and CRC")
                total += len(body)
                C.need(total <= 2074596, "bounded complete original artifact output")
                mode = 0o500 if name in ("after/tools/compiler", "after/tools/linker") else 0o600
                extracted[name] = C.put(output, "original/" + name, body, mode)
                bodies[name] = body
        C.need(total == 2074596, "entire original artifact denominator")
        C.need(bodies["scope.txt"] == b"environment witness only; no product SOURCE/native execution\n",
               "original witness qualification scope")
        before = C.decode(bodies["before/result.json"])
        after = C.decode(bodies["after/result.json"])
        C.need(C.sha(bodies["before/result.json"]) == "b11565bd1fb979738a43392ecf4dc25dcb1e6ae03f43412ccbed888d10ffe5fd"
               and C.sha(bodies["after/result.json"]) == "06b1e0be13bc4e9b9844bde941e09cac504593821c414167fb34351ff1cc1b17",
               "reviewed complete original witness reports")
        C.need(before["status"] == "PASS_ACTUAL_CI_PREFLIGHT" and before["errors"] == []
               and after["status"] == "PASS_ACTUAL_CI_ENVIRONMENT_AND_PINNED_TOOLCHAIN"
               and after["errors"] == []
               and bodies["before/python-stdlib.json"] == bodies["after/python-stdlib.json"]
               and C.sha(bodies["after/python-stdlib.json"]) == "529238898a97c01caf029d5d2168c92de5b23f5a15a86cab9496590e3f6b1592",
               "same complete original runtime manifest")
        temporary = C.no_symlinks(args.temporary.absolute())
        C.need(temporary.is_dir(), "actual private runner temporary directory")
        installed = {}
        for label, spec in TOOLS.items():
            relative = C.relative(spec["relative"])
            root = C.fresh_directory(temporary / relative.parts[0])
            body = bodies[spec["member"]]
            C.need(C.pin(body) == C.content_projection(spec), "exact original complete tool")
            C.need(after["toolchain"][label]["identity"]["mode"] == 0o700,
                   "original measured tool mode differs explicitly from archive mode")
            new = C.put(root, Path(*relative.parts[1:]).as_posix(), body, 0o700)
            C.need(C.identity_projection(new) == C.identity_projection(after["toolchain"][label]["identity"]),
                   "entire original executable content and mode; fresh physical identity")
            installed[label] = dict(path=str(temporary / relative), identity=new,
                                    original_artifact_member=spec["member"],
                                    original_artifact_identity=after["toolchain"][label]["artifact"],
                                    original_measured_tool_identity=after["toolchain"][label]["identity"])
        C.regular(args.carrier, carrier_info, single_link=True)
        C.regular(args.manifest, manifest_info, single_link=True)
        for name, spec in extracted.items():
            C.regular(output / "original" / C.relative(name), spec, single_link=True)
        result.update(status="PASS_COMPLETE_ORIGINAL_TOOL_ARTIFACT_INSTALLED_NOT_EXECUTED",
                      carrier=carrier_info, member_manifest=manifest_info, original_ZIP=ZIP,
                      original_files=23, original_total_bytes=total, installed_tools=installed,
                      original_member_readbacks=extracted,
                      archive_modes_are_transport_only=True,
                      original_physical_metadata_not_reused=True)
        C.save(output, "result-install.json", result)
        print(C.encoded(result).decode(), end="")
        return 0
    except BaseException as exc:
        result.update(status="FAIL_OR_UNCONFIRMED_ORIGINAL_ARTIFACT_INSTALL",
                      error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc())
        C.save(output, "failure-install.json", result)
        print(C.encoded(result).decode(), end="")
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
