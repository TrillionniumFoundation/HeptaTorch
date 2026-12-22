#!/usr/bin/env python3
"""Write a reviewable view-family client patch or an isolated client copy."""
import argparse
import difflib
from pathlib import Path


def propose(source):
    def replace_once(before, after):
        nonlocal source
        if source.count(before) != 1:
            raise ValueError("the expected view method changed")
        source = source.replace(before, after)

    replace_once('''            if index < 0:
                index += extent
            offset = meta.storage_offset_bytes // meta.dtype.itemsize
''', '''            if index < 0:
                index += extent
            if meta.dtype is float32 and not self._rankn:
                return self._session._wrap(self._session.native.command(
                    60131, 1, 1, self._session._handle(self), axis, index))
            offset = meta.storage_offset_bytes // meta.dtype.itemsize
''')
    replace_once('''            if start + length > extent:
                raise RuntimeError("narrow(): start plus length exceeds the selected dimension")
            shape = meta.shape[:axis] + (length,) + meta.shape[axis + 1:]
''', '''            if start + length > extent:
                raise RuntimeError("narrow(): start plus length exceeds the selected dimension")
            if meta.dtype is float32 and not self._rankn:
                return self._session._wrap(self._session.native.command(
                    60131, 1, 2, self._session._handle(self), axis, start, length))
            shape = meta.shape[:axis] + (length,) + meta.shape[axis + 1:]
''')
    start = source.index('            if meta.dtype is float32 and meta.requires_grad and not self._rankn and len(shape) <= 4:\n')
    end = source.index('            return self._session._wrap(self._session.native.command(\n                225,', start)
    source = source[:start] + '''            if meta.dtype is float32 and not self._rankn and len(shape) <= 4:
                return self._session._wrap(self._session.native.command(
                    60132, 1, 1, handle, Payload(data), len(shape)))
''' + source[end:]
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--patch", type=Path, required=True)
    parser.add_argument("--copy", type=Path)
    args = parser.parse_args()
    original = args.input.read_text()
    candidate = propose(original)
    path = "bindings/python/heptatorch/_tensor.py"
    args.patch.write_text("".join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
                                                      fromfile="a/" + path, tofile="b/" + path)))
    if args.copy is not None:
        if args.copy.resolve() == args.input.resolve():
            raise ValueError("use the reviewed patch to change the shared client")
        args.copy.write_text(candidate)


if __name__ == "__main__":
    main()
