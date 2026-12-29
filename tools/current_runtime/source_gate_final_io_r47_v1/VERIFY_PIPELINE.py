"""Exact original writer, encoder and compressor controls for bounded final I/O."""
import ast
import hashlib
import json
import os
from pathlib import Path
import sys
import threading
import types

BASE = Path("/home/qian-qi/HeptaTorch-work")
SOURCE = BASE/"r47-source-owner-match-cache-39d4e389-v5/controls/SOURCE.py"
PROGRAM = BASE/"r47-source-proof-pipeline-39d4e389-v6-module.py"
OUT = BASE/"r47-source-proof-pipeline-39d4e389-v6-controls-test"
SOURCE_PIN = {"bytes":37024,"sha256":"7144eb134ab441799013b5ee617706cd3858ed015543659b79b5c6c220c21768"}
PROGRAM_PIN = {"bytes":5952,"sha256":"1dc642ee7b2ea1bd4db99294d49b395a5acc42f0a6ca9e730dfebe6f28952301"}

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def module(name, raw):
    m=types.ModuleType(name)
    m.__file__=str(SOURCE if name=="original_source" else PROGRAM)
    exec(compile(raw,m.__file__,"exec"),m.__dict__)
    return m

def check_error(call, expected, message=None):
    try:
        call()
    except expected as error:
        if message is not None:
            assert str(error)==message,(str(error),message)
        return {"type":type(error).__name__,"message":str(error)}
    raise AssertionError("expected failure missing")

def main():
    raw=SOURCE.read_bytes()
    program=PROGRAM.read_bytes()
    assert pin(raw)==SOURCE_PIN and pin(program)==PROGRAM_PIN
    source=module("original_source",raw)
    pipe=module("proof_pipeline",program)
    OUT.mkdir(exist_ok=False)
    calls={"fsync":0,"read":0,"compressed_roundtrips":0,"durable_readbacks":0}
    source_put=source.put
    source_read=source.read
    source_need=source.need
    original_fsync=os.fsync
    def tracked_fsync(fd):
        calls["fsync"]+=1
        return original_fsync(fd)
    def tracked_read(*args,**kwargs):
        calls["read"]+=1
        return source_read(*args,**kwargs)
    def tracked_need(value,message):
        if message=="complete compressed inverse":
            calls["compressed_roundtrips"]+=1
        if message=="complete durable output readback":
            calls["durable_readbacks"]+=1
        return source_need(value,message)
    source.os=types.SimpleNamespace(**{**os.__dict__,"fsync":tracked_fsync})
    source.read=tracked_read
    source.need=tracked_need
    cases=[
        ("empty.bin",b""),
        ("small.bin",b"\x00\xfforiginal\n"),
        ("objects.json",{"z":[None,True,False,1,-2,0.0,-0.0,1e100],
                          "a":"tab\tquote\" slash\\ \u4e2d\u6587 \ud800"}),
        ("rows.json",{"rows":[{"n":i,"value":"abc"*(i%37)} for i in range(6000)]}),
        ("large.bin",b"\xff\x00"*524289),
    ]
    baseline={}
    for name,value in cases:
        baseline[name]=source.put(OUT/"baseline"/name,value)
    packed_value={"dictionary":{"z":list(range(2000)),"a":["alpha","beta",None]},
                  "long":"0123456789abcdef"*32768}
    baseline["packed.zlib"]=source.packed(OUT/"baseline/packed.zlib",packed_value)
    before=dict(calls)
    owner=threading.get_ident()
    encoder_calls=[]
    original_encoder=source.enc
    def exact_encoder(value):
        encoder_calls.append(threading.get_ident())
        assert threading.get_ident()==owner
        return original_encoder(value)
    source.enc=exact_encoder
    writer=pipe.FinalProofWrites(source.__dict__,source.enc,maximum_pending_bytes=262144)
    with writer:
        actual={name:source.put(OUT/"actual"/name,value) for name,value in cases}
        actual["packed.zlib"]=source.packed(OUT/"actual/packed.zlib",packed_value)
        nested=[actual["empty.bin"],(actual["packed.zlib"],)]
    assert source.put is source_put
    actual=writer.resolve(actual)
    nested=writer.resolve(nested)
    info=writer.info()
    assert nested[0]==actual["empty.bin"] and nested[1][0]==actual["packed.zlib"]
    assert len(encoder_calls)==3 and set(encoder_calls)=={owner}
    assert info["distinct_outputs"]==6 and info["synchronous_oversized_writes"]>=2
    assert info["maximum_observed_pending_payload_bytes"]<=262144
    assert calls["fsync"]-before["fsync"]==6
    assert calls["durable_readbacks"]-before["durable_readbacks"]==6
    assert calls["compressed_roundtrips"]-before["compressed_roundtrips"]==1
    exact=[]
    for name,_ in cases:
        a=(OUT/"baseline"/name).read_bytes()
        b=(OUT/"actual"/name).read_bytes()
        assert a==b
        assert {k:v for k,v in baseline[name].items() if k!="path"}==pin(b)
        assert {k:v for k,v in actual[name].items() if k!="path"}==pin(b)
        exact.append({"name":name,**pin(b)})
    a=(OUT/"baseline/packed.zlib").read_bytes()
    b=(OUT/"actual/packed.zlib").read_bytes()
    assert a==b
    assert baseline["packed.zlib"]["decoded"]==actual["packed.zlib"]["decoded"]
    exact.append({"name":"packed.zlib",**pin(b)})
    negatives={}
    def body_failure():
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        try:
            with w:
                source.put(OUT/"body-failure/proof.bin",b"complete")
                raise ValueError("intentional main failure")
        finally:
            assert source.put is source_put and w.joined and w.restored
            assert (OUT/"body-failure/proof.bin").read_bytes()==b"complete"
    negatives["body_failure"]=check_error(body_failure,ValueError,"intentional main failure")
    def existing_failure():
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        try:
            with w:
                source.put(OUT/"baseline/empty.bin",b"anything")
        finally:
            assert source.put is source_put and w.joined and w.restored
    negatives["existing_output"]=check_error(existing_failure,FileExistsError)
    def readback_failure():
        def bad_read(path,*args,**kwargs):
            value=source_read(path,*args,**kwargs)
            return value+b"bad" if str(path).endswith("corrupt.bin") else value
        source.read=bad_read
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        try:
            with w:
                source.put(OUT/"readback/corrupt.bin",b"original")
        finally:
            source.read=tracked_read
            assert source.put is source_put and w.joined and w.restored
    negatives["complete_readback_failure"]=check_error(
        readback_failure,AssertionError,"complete durable output readback")
    def invalid_json():
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        try:
            with w:
                source.put(OUT/"nan.json",{"a":float("nan")})
        finally:
            assert source.put is source_put and w.joined and w.restored
    negatives["original_encoder_nan"]=check_error(invalid_json,ValueError)
    def duplicate():
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        try:
            with w:
                source.put(OUT/"duplicate/proof.bin",b"first")
                source.put(OUT/"duplicate/proof.bin",b"second")
        finally:
            assert source.put is source_put and w.joined and w.restored
    negatives["duplicate_output"]=check_error(duplicate,ValueError,"each proof output is independent")
    def cross_thread():
        from concurrent.futures import ThreadPoolExecutor
        w=pipe.FinalProofWrites(source.__dict__,source.enc)
        with w:
            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(source.put,OUT/"cross-thread.bin",b"data").result()
    negatives["encoder_scope"]=check_error(
        cross_thread,RuntimeError,"only the sequential SOURCE encoder may submit")
    assert source.put is source_put
    assert SOURCE.read_bytes()==raw and PROGRAM.read_bytes()==program
    report={
        "status":"PASS_EXACT_ORIGINAL_FINAL_PROOF_IO_CONTROLS",
        "source":SOURCE_PIN,"program":PROGRAM_PIN,
        "complete_byte_pairs":exact,"negative_controls":negatives,
        "all_original_writer_fsync_and_full_readback_calls_counted":True,
        "original_packed_compress_and_complete_decompress_check_counted":True,
        "encoder_calls_only_main_thread":len(encoder_calls),
        "pipeline":info,"full_SOURCE_admission":None,
    }
    result=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (OUT/"REPORT.json").open("xb") as stream:
        stream.write(result)
        stream.flush()
        os.fsync(stream.fileno())
    assert (OUT/"REPORT.json").read_bytes()==result
    print(json.dumps({"status":report["status"],"report":pin(result),
                      "byte_pairs":len(exact),"negative_controls":len(negatives)}))
if __name__=="__main__":
    main()
