"""New finite index API observations; all original input/wire helpers remain unchanged."""
from ITEM_COMMON import *
import operator,warnings
INDEX_ERROR="only integer tensors of a single element can be converted to an index"
FORMATS={"int64":"q","bool":"?","float32":"f","float64":"d","complex64":"ff","complex128":"dd"}
WIDTHS={"int64":8,"bool":1,"float32":4,"float64":8,"complex64":8,"complex128":16}
def raw_case(c):
    if "bytes_hex" in c:raw=bytes.fromhex(c["bytes_hex"])
    else:
        values=[int(x) for x in c["values"]] if c["dtype"]=="int64" else c["values"]
        raw=struct.pack("<"+FORMATS[c["dtype"]]*len(values),*values)
    require(len(raw)==math.prod(c["shape"])*WIDTHS[c["dtype"]],"complete literal input")
    return raw
def invoke(x,operation):
    if operation=="index":return operator.index(x)
    if operation=="direct":return x.__index__()
    if operation=="list":return [10,20,30][x]
    if operation=="range":return list(range(x))
    if operation=="repeat":return [4]*x
    if operation=="slice":return [0,1,2,3,4][:x]
    raise ValueError("unknown fixed operation")
def value_record(value):
    if type(value) is int:return {"type":"int","decimal":str(value)}
    if type(value) is list and all(type(x) is int for x in value):
        return {"type":"list[int]","decimal":[str(x) for x in value]}
    raise AssertionError("unexpected Python index result type")
def observation(x,c):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            v=invoke(x,c["operation"])
            result={"status":"RETURN","result":value_record(v)}
        except Exception as e:
            result={"status":"EXCEPTION","exception":{"type":type(e).__module__+"."+type(e).__qualname__,"text":str(e)}}
    result["warnings"]=[{"category":w.category.__module__+"."+w.category.__qualname__,"text":str(w.message)} for w in caught]
    return result
def cases_from(e):
    obj=json.loads(read(e));cases=obj["cases"]
    require(len(cases)==101 and len({x["id"] for x in cases})==101,"all 101 independent cases")
    require(cases[:70]==obj["original70_retained"],"frozen first 70 case definitions")
    require(set(c["dtype"] for c in cases)==set(FORMATS),"all six exposed client dtypes")
    for c in cases:
        require(len(c["shape"])<=4 and all(type(x) is int and x>=0 for x in c["shape"]),"finite low rank shapes")
        require(c["operation"] in ("index","direct","list","range","repeat","slice"),"fixed Python consumer")
        raw_case(c)
    return obj,cases
def accepted(c):
    return c["dtype"] in ("int64","bool") and math.prod(c["shape"])==1
def same_observation(a,b):
    return a==b
def check_bound_context(q):
    S=json.loads(read(q["source"]));E=json.loads(read(q["source_completion"]))
    require(S["status"]=="PASS_SOURCE_ONLY" and S["functions"]==4415 and S["external_calls_after"]==24227,
            "actual current SOURCE identity/count")
    require(E["source"]==q["source"] and E["source_authority"]==S["source_authority"],"actual completed SOURCE")
    original=E["authority"];require(set(original["six"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"actual six")
    six={n:read(p) for n,p in original["six"].items()}
    r=json.loads(six["request.json"]);x=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
    require(all(z["job_id"]==original["job_id"] and z["launch_nonce"]==original["nonce"] for z in (r,x,w)),"actual source job")
    require(x["exit_code"]==0 and not x["cancelled"] and not x["timed_out"] and x["output_complete"] and x["output_durable"] and w["exit_sha256"]==pin(six["exit.json"])["sha256"],"real source success")
    require(six["stderr.log"]==b"" and json.loads(six["stdout.log"].splitlines()[-1])==E["terminal_record"],"complete source stream")
    for stream in ("stdout","stderr"):
        require(x["log_bytes"][stream]["seen"]==x["log_bytes"][stream]["stored"]==len(six[stream+".log"]) and not x["log_truncated"][stream] and x["log_errors"][stream] is None and x["log_synced"][stream],"complete durable source log")
    cold=json.loads(read(q["cold_handoff"]))
    require(cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_EXACT_REPRODUCTION" and cold["native"]==q["native"],"actual same 5a image")
    read(q["native"])
    manifest=json.loads(read(q["client_manifest"]))
    require(manifest["parent_commit"]=="a6de05a15ab929fc293efd57030eef4a8c4454ac"
            and manifest["only_changed_client"]=="heptatorch/_tensor.py"
            and manifest["other13_exact"] is True,"canonical complete client contract")
    require(len(manifest["before"])==len(manifest["after"])==14 and manifest["client_is_explicit_canonical_main_overlay_not_SOURCE_client"] is True,"explicit canonical overlay, not original admitted client")
    for side in ("before","after"):
        for p in manifest[side].values():read(p)
    return S,E,cold,manifest
