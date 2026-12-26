#!/usr/bin/env python3
"""Finite HEADER tests. Default: whole64 inputs under CPython3.12 -I -S -B.
Explicit --sample-units/--expected-python select labelled diagnostics only.
No SOURCE, parent readback, compiler, linker, native or Torch gate executes.
"""
import argparse, ast, hashlib, json, re, statistics, sys, time, types, unittest
from pathlib import Path
PREFIX = "continuation/main64_source_batch_header_scan_reuse_v1"
BATCH = "continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1/batch_source.py"
BEFORE = "continuation/main64_source_batch_local_compute_reuse_v1/batch_source.py"
INPUT = "continuation/main_f32_actual_source_recovery_v1/input.json"
MANIFEST = "continuation/main_f32_actual_source_recovery_v1/original/export-manifest.json"
INPUT_PIN = {"bytes":78035,"sha256":"c724f503218b7e90a1ee672c79f4269dd16fa3b51a70efd1f9d63182d7c576c2"}
MANIFEST_PIN = {"bytes":118520,"sha256":"804e2f8d774a0833358d6d3c5fbb9bb4f783ef7bff34adc1e0ae5de8dc275d2b"}
BEFORE_PIN = {"bytes":50367,"sha256":"3713514b5da7e08ed32468b8ef221aef214cf2384db4f3fe3d8f48a5d1e48911"}
AFTER_PIN = {"bytes":58290,"sha256":"355a4f3ad3c836e5433b8475add887c1540e9c085005114953d42d4fb86fc012"}
UNION = "continuation/main_f32_current86_source_union_v1/apply_source.py"
CLIENT = "continuation/main_f32_current86_client_union_v1/apply_client.py"
RECOVERY = "continuation/main_f32_actual_source_recovery_v1/recover_source.py"
CLIENT_PIN = {"bytes":19404,"sha256":"7f0b3156ed3a7a4fbfe2fde67fadebb90ab761c0e7f5859ddb7372154883a0dd"}
RECOVERY_PIN = {"bytes":20724,"sha256":"a7be091ea7151b5ea99ebecacb4b7ee47bab22aa481862747885a2075a3e4eef"}
EXPECTED_EDITS = [{"before":"@contextlib.contextmanager\ndef parser_scope(bound):\n","after":"# This bounded reuse is restricted to the two exact builders loaded by U.module.\n# U.construct and every original SOURCE reader retain their complete source bytes.\nHEADER_UNION = {\n    \"path\": \"continuation/main_f32_current86_source_union_v1/apply_source.py\",\n    \"blob_sha\": \"07feb5757ad443c497bc509b30634f490b1c97ec\",\n    \"bytes\": 18853,\n    \"sha256\": \"605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa\",\n}\nHEADER_BUILDERS = (\n    {\n        \"path\": \"continuation/main_f32_actual_source_recovery_v1/parts/318f01d8325f93a17b077856719c7fa4197c040e.txt\",\n        \"blob_sha\": \"318f01d8325f93a17b077856719c7fa4197c040e\",\n        \"bytes\": 18797,\n        \"sha256\": \"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\",\n    },\n    {\n        \"path\": \"continuation/main_f32_current86_source_union_v1/after/tools/current_runtime/build.py\",\n        \"blob_sha\": \"75f3101e540c4ea23386a9810b0a5f86e5a6b61a\",\n        \"bytes\": 18797,\n        \"sha256\": \"9252b61442fae195ead663dd0ceec2327efbb0eaf919dd48c2adc0a4a83de2be\",\n    },\n)\nHEADER_SCAN_RAW_BYTES = 1048576\nHEADER_SCAN_MATCHES = 256\nHEADER_SCAN_LIVE_BUILDERS = 128\nHEADER_PATTERN_BYTES = (rb\"fn ([A-Za-z_][A-Za-z_0-9]*)\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) \"\n                        rb\"effects\\(([^\\n]*)\\) (external\\(\\)|entry\\([A-Za-z_][A-Za-z_0-9]*\\))\\n\")\n\n\nclass _FixedHeaderView:\n    __slots__ = (\"_pattern\", \"_cache\", \"__weakref__\")\n\n    def __init__(self, pattern, cache):\n        self._pattern = pattern\n        self._cache = cache\n\n    def __getattr__(self, name):\n        # In the two fixed builders HEADER.match stays the original bound method.\n        return getattr(self._pattern, name)\n\n    def finditer(self, *args, **kwargs):\n        return self._cache.finditer(self._pattern, args, kwargs)\n\n\nclass _LastCompleteHeaderScan:\n    def __init__(self):\n        self.active = True\n        self.key = None\n        self.matches = ()\n        self.handles = []\n\n    def finditer(self, pattern, args, kwargs):\n        # All other signatures, mutable inputs and contexts go to re unchanged.\n        if (not self.active or kwargs or len(args) != 1\n                or type(args[0]) is not bytes\n                or len(args[0]) > HEADER_SCAN_RAW_BYTES):\n            return pattern.finditer(*args, **kwargs)\n        raw = args[0]\n        key = (pattern.pattern, pattern.flags, raw)\n        if self.key == key:\n            # Each consumer owns an independent iterator. Match objects and the\n            # complete bytes they reference are immutable; the fixed consumer\n            # observes only m[1].decode() and m.group(0), never object identity.\n            return iter(self.matches)\n        original = pattern.finditer(raw)\n\n        def collect():\n            rows = []\n            admitted = True\n            for item in original:\n                # Keep first-use iteration lazy, including partial consumption.\n                yield item\n                if admitted:\n                    if len(rows) < HEADER_SCAN_MATCHES:\n                        rows.append(item)\n                    else:\n                        admitted = False\n                        rows.clear()\n            # Only exhaustion without an exception publishes a complete value.\n            if self.active and admitted:\n                self.key, self.matches = key, tuple(rows)\n        return collect()\n\n    def attach(self, value):\n        self.handles[:] = [row for row in self.handles if row[0]() is not None]\n        if not self.active or len(self.handles) >= HEADER_SCAN_LIVE_BUILDERS:\n            return value\n        pattern = value.__dict__.get(\"HEADER\")\n        if (type(pattern) is not value.re.Pattern\n                or pattern.pattern != HEADER_PATTERN_BYTES or pattern.flags != 0):\n            return value\n        installed = _FixedHeaderView(pattern, self)\n        self.handles.append((weakref.ref(value), pattern, weakref.ref(installed)))\n        value.HEADER = installed\n        return value\n\n    def clear(self):\n        self.active = False\n        self.key, self.matches = None, ()\n        for owner_ref, pattern, installed_ref in reversed(self.handles):\n            owner, installed = owner_ref(), installed_ref()\n            if (owner is not None and installed is not None\n                    and owner.__dict__.get(\"HEADER\") is installed):\n                owner.HEADER = pattern\n        self.handles.clear()\n\n\n@contextlib.contextmanager\ndef source_union_header_scope(bound, A, C):\n    root, R, I, input_fact, stages = bound\n    cursor = stages[-1][2]\n    client_binding = None\n    for _ in range(32):\n        require(type(cursor) is tuple and len(cursor) == 6\n                and cursor[0] == root and cursor[2] is R,\n                \"the exact original six-slot path to the client SOURCE binding\")\n        if cursor[1] is C:\n            client_binding = cursor[3]\n            break\n        cursor = cursor[3]\n    require(type(client_binding) is tuple and len(client_binding) == 7\n            and client_binding[0] == root and client_binding[2] is R,\n            \"the actual complete seven-slot client binding, never a rebound parent\")\n    U = client_binding[1]\n    path = root / HEADER_UNION[\"path\"]\n    require(R.same(C.PARENT, HEADER_UNION)\n            and Path(U.__file__).resolve(strict=True) == path\n            and any(R.same(pin, HEADER_UNION) for pin in I[\"files\"]),\n            \"the already bound complete source-union module\")\n    R.complete(path, HEADER_UNION)\n    builder_raws = []\n    for pin in HEADER_BUILDERS:\n        require(any(R.same(item, pin) for item in I[\"files\"]),\n                \"both original complete builder byte sources remain declared\")\n        raw, _ = R.complete(R.relative(root, pin[\"path\"]), pin)\n        builder_raws.append(raw)\n    builder_raws = tuple(builder_raws)\n    original_module = U.module\n    require(type(original_module) is types.FunctionType\n            and original_module.__globals__ is U.__dict__\n            and original_module.__code__.co_name == \"module\"\n            and Path(original_module.__code__.co_filename).resolve(strict=True) == path,\n            \"the original complete U.module loader before a bounded pure wrapper\")\n    cache = _LastCompleteHeaderScan()\n\n    def scoped_module(raw, path, name):\n        # Every actual module load and exec still occurs, before attachment.\n        value = original_module(raw, path, name)\n        if (type(raw) is bytes and raw in builder_raws\n                and type(value) is types.ModuleType):\n            cache.attach(value)\n        return value\n\n    try:\n        U.module = scoped_module\n        yield\n    finally:\n        try:\n            U.module = original_module\n        finally:\n            cache.clear()\n\n\n@contextlib.contextmanager\ndef parser_scope(bound):\n"},{"before":"        A.module = scoped_module\n        yield\n","after":"        A.module = scoped_module\n        with source_union_header_scope(bound, A, C):\n            yield\n"},{"before":"                sole_A_module_wrapper=True, max_live_loaded_modules=256,\n","after":"                source_union_header_scan_reuse={\n                    \"fixed_union\": dict(HEADER_UNION),\n                    \"fixed_builders\": [dict(pin) for pin in HEADER_BUILDERS],\n                    \"whole_immutable_bytes_and_pattern_key\": True,\n                    \"last_successful_complete_scan_entries\": 1,\n                    \"input_byte_admission\": HEADER_SCAN_RAW_BYTES,\n                    \"match_count_admission\": HEADER_SCAN_MATCHES,\n                    \"weak_builder_restoration_handles\": HEADER_SCAN_LIVE_BUILDERS,\n                    \"fresh_match_iterators\": True,\n                    \"fixed_consumer_match_identity_unobserved\": True,\n                    \"original_match_and_other_pattern_operations\": True,\n                    \"original_module_load_and_exec_preserved\": True,\n                    \"unsupported_calls_use_original\": True,\n                    \"exceptions_cached\": False,\n                    \"all_original_source_function_bytes_preserved\": True,\n                    \"physical_reads_or_parent_readbacks_reused\": False,\n                    \"bounds_are_not_a_total_heap_claim\": True,\n                    \"actual_CPython312_or_600s_qualification\": False},\n                sole_A_module_wrapper=True, max_live_loaded_modules=256,\n"},{"before":"PREFIX = \"continuation/main64_source_batch_local_compute_reuse_v1\"","after":"PREFIX = \"continuation/main64_source_batch_header_scan_reuse_v1/source-cascade-v1\""}]

def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def fields(row):
    return {k:row[k] for k in ("bytes","sha256")}
def exact_file(path,pin):
    assert path.is_file() and not path.is_symlink()
    raw=path.read_bytes()
    assert identity(raw)==fields(pin)
    if "blob_sha" in pin:
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==pin["blob_sha"]
    return raw
def load_module(raw,path,label):
    m=types.ModuleType(label);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def encode(x):
    return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pattern_value(iterator):
    return [(m.span(),m.groups(),m.group(0)) for m in iterator]
def outcome(call):
    try:
        return "success",pattern_value(call())
    except Exception as e:
        return type(e).__name__,str(e)
def functions(raw):
    text=raw.decode();lines=text.splitlines(keepends=True);out={}
    for n in ast.parse(text).body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            lo=min([n.lineno]+[d.lineno for d in n.decorator_list])-1
            out[n.name]="".join(lines[lo:n.end_lineno]).encode()
    return out

def run(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("--repository",required=True)
    p.add_argument("--output",required=True)
    p.add_argument("--expected-python",default="3.12")
    p.add_argument("--sample-units",nargs="+")
    a=p.parse_args(argv);version=tuple(map(int,a.expected_python.split(".")))
    assert len(version)==2 and sys.implementation.name=="cpython" and sys.version_info[:2]==version
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
    root=Path(a.repository).resolve(strict=True);output=Path(a.output).absolute()
    assert not output.exists() and not output.is_symlink() and root not in output.parents
    output.mkdir(parents=True);started=time.monotonic()
    before=exact_file(root/BEFORE,BEFORE_PIN);after=exact_file(root/BATCH,AFTER_PIN)
    N=load_module(after,root/BATCH,"finite_candidate_batch")
    O=load_module(before,root/BEFORE,"finite_original_batch")
    uraw=exact_file(root/UNION,N.HEADER_UNION)
    U=load_module(uraw,root/UNION,"finite_original_union_definitions_only")
    C=load_module(exact_file(root/CLIENT,CLIENT_PIN),root/CLIENT,"finite_original_client_definitions_only")
    R=load_module(exact_file(root/RECOVERY,RECOVERY_PIN),root/RECOVERY,"finite_original_custody_only")
    I=json.loads(exact_file(root/INPUT,INPUT_PIN))
    M=json.loads(exact_file(root/MANIFEST,MANIFEST_PIN))
    roster=sorted(n for n in I["logical"]["parent82"] if "/units/" in n)
    assert len(roster)==64
    if a.sample_units:
        wanted=set(a.sample_units);assert len(wanted)==len(a.sample_units)
        names=[n for n in roster if Path(n).name in wanted]
        assert {Path(n).name for n in names}==wanted
    else:
        names=roster
    inputs={};input_rows=[]
    for name in names:
        row=M["domains"]["parent82"][name];pin=I["logical"]["parent82"][name]
        assert fields(row["original"])==fields(pin)
        pieces=[];offset=0
        for part in row["parts"]:
            assert part["offset"]==offset
            pp=I["parts"][part["blob_sha"]];assert fields(pp)==fields(part)
            body=exact_file(root/pp["path"],pp);pieces.append(body);offset+=len(body)
        raw=b"".join(pieces);assert offset==len(raw) and identity(raw)==fields(pin)
        inputs[name]=raw;input_rows.append({"path":name,**identity(raw),"parts":row["parts"]})
    builders=[(pin,exact_file(root/pin["path"],pin)) for pin in N.HEADER_BUILDERS]
    # TEST_ONLY: synthetic container route, not an admitted SOURCE binding.
    cb=(root,U,R,{},{},{},{})
    bound=(root,R,{"files":[N.HEADER_UNION,*N.HEADER_BUILDERS]}, {},
           (({},None,(root,C,R,cb,{},{})),))
    proof=[]

    class Tests(unittest.TestCase):
        def builder(self,index=0):
            pin,raw=builders[index]
            return load_module(raw,root/pin["path"],"finite_original_builder")
        def test_complete_fixed_inputs_and_original_import_order(self):
            for index in range(2):
                B=self.builder(index);pattern=B.HEADER;cache=N._LastCompleteHeaderScan();cache.attach(B)
                for name,raw in inputs.items():
                    wanted=pattern_value(pattern.finditer(raw))
                    self.assertEqual(pattern_value(B.HEADER.finditer(raw)),wanted)
                    self.assertEqual(pattern_value(B.HEADER.finditer(bytes(bytearray(raw)))),wanted)
                    parsed=B.parse_source(raw,True);original=[];actual=[]
                    for imported in parsed["imports"]:
                        original.append([m.group(0) for m in pattern.finditer(raw) if m[1].decode()==imported])
                        actual.append([m.group(0) for m in B.HEADER.finditer(raw) if m[1].decode()==imported])
                    self.assertEqual(actual,original);self.assertTrue(all(len(x)==1 for x in actual))
                    proof.append({"builder":index,"input":name,"headers":len(wanted),
                                  "imports":list(parsed["imports"]),
                                  "matched_headers_hex":[[x.hex() for x in row] for row in actual]})
                cache.clear();self.assertIs(B.HEADER,pattern)
        def test_parse_source_results_are_fresh_and_exact(self):
            for index in range(2):
                B=self.builder(index);raw=next(iter(inputs.values()));expected=B.parse_source(raw,True)
                cache=N._LastCompleteHeaderScan();pattern=B.HEADER;cache.attach(B)
                self.assertEqual(pattern_value(B.HEADER.finditer(raw)),pattern_value(pattern.finditer(raw)))
                current=B.parse_source(raw,True);self.assertEqual(current,expected)
                current["imports"].clear();current["definitions"].clear()
                self.assertEqual(B.parse_source(raw,True),expected);cache.clear()
        def test_fresh_iterators_partial_consumption_and_lazy_commit(self):
            B=self.builder();raw=next(iter(inputs.values()));expected=pattern_value(B.HEADER.finditer(raw))
            cache=N._LastCompleteHeaderScan();cache.attach(B)
            one=B.HEADER.finditer(raw);head=next(one);self.assertIsNone(cache.key)
            one.close();self.assertIsNone(cache.key)
            one=B.HEADER.finditer(raw);two=B.HEADER.finditer(raw);self.assertIsNot(one,two)
            head=next(one);self.assertEqual(pattern_value(two),expected)
            self.assertEqual([(head.span(),head.groups(),head.group(0))]+pattern_value(one),expected)
            items=list(B.HEADER.finditer(raw));items.clear()
            self.assertEqual(pattern_value(B.HEADER.finditer(raw)),expected)
            pending=B.HEADER.finditer(raw+b"\n");next(pending);cache.clear()
            list(pending);self.assertIsNone(cache.key)
        def test_noncanonical_calls_and_errors_delegate(self):
            B=self.builder();pattern=B.HEADER;cache=N._LastCompleteHeaderScan();cache.attach(B)
            raw=next(iter(inputs.values()))
            calls=[((),{}),(("invalid str",),{}),((None,),{}),((raw,0),{}),
                   ((raw,0,len(raw)),{}),((raw,),{"pos":0}),((raw,),{"bad":0}),
                   ((raw,None),{}),((raw,0,len(raw),1),{})]
            for args,kw in calls:
                self.assertEqual(outcome(lambda:B.HEADER.finditer(*args,**kw)),
                                 outcome(lambda:pattern.finditer(*args,**kw)))
            cache.clear()
        def test_mutable_inputs_and_subclasses_do_not_reuse(self):
            B=self.builder();pattern=B.HEADER;header=next(pattern.finditer(next(iter(inputs.values())))).group(0)
            cache=N._LastCompleteHeaderScan();cache.attach(B);raw=bytearray(header)
            self.assertEqual(pattern_value(B.HEADER.finditer(raw)),pattern_value(pattern.finditer(raw)))
            raw[0]=ord("x");self.assertEqual(pattern_value(B.HEADER.finditer(raw)),[])
            self.assertEqual(pattern_value(B.HEADER.finditer(memoryview(raw))),[])
            class Sub(bytes): pass
            value=Sub(header)
            self.assertEqual(pattern_value(B.HEADER.finditer(value)),pattern_value(pattern.finditer(value)))
            self.assertIsNone(cache.key);cache.clear()
        def test_order_duplicates_zero_matches_and_complete_key(self):
            B=self.builder();pattern=B.HEADER;raw=next(iter(inputs.values()))
            header=next(pattern.finditer(raw)).group(0);cache=N._LastCompleteHeaderScan();cache.attach(B)
            for body in (b"",b"no matching header\n",header+b"x\n"+header,
                         header.replace(b"fn ",b"xx ",1),raw,raw+b"\n"):
                self.assertEqual(pattern_value(B.HEADER.finditer(body)),pattern_value(pattern.finditer(body)))
            cache.clear()
        def test_bounded_fallback_success_only_and_control_exits(self):
            B=self.builder();pattern=B.HEADER;raw=next(iter(inputs.values()))
            header=next(pattern.finditer(raw)).group(0);cache=N._LastCompleteHeaderScan();cache.attach(B)
            list(B.HEADER.finditer(header));saved=cache.key
            for body in (b"x"*(N.HEADER_SCAN_RAW_BYTES+1),header*(N.HEADER_SCAN_MATCHES+1)):
                self.assertEqual(pattern_value(B.HEADER.finditer(body)),pattern_value(pattern.finditer(body)))
                self.assertIs(cache.key,saved)
            with self.assertRaises(TypeError): B.HEADER.finditer(None)
            self.assertIs(cache.key,saved)
            for exc in (RuntimeError,KeyboardInterrupt,SystemExit):
                pending=B.HEADER.finditer(raw);next(pending)
                with self.assertRaises(exc): pending.throw(exc("TEST_ONLY interruption"))
                self.assertIs(cache.key,saved)
            cache.clear()
        def test_actual_loader_and_scope_restoration(self):
            original=U.module
            for signal in (None,RuntimeError,KeyboardInterrupt,SystemExit):
                loaded=[]
                try:
                    with N.source_union_header_scope(bound,None,C):
                        for pin,raw in builders:
                            one=U.module(raw,root/pin["path"],"fresh1")
                            two=U.module(raw,root/pin["path"],"fresh2")
                            self.assertIsNot(one,two);self.assertIsNot(one.__dict__,two.__dict__)
                            self.assertIsInstance(one.HEADER,N._FixedHeaderView);loaded.extend((one,two))
                        other=U.module(b"x=[]\n",root/"TEST_ONLY_unrecognized.py","unsupported")
                        self.assertEqual(other.x,[])
                        if signal: raise signal("TEST_ONLY scope exit")
                except BaseException as e: self.assertIs(type(e),signal)
                else: self.assertIsNone(signal)
                self.assertIs(U.module,original)
                self.assertTrue(all(type(x.HEADER) is re.Pattern for x in loaded))
        def test_handle_bound_and_pattern_replacement(self):
            cache=N._LastCompleteHeaderScan()
            objects=[self.builder() for _ in range(N.HEADER_SCAN_LIVE_BUILDERS+1)]
            for B in objects: cache.attach(B)
            self.assertIsInstance(objects[-2].HEADER,N._FixedHeaderView)
            self.assertIs(type(objects[-1].HEADER),re.Pattern)
            other=re.compile(rb"other");objects[0].HEADER=other;retained=objects[1].HEADER
            cache.clear();self.assertIs(objects[0].HEADER,other);self.assertFalse(retained._cache.active)
            self.assertTrue(all(type(x.HEADER) is re.Pattern for x in objects))
            self.assertEqual(pattern_value(retained.finditer(b"")),[])
        def test_whole_batch_inverse_and_original_gate_functions(self):
            current=before.decode()
            for edit in EXPECTED_EDITS:
                self.assertEqual(current.count(edit["before"]),1)
                current=current.replace(edit["before"],edit["after"],1)
            self.assertEqual(current.encode(),after)
            for edit in reversed(EXPECTED_EDITS):
                self.assertEqual(current.count(edit["after"]),1)
                current=current.replace(edit["after"],edit["before"],1)
            self.assertEqual(current.encode(),before)
            f,g=functions(before),functions(after)
            self.assertEqual([name for name in f if f[name]!=g[name]],["parse_reuse_policy","parser_scope"])
            for key in ("STAGE_ROWS","BASE_CONV","RETAINED_SHARED_UA","RETAINED_FOUR_COMPONENT","ORIGINAL_LIMITS","CAP_SECONDS"):
                self.assertEqual(getattr(O,key),getattr(N,key))
            self.assertEqual(N.CAP_SECONDS,600);self.assertEqual(len(N.ORIGINAL_LIMITS),14)
            self.assertEqual(identity(uraw),fields(N.HEADER_UNION))

    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    timings=[]
    if result.wasSuccessful():
        for index in range(2):
            for name,raw in inputs.items():
                B=load_module(builders[index][1],root/builders[index][0]["path"],"timed_builder")
                imports=list(B.parse_source(raw,True)["imports"]);pattern=B.HEADER
                cache=N._LastCompleteHeaderScan();cache.attach(B)
                expected=None;row={"builder":index,"input":name,"imports":len(imports),"timings":{}}
                for label,fn in (("original",pattern.finditer),("candidate",B.HEADER.finditer)):
                    seconds=[]
                    for _ in range(3):
                        t=time.perf_counter()
                        value=[[m.group(0) for m in fn(raw) if m[1].decode()==name] for name in imports]
                        seconds.append(time.perf_counter()-t)
                        if expected is None: expected=value
                        assert value==expected
                    row["timings"][label]={"median_seconds":statistics.median(seconds),"seconds":seconds}
                cache.clear();timings.append(row)
    proof_raw=encode(proof);(output/"COMPLETE_ORDERED_IMPORT_HEADER_RESULTS.json").write_bytes(proof_raw)
    report={"schema":"heptatorch.finite-fixed-header-scan-tests.v1",
            "status":"PASS_FINITE_PURE_HEADER_SCAN_TESTS" if result.wasSuccessful() else "FAIL_FINITE_PURE_HEADER_SCAN_TESTS",
            "python":{"version":sys.version,"executable":sys.executable,"expected":list(version)},
            "fixed_parent_unit_population":64,"complete_units_tested":len(inputs),
            "all64_complete_inputs_tested":len(inputs)==64,"actual_CPython312":version==(3,12),
            "test_methods":result.testsRun,"failures":len(result.failures),"errors":len(result.errors),
            "inputs":input_rows,"before":BEFORE_PIN,"candidate":AFTER_PIN,
            "complete_header_results":identity(proof_raw),"timings":timings,
            "elapsed_seconds":time.monotonic()-started,
            "SOURCE_or_parent_readback_executed":False,"compiler_linker_native_Torch_executed":False,
            "actual_600_second_qualification":False}
    report_raw=encode(report);(output/"REPORT.json").write_bytes(report_raw)
    print(json.dumps({"status":report["status"],"report":str(output/"REPORT.json"),
                      "identity":identity(report_raw),"units":len(inputs),
                      "tests":result.testsRun,"actual_CPython312":version==(3,12)},sort_keys=True),flush=True)
    return 0 if result.wasSuccessful() else 1

if __name__=="__main__":
    raise SystemExit(run())
