"""Explicit synthetic source-domain controls; no HIA or Torch process."""
import ast, copy, hashlib, importlib.util, json, os, struct, time
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("fixed_entry_classifier",ROOT/"full35_entry_classifier.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
started=time.monotonic()
def need(v,label):
    if not v:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def packet(count=0,payload=b"",reserved=0,magic=b"HTORCH03"):
    commands=bytes(64*count)
    return magic+struct.pack("<3Q",count,32+len(commands)+len(payload),reserved)+commands+payload
def word(raw,offset,value):
    result=bytearray(raw);struct.pack_into("<Q",result,offset,value);return bytes(result)
def initialized_owner(family=0):
    slots=64;pool=131072;raw=bytearray(139264+144+552*slots+pool)
    for at,value in [(8,1),(64,int.from_bytes(b"HTSINT02","little")),(4088,family),
        (139264,int.from_bytes(b"HTOSIN02","little")),(139272,2),(139280,slots),
        (139288,pool),(139296,1),(139312,1),(139264+128+512*slots,0),
        (139264+136+512*slots,pool)]:
        struct.pack_into("<Q",raw,at,value)
    return bytes(raw)
rows=[];invalid=[]
def accept(label,body,owner=b"",capacity=None,expected=True,session=False):
    before=(sha(body),sha(owner))
    result=(m.classify_session_body(body,capacity) if session else m.classify(body,owner,capacity))
    need(type(result["reached_entry"]) is bool and result["reached_entry"] is expected,label)
    need(result["minimum_entry_calls"]==(1 if expected else 0),label+" minimum")
    need(result["actual_entry_inferred_without_hardware"] is False and
         result["actual_owner_bytes_supplied"] is (not session),label+" scope")
    need(before==(sha(body),sha(owner)),label+" actual bytes unchanged")
    rows.append(dict(label=label,expected=expected,result=result))
    return result
def refuse(label,callback):
    try:callback()
    except (ValueError,TypeError,OverflowError) as error:
        invalid.append(dict(label=label,error=type(error).__name__,message=str(error)));return
    raise ValueError("negative control accepted: "+label)
good=packet();one=packet(1);owner=initialized_owner()
accept("empty-owner-valid-empty-envelope",good)
accept("ordinary-valid-command-envelope",one)
accept("valid-envelope-unknown-opcode",word(one,32,(1<<64)-1))
accept("valid-envelope-truncated-payload",packet(1,b"x"))
accept("valid-envelope-overlapping-payload-offset",word(one,32+16,33))
accept("valid-envelope-extra-payload-kept",packet(0,b"x"*65))
accept("frame-body-exact-one-MiB",packet(0,bytes((1<<20)-32)))
for label,body in [
    ("empty",b""),("short31",bytes(31)),("wrong-magic",b"X"+good[1:]),
    ("trailing-stale-length",good+b"x"),("truncated-stale-length",good[:-1]),
    ("nonzero-reserved",word(good,24,1)),("too-many-commands",word(one,8,2)),
    ("U64-command-count",word(one,8,(1<<64)-1)),("body-over-one-MiB",packet(0,bytes((1<<20)-31)))]:
    accept("invalid-envelope-"+label,body,expected=False)
    accept("body-only-invalid-envelope-"+label,body,expected=False,session=True)
for cap in (0,1,31):accept("actual-ABI-short-capacity-"+str(cap),one,capacity=cap,expected=False)
for cap in (32,63,64,(1<<20),(1<<64)-1):accept("actual-ABI-capacity-"+str(cap),one,capacity=cap)
for family in (0,217,220):accept("complete-synthetic-owner-family-"+str(family),one,initialized_owner(family))
accept("nonempty-generator-owner",one,b"HTCGST01",expected=False)
accept("empty-owner-generator-packet",b"HTCGEN01"+bytes(56),expected=False)
accept("short-invalid-owner",one,b"x",expected=False)
accept("invalid-owner-correct-size-wrong-tag",one,bytes(len(owner)),expected=False)
accept("invalid-tensor-header-family",one,initialized_owner(218),expected=False)
accept("invalid-tensor-header-backing-version",one,word(owner,139272,3),expected=False)
accept("invalid-tensor-header-uncleared-hint",one,word(owner,48,64),expected=False)
accept("invalid-tensor-header-page-token",one,word(owner,6144,1),expected=False)
accept("valid-tensor-owner",one,owner)
accept("body-only-valid-envelope-has-no-fake-state",one,session=True)
accept("body-only-valid-envelope-bad-payload-still-required",word(one,48,(1<<64)-1),session=True)
accept("body-only-short-output-is-source-excluded",one,capacity=31,expected=False,session=True)
for label,call in [
    ("boolean-capacity",lambda:m.classify(one,b"",True)),
    ("negative-capacity",lambda:m.classify(one,b"",-1)),
    ("overflow-capacity",lambda:m.classify(one,b"",1<<64)),
    ("float-capacity",lambda:m.classify(one,b"",32.0)),
    ("string-capacity",lambda:m.classify(one,b"","32")),
    ("bytearray-request",lambda:m.classify(bytearray(one),b"")),
    ("bytearray-owner",lambda:m.classify(one,bytearray())),
    ("missing-owner",lambda:m.classify(one,None)),
    ("body-only-bytearray",lambda:m.classify_session_body(bytearray(one))),
]:
    refuse(label,call)

# Complete HIA semantic mutations bypass the outer basis pin only in controls.
def changed(name,before,after):
    raw=m._BODIES[name]
    need(raw.count(before)==1 and after not in raw,"one explicit semantic mutation")
    parsed=dict(m._PARSED);parsed[name]=m._parse(raw.replace(before,after))
    return parsed
def model(parsed,body,owner=b"",capacity=1<<20):
    vm=m.VM(parsed)
    try:vm.evaluate("step",(m.View(body),m.View(size=capacity,role="output"),
                            m.View(owner,role="actual-owner"),m.View(b"")))
    except m.Reached:return True
    except m.NoEntry:return False
    return False
def expect_model(parsed,body,owner,expected,capacity=1<<20):
    need(model(parsed,body,owner,capacity) is expected,"original source classification changes")
refuse("changed-frame-command-upper-bound",
       lambda:expect_model(changed("frame_valid",b"compare.gt(v41,v47)",b"compare.ge(v41,v47)"),one,b"",True))
refuse("changed-frame-magic",
       lambda:expect_model(changed("frame_valid",b'"value":3688527548797375560',b'"value":3688527548797375561'),one,b"",True))
refuse("changed-frame-size-limit",
       lambda:expect_model(changed("frame_valid",b'"value":1048576',b'"value":1048575'),
                           packet(0,bytes((1<<20)-32)),b"",True))
refuse("changed-state-family-217",
       lambda:expect_model(changed("state_header",b'"value":217',b'"value":218'),
                           one,initialized_owner(217),True))
refuse("changed-real-header-hint-check",
       lambda:expect_model(changed("ua2019_state_header",b"compare.ne(v41,v42)",b"compare.eq(v41,v42)"),
                           one,owner,True))
refuse("changed-dispatch-owner-tag",
       lambda:expect_model(changed("step",b'"value":3616483195992888392',b'"value":3616483195992888393'),
                           one,owner,True))
refuse("changed-step-output-bound",
       lambda:expect_model(changed("tensor_step",b'"value":32',b'"value":33'),one,b"",True,capacity=32))
refuse("unknown-HIA-operation",
       lambda:expect_model(changed("frame_valid",b"compare.gt(v41,v47)",b"mystery.gt(v41,v47)"),one,b"",True))
refuse("ret-followed-by-instruction",
       lambda:m._parse(m._BODIES["frame_valid"].replace(b"  ret(v51)\nend",b"  ret(v51)\n  x:u64 = const() {\"value\":1}\nend")))
refuse("SSA-redefinition",
       lambda:m._parse(m._BODIES["frame_valid"].replace(b"  ret(v51)\nend",b"  v51:u64 = const() {\"value\":1}\n  ret(v51)\nend")))
refuse("attempted-Owner-write",
       lambda:expect_model(changed("getw",b"v20:u8 = buffer.load(v10,v19)",
                                   b"v20:u8 = buffer.store(v10,v19,v19)"),one,owner,True))
refuse("unknown-call",
       lambda:expect_model(changed("frame_valid",b'call(v14,v16) {"function":"getr"}',
                                   b'call(v14,v16) {"function":"unbound"}'),one,b"",True))
refuse("attempted-actual-Owner-drop",
       lambda:expect_model(changed("tensor_step",b"_ = owner.drop(scratch3)",
                                   b"_ = owner.drop(st3)"),b"",b"",False))
refuse("duplicate-conditional-scratch-drop",
       lambda:expect_model(changed("tensor_step",b"_ = owner.drop(scratch3)",
                                   b"_ = owner.drop(scratch3)\n  _ = owner.drop(scratch3)"),b"",b"",False))
actual=Path("/data/heptatorch-view2831-c10d/cold-desktop-v1")
source=(actual/"aggregate.hepta").read_bytes();owners=(actual/"native/owners.hepta").read_bytes()
native=(actual/"native/heptatorch").read_bytes()
bound=m.prove_source(source,owners,native)
refuse("complete-actual-source-byte-change",lambda:m.prove_source(source[:-1]+b" ",owners,native))
refuse("complete-owners-byte-change",lambda:m.prove_source(source,owners[:-1]+b" ",native))
refuse("complete-native-byte-change",lambda:m.prove_source(source,owners,native[:-1]+bytes([native[-1]^1])))
dup=[one,one,word(one,48,(1<<64)-1)]
counts=Counter(sha(x) for x in dup if m.classify_session_body(x)["reached_entry"])
need(sum(counts.values())==3 and counts[sha(one)]==2,"all original duplicate wires remain counted")
source_rows={}
for p in m.source_paths()+[Path(__file__).resolve()]:
    raw=p.read_bytes();ast.parse(raw) if p.suffix==".py" else json.loads(raw)
    source_rows[p.name]=dict(bytes=len(raw),sha256=sha(raw))
report=dict(status="PASS_COMPLETE_FIXED_ENTRY_CLASSIFIER_SOURCE_CONTROLS",
    positive_and_source_exclusion_controls=len(rows),refusal_controls=len(invalid),
    controls=rows,refusals=invalid,complete_actual_source_proof=bound,
    source_files=source_rows,duplicate_request_sha256_counts=dict(counts),
    synthetic_owner_only=True,native_executed=False,Torch_executed=False,
    numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (ROOT/"controls-report.json").open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status=report["status"],controls=len(rows),refusals=len(invalid),
                     bytes=len(raw),sha256=sha(raw)),sort_keys=True))
