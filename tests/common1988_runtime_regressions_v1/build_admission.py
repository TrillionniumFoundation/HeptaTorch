"""Expose the frozen1988 full reader through the inherited build admission interface."""
import hashlib
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
READER = "tests/typed_view_vjp_common_v1/build_binding.py"
READER_SHA = "34cc4ec4e7174a19bad1eadeb16ccb7903347c057f43a091d6cba49ce3c66a3e"
BUILDER = "tools/current_runtime/typed_view_vjp_common_v1/build.py"
BUILDER_SHA = "ec68438d3a66ec75da58136ceac7d0509d0d1ef9b722e90f4ea296699aa2d049"
SOURCE_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
NATIVE_SHA = "ae1a016f6e356ad330fc0fb95876585026561da8d16fcc98d80c5e347ca4198a"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link whole build producer")
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "stable whole build producer")
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(relative, expected, name):
    path = ROOT / relative
    raw = read(path)
    need(hashlib.sha256(raw).hexdigest() == expected, "fixed complete1988 dependency: " + relative)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def current_inventory():
    """Provide repository-relative full source identities; no native PASS is inherited."""
    builder = load(BUILDER, BUILDER_SHA, "common1988_inherited_fixed_builder")
    inventory = builder.current_inventory(ROOT)
    result = {}
    for name, row in inventory.items():
        path = Path(name).resolve(strict=True)
        need(path.is_relative_to(ROOT) and identity(path) == row, "every actual builder source stays bound")
        relative = str(path.relative_to(ROOT))
        need(relative not in result, "unique complete builder source")
        result[relative] = row
    paths = {ROOT / READER, ROOT / BUILDER}
    paths.update(p for p in HERE.rglob("*") if p.is_file())
    for path in sorted(paths):
        relative = str(path.relative_to(ROOT))
        row = identity(path)
        need(relative not in result or result[relative] == row, "same whole repeated producer")
        result[relative] = row
    need(result[READER]["sha256"] == READER_SHA and result[BUILDER]["sha256"] == BUILDER_SHA,
         "fixed complete reader and builder")
    return result


def bind_current(build_report, binary):
    before = current_inventory()
    reader = load(READER, READER_SHA, "common1988_inherited_full_build_reader")
    result = reader.bind_current(Path(build_report), Path(binary))
    need(result["functions"] == 1988 and result["source_sha256"] == SOURCE_SHA
         and result["native_sha256"] == NATIVE_SHA
         and result["complete_build_custody_rechecked"] is True
         and result["all_external_build_inputs_rechecked"] is True
         and result["complete_parent_and_original_source_inverses_rechecked"] is True,
         "full current1988 image, every artifact and all actual parent/source inputs")
    need(current_inventory() == before, "all full producer inputs unchanged around complete binding")
    return result
