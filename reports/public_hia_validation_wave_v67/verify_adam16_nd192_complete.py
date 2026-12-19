"""Root terminal/source/result joins for complete original Adam16 and ND192."""
import hashlib,json
from pathlib import Path
ROOT=Path("/run/heptatorch-root-workbench")
CHECKOUT=ROOT/"wave49-evidence/checkout"
ADAM=CHECKOUT/"tests/adam_addcdiv_order_common3700_public16_v1/evidence/complete-strict-pass-v1"
REC=ROOT/"adam16-complete-root-review"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def sdk(path):
    d=json.loads(path.read_bytes());need(not d.get("isError"),"successful original SDK")
    if d.get("structuredContent"):return d["structuredContent"]
    texts=[v["text"] for v in d["content"] if v["type"]=="text"]
    need(len(texts)==1,"one complete original SDK text");return json.loads(texts[0])
def terminal(prefix,job,digest,length):
    launch=sdk(ADAM/(prefix+"-launch.original-sdk.json"))
    request=json.loads((ADAM/(prefix+"-request.json")).read_bytes())
    authority=sdk(ADAM/(prefix+"-authority.original-sdk.json"))
    streams=sdk(ADAM/(prefix+"-streams.original-sdk.json"))
    need(launch["job"]["id"]==authority["job_id"]==streams["job_id"]==job,"same original job")
    need(launch["job"]["request_digest"]==digest,"original durable request digest")
    for k in ("args","executable","cwd","execution_mode","idempotency_key"):
        if k in request:need(launch["job"][k]==request[k],"entire original request "+k)
    need(launch["job"]["args"][-1]==(ADAM/(prefix+"-guard.py")).read_text(),"entire unmodified launch guard")
    need(authority["state"]=="succeeded" and authority["exit_code"]==0 and authority["output_complete"]
         and authority["output_durable"] and authority["terminal_publication_confirmed"]
         and not authority["cancelled"] and not authority["timed_out"],"actual complete authoritative zero")
    raw={}
    for name,size in [("stdout",length),("stderr",0)]:
        s=streams[name];b=bytes.fromhex(s["bytes_hex"])
        need(s["offset"]==0 and s["size"]==s["next_offset"]==len(b)==size and s["eof"]
             and s["text"].encode()==b,"whole exact original terminal stream")
        need(authority["log_bytes"][name]=={"seen":size,"stored":size} and
             authority["log_synced"][name] and not authority["log_truncated"][name]
             and authority["log_errors"][name] is None,"authoritative full stream publication")
        raw[name]=b
    records=[json.loads(line) for line in raw["stdout"].splitlines()]
    return {"job":job,"request_digest":digest,"exit_code":0,"stdout":pin(raw["stdout"]),
            "stderr":pin(raw["stderr"]),"last":records[-1],"complete_stdout_records":len(records)}
native=terminal("native","1a28c96b121-774e-756f","df8bddd4ebf8c53f48be35d80e9656507f8712836213dca3ed0581f0c14185c1",2451)
strict=terminal("strict","1a28ca20d30-774e-7602","2c07e3787292184befab0ae56bc67f21baeae5f2fa6e35858848dab50ff58a5e",335)
replay_raw=(REC/"root-replay.json").read_bytes();replay=json.loads(replay_raw)
need(replay_raw==(ADAM/"primary-replay-report.json").read_bytes(),"root independently replayed full report identical")
need(replay["counters"]==strict["last"]["counters"] and strict["last"]["difference_count"]==0
     and strict["last"]["cases"]==native["last"]["cases"]==16
     and strict["last"]["cycles"]==native["last"]["cycles"]==128,"entire exact result and terminal join")
need(native["last"]["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and
     native["last"]["snapshots"]==3104 and native["last"]["frames"]==12512 and
     native["last"]["error"] is None,"all actual native records passed")
for folder,sub in [("complete-strict-pass-v1","success-restored"),("complete-native-mode-failure-v1","failure-restored")]:
    a=(REC/sub/"primary-readback.json").read_bytes()
    b=(ADAM.parent/folder/"primary-readback.json").read_bytes()
    need(a==b,"whole independent root archive recovery identical including original modes")
ndraw=(ROOT/"nd7402-complete-original-root-recovery/readback-report.json").read_bytes()
nd=json.loads(ndraw)
need(nd["status"]=="PASS_COMPLETE_ORIGINAL_FILES_AND_PUBLIC192_JOIN" and nd["unique_original_files"]==380
     and nd["original_SDK_documents"]==65 and nd["original_SDK_bytes"]==10918178,"all ND original files and SDK recovered")
report={"schema":"heptatorch.root-full-original16-and192-review.v1",
        "status":"PASS_ORIGINAL_ADAM16_EXACT_REPLAY_AND_COMPLETE_ND192_ORIGINALS",
        "adam_native_terminal":native,"adam_strict_terminal":strict,
        "adam_independent_replay":pin(replay_raw),
        "adam_success_original_files":166,"adam_previous_failure_original_files":41,
        "adam_exact_counters":replay["counters"],"adam_difference_count":0,
        "nd_complete_original_readback":pin(ndraw),"nd_complete_original_files":380,
        "nd_cases":nd["cases"],"nd_cycles":nd["cycles"],"nd_snapshots":nd["snapshots"],
        "nd_frames":nd["frames"],"nd_compared_fields":nd["compared_fields"],
        "nd_root_reexecuted_mathematical_comparator":False,
        "root_new_native_or_Torch_execution":False,
        "original_reference_resampled":False,"old_failures_removed":False,
        "full_precision_hyperparameter_qualification":False,"true_F64_parameter_qualification":False,
        "original14_qualification":False,"original35_qualification":False,"full_PyTorch_rewrite_complete":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (REC/"root-whole-review.json").open("xb") as f:f.write(raw)
print(json.dumps({"status":report["status"],"report":pin(raw),"Adam_differences":0,"ND_original_files":380}))
