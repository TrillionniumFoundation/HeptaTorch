"""Pure complete Half frame/numerical readback; no Torch or native execution."""
import hashlib
import itertools
import math
from pathlib import Path
import struct
import common as C
import half_acceptance

class Frames:
    def __init__(self,env,directory,expected):
        C.need(set(expected)=={"oracle-inputs","oracle-outputs","native-physical","native-logical"},"all four original frame streams")
        self.data={};self.rows={};self.used={}
        for name,digest in expected.items():
            raw=env["inputs"].bind(directory/(name+".frames.bin"),digest)
            rows={};at=0
            while at<len(raw):
                C.need(at+8<=len(raw),"full frame length")
                size=struct.unpack_from("<Q",raw,at)[0];end=at+8+size
                C.need(end<=len(raw),"whole frame extent")
                rows[at]=raw[at+8:end];at=end
            C.need(at==len(raw),"entire original stream EOF")
            self.data[name]=raw;self.rows[name]=rows;self.used[name]=set()
    def get(self,name,pin):
        C.need(set(pin)=={"offset","bytes","sha256"} and type(pin["offset"]) is int
               and type(pin["bytes"]) is int and pin["offset"] in self.rows[name],"exact original frame index")
        raw=self.rows[name][pin["offset"]]
        C.need(C.identity(raw)=={k:pin[k] for k in ("bytes","sha256")},"complete original frame bytes")
        self.used[name].add(pin["offset"]);return raw
    def finish(self):
        C.need(all(self.used[k]==set(self.rows[k]) for k in self.rows),"all original frames consumed with no extras")
        return {k:dict(frames=len(self.rows[k]),**C.identity(self.data[k])) for k in self.data}

def gather(raw,shape,strides,offset,width):
    C.need(len(shape)==len(strides) and all(type(n) is int and n>=0 for n in shape)
           and all(type(n) is int and n>=0 for n in strides),"original full nonnegative shape/strides")
    result=bytearray()
    for indexes in itertools.product(*(range(n) for n in shape)):
        at=(offset+sum(i*s for i,s in zip(indexes,strides)))*width
        C.need(0<=at<=len(raw)-width,"full logical element storage bounds")
        result.extend(raw[at:at+width])
    return bytes(result)

def transport(env,directory,row,image_sha,wire):
    raw=env["inputs"].bind(directory/"transport.json",row["receipt_sha256"]);t=C.decode(raw)
    C.need(set(t)=={"pid","frames","executable_sha256","rows","exit_code","responses_before_stdin_eof"}
           and t["frames"]==row["frames"]==len(t["rows"])
           and type(t["pid"]) is int and t["pid"]>0
           and t["executable_sha256"]==image_sha and t["exit_code"]==0
           and t["responses_before_stdin_eof"] is True,"whole original transport/PID/image/EOF receipt")
    requests=env["inputs"].bind(directory/"requests.frames.bin")
    responses=env["inputs"].bind(directory/"responses.frames.bin")
    q=r=0
    statuses={}
    for index,event in enumerate(t["rows"],1):
        C.need(event["frame"]==index and event["pid"]==t["pid"] and event["stdin_open"] is True,"every original live-response event")
        C.need(q+16<=len(requests) and r+16<=len(responses),"complete paired owner-frame headers")
        qm,qn=struct.unpack_from("<8sQ",requests,q);rm,rn=struct.unpack_from("<8sQ",responses,r)
        C.need(qm==b"HTOWNR01" and rm==b"HTOWNS01" and 32<=qn<=1<<20 and 32<=rn<=1<<20,
               "original protocol magic and one MiB limits")
        q+=16;r+=16
        C.need(q+qn<=len(requests) and r+rn<=len(responses) and event["response_bytes"]==rn,"complete paired body extents")
        request=requests[q:q+qn];response=responses[r:r+rn];q+=qn;r+=rn
        magic,count,total,reserved=struct.unpack_from("<8s3Q",request)
        C.need(magic==b"HTORCH03" and reserved==0 and total==qn and 32+64*count<=qn,"complete original request body")
        status,records=wire.parse(response);statuses[str(status)]=statuses.get(str(status),0)+1
        if status==0:
            C.need(len(records)==count and [x["opcode"] for x in records]==
                   [struct.unpack_from("<Q",request,32+64*i)[0] for i in range(count)],"all paired command opcodes")
    C.need(q==len(requests) and r==len(responses),"no unconsumed complete request/response bytes")
    terminal=row["terminal"]
    C.need(terminal["valid_descriptors"]==0 and all(terminal["live_objects"][k]==0 for k in (0,2,3,6)),
           "original final all-handle/Owner cleanup assertion record")
    return dict(name=row["name"],frames=t["frames"],statuses=statuses,
                requests=C.identity(requests),responses=C.identity(responses),receipt=C.identity(raw))

def read(env,family,directory,bound,side,predecessor):
    directory=Path(directory);raw=env["inputs"].bind(directory/"result.json");result=C.decode(raw)
    half_acceptance.CHECKS[family](result)
    C.need(result["minimal"] is False and result["current_image_objects"]==64
           and result["source_sha256"]==C.SOURCE["sha256"]
           and result["native_sha256"]==bound["images"][side]["identity"]["sha256"]
           and C.canonical(result["source_admission"]["complete_same_image_admission"])==C.canonical(bound)
           and result["historical_predecessor_source_sha256"]==C.PREDECESSOR861
           and result["historical_predecessor_native_sha256"]==predecessor["native_sha256"]
           and result["original72_refusal_image_role"]==result["original_f64_refusal_image_role"]=="historical_predecessor"
           and result["current_f32_fallback_image_role"]=="current3908"
           and result["current_f64_positive_qualification_in_this_report"] is False,
           "separate actual current Half/F32 and historical72/F64 refusal sources")
    original=env["producer"]/("tools/current_runtime/half_"+family)
    fixtures=C.module(env,original/"cases.py","half_complete_saved_fixtures_"+family)
    mathref=C.module(env,original/"reference.py","half_complete_saved_decimal_"+family)
    wire=C.module(env,env["producer"]/"tests/integer_tensor_review/wire/protocol.py","half_complete_saved_wire")
    C.need(result["operations"]==list(fixtures.OPERATIONS)
           and C.canonical(result["mathematical_self_checks"])==C.canonical(mathref.self_check()),
           "entire original operation set and Decimal controls")
    streams=Frames(env,directory,result["streams"]);expected=[]
    for dtype in (5,6):
        expected.extend((dtype,g) for g in fixtures.geometries(dtype,False))
    C.need(len(expected)==len(result["cases"])==len(result["inputs"])==fixtures.case_count(),
           "no filtering of any original complete family case")
    visits={(code,name):bytearray(65536) for code in (5,6) for name in
            ("all-encodings-vector","all-encodings-scalar","all-encodings-31-element-tails")}
    elements=mathcount=mathdiff=0
    for (dtype,geometry),item,input_row in zip(expected,result["cases"],result["inputs"]):
        C.need(C.canonical(item["geometry"])==C.canonical(geometry)==C.canonical(input_row["geometry"])
               and item["dtype"]==input_row["dtype"]==dtype and item["operation"] in fixtures.OPERATIONS
               and item["name"]==fixtures.OPERATIONS[item["operation"]]
               and item["input_frame"]==input_row["frame"],"entire ordered original geometry/input association")
        words=fixtures.input_words(geometry,dtype);wanted=struct.pack("<%dH"%len(words),*words)
        observed=streams.get("oracle-inputs",item["input_frame"])
        C.need(observed==wanted,"every original literal word in each entire input")
        logical=gather(observed,geometry["shape"],geometry["strides"],geometry["offset"],2)
        oracle=streams.get("oracle-outputs",item["torch_physical"])
        native=streams.get("native-physical",item["native_physical"])
        native_logical=streams.get("native-logical",item["native_logical"])
        oracle_logical=gather(oracle,geometry["shape"],item["output_strides"],0,2)
        C.need(native==oracle and native_logical==oracle_logical
               and item["status"]=="PASS" and item["differences"]=={}
               and item["elements"]==math.prod(geometry["shape"])==len(oracle_logical)//2,
               "complete exact Half logical and physical words, including signed zero and NaN payload")
        C.need(all(item[k] is True for k in ("fresh_output","input_survives_root_release",
               "output_survives_all_inputs","transaction_rollback")),"all original live Owner/lifecycle assertion outcomes")
        checked,differences=mathref.check_output(logical,oracle_logical,dtype)
        C.need(checked==item["mathematical_reference_checked"]
               and C.canonical(differences)==C.canonical(item["torch_mathematical_differences"]),
               "independent original Decimal diagnostics unchanged; no comparator relaxation")
        elements+=item["elements"];mathcount+=checked;mathdiff+=len(differences)
        key=(dtype,geometry["name"])
        if key in visits:
            data=logical[:131072] if geometry.get("all_words_tail_rows") else logical
            for word in struct.unpack("<%dH"%(len(data)//2),data):
                C.need(visits[key][word]==0,"every encoding appears once within its fixed path")
                visits[key][word]=1
    census=[dict(dtype=code,path=name,unique_encodings=65536,each_encoding_once=True,
                 actual_input_census_sha256=hashlib.sha256(bytes([1])*65536).hexdigest()) for code,name in visits]
    C.need(all(v==bytes([1])*65536 for v in visits.values())
           and census==result["actual_input_encoding_census"]
           and (elements,mathcount,mathdiff)==(result["elements"],result["mathematical_reference_checked"],
                                             result["torch_mathematical_difference_count"]),
           "all six full65536 censuses and all entire original observations recomputed")
    legacy=[(code,g) for code in (5,6) for g in fixtures.legacy_geometries(code)]
    C.need(len(legacy)==len(result["legacy_cases"])==72,"entire historical72 remains separate")
    for (code,g),row in zip(legacy,result["legacy_cases"]):
        C.need(row["dtype"]==code and C.canonical(row["geometry"])==C.canonical(g)
               and row["accepted"] is False and row["native_status"]==7
               and fixtures.original_supported(g) is False,"unchanged historical scope rejection")
        words=fixtures.input_words(g,code);data=struct.pack("<%dH"%len(words),*words)
        C.need(streams.get("oracle-inputs",row["input"])==data,"whole original predecessor input")
        streams.get("oracle-outputs",row["expected_output"])
    for row in result["mutation_controls"]:
        for key in ("input","mutated_input"):streams.get("oracle-inputs",row[key])
        for key in ("old_output","new_output"):streams.get("oracle-outputs",row[key])
        C.need(all(row[k] is True for k in ("shared_version_incremented","new_output_reads_changed_view",
               "old_output_unchanged","mutation_prefix_rollback")),"all original mutation conditions")
    for row in result["resource_controls"]:
        streams.get("oracle-inputs",row["input"]);streams.get("oracle-outputs",row["output"])
        C.need(row["native_status"]==3 and row["owner_unchanged"] is True
               and row["identical_request_recovered"] is True and 0<=row["failed_attempt"]<128,
               "actual original bounded allocation failure and identical-request recovery")
    for row in result["budget_controls"]:
        C.need(row["status"]==3 and row["elements"]==262145 and row["shared_dimension_limit"]==262144
               and row["owner_unchanged"] is True and row["mutation_prefix_rollback"] is True,"all original descriptor bounds")
    f32,f64=result["non_half_fallbacks"]
    C.need(f32["dtype"]==0 and f32["retained_success"] is True and f64["dtype"]==4
           and f64["retained_refusal_status"]==7 and f64["owner_unchanged"] is True
           and f64["image_role"]=="historical_predecessor"
           and f64["image_sha256"]==predecessor["native_sha256"],"F32 current success versus distinct historical F64 refusal")
    streams.get("oracle-inputs",f32["input"]);streams.get("oracle-outputs",f32["output"])
    C.need([x["name"] for x in result["transports"]]==["legacy-5","legacy-6","native-5",
        "resource-5-"+str(result["operations"][0]),"native-6","resource-6-"+str(result["operations"][0]),
        "non-half-fallbacks","legacy-f64-fallback"],"all original sessions and the separately identified F64 predecessor")
    transports=[transport(env,directory/r["name"],r,
        predecessor["native_sha256"] if r["name"].startswith("legacy-") else result["native_sha256"],wire)
        for r in result["transports"]]
    return dict(schema="heptatorch.main3908.complete-half-saved-readback.v1",status="PASS",
        family=family,side=side,original_report=C.identity(raw),source=C.SOURCE,current_image=bound["images"][side],
        cases=len(expected),elements=elements,complete_encoding_census=census,streams=streams.finish(),transports=transports,
        historical_refusals=72,historical_F64_refusal=1,current_F64_qualified_here=False,
        original_live_Owner_assertions_preserved=True,
        every_live_Owner_snapshot_independently_replayed=False,
        reason_for_Owner_replay_limit="The unchanged original Half producer stores terminal Owner counts and frames, not each complete intermediate Owner body.",
        native_executed=False,Torch_executed=False,original_AD597_qualified=False)
