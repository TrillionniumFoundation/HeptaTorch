#!/usr/bin/env python3
"""Eight finite synthetic ZIP/transport checks. Never request the production artifact."""
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
import warnings
import zipfile

PROGRAM = json.loads(r'''{"path":"continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py","blob_sha":"1475a28a52cc6cbd8163d615e75babe02cd52357","bytes":46845,"sha256":"038d1ced5325dfeeedba5e4fcf8a6ccfd4f91a84ddf6cf91f0958f3e318ad207"}''')
METHODS = (
    "test_complete_files_empty_and_parts",
    "test_path_policy",
    "test_duplicate_member",
    "test_symlink_encryption_and_method",
    "test_crc_failure",
    "test_archive_identity_failure",
    "test_member_identity_and_size_failure",
    "test_storage_headers_and_URL_gate",
)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw,
                                    usedforsecurity=False).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

class QuietClock:
    def check(self):
        pass
    def remaining(self):
        return 30

P = None

class FinitePreservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fixed-control-finite-")
        self.root = Path(self.temp.name)
        self.counter = 0
    def tearDown(self):
        self.temp.cleanup()
    def make(self, entries, compression=zipfile.ZIP_STORED):
        self.counter += 1
        path = self.root/("case%d.zip"%self.counter)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with zipfile.ZipFile(path,"w",compression=compression) as archive:
                for name,raw in entries:
                    archive.writestr(name,raw)
        return path
    def expected(self, values):
        return [dict(path=name,**identity(raw)) for name,raw in values]
    def check_zip(self,path,expected,archive_identity=None):
        self.counter += 1
        scope = self.root/("out%d"%self.counter)
        scope.mkdir()
        return P.validate_zip(path,scope,expected,archive_identity or identity(path.read_bytes()),QuietClock())
    def test_complete_files_empty_and_parts(self):
        values = [("diagnostics/empty.txt",b""),("selected/text.json",b'{"v":1}\n')]
        path = self.make(values,zipfile.ZIP_DEFLATED)
        result = self.check_zip(path,self.expected(values))
        self.assertTrue(result["audit"]["all_member_CRC_and_size_checked"])
        self.assertEqual(result["audit"]["CRC_checked_members"],2)
        self.assertEqual(result["audit"]["selected_original_bytes"],8)
        self.assertEqual({x["zip_member"]:Path(x["recovered_path"]).read_bytes()
                          for x in result["originals"]},dict(values))
        scope = self.root/"parts"
        scope.mkdir()
        local = P.LocalParts(scope,QuietClock())
        for raw in (b"",b"x"*399999+"é".encode("utf-8")):
            descriptor = local.logical("selected/value",raw)
            pieces = [scope/r["physical"]["path"] for r in descriptor["parts"]]
            encoded = b"".join(p.read_bytes() for p in pieces)
            self.assertTrue(all(p.stat().st_size <= 400000 for p in pieces))
            rebuilt = base64.b64decode(encoded,validate=True) if descriptor["encoding"] == "base64" else encoded
            self.assertEqual(rebuilt,raw)
            self.assertEqual(descriptor["original_identity"],identity(raw))
            self.assertEqual(descriptor["encoded_identity"],identity(encoded))
    def test_path_policy(self):
        for name in ("../x","/x","a/../x","a//x","a\\x","a:x","a\0x"):
            with self.subTest(name=repr(name)):
                with self.assertRaises(P.RecoveryFailure):
                    P.relative(name)
        path = self.make([("../x",b"x")])
        with self.assertRaises(P.RecoveryFailure):
            self.check_zip(path,self.expected([("x",b"x")]))
    def test_duplicate_member(self):
        path = self.make([("x",b"x"),("x",b"x")])
        with self.assertRaises(P.RecoveryFailure):
            self.check_zip(path,self.expected([("x",b"x")]))
    def test_symlink_encryption_and_method(self):
        symlink = zipfile.ZipInfo("x")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK|0o777)<<16
        path = self.make([(symlink,b"x")])
        with self.assertRaises(P.RecoveryFailure):
            self.check_zip(path,self.expected([("x",b"x")]))
        path = self.make([("x",b"x")],zipfile.ZIP_BZIP2)
        with self.assertRaises(P.RecoveryFailure):
            self.check_zip(path,self.expected([("x",b"x")]))
        path = self.make([("x",b"x")])
        data = bytearray(path.read_bytes())
        for signature,offset in ((b"PK\x03\x04",6),(b"PK\x01\x02",8)):
            at = data.find(signature)
            self.assertGreaterEqual(at,0)
            data[at+offset] |= 1
        path.write_bytes(data)
        with self.assertRaises(P.RecoveryFailure):
            self.check_zip(path,self.expected([("x",b"x")]))
    def test_crc_failure(self):
        raw = b"unique CRC payload"
        path = self.make([("x",raw)])
        data = bytearray(path.read_bytes())
        at = data.find(raw)
        self.assertGreaterEqual(at,0)
        data[at] ^= 1
        path.write_bytes(data)
        with self.assertRaises((P.RecoveryFailure,zipfile.BadZipFile)):
            self.check_zip(path,self.expected([("x",raw)]))
    def test_archive_identity_failure(self):
        path = self.make([("x",b"x")])
        correct = identity(path.read_bytes())
        for changes in ({"bytes":correct["bytes"]+1},{"sha256":"0"*64}):
            with self.subTest(changes=changes):
                with self.assertRaises(P.RecoveryFailure):
                    self.check_zip(path,self.expected([("x",b"x")]),dict(correct,**changes))
    def test_member_identity_and_size_failure(self):
        path = self.make([("x",b"x")])
        for changes in ({"sha256":"0"*64},{"bytes":2},{"blob_sha":"0"*40}):
            with self.subTest(changes=changes):
                rows = self.expected([("x",b"x")])
                rows[0].update(changes)
                with self.assertRaises(P.RecoveryFailure):
                    self.check_zip(path,rows)
    def test_storage_headers_and_URL_gate(self):
        requests = []
        class Opener:
            def open(self,request,timeout):
                requests.append(request)
                return type("Response",(),{"status":200})()
        network = P.Network.__new__(P.Network)
        network.clock,network.records,network.opener = QuietClock(),[],Opener()
        response,record = network.storage_response("https://example.blob.core.windows.net/path?sig=private")
        self.assertEqual(response.status,200)
        self.assertNotIn("authorization",{k.lower():v for k,v in requests[0].header_items()})
        self.assertFalse(record["authorization_sent"])
        self.assertFalse(record["signed_URL_saved"])
        dumped = json.dumps(network.records)
        self.assertNotIn("sig=private",dumped)
        self.assertNotIn("private",dumped)
        self.assertNotIn("https://example.blob.core.windows.net/path?sig=private",dumped)
        for url in ("http://example.blob.core.windows.net/x",
                    "https://token@example.blob.core.windows.net/x",
                    "https://example.com/x","https://example.blob.core.windows.net:444/x"):
            with self.subTest(url=url):
                with self.assertRaises(P.RecoveryFailure):
                    network.storage_response(url)
        self.assertEqual(len(requests),1)

def main():
    global P
    if len(sys.argv) != 2:
        raise SystemExit("one exact program path required")
    path = Path(sys.argv[1]).absolute()
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
        raise SystemExit("whole regular program required")
    raw = path.read_bytes()
    if identity(raw) != {k:PROGRAM[k] for k in ("blob_sha","bytes","sha256")}:
        raise SystemExit("fixed program identity")
    if os.lstat(path) != before:
        raise SystemExit("program changed")
    spec = importlib.util.spec_from_file_location("fixed_control_preservation_under_test",path)
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    actual = tuple(unittest.defaultTestLoader.getTestCaseNames(FinitePreservationTests))
    if sorted(actual) != sorted(METHODS) or len(actual) != 8:
        raise SystemExit("exact eight finite methods")
    suite = unittest.TestSuite(FinitePreservationTests(name) for name in METHODS)
    result = unittest.TextTestRunner(stream=sys.stderr,verbosity=2).run(suite)
    passed = (result.testsRun == 8 and result.wasSuccessful() and not result.skipped
              and not result.expectedFailures and not result.unexpectedSuccesses)
    print(json.dumps(dict(schema="heptatorch.fixed-control-artifact.finite.v1",
        status="PASS_EIGHT_FINITE_CHECKS" if passed else "INCOMPLETE",
        program=PROGRAM,methods=list(METHODS),tests_run=result.testsRun,
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
        production_archive_downloaded=False,original_code_executed=False,
        native_numeric_SOURCE_PyTorch_qualification=False),sort_keys=True,allow_nan=False))
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
