"""Restore complete public-entry records and independently replay their observations."""
import argparse,base64,hashlib,importlib.util,io,json,stat,sys,tarfile,time,zlib
from pathlib import Path

def sha(data):
    return hashlib.sha256(data).hexdigest()

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def sdk(path):
    raw=json.loads(path.read_bytes())
    assert not raw.get("isError")
    if raw.get("structuredContent") is not None:
        return raw["structuredContent"]
    texts=[item["text"] for item in raw["content"] if item["type"]=="text"]
    assert len(texts)==1
    return json.loads(texts[0])

def single_gzip(data):
    decoder=zlib.decompressobj(31)
    raw=decoder.decompress(data)+decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    return raw

def run(package,output):
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    output.mkdir(parents=True,exist_ok=False)
    at=time.monotonic()
    spec=importlib.util.spec_from_file_location("selection_public_record_verifier",package/"verify_results.py")
    verifier=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=verifier
    spec.loader.exec_module(verifier)
    reader=verifier.Reader()
    reader.read(Path(__file__).resolve())
    reader.read(package/"verify_results.py")
    manifest=reader.json(package/"records/manifest.json")
    assert manifest["schema"]=="heptatorch.functional-selection.record-transport.v1"
    assert manifest["files"]==1067 and manifest["logical_bytes"]==4362369
    def decoded(row):
        name=Path(row["file"])
        assert len(name.parts)==1 and name.name==row["file"]
        encoded=reader.read(package/"records"/name,{key:row[key] for key in ("bytes","sha256")})
        assert encoded.endswith(b"\n")
        raw=base64.b64decode(encoded[:-1],validate=True)
        assert base64.b64encode(raw)+b"\n"==encoded
        assert len(raw)==row["decoded_bytes"] and sha(raw)==row["decoded_sha256"]
        return raw
    index_bytes=single_gzip(decoded(manifest["index_transport"]))
    assert len(index_bytes)==manifest["index"]["bytes"] and sha(index_bytes)==manifest["index"]["sha256"]
    index=json.loads(index_bytes)
    assert index["schema"]=="heptatorch.functional-selection.complete-entry-records.v1"
    assert index["file_count"]==manifest["files"] and index["logical_bytes"]==manifest["logical_bytes"]
    assert index["all_original_inputs_physically_unchanged"] and not index["native_reexecuted"]
    pieces=[];offset=0
    for row in manifest["parts"]:
        assert row["offset"]==offset
        raw=decoded(row);pieces.append(raw);offset+=len(raw)
    archive=b"".join(pieces)
    assert len(archive)==manifest["archive"]["bytes"] and sha(archive)==manifest["archive"]["sha256"]
    assert index["archive"]==manifest["archive"]
    tar_bytes=single_gzip(archive)
    rows={row["path"]:row for row in index["files"]}
    assert len(rows)==len(index["files"])==1067 and sum(row["bytes"] for row in rows.values())==4362369
    restored=output/"restored";restored.mkdir();seen=set()
    with tarfile.open(fileobj=io.BytesIO(tar_bytes),mode="r:") as tar:
        for member in tar:
            path=Path(member.name)
            assert member.isfile() and not path.is_absolute() and ".." not in path.parts
            assert member.name in rows and member.name not in seen
            row=rows[member.name]
            assert member.size==row["bytes"] and stat.S_IMODE(member.mode)==row["mode"]
            with tar.extractfile(member) as stream:
                data=stream.read()
            assert len(data)==row["bytes"] and sha(data)==row["sha256"]
            target=restored/path;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as stream:
                stream.write(data)
            target.chmod(row["mode"]);seen.add(member.name)
    assert seen==set(rows)
    restored_before={str(restored/name):verifier.physical(restored/name) for name in rows}
    evidence=package/"evidence"
    for path in sorted(evidence.glob("*")):
        assert path.is_file()
        reader.read(path)
    executions=[]
    for prefix,job in [("public-entry",manifest["original_native_job_id"]),("public-entry-archive",manifest["original_archive_job_id"])]:
        request=reader.json(evidence/(prefix+"-request.json"))
        start=sdk(evidence/(prefix+"-start.raw-sdk.json"))
        status=sdk(evidence/(prefix+"-status.raw-sdk.json"))
        streams=sdk(evidence/(prefix+"-streams.raw-sdk.json"))
        assert start["job"]["id"]==status["job_id"]==streams["job_id"]==job
        assert start["job"]["args"]==request["args"] and start["job"]["executable"]==request["executable"]
        assert start["job"]["idempotency_key"]==request["idempotency_key"]
        assert status["state"]=="succeeded" and status["exit_code"]==0 and status["output_complete"] and status["output_durable"]
        assert not status["timed_out"] and status["log_errors"]=={"stdout":None,"stderr":None}
        for channel in ("stdout","stderr"):
            stream=streams[channel];data=bytes.fromhex(stream["bytes_hex"])
            assert stream["offset"]==0 and stream["eof"] and stream["next_offset"]==stream["size"]==len(data)
            assert data.decode()==stream["text"]
            assert status["log_bytes"][channel]["seen"]==status["log_bytes"][channel]["stored"]==len(data)
            assert status["log_synced"][channel] and not status["log_truncated"][channel]
        assert streams["stderr"]["size"]==0
        observed=json.loads(streams["stdout"]["text"])
        if prefix=="public-entry":
            assert observed["terminal"]["exit_code"]==0 and observed["stderr"]==""
            assert observed["terminal"]==json.loads((restored/"terminal.json").read_bytes())
            assert observed["stdout"].encode()==(restored/"stdout.bin").read_bytes()
            payload=json.loads(request["stdin"])
            assert payload==json.loads((restored/"request.json").read_bytes())
            assert payload["controller_source"]==request["args"][-1]==(restored/"controller.py").read_text()
        else:
            assert observed["status"]=="PASS_COMPLETE_PUBLIC_ENTRY_RECORD_SEAL"
            assert observed["archive"]==manifest["archive"] and observed["index"]==manifest["index"]
            assert observed["file_count"]==1067 and observed["logical_bytes"]==4362369
        executions.append({"job_id":job,"exit_code":0,"stdout_bytes":streams["stdout"]["size"],"stderr_bytes":0,"both_eof":True})
    repository=package.parents[1]
    source_request=json.loads((restored/"request.json").read_bytes())
    assert len(source_request["files"])==21
    for row in source_request["files"]:
        relative=Path(row["path"])
        assert not relative.is_absolute() and ".." not in relative.parts
        data=reader.read(repository/relative,{key:row[key] for key in ("bytes","sha256")})
        assert data==(restored/"repository"/relative).read_bytes()
    actual=restored/"execution-v1"
    assert (actual/"inputs-before.json").read_bytes()==(actual/"inputs-after.json").read_bytes()
    terminal=json.loads((actual/"terminal.json").read_bytes())
    assert terminal["exit_code"]==0 and not terminal["timed_out"] and terminal["all_inputs_physically_unchanged"]
    for channel in ("stdout","stderr"):
        data=(actual/(channel+".bin")).read_bytes()
        assert len(data)==terminal[channel]["bytes"] and sha(data)==terminal[channel]["sha256"]
    assert terminal["stderr"]["bytes"]==0
    comparison=verifier.verify(package,actual/"native",repository/"bindings/python/heptatorch",output/"verification")
    assert comparison["comparisons"]==3460 and comparison["tensor_observations"]==486
    for path,physical in restored_before.items():
        assert verifier.physical(Path(path))==physical
    reader.finish()
    report=dict(schema="heptatorch.functional-selection.record-reader.v1",
                status="PASS_COMPLETE_PUBLIC_ENTRY_RESTORE_AND_EXACT_COMPARISON",
                original_files=1067,original_bytes=4362369,source_files=21,
                single_gzip_crc_and_eof=True,complete_archive_sha256=sha(archive),
                original_execution_records=executions,
                native_sessions=143,raw_frames=3875,cases=114,controls=29,
                exact_exception_types=True,tensor_observations=486,comparisons=3460,
                all_public_inputs_physically_unchanged=True,all_restored_inputs_physically_unchanged=True,
                restored_copies_are_new_physical_objects=True,
                native_reexecuted=False,torch_reexecuted=False,
                source33_qualified=False,original35_qualified=False,default_promoted=False,full_rewrite_complete=False,
                elapsed_seconds=time.monotonic()-at)
    (output/"report.json").write_bytes(encode(report))
    (output/"checked-public-inputs.json").write_bytes(encode(reader.inputs))
    return report

if __name__=="__main__":
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(run(Path(__file__).resolve().parent,args.output),sort_keys=True))

