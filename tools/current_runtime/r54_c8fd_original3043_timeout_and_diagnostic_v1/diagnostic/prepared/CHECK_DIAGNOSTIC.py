import ast,hashlib,io,json,pathlib,struct,sys,types
root=pathlib.Path(__file__).resolve().parent
source=(root/"CLASSIFY_CLOSED_WIRE.py").read_bytes();native=(root/"matching_native.py").read_bytes();guard_source=(root/"ORIGINAL_NO_EFFECTS.py").read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
assert pin(source)==dict(bytes=12467,sha256="249df453b77941e1c98bf3183a8c48e1a53780723cd79c17fe9f81b2beff8bb6")
assert pin(native)==dict(bytes=18709,sha256="4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026")
assert pin(guard_source)==dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
ast.parse(source);code=compile(source,"<exact-closed-wire-classifier>","exec")
gn={};exec(compile(guard_source,"<original-no-effects>","exec"),gn);guard=gn["NoEffects"]()
module=types.ModuleType("_original_native_encoder_for_static_parser");sys.modules[module.__name__]=module
checks=[];positive=[]
with guard:
 ns={"__name__":"_pure_classifier_test"};exec(code,ns);exec(compile(native,"<original-native-client>","exec"),module.__dict__)
 for action in(2,3):
  b=module.encode_packet([(96,4294967297,7,action)]);r=ns["request_info"](b)
  assert r["query"]=="query=7/action="+str(action)and r["commands"]==["96"]
  wire=b"HTOWNR01"+struct.pack("<Q",len(b))+b
  assert ns["frame"](io.BytesIO(wire),b"HTOWNR01")==wire
  positive.append(dict(kind="actual_original_encoder_output",query=r["query"],body=pin(b)))
 success=struct.pack("<8s3Q4Q",b"HTORSP03",3,1,0,96,0,1,0)
 assert ns["response_status"](success)==0
 refusal=struct.pack("<8s3Q",b"HTORSP03",3,0,7);assert ns["response_status"](refusal)==7
 positive.append(dict(kind="complete_response_and_atomic_refusal_geometry",success=pin(success),refusal=pin(refusal)))
 def refused(name,call):
  try:call()
  except(ValueError,struct.error,UnicodeDecodeError)as e:checks.append(dict(name=name,refused=True,error_type=type(e).__name__))
  else:raise AssertionError(name+" accepted")
 body=module.encode_packet([(96,4294967297,7,2)])
 refused("truncated_request_header",lambda:ns["request_info"](body[:31]))
 changed=bytearray(body);struct.pack_into("<Q",changed,16,len(body)+1)
 refused("wrong_whole_request_extent",lambda:ns["request_info"](bytes(changed)))
 changed_count=bytearray(body);struct.pack_into("<Q",changed_count,8,20000)
 refused("overlarge_record_count",lambda:ns["request_info"](bytes(changed_count)))
 refused("short_response_header",lambda:ns["response_status"](success[:31]))
 refused("wrong_response_profile",lambda:ns["response_status"](b"BADMAGIC"+success[8:]))
 refused("extra_success_bytes",lambda:ns["response_status"](success+b"!"))
 refused("atomic_refusal_exposes_record",lambda:ns["response_status"](refusal+b"!"))
 refused("truncated_frame_envelope",lambda:ns["frame"](io.BytesIO(b"HTOWNR01"),b"HTOWNR01"))
 refused("wrong_frame_envelope",lambda:ns["frame"](io.BytesIO(b"BADMAGIC"+struct.pack("<Q",32)+bytes(32)),b"HTOWNR01"))
 refused("overlarge_frame_body",lambda:ns["frame"](io.BytesIO(b"HTOWNR01"+struct.pack("<Q",1048577)),b"HTOWNR01"))
 refused("truncated_frame_body",lambda:ns["frame"](io.BytesIO(b"HTOWNR01"+struct.pack("<Q",32)+bytes(31)),b"HTOWNR01"))
 refused("duplicate_original_event_key",lambda:ns["parse"](b'{"frame":1,"frame":2}'))
 assert not guard.events
assert not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue()
report=dict(schema="r54.original3043.closed-wire-classifier.local-static-checks.v1",status="PASS_AST_AND_PURE_PROTOCOL_HELPERS_ONLY",source=pin(source),original_native_encoder=pin(native),original_NoEffects=pin(guard_source),positive_checks=positive,negative_checks=checks,NoEffects_events=[],original_native_class_instantiated=False,actual_trace_files_read=False,main_executed=False,H_processes_started=0,H_files_written=0,numerical_qualification=None)
p=root/"LOCAL_DIAGNOSTIC_CHECKS.json";raw=enc(report)
with p.open("xb")as f:f.write(raw);f.flush()
assert p.read_bytes()==raw
print(json.dumps(dict(status=report["status"],positive=len(positive),negative=len(checks),report=pin(raw)),sort_keys=True))
