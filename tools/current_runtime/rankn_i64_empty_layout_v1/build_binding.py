"""Validate exact 1396 cold-build identity without modifying earlier build gates."""
import hashlib
import json


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def bind_build(report_path, binary, parent_control=False):
    """Verify the cold build's actual source, tools, objects and linked image."""
    report = json.loads(report_path.read_text())
    root = report_path.parent
    expected_functions = 1394 if parent_control else 1396
    expected_source = ("1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90" if parent_control else
                       "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8")
    expected_image = ("96e86769bc8df9bb3f1c8eac27246746759de1da549b1c7824ac6c34bb219c07" if parent_control else
                      "480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b")
    need(report["source_sha256"] == expected_source and report["native_sha256"] == expected_image,
         "exact selected complete source and actual linked image")
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY", "successful complete native build receipt")
    need(report["all_inputs_unchanged"] is True and report["objects_reused"] is False
         and report["link_exit"] == 0, "cold build with stable source inputs")
    need(report["units_planned"] == len(report["units"]) == 27
         and report["complete_core_bodies_matched"] == report["functions"]
         and report["functions"] == expected_functions, "complete selected source and 27 compiled units")
    need(sha(binary.read_bytes()) == report["native_sha256"]
         and binary.stat().st_size == report["native_bytes"], "executed image equals linked image")
    need(sha((root/"runtime.hepta").read_bytes()) == report["source_sha256"]
         and sha((root/"manifest.json").read_bytes()) == report["manifest_sha256"],
         "actual aggregate and source manifest match build receipt")
    manifest = json.loads((root/"manifest.json").read_text())
    need(manifest["runtime"]["sha256"] == report["source_sha256"], "manifest binds complete source")
    tool_pins = {"compiler": ("stack-module-compiler", "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),
                 "linker": ("stack-linker-session", "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e")}
    for role, (name, digest) in tool_pins.items():
        need(report[role+"_sha256"] == sha((root/"toolchain"/name).read_bytes()) == digest,
             (role, "exact native toolchain"))
    processes = {p["name"]: p for p in report["processes"]}
    need(len(processes) == len(report["processes"]) == 28, "one cold process per object and linker")
    manifest_units = {u["name"]: u for u in manifest["units"]}
    need(set(processes) == {u["name"] for u in report["units"]} | {"link"}, "complete process names")
    for p in processes.values():
        need(p["started"] and p["exit_code"] == 0 and p["stderr_bytes"] == 0
             and p["stdout_EOF"] and p["stderr_EOF"], (p["name"], "real process clean EOF and exit"))
    for unit in report["units"]:
        name = unit["name"]
        source = (root/(name+".hepta")).read_bytes()
        obj = (root/(name+".o")).read_bytes()
        process = processes[name]
        need(unit["compiler_exit"] == unit["compiler_stderr_bytes"] == 0
             and (root/(name+".stderr")).read_bytes() == b"", (name, "clean compiler output"))
        need(sha(source) == unit["source_sha256"] == manifest_units[name]["sha256"] == process["input_sha256"]
             and len(source) == process["input_bytes"], (name, "exact compiled source bytes"))
        need(sha(obj) == unit["object_sha256"] == process["stdout_sha256"]
             and len(obj) == unit["object_bytes"] == process["stdout_bytes"], (name, "exact compiled object bytes"))
    link = processes["link"]
    link_request = (root/"link.request.bin").read_bytes()
    need(sha(link_request) == link["input_sha256"] and len(link_request) == link["input_bytes"]
         and link["stdout_sha256"] == report["native_sha256"] and link["stdout_bytes"] == report["native_bytes"]
         and (root/"link.stderr").read_bytes() == b"", "exact linker transaction")
    return dict(report_path=str(report_path), report_sha256=sha(report_path.read_bytes()),
                source_sha256=report["source_sha256"], manifest_sha256=report["manifest_sha256"],
                functions=report["functions"], objects=len(report["units"]),
                compiler_sha256=report["compiler_sha256"], linker_sha256=report["linker_sha256"],
                native_sha256=report["native_sha256"], cold_build=True)

