"""Twelve private storage fixtures; no real API, worker, Torch, log or archive GET.
This candidate is unexecuted until a separately approved finite CI runs it.
"""
import argparse, ast, base64, contextlib, copy, gzip, hashlib, importlib.util, io, json, os
from pathlib import Path
import stat, struct, sys, tarfile, tempfile, unittest, warnings, zipfile, zlib
from unittest import mock

PINS = json.loads(r'''{"program":{"path":"continuation/nll252_reference_artifact_return_v1/return_artifact.py","blob_sha":"69b0b8aae3e88ef986c0e713399a37a630a326f1","bytes":84504,"sha256":"3413f52e1135a9f36164612365bc493b9009e9ad46824aabe3f7095995b4551f"},"template":{"path":"continuation/nll252_reference_artifact_return_v1/input-unbound-template.json","blob_sha":"b0850c5802b5609ab2bd5f3aacd3af556f5f0038","bytes":9110,"sha256":"28e3a4ddd144e6a2e05cdb8ef317245c1fc1e7d29985127382124d6ae4df0b53"},"packet_source":{"path":"continuation/nll252_fixed_artifact_preservation_v1/preserve_artifact.py","blob_sha":"1475a28a52cc6cbd8163d615e75babe02cd52357","bytes":46845,"sha256":"038d1ced5325dfeeedba5e4fcf8a6ccfd4f91a84ddf6cf91f0958f3e318ad207"}}''')

EXPECTED_METHODS = (
    "test_01_unbound_rejected_before_token_clock_network_output",
    "test_02_fixed_source_and_unchanged_packet_functions",
    "test_03_metadata_origin_and_mandatory_digest",
    "test_04_one_archive_GET_and_no_storage_Authorization",
    "test_05_outer_ZIP_three_whole_members_and_CRC",
    "test_06_ZIP_duplicate_path_symlink_and_method_rejected",
    "test_07_complete_PAX_tar_empty_and_large_stream",
    "test_08_tar_order_duplicate_link_path_and_unknown_rejected",
    "test_09_gzip_CRC_truncation_trailing_and_decoded_bounds",
    "test_10_original_INDEX_projection_raw_vs_descriptor_domains",
    "test_11_exact_UTF8_base64_empty_and_integer_lexemes",
    "test_12_atomic_total_console_bound_and_partial_write_retention")
P = None
REPOSITORY = None
SOURCE = None
TEMPLATE = None
ORIGINAL_PACKET_SOURCE = None

def own_identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
                bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def exact_file(repository,pin):
    path = repository/pin["path"]
    raw = path.read_bytes()
    if own_identity(raw) != {k:pin[k] for k in ("blob_sha","bytes","sha256")}:
        raise AssertionError("complete finite dependency mismatch")
    return raw

class NoClock:
    def check(self): pass
    def remaining(self): return 10.0

class Captured:
    def __init__(self): self.buffer=io.BytesIO()
    def write(self,text): return self.buffer.write(text.encode())
    def flush(self): pass

@contextlib.contextmanager
def root_store():
    with tempfile.TemporaryDirectory(prefix="nll-reference-return-tiny-") as temporary:
        root=Path(temporary).resolve()
        yield root,P.DiskStore(root)

def metadata_fixture(payload=b"tiny archive fixture"):
    target=dict(run_id=101,job_id=202,run_attempt=1,head_sha="3"*40,
        branch=P.POLICY["branch"],workflow_path=P.POLICY["reference_workflow_path"],
        workflow_name=P.POLICY["reference_workflow_name"],job_name=P.POLICY["reference_job_name"],
        event="push",run_conclusion="success",job_conclusion="success")
    artifact=dict(id=303,name="nll252-fixed-reference-only-101-1",bytes=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
        created_at="2026-01-01T00:00:20Z",expires_at="2026-01-15T00:00:20Z")
    repo=dict(full_name=P.REPOSITORY,id=404)
    run=dict(id=101,run_attempt=1,head_sha=target["head_sha"],head_branch=target["branch"],
        name=target["workflow_name"],status="completed",conclusion="success",event="push",
        path=target["workflow_path"],repository=repo,head_repository=dict(repo),
        run_started_at="2026-01-01T00:00:00Z",updated_at="2026-01-01T00:00:30Z")
    job=dict(id=202,run_id=101,head_sha=target["head_sha"],head_branch=target["branch"],
        workflow_name=target["workflow_name"],name=target["job_name"],status="completed",
        conclusion="success",started_at="2026-01-01T00:00:01Z",completed_at="2026-01-01T00:00:29Z",
        steps=[dict(name="private tiny data only",number=1,status="completed",conclusion="success")])
    association=dict(id=101,head_sha=target["head_sha"],head_branch=target["branch"],
                     repository_id=404,head_repository_id=404)
    av=dict(id=303,name=artifact["name"],expired=False,size_in_bytes=len(payload),
        digest="sha256:"+artifact["sha256"],created_at=artifact["created_at"],
        expires_at=artifact["expires_at"],workflow_run=association,
        archive_download_url="https://api.github.com"+P.api_paths(target,artifact)["archive"])
    return target,artifact,dict(run=run,jobs=dict(total_count=1,jobs=[dict(job)]),job=job,artifact=av)

def zip_bytes(entries,method=zipfile.ZIP_DEFLATED):
    out=io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",UserWarning)
        with zipfile.ZipFile(out,"w",compression=method) as archive:
            for name,body in entries:
                archive.writestr(name,body)
    return out.getvalue()

def save_outer(root,raw):
    path=root/"fixture.zip"; path.write_bytes(raw)
    return path

def fixture_tar(entries,index_raw=b'{"private":"tiny"}\n',with_index=True):
    data=io.BytesIO()
    with tarfile.open(fileobj=data,mode="w",format=tarfile.PAX_FORMAT) as archive:
        for name,body,mode,kind in entries:
            info=tarfile.TarInfo(name);info.mode=mode;info.uid=12;info.gid=13;info.mtime=0
            info.type=kind
            if kind == tarfile.SYMTYPE:
                info.linkname="not-extracted"
            else:
                info.size=len(body)
            archive.addfile(info,io.BytesIO(body) if info.isfile() else None)
        if with_index:
            info=tarfile.TarInfo("INDEX.json");info.mode=0o600;info.size=len(index_raw);info.mtime=0
            archive.addfile(info,io.BytesIO(index_raw))
    return gzip.compress(data.getvalue(),compresslevel=1,mtime=0)

def rows_for(entries):
    return [dict(member=name,**own_identity(body),mode=mode,uid=12,gid=13)
            for name,body,mode,kind in entries]

def consume_fixture(raw,rows,index_raw,selected=None):
    with root_store() as (root,store):
        path=root/"fixture.tar.gz";path.write_bytes(raw)
        result=P.consume_tar(path,index_raw,rows,
            {r["member"] for r in rows} if selected is None else selected,
            store,NoClock(),own_identity(raw))
        contents={}
        for row in result["rows"]:
            if row["raw_retained_for_return"]:
                contents[row["member"]]=Path(row["path"]).read_bytes()
        return result,contents

def packet_bodies(raw):
    lines=raw.splitlines()
    result={};i=0
    while i<len(lines):
        assert lines[i].startswith(b"OWNED_LEAF-COMPLETE ")
        header=json.loads(lines[i].split(b" ",1)[1]);i+=1
        assert header["role"] not in result
        parts=[]
        for number in range(header["parts"]):
            assert lines[i].startswith(b"OWNED_LEAF-PART ")
            part=json.loads(lines[i].split(b" ",1)[1]);i+=1
            decoded=base64.b64decode(part["base64"],validate=True)
            assert part["role"]==header["role"] and part["index"]==number
            assert len(decoded)==part["bytes"] and hashlib.sha256(decoded).hexdigest()==part["sha256"]
            parts.append(decoded)
        encoded=b"".join(parts)
        if header.get("encoding")=="gzip":
            assert own_identity(encoded)==header["encoded_identity"]
            decoded=gzip.decompress(encoded)
        else: decoded=encoded
        assert own_identity(decoded)==header["identity"]
        result[header["role"]]=decoded
    return result

class TinyFixtures(unittest.TestCase):
    def test_01_unbound_rejected_before_token_clock_network_output(self):
        self.assertEqual(TEMPLATE["binding_status"],"UNBOUND_NO_NETWORK")
        with self.assertRaises(P.UnboundInput):
            P.validate_binding(copy.deepcopy(TEMPLATE))
        with root_store() as (root,_):
            raw=P.encode(TEMPLATE);input_path=root/"input.json";input_path.write_bytes(raw)
            output=root/"must-not-exist";stdout,stderr=Captured(),io.StringIO()
            argv=["private-finite","--repository",str(root),"--input",str(input_path),
                  "--input-sha256",hashlib.sha256(raw).hexdigest(),"--output",str(output)]
            with mock.patch.object(sys,"argv",argv),mock.patch.object(sys,"stdout",stdout),\
                 mock.patch.object(sys,"stderr",stderr),\
                 mock.patch.object(P,"Network",side_effect=AssertionError("network must remain unreachable")),\
                 mock.patch.object(P,"Clock",side_effect=AssertionError("clock must remain unreachable")):
                self.assertEqual(P.main(),1)
            self.assertFalse(output.exists())
            self.assertIn("future_actual_metadata_not_bound_no_network_or_output",
                          next(iter(packet_bodies(stdout.buffer.getvalue()).values())).decode())

    def test_02_fixed_source_and_unchanged_packet_functions(self):
        left=ast.parse(SOURCE);right=ast.parse(ORIGINAL_PACKET_SOURCE)
        for name in ("packet","whole_file_packets"):
            a=next(n for n in left.body if isinstance(n,ast.FunctionDef) and n.name==name)
            b=next(n for n in right.body if isinstance(n,ast.FunctionDef) and n.name==name)
            self.assertEqual(ast.get_source_segment(SOURCE,a),ast.get_source_segment(ORIGINAL_PACKET_SOURCE,b))
        self.assertEqual(P.LIMITS["work_seconds"],1200)
        self.assertEqual(P.LIMITS["console_bytes"],2097152)
        self.assertEqual(P.LIMITS["part_bytes"],400000)
        self.assertEqual(P.POLICY["reference_retention"]["blob_sha"],
                         "6624c6e35724663dccdbba900ace2d03a14c349e")
        self.assertEqual(P.POLICY["reference_workflow"]["blob_sha"],
                         "423fa0fbd1b1d4efd689e477d6c42b47a9209c81")
        self.assertNotIn("subprocess",SOURCE)
        self.assertEqual(packet_bodies(P.whole_file_packets("tiny",b"",own_identity(b""))),{"tiny":b""})

    def test_03_metadata_origin_and_mandatory_digest(self):
        target,artifact,values=metadata_fixture()
        self.assertEqual(P.bind_metadata(values,target,artifact)["artifact"],artifact)
        original_three={k:values[k] for k in ("run","jobs","artifact")}
        self.assertEqual(P.registered_metadata(original_three,target,artifact),
                         P.bind_metadata(values,target,artifact))
        with self.assertRaises(P.RecoveryFailure):
            P.registered_metadata(values,target,artifact)  # four is not three raw sources
        broken=copy.deepcopy(original_three);broken["jobs"]["jobs"][0]["id"]=909
        with self.assertRaises(P.RecoveryFailure):
            P.registered_metadata(broken,target,artifact)
        for kind,key,new in (("run","head_sha","4"*40),("job","id",999),("artifact","expired",True),
                             ("artifact","digest",None),("artifact","size_in_bytes",999)):
            altered=copy.deepcopy(values);altered[kind][key]=new
            with self.assertRaises((P.RecoveryFailure,KeyError,TypeError)):
                P.bind_metadata(altered,target,artifact)
        bound=copy.deepcopy(TEMPLATE);bound.update(binding_status="BOUND_REAL_METADATA",
            target=target,artifact=artifact,registration_source=PINS["template"],
            retention_receipt_source=PINS["template"])
        P.validate_binding(bound)
        bound["artifact"]["sha256"]=None
        with self.assertRaises(P.RecoveryFailure):P.validate_binding(bound)

    def test_04_one_archive_GET_and_no_storage_Authorization(self):
        payload=b"only private byte fixture"
        target,artifact,values=metadata_fixture(payload)
        class Response(io.BytesIO):
            def __init__(self,raw,status,headers=None):
                super().__init__(raw);self.status=status;self.headers=headers or {}
        class Opener:
            def __init__(self):self.requests=[]
            def open(inner,request,timeout):
                inner.requests.append(request)
                url=request.full_url
                paths=P.api_paths(target,artifact)
                if url=="https://api.github.com"+paths["archive"]:
                    return Response(b"",302,{"Location":"https://tiny.blob.core.windows.net/a?sig=private"})
                if url=="https://tiny.blob.core.windows.net/a?sig=private":
                    return Response(payload,200,{"Content-Length":str(len(payload))})
                for kind in ("run","jobs","job","artifact"):
                    if url=="https://api.github.com"+paths[kind]:
                        return Response(P.encode(values[kind]),200)
                raise AssertionError("unapproved fixture URL")
        with root_store() as (root,store):
            opener=Opener()
            with mock.patch.object(P.urllib.request,"build_opener",return_value=opener):
                network=P.Network("private-token",NoClock(),target,artifact,store)
            observed,_=network.metadata(root);P.bind_metadata(observed,target,artifact)
            fact=network.download_once(root/"artifact.zip")
            self.assertEqual(P.pin3(fact),own_identity(payload))
            with self.assertRaises(P.RecoveryFailure):network.download_once(root/"artifact.zip")
            self.assertEqual((network.archive_requests,network.download_body_requests),(1,1))
            self.assertEqual(len(opener.requests),6)
            for request in opener.requests:
                headers={k.lower():v for k,v in request.header_items()}
                if request.full_url.startswith("https://api.github.com/"):
                    self.assertEqual(headers["authorization"],"Bearer private-token")
                else:self.assertNotIn("authorization",headers)
            dumped=json.dumps(network.records)
            self.assertNotIn("sig=private",dumped);self.assertNotIn("private-token",dumped)
            self.assertFalse(network.records[-1]["signed_URL_saved"])
            with self.assertRaises(P.RecoveryFailure):
                network.storage_response("https://api.github.com/not-storage")
            self.assertEqual(len(opener.requests),6)

    def test_05_outer_ZIP_three_whole_members_and_CRC(self):
        files={"reference-originals.tar.gz":b"x"*200000,"INDEX.json":b"{}\n","RETENTION.json":b""}
        expected={name:own_identity(raw) for name,raw in files.items()}
        with root_store() as (root,store):
            result=P.outer_zip(save_outer(root,zip_bytes(list(files.items()))),expected,store,NoClock())
            self.assertTrue(result["all_CRC_complete"])
            for row in result["files"]:self.assertEqual(Path(row["path"]).read_bytes(),files[row["member"]])
        damaged=bytearray(zip_bytes(list(files.items()),zipfile.ZIP_STORED))
        offset=30+len("reference-originals.tar.gz");damaged[offset]^=1
        with root_store() as (root,store),self.assertRaises((P.RecoveryFailure,zipfile.BadZipFile,zlib.error)):
            P.outer_zip(save_outer(root,bytes(damaged)),expected,store,NoClock())
        bad=dict(expected);bad["INDEX.json"]=own_identity(b"xx\n")
        with root_store() as (root,store),self.assertRaises(P.RecoveryFailure):
            P.outer_zip(save_outer(root,zip_bytes(list(files.items()))),bad,store,NoClock())

    def test_06_ZIP_duplicate_path_symlink_and_method_rejected(self):
        files=[("reference-originals.tar.gz",b"a"),("INDEX.json",b"b"),("RETENTION.json",b"c")]
        expected={name:own_identity(raw) for name,raw in files}
        cases=[zip_bytes(files+[files[0]]),
               zip_bytes([("../reference-originals.tar.gz",b"a"),*files[1:]])]
        symlink=zipfile.ZipInfo("reference-originals.tar.gz")
        symlink.create_system=3;symlink.external_attr=(stat.S_IFLNK|0o777)<<16
        cases.append(zip_bytes([(symlink,b"a"),*files[1:]]))
        cases.append(zip_bytes(files,zipfile.ZIP_BZIP2))
        cases.append(zip_bytes(files)+b"trailing")
        for raw in cases:
            with self.subTest(identity=hashlib.sha256(raw).hexdigest()):
                with root_store() as (root,store),self.assertRaises((P.RecoveryFailure,zipfile.BadZipFile)):
                    P.outer_zip(save_outer(root,raw),expected,store,NoClock())

    def test_07_complete_PAX_tar_empty_and_large_stream(self):
        entries=[("runtime/"+("long/"*24)+"body.txt",b"x"*200000,0o444,tarfile.REGTYPE),
                 ("runtime/empty",b"",0o600,tarfile.REGTYPE),
                 ("runtime/unicode","λ原文\n".encode(),0o400,tarfile.REGTYPE)]
        index=b'{"large_integer":23060000000000000001,"x":-0}\n'
        result,contents=consume_fixture(fixture_tar(entries,index),rows_for(entries),index)
        self.assertTrue(result["whole_gzip_CRC_and_EOF"])
        self.assertTrue(result["inner_INDEX_equal"])
        self.assertEqual(result["regular_members"],4)
        self.assertGreater(result["local_PAX_bytes"],0)
        self.assertEqual(contents,{name:body for name,body,_,_ in entries})

    def test_08_tar_order_duplicate_link_path_and_unknown_rejected(self):
        base=[("runtime/a",b"a",0o600,tarfile.REGTYPE),("runtime/b",b"b",0o600,tarfile.REGTYPE)]
        rows=rows_for(base);index=b"{}\n"
        variants=[list(reversed(base)),base+[base[0]],
            [("runtime/a",b"",0o600,tarfile.SYMTYPE),base[1]],
            [("../escape",b"a",0o600,tarfile.REGTYPE),base[1]],
            base+[("runtime/unknown",b"x",0o600,tarfile.REGTYPE)]]
        for entries in variants:
            with self.subTest(names=[x[0] for x in entries]):
                with self.assertRaises((P.RecoveryFailure,tarfile.TarError,ValueError)):
                    consume_fixture(fixture_tar(entries,index),rows,index)
        with self.assertRaises(P.RecoveryFailure):
            consume_fixture(fixture_tar(base,b'{"different":true}\n'),rows,index)

    def test_09_gzip_CRC_truncation_trailing_and_decoded_bounds(self):
        entries=[("runtime/a",b"x"*100000,0o600,tarfile.REGTYPE)]
        raw=fixture_tar(entries,b"{}\n");damaged=bytearray(raw);damaged[-8]^=1
        for body in (raw[:-3],bytes(damaged),raw+b"x",raw+gzip.compress(b"",mtime=0)):
            with self.subTest(identity=hashlib.sha256(body).hexdigest()):
                with self.assertRaises((P.RecoveryFailure,zlib.error)):
                    consume_fixture(body,rows_for(entries),b"{}\n")
        with mock.patch.dict(P.LIMITS,{"tar_decoded_bytes":1024}),self.assertRaises(P.RecoveryFailure):
            consume_fixture(raw,rows_for(entries),b"{}\n")

    def test_10_original_INDEX_projection_raw_vs_descriptor_domains(self):
        target,_,_=metadata_fixture()
        repo="/private-fixture/repo";root="/private-fixture"
        output=root+"/nll252-reference-101-1"
        def row(name,pin,path,mode=0o600):
            return dict(member=name,**P.pin3(pin),path=path,mode=mode,device=1,
                        inode=23060000000000000001,uid=12,gid=13)
        rows=[row("package/input.json",P.POLICY["reference_input"],repo+"/"+P.POLICY["reference_input"]["path"])]
        rows += [row("source/"+p["path"],p,repo+"/"+p["path"]) for p in P.POLICY["source20"]]
        runtime={"reference/worker/private-tiny/RESULT.json":b'{"status":"CAPTURED"}\n',
                 "reference/worker/REPORT.json":b"{}\n","stages/reference/runner.stderr":b""}
        rows += [row("runtime/"+n,own_identity(b),output+"/"+n) for n,b in sorted(runtime.items())]
        leaf="torch/tiny"
        anchor=dict(bytes=1,sha256=hashlib.sha256(b"z").hexdigest(),mode=0o644)
        rows.append(row("installation/pytorch-reference-installed/"+leaf,own_identity(b"z"),
                        repo+"/build/pytorch-reference-installed/"+leaf,anchor["mode"] & ~0o022))
        present={r["member"] for r in rows}
        top=["runtime/READBACK.json","runtime/reference/REFERENCE.json","runtime/reference/worker/REPORT.json",
             "installation/pytorch-install.json","installation/pytorch-reference-support-install.json",
             "installation/pytorch-reference-wheel.whl"]
        missing=[n for n in top if n not in present]
        index=dict(schema="heptatorch.nll252.reference-only.complete-retention-index.v1",
            status="RETAINED_ALL_PRESENT_ORIGINAL_BYTES",
            input=dict(path=repo+"/"+P.POLICY["reference_input"]["path"],**P.pin3(P.POLICY["reference_input"])),
            files=rows,file_count=len(rows),full_file_bytes=sum(r["bytes"] for r in rows),
            required_top_level_missing=missing,saved_independent_reader_status=None,
            original_bytes_reencoded=False,snapshot_modes_preserved=True,
            installed_environment_directory_duplicated=False,installed_environment_relation="private tiny data",
            console_is_complete_payload=False,native_qualification=False,
            numerical_comparison_performed=False,full_PyTorch_qualification=False)
        receipt=dict(archive=dict(path=root+"/nll252-reference-retained-101-1/reference-originals.tar.gz"),
            file_count=len(rows),full_original_bytes=index["full_file_bytes"],
            required_top_level_missing=missing,saved_independent_reader_status=None,
            status="SAVED_INCOMPLETE_TASK_ORIGINAL_CARRIER")
        authority=dict(case_ids=["private-tiny"],immutable={leaf:anchor})
        projection=P.index_contract(P.encode(index),receipt,target,authority)
        self.assertEqual(set(projection["selected"]),{"runtime/"+n for n in runtime})
        self.assertEqual(len(projection["descriptor_only"]),22)
        self.assertFalse(projection["reference_task_source_complete_claim"])
        self.assertFalse(projection["numerical_qualification"])
        self.assertIn("runtime/READBACK.json",projection["missing_required"])
        wrong_mode=copy.deepcopy(index);wrong_mode["files"][-1]["mode"]=0o444
        with self.assertRaises(P.RecoveryFailure):
            P.index_contract(P.encode(wrong_mode),receipt,target,authority)
        wrong=copy.deepcopy(index);wrong["files"][0]["sha256"]="0"*64
        with self.assertRaises(P.RecoveryFailure):P.index_contract(P.encode(wrong),receipt,target,authority)

    def test_11_exact_UTF8_base64_empty_and_integer_lexemes(self):
        payloads=[("utf8",b"a"*399999+"λ".encode()+b"end"),("empty",b""),
                  ("binary",bytes(range(256))*17),
                  ("raw_json",b'{"inode":23060000000000000001,"minus_zero":-0,"v":1.2300}\n')]
        with root_store() as (root,store):
            parts=P.LocalParts(store,NoClock())
            for name,raw in payloads:
                body=parts.logical(name,raw,{"kind":"private-tiny"})
                self.assertEqual(P.reconstruct_local(store,body),raw)
                self.assertTrue(all(r["physical"]["identity"]["bytes"]<=400000 for r in body["parts"]))
                if name=="empty":
                    self.assertEqual(len(body["parts"]),1);self.assertEqual(body["parts"][0]["encoded_bytes"],0)
                if name=="binary":self.assertEqual(body["encoding"],"base64")
                if name=="utf8":self.assertEqual(body["parts"][0]["encoded_bytes"],399999)

    def test_12_atomic_total_console_bound_and_partial_write_retention(self):
        with root_store() as (root,store):
            parts=P.LocalParts(store,NoClock())
            body=parts.logical("tiny",b"original bytes",{"kind":"private-tiny"})
            manifest=dict(bodies=[body]);receipt=dict(status="private tiny complete")
            stdout=Captured()
            with mock.patch.object(sys,"stdout",stdout):
                console,mraw,rraw=P.assemble_console(store,parts,manifest,receipt,NoClock())
            self.assertEqual(stdout.buffer.getvalue(),b"")
            decoded=packet_bodies(console)
            self.assertEqual(decoded["reference-return-MANIFEST"],mraw)
            self.assertEqual(decoded["reference-return-RECEIPT"],rraw)
            self.assertLessEqual(len(console),2097152)
            self.assertNotIn(b"OWNED_LEAF-INDEX ",console)
        with root_store() as (root,store):
            parts=P.LocalParts(store,NoClock())
            raw=hashlib.shake_256(b"only private finite storage bytes").digest(1700000)
            parts.logical("incompressible",raw,{"kind":"private-tiny"})
            stdout=Captured()
            with mock.patch.object(sys,"stdout",stdout),self.assertRaises(P.RecoveryFailure):
                P.assemble_console(store,parts,{}, {},NoClock())
            self.assertEqual(stdout.buffer.getvalue(),b"")
            self.assertTrue(any((root/"parts").iterdir()))
            self.assertFalse((root/"RECEIPT.json").exists())
        with root_store() as (root,store):
            original=store.write;calls=[]
            def failing(path,raw):
                calls.append(path)
                if len(calls)==2:raise OSError("private finite second write failure")
                return original(path,raw)
            with mock.patch.object(store,"write",side_effect=failing),self.assertRaises(OSError):
                P.LocalParts(store,NoClock()).logical("partial",b"a"*400000+b"b",{})
            self.assertEqual(len(list((root/"parts").iterdir())),1)
            self.assertFalse((root/"MANIFEST.json").exists())


def main():
    global P,REPOSITORY,SOURCE,TEMPLATE,ORIGINAL_PACKET_SOURCE
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",required=True,type=Path)
    args=parser.parse_args();REPOSITORY=args.repository.resolve(strict=True)
    if args.repository!=REPOSITORY:raise AssertionError("absolute canonical finite repository")
    SOURCE=exact_file(REPOSITORY,PINS["program"]).decode()
    TEMPLATE=json.loads(exact_file(REPOSITORY,PINS["template"]))
    ORIGINAL_PACKET_SOURCE=exact_file(REPOSITORY,PINS["packet_source"]).decode()
    if sys.implementation.name!="cpython" or sys.version_info[:2]!=(3,12) or not sys.flags.isolated\
       or not sys.flags.no_site or not sys.dont_write_bytecode or sys.flags.optimize:
        raise AssertionError("fixed isolated CPython3.12 finite context")
    spec=importlib.util.spec_from_file_location("nll_reference_return_private_finite",
                                              REPOSITORY/PINS["program"]["path"])
    P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    actual=tuple(unittest.defaultTestLoader.getTestCaseNames(TinyFixtures))
    if actual!=EXPECTED_METHODS:raise AssertionError("exact twelve finite methods")
    suite=unittest.TestSuite(TinyFixtures(name) for name in EXPECTED_METHODS)
    result=unittest.TextTestRunner(verbosity=2,stream=sys.stderr).run(suite)
    ok=(result.wasSuccessful() and result.testsRun==12 and not result.skipped
        and not result.expectedFailures and not result.unexpectedSuccesses)
    value=dict(schema="heptatorch.nll252.fixed-reference-artifact-return.finite.v1",
        status="PASS_TWELVE_PRIVATE_STORAGE_FIXTURES" if ok else "FAIL_TWELVE_PRIVATE_STORAGE_FIXTURES",
        tests_run=result.testsRun,expected_tests=12,methods=list(EXPECTED_METHODS),
        failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),
        expected_failures=len(result.expectedFailures),unexpected_successes=len(result.unexpectedSuccesses),
        source_pins=PINS,real_network_calls=0,real_archive_downloads=0,
        real_reference_or_native_execution=False,old_entry_calls=0,production_input_remains_unbound=True)
    print(json.dumps(value,sort_keys=True,allow_nan=False),flush=True)
    return 0 if ok else 1

if __name__=="__main__":
    raise SystemExit(main())
