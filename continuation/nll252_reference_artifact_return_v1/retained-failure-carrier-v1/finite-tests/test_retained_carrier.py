#!/usr/bin/env python3
"""Twelve private tiny SOURCE regressions; no HTTP, real artifact or producer entry.
Only selected definitions are compiled in an isolated namespace. No Network,
bind, preserve, consume_tar, main, worker or HOSTED function is made callable.
"""
import argparse, ast, base64, contextlib, copy, datetime, gzip, hashlib, io, json
import os, re, stat, struct, sys, tempfile, time, unittest, warnings, zipfile, zlib
from pathlib import Path, PurePosixPath

METHODS = (
 "test_01_unbound_before_network_timer_and_output",
 "test_02_three_raw_carrier_registration_projection",
 "test_03_fixed_failure_members_and_exact_integer_lexemes",
 "test_04_original_artifact_raw_span_admission",
 "test_05_nine_tiny_members_stored_and_deflated",
 "test_06_exact_names_duplicates_paths_and_regular_files",
 "test_07_declared_size_three_identities_and_CRC",
 "test_08_ZIP_EOF_prefix_flags_and_method",
 "test_09_recovered_original_three_member_ZIP",
 "test_10_partial_writes_and_failure_are_not_promoted",
 "test_11_empty_binary_and_multibyte_local_parts",
 "test_12_preserved_sources_caps_and_one_new_download",
)
IDS = ("blob_sha","bytes","sha256")
CONFIG = RAW = INPUT_IDENTITY = None
FUNCTIONS = {
 "need","same","identity","pin3","encode","decode","relative","stat_value","read_plain",
 "no_links","api_paths","bind_metadata","validate_binding","validate_original_binding",
 "registered_carrier_metadata","original_projection_admission","retained_member_contract",
 "verify_zip_compressed","retained_failure_zip","outer_zip","packet","whole_file_packets",
 "reconstruct_local","failure_diagnostic",
}
CLASSES = {"RecoveryFailure","DeadlineExpired","UnboundInput","DiskStore","StreamIdentity","LocalParts"}
CONSTANTS = {"POLICY","LIMITS","CARRIER_POLICY","REPOSITORY","PROGRAM_PATH","SCHEMA",
 "ORIGINAL_SCHEMA","PREFIX","LIMIT","HEX40","HEX64","STAT_FIELDS"}

def need(ok, message):
    if not ok: raise ValueError("retained-carrier-fixture: "+message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(
        b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw,usedforsecurity=False).hexdigest(),
        bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def checked_file(repository, name, maximum=1000000):
    p = PurePosixPath(name)
    need(type(name) is str and str(p) == name and not p.is_absolute()
         and all(c not in ("",".","..") for c in p.parts), "canonical relative source")
    path = repository/name
    need(path.resolve(strict=True) == path
         and all(not q.is_symlink() for q in [path,*path.parents]), "source has no symlink components")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= maximum, "bounded single regular SOURCE")
    raw = path.read_bytes(); after = path.lstat()
    fields = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
    need(tuple(getattr(before,k) for k in fields) == tuple(getattr(after,k) for k in fields)
         and len(raw) == before.st_size, "complete stable SOURCE")
    return raw

def isolated():
    tree = ast.parse(RAW["program"].decode("utf-8"),filename=CONFIG["sources"]["program"]["path"])
    nodes, found, classes = [],set(),set()
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in FUNCTIONS:
            nodes.append(node); found.add(node.name)
        elif isinstance(node,ast.ClassDef) and node.name in CLASSES:
            nodes.append(node); classes.add(node.name)
        elif isinstance(node,ast.Assign):
            assigned = {n.id for t in node.targets for n in ast.walk(t) if isinstance(n,ast.Name)}
            if assigned and assigned <= CONSTANTS: nodes.append(node)
    need(found == FUNCTIONS and classes == CLASSES,"only fixed selected definitions")
    ns = dict(json=json,re=re,hashlib=hashlib,base64=base64,gzip=gzip,
        os=os,stat=stat,contextlib=contextlib,datetime=datetime,struct=struct,
        Path=Path,PurePosixPath=PurePosixPath,zipfile=zipfile,zlib=zlib)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),CONFIG["sources"]["program"]["path"],
                 "exec",dont_inherit=True),ns)
    need(not {"Network","Clock","bind","preserve","consume_tar","main","source_file"} & set(ns),
         "production network and execution paths absent")
    return ns

class TinyClock:
    def __init__(self): self.checks = 0
    def check(self): self.checks += 1

def zip_bytes(rows, method=zipfile.ZIP_STORED, prefix=b"", comment=b""):
    result = io.BytesIO()
    result.write(prefix)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",UserWarning)
        with zipfile.ZipFile(result,"w",compression=method,allowZip64=False) as archive:
            for name,raw,mode in rows:
                info = zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0))
                info.create_system=3; info.external_attr=mode<<16; info.compress_type=method
                archive.writestr(info,raw)
            archive.comment = comment
    return result.getvalue()

def tiny_payloads():
    old = {"reference-originals.tar.gz":b"private tiny inner bytes\n",
           "INDEX.json":b'{"tiny":true}\n',"RETENTION.json":b"{}\n"}
    nested = zip_bytes([(n,b,stat.S_IFREG|0o600) for n,b in old.items()])
    data = {"artifact.zip":nested,"metadata/run.json":b'{"tiny":"run"}\n',
            "metadata/jobs.json":b"{}\n","metadata/job.json":b"\xff\0binary\n",
            "metadata/artifact.json":b"{}\n","outer/INDEX.json":old["INDEX.json"],
            "outer/RETENTION.json":old["RETENTION.json"],
            "outer/reference-originals.tar.gz":old["reference-originals.tar.gz"],"FAILURE.json":b""}
    return data,old

def synthetic_metadata(ns):
    cp = ns["CARRIER_POLICY"]; target = copy.deepcopy(cp["carrier_target"])
    artifact = copy.deepcopy(cp["carrier_artifact"])
    repository = dict(full_name=ns["REPOSITORY"],id=7)
    start,end = "2026-12-26T00:00:00Z","2026-12-26T23:59:59Z"
    job = dict(id=target["job_id"],run_id=target["run_id"],head_sha=target["head_sha"],
        head_branch=target["branch"],workflow_name=target["workflow_name"],name=target["job_name"],
        status="completed",conclusion=target["job_conclusion"],started_at=start,completed_at=end,steps=[])
    run = dict(id=target["run_id"],run_attempt=target["run_attempt"],head_sha=target["head_sha"],
        head_branch=target["branch"],name=target["workflow_name"],status="completed",
        conclusion=target["run_conclusion"],event=target["event"],path=target["workflow_path"],
        repository=repository,head_repository=dict(repository),run_started_at=start,updated_at=end)
    member = dict(id=artifact["id"],name=artifact["name"],expired=False,
        size_in_bytes=artifact["bytes"],digest="sha256:"+artifact["sha256"],
        created_at=artifact["created_at"],expires_at=artifact["expires_at"],
        archive_download_url="https://api.github.com"+ns["api_paths"](target,artifact)["archive"],
        workflow_run=dict(id=target["run_id"],head_sha=target["head_sha"],head_branch=target["branch"],
                          repository_id=7,head_repository_id=7))
    return dict(run=run,jobs=dict(total_count=1,jobs=[job]),
                artifact_list=dict(total_count=1,artifacts=[member])),target,artifact

class RetainedCarrierTinyFixtures(unittest.TestCase):
    def setUp(self):
        self.ns = isolated()
        self.temp = tempfile.TemporaryDirectory(prefix="hepta-retained-carrier-tiny-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.serial = 0

    def extract(self, raw, expected=None):
        self.serial += 1
        source = self.root/("input-%d.zip"%self.serial); source.write_bytes(raw)
        scope = self.root/("out-%d"%self.serial); scope.mkdir()
        store = self.ns["DiskStore"](scope)
        if expected is None:
            data,_ = tiny_payloads(); expected = {n:identity(b) for n,b in data.items()}
        result = self.ns["retained_failure_zip"](source,expected,store,TinyClock())
        return result,store

    def rejects(self, raw, expected=None, pattern=None):
        exception = (self.ns["RecoveryFailure"],zipfile.BadZipFile,NotImplementedError)
        with self.assertRaises(exception) as caught: self.extract(raw,expected)
        if pattern is not None: self.assertIn(pattern,str(caught.exception))

    def test_01_unbound_before_network_timer_and_output(self):
        value = json.loads(RAW["input_template"])
        with self.assertRaises(self.ns["UnboundInput"]):
            self.ns["validate_binding"](value)
        self.assertIsNone(value["carrier_target"])
        self.assertIsNone(value["carrier_artifact"])
        self.assertIsNone(value["carrier_registration_source"])
        self.assertNotIn("Network",self.ns)
        tree = ast.parse(RAW["program"].decode())
        main = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
        source = ast.get_source_segment(RAW["program"].decode(),main)
        self.assertLess(source.index("validate_binding(decode(raw))"),source.index("clock = Clock()"))
        self.assertLess(source.index("clock = Clock()"),source.index('binding["output"].mkdir'))
        changed = copy.deepcopy(value); changed["binding_status"]="BOUND_REAL_RETAINED_FAILURE_METADATA"
        changed["carrier_target"]=copy.deepcopy(self.ns["CARRIER_POLICY"]["carrier_target"])
        changed["carrier_artifact"]=copy.deepcopy(self.ns["CARRIER_POLICY"]["carrier_artifact"])
        changed["carrier_artifact"]["id"]=17894316738
        with self.assertRaisesRegex(self.ns["RecoveryFailure"],"only_new_retained"):
            self.ns["validate_binding"](changed)

    def test_02_three_raw_carrier_registration_projection(self):
        values,target,artifact = synthetic_metadata(self.ns)
        result = self.ns["registered_carrier_metadata"](values,target,artifact)
        self.assertTrue(result["job_object_is_projection_of_whole_jobs"])
        self.assertTrue(result["artifact_object_is_projection_of_whole_artifact_list"])
        self.assertFalse(result["independent_registration_job_endpoint_observed"])
        self.assertFalse(result["independent_registration_artifact_endpoint_observed"])
        self.assertEqual(result["binding"]["run_conclusion"],"failure")
        for domain in ("jobs","artifact_list"):
            bad=copy.deepcopy(values)
            if domain=="jobs":
                bad[domain]["jobs"]*=2; bad[domain]["total_count"]=2
            else:
                bad[domain]["artifacts"]*=2; bad[domain]["total_count"]=2
            with self.assertRaises(self.ns["RecoveryFailure"]):
                self.ns["registered_carrier_metadata"](bad,target,artifact)
        bad=copy.deepcopy(values); bad["artifact_list"]["artifacts"][0]["digest"]=None
        with self.assertRaises(self.ns["RecoveryFailure"]):
            self.ns["registered_carrier_metadata"](bad,target,artifact)
        self.assertNotEqual(artifact["id"],self.ns["CARRIER_POLICY"]["original_reference_artifact"]["id"])

    def test_03_fixed_failure_members_and_exact_integer_lexemes(self):
        cp=self.ns["CARRIER_POLICY"]
        result=self.ns["retained_member_contract"](RAW["failure"],RAW["retention"],
            cp["original_reference_target"],cp["original_reference_artifact"])
        self.assertEqual(len(result["expected"]),9)
        self.assertEqual(sum(p["bytes"] for p in result["expected"].values()),910123081)
        self.assertEqual(result["expected"],cp["expected_members"])
        physical=result["failure"]["archive"]["physical"]
        self.assertIs(type(physical["st_ctime_ns"]),int)
        self.assertEqual(physical["st_ctime_ns"],1798271250503688509)
        self.assertEqual(physical["st_mtime_ns"],1798271248308709480)
        self.assertIn(b"1798271250503688509",RAW["failure"])
        self.assertEqual(result["old_original_archive_GETs_in_this_task"],0)
        self.assertTrue(result["source_only_member_prediction"])
        with self.assertRaisesRegex(self.ns["RecoveryFailure"],"complete_fixed_original"):
            self.ns["retained_member_contract"](RAW["failure"]+b" ",RAW["retention"],
                cp["original_reference_target"],cp["original_reference_artifact"])

    def test_04_original_artifact_raw_span_admission(self):
        old=json.loads(RAW["original_input"]); reg=json.loads(RAW["original_registry"])
        result=self.ns["original_projection_admission"](RAW["artifact_list"],RAW["projection"],
            RAW["artifact_object"],old,reg["metadata_source_pins"])
        self.assertFalse(result["independent_original_artifact_endpoint_response_claimed"])
        self.assertFalse(result["raw_bytes_reencoded"])
        self.assertEqual(result["complete_original_byte_span"]["start_byte"],30)
        self.assertEqual(result["complete_original_byte_span"]["end_byte"],789)
        bad=json.loads(RAW["projection"]); bad["span"]["start_byte"]=31
        with self.assertRaises(self.ns["RecoveryFailure"]):
            self.ns["original_projection_admission"](RAW["artifact_list"],
                self.ns["encode"](bad),RAW["artifact_object"],old,reg["metadata_source_pins"])
        with self.assertRaises(self.ns["RecoveryFailure"]):
            self.ns["original_projection_admission"](RAW["artifact_list"],RAW["projection"],
                self.ns["encode"](json.loads(RAW["artifact_object"])),old,reg["metadata_source_pins"])

    def test_05_nine_tiny_members_stored_and_deflated(self):
        data,_=tiny_payloads()
        for method in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
            with self.subTest(method=method):
                result,store=self.extract(zip_bytes([(n,b,stat.S_IFREG|0o600) for n,b in data.items()],method))
                self.assertTrue(result["all_nine_members_read"])
                self.assertTrue(result["all_CRC_complete"])
                self.assertTrue(result["physical_EOF"])
                self.assertEqual(store.used,sum(map(len,data.values())))
                self.assertEqual(len(result["files"]),9)
                for row in result["files"]:
                    self.assertEqual(Path(row["path"]).read_bytes(),data[row["member"]])
                    self.assertEqual(row["identity"],identity(data[row["member"]]))
                    self.assertEqual(row["mode"],0o600)
                    self.assertEqual(row["physical"]["st_nlink"],1)

    def test_06_exact_names_duplicates_paths_and_regular_files(self):
        data,_=tiny_payloads(); rows=[(n,b,stat.S_IFREG|0o600) for n,b in data.items()]
        self.rejects(zip_bytes(rows[:-1]),pattern="nine_members")
        self.rejects(zip_bytes(rows+[("extra.txt",b"x",stat.S_IFREG|0o600)]),pattern="nine_members")
        self.rejects(zip_bytes(rows[:-1]+[rows[0]]),pattern="unique_outer_names")
        for name in ("../escape","/absolute","metadata/../run.json","metadata\\run.json","metadata/"):
            bad=list(rows); bad[-1]=(name,b"",stat.S_IFREG|0o600)
            self.rejects(zip_bytes(bad),pattern="unique_outer_names")
        bad=list(rows); bad[1]=(bad[1][0],bad[1][1],stat.S_IFLNK|0o777)
        self.rejects(zip_bytes(bad),pattern="regular_unencrypted")

    def test_07_declared_size_three_identities_and_CRC(self):
        data,_=tiny_payloads(); expected={n:identity(b) for n,b in data.items()}
        raw=zip_bytes([(n,b,stat.S_IFREG|0o600) for n,b in data.items()])
        first=next(iter(expected)); bad=copy.deepcopy(expected); bad[first]["bytes"]+=1
        self.rejects(raw,bad,pattern="ZIP_fixed_size")
        for key,digits in (("sha256",64),("blob_sha",40)):
            bad=copy.deepcopy(expected); bad[first][key]="0"*digits
            self.rejects(raw,bad,pattern="three_identity")
        buffer=bytearray(raw)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            item=archive.getinfo("outer/reference-originals.tar.gz")
            header=struct.unpack_from("<4s5H3I2H",buffer,item.header_offset)
            offset=item.header_offset+30+header[-2]+header[-1]
        buffer[offset]^=1
        self.rejects(bytes(buffer))
        partial=self.root/("out-%d"%self.serial)
        self.assertTrue((partial/"retained-failure/artifact.zip").is_file())
        self.assertFalse((partial/"MANIFEST.json").exists())

    def test_08_ZIP_EOF_prefix_flags_and_method(self):
        data,_=tiny_payloads(); rows=[(n,b,stat.S_IFREG|0o600) for n,b in data.items()]
        raw=zip_bytes(rows)
        self.rejects(raw+b"x",pattern="physical_EOF")
        self.rejects(raw[:-1],pattern="physical_EOF")
        self.rejects(zip_bytes(rows,comment=b"unexpected"),pattern="physical_EOF")
        self.rejects(zip_bytes(rows,prefix=b"prefix"),pattern="no_prefix")
        for which in ("encrypted","method"):
            b=bytearray(raw); local=b.index(b"PK\x03\x04"); central=b.index(b"PK\x01\x02")
            if which=="encrypted":
                struct.pack_into("<H",b,local+6,struct.unpack_from("<H",b,local+6)[0]|1)
                struct.pack_into("<H",b,central+8,struct.unpack_from("<H",b,central+8)[0]|1)
            else:
                struct.pack_into("<H",b,local+8,99); struct.pack_into("<H",b,central+10,99)
            self.rejects(bytes(b),pattern="regular_unencrypted")

    def test_09_recovered_original_three_member_ZIP(self):
        data,old=tiny_payloads()
        recovered,store=self.extract(zip_bytes([(n,b,stat.S_IFREG|0o600) for n,b in data.items()]))
        row=next(r for r in recovered["files"] if r["member"]=="artifact.zip")
        result=self.ns["outer_zip"](Path(row["path"]),{n:identity(b) for n,b in old.items()},store,TinyClock())
        self.assertTrue(result["all_three_members_read"])
        self.assertEqual({r["member"] for r in result["files"]},set(old))
        self.assertEqual(Path(row["path"]).read_bytes(),data["artifact.zip"])
        for r in result["files"]:
            self.assertEqual(Path(r["path"]).read_bytes(),old[r["member"]])
        self.assertNotIn("Network",self.ns)
        another=self.root/"separate"; another.mkdir()
        bad={n:identity(b) for n,b in old.items()}; bad["INDEX.json"]["sha256"]="0"*64
        with self.assertRaisesRegex(self.ns["RecoveryFailure"],"three_identity"):
            self.ns["outer_zip"](Path(row["path"]),bad,self.ns["DiskStore"](another),TinyClock())
        self.assertTrue((another/"outer/INDEX.json").exists())

    def test_10_partial_writes_and_failure_are_not_promoted(self):
        scope=self.root/"limited"; scope.mkdir(); store=self.ns["DiskStore"](scope)
        store.maximum=6
        with self.assertRaisesRegex(self.ns["RecoveryFailure"],"bounded_complete_write"):
            with store.create(scope/"partial.bin",10) as handle:
                handle.write(b"abc"); handle.write(b"defg")
        self.assertEqual((scope/"partial.bin").read_bytes(),b"abc")
        self.assertEqual(store.used,3)
        with self.assertRaisesRegex(self.ns["RecoveryFailure"],"never_replace"):
            with store.create(scope/"partial.bin",1) as handle: handle.write(b"x")
        raw,framed=self.ns["failure_diagnostic"]({},self.ns["RecoveryFailure"]("tiny_failure"))
        result=json.loads(raw)
        self.assertEqual(result["status"],"INCOMPLETE_RETAINED_FAILURE_CARRIER_RETURN")
        self.assertFalse(result["complete_raw_return_packet_set"])
        self.assertFalse(result["retained_carrier_fully_read"])
        self.assertFalse(result["whole_original_archive_already_verified"])
        self.assertEqual(result["original_artifact_GETs"],0)
        self.assertTrue(result["original_FAILED_consumer_conclusion_not_upgraded"])
        self.assertTrue(result["recovered_historical_metadata_not_claimed_fresh"])
        self.assertLessEqual(len(framed),self.ns["LIMITS"]["console_bytes"])
        self.assertFalse((scope/"MANIFEST.json").exists())
        self.assertFalse((scope/"RECEIPT.json").exists())

    def test_11_empty_binary_and_multibyte_local_parts(self):
        scope=self.root/"parts"; scope.mkdir(); store=self.ns["DiskStore"](scope)
        parts=self.ns["LocalParts"](store,TinyClock())
        raws=[b"",b"\0\xff\xfe",b"a"*399999+"é\n".encode("utf-8")]
        for number,raw in enumerate(raws):
            body=parts.logical("tiny/body-%d"%number,raw,dict(private_fixture=True))
            self.assertEqual(self.ns["reconstruct_local"](store,body),raw)
            self.assertEqual(body["original_identity"],identity(raw))
            self.assertTrue(body["original_bytes_not_reserialized"])
            for p in body["parts"]:
                self.assertLessEqual(p["encoded_bytes"],400000)
                (store.root/p["physical"]["path"]).read_bytes().decode("utf-8")
            if not raw:
                self.assertEqual(len(body["parts"]),1)
                self.assertEqual(body["parts"][0]["encoded_bytes"],0)
            if b"\0" in raw: self.assertEqual(body["encoding"],"base64")
        self.assertEqual(self.ns["LIMITS"]["disk_bytes"],5*1024**3)

    def test_12_preserved_sources_caps_and_one_new_download(self):
        before,after=RAW["base_consumer"].decode(),RAW["program"].decode()
        def definitions(text):
            return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
                    if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        old,new=definitions(before),definitions(after)
        for name in CONFIG["unchanged_definitions"]:
            self.assertEqual(old[name],new[name],name)
        self.assertEqual(len(CONFIG["unchanged_definitions"]),36)
        self.assertIn('key=lambda name: PurePosixPath(name).parts',new["index_contract"])
        self.assertEqual(new["preserve"].count("Network("),1)
        self.assertIn('Network(token,clock,binding["carrier_target"],binding["carrier_artifact"],store)',new["preserve"])
        self.assertEqual(new["preserve"].count("network.download_once("),1)
        self.assertIn('network.download_once(store.root/"retained-failure-artifact.zip")',new["preserve"])
        self.assertNotIn('api_paths(original',new["preserve"])
        self.assertIn('original_archive_GETs=0',new["preserve"])
        self.assertIn('len(projected["selected"])+11 <= LIMITS["max_returned_files"]',new["preserve"])
        self.assertIn('projected["selected_original_bytes"]+extra_raw_bytes <= LIMITS["returned_total_bytes"]',new["preserve"])
        self.assertEqual(new["main"].replace("INCOMPLETE_RETAINED_FAILURE_CARRIER_RETURN",
                                            "INCOMPLETE_FIXED_REFERENCE_ARTIFACT_RETURN"),old["main"])
        self.assertEqual(self.ns["LIMITS"],CONFIG["original_limits"])
        self.assertEqual(self.ns["LIMITS"]["work_seconds"],1200)
        self.assertEqual(self.ns["LIMITS"]["archive_bytes"],2*1024**3)
        self.assertEqual(self.ns["LIMITS"]["console_bytes"],2*1024**2)
        self.assertEqual(self.ns["CARRIER_POLICY"]["recovered_original_archive_GETs"],0)
        self.assertNotEqual(self.ns["CARRIER_POLICY"]["carrier_artifact"]["id"],
                            self.ns["CARRIER_POLICY"]["original_reference_artifact"]["id"])

def main():
    global CONFIG,RAW,INPUT_IDENTITY
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository","input","input-sha256"): parser.add_argument("--"+key,required=True)
    args=parser.parse_args(); repository=Path(args.repository).resolve(strict=True)
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.platform=="linux" and sys.flags.isolated==1 and sys.flags.no_site==1
         and sys.dont_write_bytecode and sys.flags.optimize==0,"CPython312 -I -S -B assertions")
    raw=checked_file(repository,args.input,65536); INPUT_IDENTITY=identity(raw)
    need(INPUT_IDENTITY["sha256"]==args.input_sha256,"finite input full SHA")
    CONFIG=json.loads(raw)
    need(CONFIG["schema"]=="heptatorch.nll252.retained-failure-carrier.finite-input.v1"
         and CONFIG["methods"]==list(METHODS),"fixed private finite domain")
    pins=dict(CONFIG["sources"]); pins["tests"]=CONFIG["test"]
    need(len({p["path"] for p in pins.values()})==len(pins),"unique complete fixed sources")
    RAW={}
    for name,pin in pins.items():
        content=checked_file(repository,pin["path"])
        need(identity(content)=={k:pin[k] for k in IDS},"whole fixed source: "+name)
        RAW[name]=content
    need(Path(__file__).resolve(strict=True)==repository/CONFIG["test"]["path"],"actual fixed test source")
    need(unittest.defaultTestLoader.getTestCaseNames(RetainedCarrierTinyFixtures)==list(METHODS),
         "exact twelve methods no hidden test population")
    started=time.monotonic()
    result=unittest.TextTestRunner(stream=sys.stderr,verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(RetainedCarrierTinyFixtures))
    complete=(result.testsRun==12 and result.wasSuccessful() and not result.skipped
              and not result.expectedFailures and not result.unexpectedSuccesses)
    print(json.dumps(dict(schema="heptatorch.nll252.retained-failure-carrier.finite-result.v1",
        status="PASS" if complete else "FAIL",tests_run=result.testsRun,expected_methods=list(METHODS),
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
        source_files_verified=len(pins),full_source_bytes=sum(p["bytes"] for p in pins.values()),
        input_identity=INPUT_IDENTITY,elapsed_seconds=time.monotonic()-started,
        only_private_tiny_ZIP_fixtures=True,production_consumer_executed=False,
        hosted_reader_executed=False,actual_network_or_archive_accessed=False,
        actual_retained_members_observed=False,native_or_numerical_qualification=False),
        sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    return 0 if complete else 1

if __name__=="__main__":
    raise SystemExit(main())
