"""Original native exec/owner transport with four explicit dependency bindings."""
from hashlib import sha256
import json
from pathlib import Path
import sys

def execute(directory, name, executable, source, *, owner, child, inspector, mode="ordinary", arguments=()):
    run_owned = owner.run_owned
    directory = Path(directory) / name
    directory.mkdir()
    executable = Path(executable).resolve(strict=True)
    source_path = (directory / "stdin.raw").absolute()
    source_path.write_bytes(source)
    image = executable.read_bytes()
    request = {"executable": str(executable), "executable_sha256": sha256(image).hexdigest(),
        "input": str(source_path), "input_sha256": sha256(source).hexdigest(),
        "mode": mode, "arguments": list(arguments)}
    raw = json.dumps(request, sort_keys=True).encode()
    path = (directory / "request.json").absolute()
    path.write_bytes(raw)
    child = Path(child).resolve(strict=True)
    receipt = run_owned([sys.executable, "-I", "-S", "-B", str(child),
        "--request", str(path), "--sha256", sha256(raw).hexdigest()],
        cwd=str(directory.absolute()), env={"PATH": "/usr/bin:/bin", "HOME": str(directory.absolute()),
            "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC"},
        stdout_path=directory / "stdout.raw", stderr_path=directory / "stderr.raw",
        receipt_path=directory / "owner.json", qualification_seconds=15)
    output = (directory / "stdout.raw").read_bytes()
    stderr = (directory / "stderr.raw").read_bytes()
    if (executable.read_bytes() != image or source_path.read_bytes() != source
            or path.read_bytes() != raw):
        raise AssertionError("native CLI input or executable changed")
    receipt.update(input_sha256=request["input_sha256"], executable_sha256=request["executable_sha256"],
        output_sha256=sha256(output).hexdigest(), output_bytes=len(output), stderr_hex=stderr.hex(),
        stdin_mode=mode, executable_inspection=inspector(image),
        native_execution="execve of kernel ELF; Python setup replaced, not a compiler/runtime dependency")
    return receipt, output
