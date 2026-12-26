"""Explicit alpha repair of eleven repeated internal formals; no operation change."""
import re
MAPS={
 "capacity_f32_loss_reduce_body_r46_v1":{"mse_dispatch":{"v39":"r39","v40":"r40","v41":"r41","v43":"r43","v47":"r47","v48":"r48"}},
 "capacity_f32_unary_nograd_body_r46_v1":{"recorded_tail":{"v86":"r86","v87":"r87","v88":"r88","v90":"r90"},"unrecorded_tail":{"v90":"u90"}}
}
def transform(C,name,raw):
 mapping=MAPS[name];lines=raw.splitlines(keepends=True);block=None;out=[];edits=[];offset=0
 for line in lines:
  h=C.BLOCK.fullmatch(line)
  if h:block=h[1].decode()
  renames=mapping.get(block,{})if not line.startswith((b"fn ",b"end\n"))else{}
  part=line;tail=b""
  op=C.OP.fullmatch(line)
  if op:part=line[:op.start(4)];tail=line[op.start(4):]
  if renames:
   rx=re.compile(rb"\b(?:"+b"|".join(x.encode()for x in renames)+rb")\b")
   changed=rx.sub(lambda m:renames[m[0].decode()].encode(),part)+tail
  else:changed=line
  if changed!=line:edits.append(dict(offset=offset,before=line.decode(),after=changed.decode(),block=block))
  out.append(changed);offset+=len(line)
 after=b"".join(out);C.function(after)
 assert len(after)==len(raw)
 return after,dict(function=name,mapping=mapping,before=C.pin(raw),after=C.pin(after),exact_edits=edits,
  old_physical_block_order_preserved=True,all_operation_attributes_unchanged=True)
def inverse(after,proof):
 raw=after
 for e in reversed(proof["exact_edits"]):
  at=e["offset"];a=e["after"].encode();b=e["before"].encode()
  assert raw[at:at+len(a)]==a;raw=raw[:at]+b+raw[at+len(a):]
 return raw
