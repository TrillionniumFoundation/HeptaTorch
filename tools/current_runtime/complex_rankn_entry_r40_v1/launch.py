"""Run a user script with the exact restored complex rank-N client and native image."""
import hashlib, importlib, json, runpy, stat, sys, types
from pathlib import Path

SOURCE_SHA = "5caaee1c84f284800e0c47de58650fa9af3c19e3cbd6648d7f030b5857ce688d"
IMAGE = {"bytes":14934016,"sha256":"90b6121074ad3fa688ff45764299b67eecb16d8b33a12dfad85bf6303474d6de"}
CLIENT = {"__init__.py":{"bytes":2299,"sha256":"2ebe02d082e2f1d76424b258a44df6da2c0344d7af2f3e5e5b8f0aa200c51dd8"},"_functional.py":{"bytes":23714,"sha256":"45d07233f7707ecef4d3a27b78ad33ef84126ea5026c0f4bd59c4ad462211708"},"_functional_binary.py":{"bytes":7133,"sha256":"794827aa111fa932f48210f18fb82828744ff52bfbee166db720e64ce52136ff"},"_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"_functional_ops.py":{"bytes":2265,"sha256":"fef6bbed2d2817d3fe29ce49a82a3bc33b4c364055e0dd6787e2bb3eb88728ea"},"_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"_native.py":{"bytes":18703,"sha256":"ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"},"_rankn.py":{"bytes":6554,"sha256":"4de2c21e65e7da1b2250c93378e7f784a6f8419cf447d48e17e8e6f2865ff158"},"_tensor.py":{"bytes":88176,"sha256":"568727a98ecc8982a78928d021393e32feb1fb5f97877a10118e147f1a5f97d2"},"nn.py":{"bytes":63457,"sha256":"b25380495905bf6b75010622b0acd90aa7a32b6110fcd91b80508df9b4130fbd"},"optim.py":{"bytes":12637,"sha256":"d8106781f0ebe5d71d7d271242d57ab7f9c9575be12468060e9461d02e03803f"}}
FIELDS = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid",
          "st_size","st_mtime_ns","st_ctime_ns")

def need(ok, message):
    if not ok:
        raise RuntimeError(message)

def read(path, pin=None):
    need(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),
         "absolute direct runtime path required")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular runtime file")
    raw = path.read_bytes()
    after = path.lstat()
    state = tuple(getattr(after, key) for key in FIELDS)
    need(state == tuple(getattr(before, key) for key in FIELDS), "runtime file changed during read")
    actual = {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
    if pin is not None:
        need(actual == pin, "paired runtime input differs: " + str(path))
    return raw, state

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "run with unoptimized Python -I -S -B")
    if len(sys.argv) < 2 or sys.argv[1] in ("-h","--help"):
        print("Usage: python3 -I -S -B /path/to/runtime/python.py SCRIPT.py [ARG ...]\n"
              "SCRIPT imports heptatorch and heptatorch_runtime.open_session.")
        return 0 if len(sys.argv) > 1 else 2
    root = Path(__file__).absolute().parent
    descriptor = json.loads(read(root / "runtime.json")[0])
    need(descriptor.get("schema") == "heptatorch.complex-rankn-entry.runtime.r40.v1"
         and descriptor.get("source_inputs_sha256") == SOURCE_SHA
         and descriptor.get("image") == IMAGE and descriptor.get("client") == CLIENT,
         "complete fixed runtime descriptor")
    image = root / "native/heptatorch"
    client = root / "source/client/heptatorch"
    need({p.name for p in client.iterdir() if p.suffix == ".py"} == set(CLIENT),
         "exact thirteen client modules required")
    watch = {}
    _, watch[image] = read(image, IMAGE)
    for name, pin in CLIENT.items():
        _, watch[client/name] = read(client/name, pin)
    need("heptatorch" not in sys.modules, "client must not be preloaded")
    sys.path.insert(0, str(client.parent))
    api = importlib.import_module("heptatorch")
    need(Path(api.__file__).absolute() == client / "__init__.py", "actual paired client origin")
    def open_session(*, timeout=120, trace_directory=None):
        for path, previous in watch.items():
            pin = IMAGE if path == image else CLIENT[path.name]
            _, state = read(path, pin)
            need(state == previous, "paired runtime identity changed before session")
        return api.TensorSession(str(image), timeout=timeout,
                                 expected_sha256=IMAGE["sha256"],
                                 trace_directory=trace_directory)
    helper = types.ModuleType("heptatorch_runtime")
    helper.open_session = open_session
    helper.api = api
    helper.image_path = str(image)
    helper.source_inputs_sha256 = SOURCE_SHA
    helper.__all__ = ["open_session", "api", "image_path", "source_inputs_sha256"]
    sys.modules[helper.__name__] = helper
    script = Path(sys.argv[1]).absolute()
    need(script.is_file() and not script.is_symlink(), "user script must be a regular file")
    sys.argv = [str(script), *sys.argv[2:]]
    sys.path.insert(1, str(script.parent))
    runpy.run_path(str(script), run_name="__main__")
    for path, previous in watch.items():
        pin = IMAGE if path == image else CLIENT[path.name]
        _, state = read(path, pin)
        need(state == previous, "paired runtime identity changed during user script")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
