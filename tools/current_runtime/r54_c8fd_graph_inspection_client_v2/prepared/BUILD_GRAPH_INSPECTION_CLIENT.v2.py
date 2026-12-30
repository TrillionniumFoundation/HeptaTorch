"""Create an unqualified client candidate and replayable complete source inverse."""
import ast
import hashlib
import json
import os
import pathlib
import tarfile

ROOT = pathlib.Path(__file__).resolve().parent
ARCHIVE = ROOT.parent / "type54-static/SOURCE.tar.xz"
INDEX = ROOT.parent / "type54-static/SOURCE_INDEX.json"
ARCHIVE_PIN = (2585348, "4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9")
INDEX_PIN = (20162, "d03a8967e19a8f7ed5c4a6a46b682b700f11789b7715bab75492a15636b115aa")
TENSOR_PIN = (196346, "48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8")

HELPER = '''def _graph_inspection_preserves_owners(body):
    """Recognize the complete physical/version inspection wire contract.

    These queries do not publish or release a graph edge. Unknown profiles,
    malformed fields and view-refreshing metadata retain full synchronization.
    The caller freezes mutable input under the existing session gate first.
    """
    if type(body) is not bytes or len(body) != 96 or body[:8] != b"HTINSP01":
        return False
    if struct.unpack_from("<3Q", body, 8) != (1, 96, 1):
        return False
    opcode, _handle, mode, *reserved = struct.unpack_from("<8Q", body, 32)
    return opcode == 96 and mode in (4, 6) and reserved == [0] * 5


'''

OLD_OBSERVED = '''    def _observed(self, operation, *args, **kwargs):
        owner = self._graph_owner()
        if owner is None:
            return operation(self, *args, **kwargs)
        with owner._gate:
            try:
                result = operation(self, *args, **kwargs)
            except BaseException:
                if self.closed:
                    owner._clear_native_graph_owners()
                raise
            if self.closed:
                owner._clear_native_graph_owners()
            elif not owner._closing_graph:
                owner._sync_native_graph_owners()
            return result
'''

NEW_OBSERVED = '    def _observed(self, operation, *args, **kwargs):\n        owner = self._graph_owner()\n        if owner is None:\n            return operation(self, *args, **kwargs)\n        with owner._gate:\n            clean = getattr(self, "_graph_inspection_boundary_clean", False)\n            token = getattr(self, "_graph_inspection_epoch", 0) + 1\n            self._graph_inspection_epoch = token\n            self._graph_inspection_boundary_clean = False\n            try:\n                inspection = False\n                if operation is NativeSession.exchange and args:\n                    body = args[0]\n                    if isinstance(body, (bytes, bytearray, memoryview)):\n                        body = bytes(body)\n                        args = (body,) + args[1:]\n                        inspection = _graph_inspection_preserves_owners(body)\n                result = operation(self, *args, **kwargs)\n            except BaseException:\n                self._graph_inspection_boundary_clean = False\n                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1\n                if self.closed:\n                    owner._clear_native_graph_owners()\n                raise\n            if self.closed:\n                owner._clear_native_graph_owners()\n            elif not owner._closing_graph:\n                failures = getattr(self, "_graph_inspection_failures", 0)\n                if not (inspection and clean and self._graph_inspection_epoch == token\n                        and not owner._syncing_graph_owners):\n                    try:\n                        owner._sync_native_graph_owners()\n                    except BaseException:\n                        self._graph_inspection_boundary_clean = False\n                        self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1\n                        raise\n                self._graph_inspection_boundary_clean = (\n                    not self.closed and not owner._closing_graph and not owner._syncing_graph_owners\n                    and getattr(self, "_graph_inspection_failures", 0) == failures)\n            return result\n'
OLD_REQUEST = 'def request(self, commands):\n        # NativeSession.request routes every actual frame through self.exchange.\n        # That boundary already synchronizes graph ownership. Keep its single\n        # synchronization and preserve the Session-before-transport lock order.\n        owner = self._graph_owner()\n        if owner is None:\n            return NativeSession.request(self, commands)\n        with owner._gate:\n            try:\n                return NativeSession.request(self, commands)\n            except BaseException:\n                if self.closed:\n                    owner._clear_native_graph_owners()\n                raise'
NEW_REQUEST = 'def request(self, commands):\n        # NativeSession.request routes every actual frame through self.exchange.\n        # That boundary already synchronizes graph ownership. Keep its single\n        # synchronization and preserve the Session-before-transport lock order.\n        owner = self._graph_owner()\n        if owner is None:\n            return NativeSession.request(self, commands)\n        with owner._gate:\n            try:\n                return NativeSession.request(self, commands)\n            except BaseException:\n                self._graph_inspection_boundary_clean = False\n                self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1\n                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1\n                if self.closed:\n                    owner._clear_native_graph_owners()\n                raise'
OLD_PROBE = 'def _graph_probe(self, handle, action):\n        # A read-only inspection uses the unchanged original transport directly.\n        # It cannot create a holder and never changes thread/native grad mode.\n        try:\n            rows = NativeSession.exchange(\n                self, encode_packet([(96, handle, 7, action)]),\n                expected_opcodes=(96,))\n        except BaseException:\n            owner = self._graph_owner()\n            if self.closed and owner is not None:\n                owner._clear_native_graph_owners()\n            raise\n        if len(rows) != 1 or rows[0].payload or rows[0].value not in (0, 1):\n            # A valid frame with an invalid ownership result is still a\n            # protocol failure. Use the original abort path before discarding\n            # preserved wrappers; no release command follows the closed pipe.\n            try:\n                with self._lock:\n                    NativeSession._abort(self)\n            finally:\n                owner = self._graph_owner()\n                if owner is not None:\n                    owner._clear_native_graph_owners()\n            raise ProtocolError("invalid native graph ownership response")\n        return bool(rows[0].value)'
NEW_PROBE = 'def _graph_probe(self, handle, action):\n        # A read-only inspection uses the unchanged original transport directly.\n        # It cannot create a holder and never changes thread/native grad mode.\n        self._graph_inspection_epoch = getattr(self, "_graph_inspection_epoch", 0) + 1\n        self._graph_inspection_boundary_clean = False\n        try:\n            rows = NativeSession.exchange(\n                self, encode_packet([(96, handle, 7, action)]),\n                expected_opcodes=(96,))\n        except BaseException:\n            self._graph_inspection_boundary_clean = False\n            self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1\n            owner = self._graph_owner()\n            if self.closed and owner is not None:\n                owner._clear_native_graph_owners()\n            raise\n        if len(rows) != 1 or rows[0].payload or rows[0].value not in (0, 1):\n            # A valid frame with an invalid ownership result is still a\n            # protocol failure. Use the original abort path before discarding\n            # preserved wrappers; no release command follows the closed pipe.\n            try:\n                with self._lock:\n                    NativeSession._abort(self)\n            finally:\n                self._graph_inspection_boundary_clean = False\n                self._graph_inspection_failures = getattr(self, "_graph_inspection_failures", 0) + 1\n                owner = self._graph_owner()\n                if owner is not None:\n                    owner._clear_native_graph_owners()\n            raise ProtocolError("invalid native graph ownership response")\n        self._graph_inspection_boundary_clean = False\n        return bool(rows[0].value)'


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def checked(path, expected):
    raw = path.read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected, str(path)
    return raw


def json_bytes(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + "\n").encode()


def create(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.is_file() and not path.is_symlink() and path.read_bytes() == raw, str(path)
    else:
        with path.open("xb") as out:
            out.write(raw)
            out.flush()
            os.fsync(out.fileno())
    assert path.read_bytes() == raw, str(path)


def main():
    archive_raw = checked(ARCHIVE, ARCHIVE_PIN)
    index_raw = checked(INDEX, INDEX_PIN)
    index = json.loads(index_raw)
    originals = {}
    with tarfile.open(ARCHIVE, "r:xz") as archive:
        members = archive.getmembers()
        assert len(members) == 110
        for member in members:
            if not member.name.startswith("client14/"):
                continue
            assert member.isfile() and member.name in index["files"]
            raw = archive.extractfile(member).read()
            assert pin(raw) == index["files"][member.name], member.name
            originals[member.name.removeprefix("client14/")] = raw
    assert len(originals) == 14
    original = originals["heptatorch/_tensor.py"]
    assert (len(original), hashlib.sha256(original).hexdigest()) == TENSOR_PIN
    old = original.decode()
    anchor = "class _OwnedGraphNativeSession(NativeSession):\n"
    assert old.count(anchor) == 1 and old.count(OLD_OBSERVED) == 1
    assert "def _graph_inspection_preserves_owners" not in old
    steps = [{"before": anchor, "after": HELPER + anchor},
             {"before": OLD_OBSERVED, "after": NEW_OBSERVED},
             {"before": OLD_REQUEST, "after": NEW_REQUEST},
             {"before": OLD_PROBE, "after": NEW_PROBE}]
    candidate = old
    records = []
    for number, step in enumerate(steps, 1):
        assert candidate.count(step["before"]) == 1
        before = candidate
        candidate = candidate.replace(step["before"], step["after"], 1)
        records.append({"ordinal": number, "input": pin(before.encode()),
                        "output": pin(candidate.encode()), **step})
    candidate_raw = candidate.encode()
    restored = candidate
    for record in reversed(records):
        assert pin(restored.encode()) == record["output"]
        assert restored.count(record["after"]) == 1
        restored = restored.replace(record["after"], record["before"], 1)
        assert pin(restored.encode()) == record["input"]
    assert restored == old
    original_tree = ast.parse(old)
    candidate_tree = ast.parse(candidate)
    original_defs = {x.name: ast.get_source_segment(old, x) for x in original_tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))}
    candidate_defs = {x.name: ast.get_source_segment(candidate, x) for x in candidate_tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))}
    assert set(candidate_defs) - set(original_defs) == {"_graph_inspection_preserves_owners"}
    changed = [n for n in original_defs if original_defs[n] != candidate_defs[n]]
    assert changed == ["_OwnedGraphNativeSession"]
    old_class = next(x for x in original_tree.body if isinstance(x, ast.ClassDef) and x.name == changed[0])
    new_class = next(x for x in candidate_tree.body if isinstance(x, ast.ClassDef) and x.name == changed[0])
    old_methods = {x.name: ast.get_source_segment(old, x) for x in old_class.body if isinstance(x, ast.FunctionDef)}
    new_methods = {x.name: ast.get_source_segment(candidate, x) for x in new_class.body if isinstance(x, ast.FunctionDef)}
    assert set(old_methods) == set(new_methods)
    changed_methods = [n for n in old_methods if old_methods[n] != new_methods[n]]
    assert changed_methods == ["_observed", "request", "_graph_probe"]
    compile(candidate_raw, "matching_candidate/_tensor.py", "exec")
    outputs = dict(originals)
    outputs["heptatorch/_tensor.py"] = candidate_raw
    for name, raw in outputs.items():
        ast.parse(raw, filename=name)
    checked(ARCHIVE, ARCHIVE_PIN)
    checked(INDEX, INDEX_PIN)
    assert archive_raw == ARCHIVE.read_bytes() and index_raw == INDEX.read_bytes()
    manifest = {"schema": "r54.inspection.client-candidate.v1", "status": "PREPARED_ONLY_UNQUALIFIED",
                "source_archive": pin(archive_raw), "source_index": pin(index_raw),
                "original_files": [{"path": n, **pin(b)} for n, b in sorted(originals.items())],
                "candidate_files": [{"path": n, **pin(b)} for n, b in sorted(outputs.items())],
                "unchanged_files": sorted(set(originals) - {"heptatorch/_tensor.py"}),
                "changed_original_definitions": changed, "changed_original_methods": changed_methods,
                "added_definitions": ["_graph_inspection_preserves_owners"],
                "original_methods_retained": sorted(set(old_methods) - set(changed_methods)),
                "ast_checks": 14, "whole_inverse_replayed": True,
                "H_execution": False, "native_execution": False,
                "full_SOURCE_qualification": None, "original32_qualification": None,
                "original3043_qualification": None,
                "original_3043_cases_per_client": 3043, "original_batches_per_client": 24,
                "original_native_children_per_client": 48,
                "original_native_limit_seconds": 1200, "original_native_memory_bytes": 4294967296}
    inverse = {"schema": "r54.inspection.complete-client-source-inverse.v1",
               "original": pin(original), "candidate": pin(candidate_raw),
               "original_utf8": old, "candidate_utf8": candidate,
               "ordered_whole_source_steps": records,
               "full_reverse_replayed_equal": True}
    for name, raw in sorted(outputs.items()):
        create(ROOT / "matching_candidate_v2" / name, raw)
    create(ROOT / "MATCHING_CLIENT_CANDIDATE.v2.json", json_bytes(manifest))
    create(ROOT / "WHOLE_TENSOR_INVERSE.v2.json", json_bytes(inverse))
    print(json.dumps({"candidate": pin(candidate_raw), "files": len(outputs),
                      "manifest": pin(json_bytes(manifest)), "inverse": pin(json_bytes(inverse)),
                      "status": manifest["status"]}, sort_keys=True))


if __name__ == "__main__":
    main()
