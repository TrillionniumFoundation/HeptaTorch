#!/usr/bin/env python3
"""Offline audit of original failed Threshold tail; never executes native/Torch."""
import hashlib,importlib.util,json,re,struct,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
D=B/"threshold-empty-successor-full-v1/empty-tail"
O=B/"threshold-empty-successor-full-v1-page-audit-v2"
O.mkdir(exist_ok=False)
R=B/"development"
p=R/"tools/current_runtime/empty_saved_view_lifetime/validation/threshold_tail_readback.py"
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="f479b1be8dc0fd24d656ffab4081ec57b388e0a72ee280bde39500db764635ad"
spec=importlib.util.spec_from_file_location("failed_tail_page_reader",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(p),"exec"),m.__dict__)
q=m.module(p.parent.parent/"qualify.py","failed_tail_page_helpers",m.QUALIFIER)
ctx=q.helpers();life,Memory=ctx["life"],ctx["Memory"]
capture=json.loads((D/"capture.json").read_bytes())
events=[json.loads(x) for x in (D/"owner-events.jsonl").read_bytes().splitlines()]
owners=m.Owners(D,capture,life,Memory)
requests=m.frames((D/"requests.frames.bin").read_bytes(),b"HTOWNR01")
responses=m.frames((D/"responses.frames.bin").read_bytes(),b"HTOWNS01")
assert len(events)==len(requests)==len(responses)==49
BASE=139264
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")
def inventory(owner):
 memory=Memory(owner["bytes"]);counts=life.counts(owner,Memory)
 tables={};live_rows={}
 for kind in range(1,9):
  rows={}
  at=BASE+128+(kind-1)*memory.slots*64
  for slot,row in enumerate(struct.iter_unpack("<8Q",memory.raw[at:at+memory.slots*64]),1):
   assert row[1] in (0,1)
   if row[1]:
    token=(row[0]<<32)|(kind<<24)|slot
    assert row[0]>0 and memory.row(kind,token)==row
    rows[str(token)]=list(row)
  tables[str(kind)]=rows
  assert len(rows)==counts["live_objects"][kind-1]
 for page in counts["descriptor_pages"]:
  assert str(page["legacy_handle"]) in tables["6"]
  assert str(page["storage_handle"]) in tables["2"]
 return dict(highwater=memory.q(8),slots=memory.slots,pool=memory.pool,
  owner_bytes=len(memory.raw),owner_sha256=sha(memory.raw),counts=counts,tables=tables)
summaries={}
for event in events:
 for key in ("before","after"):
  ref=event[key];digest=ref["sha256"]
  if digest not in summaries:summaries[digest]=inventory(owners.owner(ref))
assert len(summaries)==capture["owner_files"]==20
before=owners.owner(events[0]["before"]);after=owners.owner(events[-1]["after"])
bm,am=Memory(before["bytes"]),Memory(after["bytes"])
bi,ai=summaries[sha(bm.raw)],summaries[sha(am.raw)]
bp,ap=bi["counts"]["descriptor_pages"],ai["counts"]["descriptor_pages"]
assert len(bp)==168 and len(ap)==169 and ap[:len(bp)]==bp
assert bi["counts"]["valid_descriptors"]==ai["counts"]["valid_descriptors"]==0
assert bi["counts"]["valid_descriptors_by_dtype"]==ai["counts"]["valid_descriptors_by_dtype"]=={}
life.assert_results(bi["counts"],ai["counts"],0)
old_rows_equal={}
new_rows={}
for kind in range(1,9):
 b,a=bi["tables"][str(kind)],ai["tables"][str(kind)]
 assert all(token in a and a[token]==row for token,row in b.items())
 old_rows_equal[str(kind)]=len(b)
 new_rows[str(kind)]={t:r for t,r in a.items() if t not in b}
 if kind not in (2,6):assert a==b=={}
assert set(ai["tables"]["2"])=={str(x["storage_handle"]) for x in ap}
assert set(ai["tables"]["6"])=={str(x["legacy_handle"]) for x in ap}
assert set(bi["tables"]["2"])=={str(x["storage_handle"]) for x in bp}
assert set(bi["tables"]["6"])=={str(x["legacy_handle"]) for x in bp}
assert list(new_rows["2"])==[str(ap[-1]["storage_handle"])]
assert list(new_rows["6"])==[str(ap[-1]["legacy_handle"])]
page_bytes=[]
old_descriptors_checked=0
for page in bp:
 at=bm.start+page["relative_offset"]
 old=bm.raw[at:at+172032];new=am.raw[at:at+172032]
 changed=[]
 for local in range(256):
  index=256*page["page"]+local
  x,y=old[local*672:(local+1)*672],new[local*672:(local+1)*672]
  if index<bi["highwater"]:
   assert x==y
   old_descriptors_checked+=1
  if x!=y:
   changed.append(dict(index=index,before_sha256=sha(x),after_sha256=sha(y),
    before_live=struct.unpack_from("<Q",x,304)[0],after_live=struct.unpack_from("<Q",y,304)[0]))
 if changed:page_bytes.append(dict(page=page["page"],old_page_sha256=sha(old),new_page_sha256=sha(new),changed_descriptors=changed))
trace=[];growth=[]
for event,request,response in zip(events,requests,responses):
 b,a=summaries[event["before"]["sha256"]],summaries[event["after"]["sha256"]]
 status,records=ctx["wire"].parse(response)
 item=dict(native_frame=event["native_frame"],window_frame=event["window_frame"],phase=event["phase"],
  command_words=[list(x) for x in m.command_words(request)],status=status,
  records=[dict(opcode=x["opcode"],value=x["value"],payload_hex=x["payload"].hex()) for x in records],
  before_highwater=b["highwater"],after_highwater=a["highwater"],
  before_pages=len(b["counts"]["descriptor_pages"]),after_pages=len(a["counts"]["descriptor_pages"]),
  before_live_objects=b["counts"]["live_objects"],after_live_objects=a["counts"]["live_objects"],
  before_sha256=event["before"]["sha256"],after_sha256=event["after"]["sha256"])
 if item["before_pages"]!=item["after_pages"]:growth.append(item)
 trace.append(item)
source=B/"empty-saved-view-lifetime-build-v1/native-1/runtime.hepta"
sr=source.read_bytes();assert sha(sr)=="3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9"
bodies={}
for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(",sr):
 end=sr.find(b"\nend\n",match.start());assert end>=0
 bodies[match[1].decode()]=sr[match.start():end+5]
selected={name:body for name,body in bodies.items() if b'{"value":172032}' in body or (b'{"value":4096}' in body and b'{"value":6144}' in body)}
sources={}
for name,body in selected.items():
 target=O/(name+".hepta");target.write_bytes(body)
 sources[name]=dict(bytes=len(body),sha256=sha(body),path=str(target),
  calls=re.findall(r'"function":"([^"]+)"',body.decode()))
result=dict(schema="heptatorch.threshold-failed-tail-page-audit.v2",status="PASS_DIAGNOSTIC_ORIGINAL_FULL_RUN_REMAINS_FAIL",
 original_status="FAIL",native_reexecuted=False,Torch_reexecuted=False,
 actual_owner_files=len(summaries),actual_frames=len(events),baseline=bi,after=ai,
 every_live_row_is_exact_descriptor_page_support=True,old_live_rows_completely_unchanged=old_rows_equal,
 only_new_live_rows=new_rows,original_descriptor_prefix_bytes_unchanged=old_descriptors_checked,
 prior_page_byte_changes=page_bytes,allocation_growth_frames=growth,frame_trace=trace,
 original_lifecycle_assert_results_zero_passed=True,source_sha256=sha(sr),source_functions=sources)
dump(O/"report.json",result)
dump(O/"summary.json",{k:v for k,v in result.items() if k not in ("baseline","after","frame_trace")}|dict(
 baseline_highwater=bi["highwater"],after_highwater=ai["highwater"],
 baseline_live_objects=bi["counts"]["live_objects"],after_live_objects=ai["counts"]["live_objects"],
 report_sha256=sha((O/"report.json").read_bytes()),report_bytes=(O/"report.json").stat().st_size))
print((O/"summary.json").read_text(),end="")
