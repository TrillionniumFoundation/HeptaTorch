"""TEST_ONLY mock-wire checks. These are not native/PyTorch qualification."""
import importlib.util
import io
import json
import math
import operator
from pathlib import Path
import struct
import sys
import threading
import types
import unittest

MESSAGE = "only integer tensors of a single element can be converted to an index"

def load_client(root, name):
    spec = importlib.util.spec_from_file_location(name, Path(root) / "heptatorch" / "__init__.py",
        submodule_search_locations=[str(Path(root) / "heptatorch")])
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module, sys.modules[name + "._tensor"]

def raw_case(case):
    if "bytes_hex" in case:
        return bytes.fromhex(case["bytes_hex"])
    fmt = {"int64":"q", "bool":"?", "float32":"f"}[case["dtype"]]
    vals = [int(x) for x in case["values"]] if case["dtype"] == "int64" else case["values"]
    return struct.pack("<" + str(len(vals)) + fmt, *vals)

def invoke(x, operation):
    if operation == "index": return operator.index(x)
    if operation == "list": return [10, 20, 30][x]
    if operation == "range": return list(range(x))
    if operation == "repeat": return [4] * x
    if operation == "slice": return [0, 1, 2, 3, 4][:x]
    raise AssertionError("unknown fixed operation")

def run(root, cases):
    package, tensor_module = load_client(root, "_scalar_index_test_only")
    counts = {"cases":0,"assertions":0}
    class FakeSession:
        def __init__(self, case):
            self.case, self._gate, self.closed = case, threading.RLock(), False
            self.native = self
            self.calls = []
            self.read_error = None
            self.metadata_error = None
            self.bad_payload = False
            self.handle = (1 << 32) | (1 << 24) | 1
        def _handle(self, tensor):
            if tensor._session is not self or self.closed or tensor._released:
                raise package.ProtocolError("Tensor or its native session has been released")
            return tensor._handle
        def request(self, commands):
            self.calls.append(("metadata", tuple(commands)))
            if self.metadata_error is not None:
                raise self.metadata_error
            assert commands == [(13,self.handle),(96,self.handle,0)]
            c = self.case
            shape = tuple(c["shape"]); rank=len(shape); count=math.prod(shape)
            code = {"float32":0,"bool":1,"int64":2}[c["dtype"]]
            width = {"float32":4,"bool":1,"int64":8}[c["dtype"]]
            stride=[]; carry=1
            for n in reversed(shape):
                stride.insert(0,carry); carry *= max(n,1)
            words=(rank,count,int(c["requires_grad"]))+shape+(0,)*(4-rank)+tuple(stride)+(0,)*(4-rank)+(1,2,0,0,count*width)
            assert len(words)==16
            return [package.Response(13,self.handle,struct.pack("<16Q",*words)),
                    package.Response(96,0,struct.pack("<4Q",code,width,1,1))]
        def command(self, opcode, handle, start, count):
            self.calls.append(("values",opcode,handle,start,count))
            assert (opcode,handle,start,count)==(98,self.handle,0,1)
            if self.read_error is not None:
                raise self.read_error
            return package.Response(98,count,b"" if self.bad_payload else raw_case(self.case))
    def make(case):
        session=FakeSession(case)
        obj=tensor_module.Tensor(session,session.handle,_key=tensor_module._TOKEN)
        return session,obj
    class Contract(unittest.TestCase):
        def mark(self): counts["assertions"] += 1
        def test_exact_case_contract_and_no_rejected_data_reads(self):
            for c in cases:
                with self.subTest(id=c["id"]):
                    s,x=make(c); counts["cases"]+=1
                    valid=c["dtype"] in ("int64","bool") and math.prod(c["shape"])==1
                    if not valid:
                        with self.assertRaises(TypeError) as caught: invoke(x,c["operation"])
                        self.mark(); self.assertEqual(str(caught.exception),MESSAGE)
                        self.mark(); self.assertFalse(any(e[0]=="values" for e in s.calls))
                    else:
                        v=int(c["values"][0])
                        want=invoke(v,c["operation"])
                        got=invoke(x,c["operation"])
                        self.mark(); self.assertEqual(got,want)
                        self.mark(); self.assertIs(type(got),type(want))
                        self.mark(); self.assertEqual(sum(e[0]=="values" for e in s.calls),1)
        def test_original_metadata_refusal_propagates_before_data(self):
            s,x=make(cases[0]); failure=package.NativeError(6); s.metadata_error=failure
            with self.assertRaises(package.NativeError) as caught: operator.index(x)
            self.mark(); self.assertIs(caught.exception,failure)
            self.mark(); self.assertFalse(any(e[0]=="values" for e in s.calls))
        def test_original_data_refusal_and_malformed_response_propagate(self):
            s,x=make(cases[0]); failure=package.NativeError(6); s.read_error=failure
            with self.assertRaises(package.NativeError) as caught: operator.index(x)
            self.mark(); self.assertIs(caught.exception,failure)
            s,x=make(cases[0]); s.bad_payload=True
            with self.assertRaises(package.ProtocolError): operator.index(x)
            self.mark()
        def test_revoked_tensor_or_closed_session_does_not_read(self):
            for close in (False,True):
                s,x=make(cases[0])
                if close: s.closed=True
                else: x._released=True
                with self.assertRaises(package.ProtocolError): operator.index(x)
                self.mark(); self.assertEqual(s.calls,[])
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Contract))
    if not result.wasSuccessful():
        raise AssertionError(stream.getvalue())
    return {"status":"PASS_TEST_ONLY_MOCK_WIRE","methods":result.testsRun,**counts,
            "stdout":stream.getvalue(),"actual_native_executed":False,"actual_PyTorch_executed":False,
            "upstream_Dynamo_test_methods_executed":False}
