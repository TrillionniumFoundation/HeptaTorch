"""Actual byte and failure controls for final SOURCE I/O scheduling."""
import ast, hashlib, json, os, threading, types
from pathlib import Path
BASE=Path("/home/qian-qi/HeptaTorch-work")
OLD=BASE/"r47-source-proof-pipeline-39d4e389-v6/controls"
NEW=BASE/"r47-source-final-readback-39d4e389-v7/controls"
OUT=BASE/"r47-source-final-readback-39d4e389-v7-io-controls"
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def module(name,path):
    m=types.ModuleType(name);m.__file__=str(path)
    raw=path.read_bytes();exec(compile(raw,m.__file__,"exec"),m.__dict__)
    return m,raw
def fail(call,kind):
    try:call()
    except kind as error:return {"type":type(error).__name__,"message":str(error)}
    raise AssertionError("required failure missing")
def main():
    old,old_raw=module("old_source",OLD/"SOURCE.py")
    new,new_raw=module("new_source",NEW/"SOURCE.py")
    manifest=json.loads((NEW/"CONTROL_MANIFEST.json").read_bytes())
    assert pin(new_raw)==manifest["files"]["SOURCE.py"]
    assert pin(old_raw)=={"bytes":38127,"sha256":"7df052866efa23a8328992f4c3f3e422d8d510969d0e18ea17523c84c8cd191a"}
    OUT.mkdir(exist_ok=False)
    values=[{"index":i,"nested":[None,True,False,-0.0,1e100],
             "text":"abcdef\u4e2d\u6587"*(i+1)} for i in range(7)]
    baseline=[old.put(OUT/"baseline"/(str(i)+".json"),value) for i,value in enumerate(values)]
    actual=[]
    cursor=0
    for size in (2,3,2):
        calls=[lambda i=i:new.put(OUT/"actual"/(str(i)+".json"),values[i])
               for i in range(cursor,cursor+size)]
        actual.extend(new.parallel_record_calls(*calls));cursor+=size
    pairs=[]
    for i,(a,b) in enumerate(zip(baseline,actual)):
        left=Path(a["path"]).read_bytes();right=Path(b["path"]).read_bytes()
        assert left==right
        assert {k:v for k,v in a.items() if k!="path"}==pin(left)
        assert {k:v for k,v in b.items() if k!="path"}==pin(left)
        pairs.append({"name":str(i)+".json",**pin(left)})
    rows=[]
    for i in range(32):
        raw=bytes([i])*((i+1)*1021)
        path=OUT/"readback"/(str(i)+".bin")
        new.put(path,raw);rows.append((path,raw))
    lock=threading.Lock();visited=[]
    def readback(item):
        path,raw=item
        new.need(new.read(path,new.pin(raw))==raw,"synthetic complete readback equality")
        with lock:visited.append(str(path))
    for item in rows:readback(item)
    assert sorted(visited)==sorted(str(p) for p,_ in rows)
    visited.clear()
    new.parallel_final_readback(readback,rows)
    assert sorted(visited)==sorted(str(p) for p,_ in rows) and len(visited)==32
    bad=list(rows);bad[17]=(bad[17][0],bad[17][1]+b"changed")
    sequential=fail(lambda:[readback(item) for item in bad],AssertionError)
    parallel=fail(lambda:new.parallel_final_readback(readback,bad),AssertionError)
    assert sequential==parallel
    negatives={"changed_complete_input":parallel}
    negatives["nonempty_return"]=fail(
        lambda:new.parallel_final_readback(lambda item:b"retained",[1]),AssertionError)
    assert negatives["nonempty_return"]["message"]=="final readback tasks retain no complete byte buffers"
    negatives["invalid_group_count"]=fail(lambda:new.parallel_record_calls(lambda:None),AssertionError)
    negatives["existing_output"]=fail(lambda:new.parallel_record_calls(
        lambda:new.put(OUT/"baseline/0.json",b"existing"),
        lambda:new.put(OUT/"negative/new.json",b"new")),FileExistsError)
    assert all(not t.name.startswith("ThreadPoolExecutor") for t in threading.enumerate())
    assert (OLD/"SOURCE.py").read_bytes()==old_raw and (NEW/"SOURCE.py").read_bytes()==new_raw
    report={"schema":"r47.source-final-readback.io-controls.v1",
            "status":"PASS_EXACT_METADATA_BYTES_AND_COMPLETE_READBACK_CONTROLS",
            "original_SOURCE":pin(old_raw),"scheduled_SOURCE":pin(new_raw),
            "complete_metadata_pairs":pairs,"original_metadata_groups":[2,3,2],
            "complete_readback_rows":32,"all_rows_verified_once":True,
            "negative_controls":negatives,"all_worker_threads_joined":True,
            "full_SOURCE_admission":None}
    raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with (OUT/"REPORT.json").open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    assert (OUT/"REPORT.json").read_bytes()==raw
    print(json.dumps({"status":report["status"],"report":pin(raw),
                      "metadata_pairs":7,"readback_rows":32,"negative_controls":len(negatives)}))
if __name__=="__main__":main()
