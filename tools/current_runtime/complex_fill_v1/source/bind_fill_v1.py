"""Add one bounded native complex fill method to the complete published alpha client."""
import argparse
import ast
import hashlib
import json
import stat
from pathlib import Path

BASE = '8cefcdd0b264da70aa0dccbaaba041271fa2a4ec813342bb0e78fea584c5c3de'
METHOD = '''    def fill_(self, value):
        """Fill an admitted complex Tensor in place through the native runtime."""
        if not isinstance(value, numbers.Complex):
            raise TypeError("fill_ requires a numeric scalar")
        with self._session._gate:
            handle = self._session._handle(self)
            dtype = self.dtype
            if dtype not in (complex64, complex128):
                raise TypeError("native fill_ currently supports complex64 and complex128")
            raw = _pack([value], dtype)
            real, imag = struct.unpack("<II" if dtype is complex64 else "<QQ", raw)
            row = self._session.native.command(3, 60124, handle, real, imag)
            if row.value != handle or row.payload:
                raise ProtocolError("fill_ changed the public handle")
            return self

'''


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def dump(p, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()
    with p.open('xb') as f:
        assert f.write(raw) == len(raw)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--basis', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    files = sorted(a.basis.glob('*.py'))
    assert len(files) == 11
    rows = []
    for src in files:
        before_stat = src.stat()
        before = src.read_bytes()
        assert before_stat == src.stat()
        after = before
        if src.name == '_tensor.py':
            assert pin(before) == {'bytes': 41569, 'sha256': BASE}
            marker = b'    def conj_physical(self):\n'
            assert before.count(marker) == 1 and b'def fill_(' not in before
            after = before.replace(marker, METHOD.encode() + marker, 1)
            assert after.count(METHOD.encode()) == 1
            assert after.replace(METHOD.encode(), b'', 1) == before
            tree = ast.parse(after)
            tensor = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Tensor')
            inserted = [n for n in tensor.body if isinstance(n, ast.FunctionDef) and n.name == 'fill_']
            assert len(inserted) == 1
            tensor.body.remove(inserted[0])
            assert ast.dump(tree, include_attributes=False) == ast.dump(ast.parse(before), include_attributes=False)
            delta = a.output / 'delta'
            delta.mkdir()
            for name, raw in [('before.py', before), ('after.py', after), ('method.py', METHOD.encode())]:
                with (delta / name).open('xb') as f:
                    assert f.write(raw) == len(raw)
        target = a.output / 'bindings/python/heptatorch' / src.name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            assert f.write(after) == len(after)
        target.chmod(stat.S_IMODE(before_stat.st_mode))
        assert target.read_bytes() == after and src.stat() == before_stat and src.read_bytes() == before
        rows.append({'name': src.name, 'path': str(src), 'before': pin(before), 'after': pin(after),
                     'input_physical': {k: getattr(before_stat, k) for k in
                       ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')},
                     'mode': stat.S_IMODE(before_stat.st_mode), 'input_unchanged': True})
    report = {'status': 'PASS_WHOLE_FILE_INVERSE', 'files': rows, 'added_method': 'Tensor.fill_',
              'all_other_AST_unchanged': True, 'original_neg_alpha_and_factories_preserved': True,
              'old_native_compatibility_claimed_for_new_fill': False, 'default_changed': False}
    dump(a.output / 'binding-report.json', report)
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
