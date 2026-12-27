import hashlib,re
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def blocks(raw):
 text=raw.decode();lines=text.splitlines(keepends=True)
 need(lines[-1]=="end\n","complete function")
 heads=[i for i,s in enumerate(lines)if s.startswith("block ")]
 need(heads and heads[0]==1,"one original header")
 out=[]
 for j,i in enumerate(heads):
  name=lines[i].split("(",1)[0][6:];end=heads[j+1]if j+1<len(heads)else len(lines)-1
  need(all(name!=n for n,_ in out),"unique block")
  out.append((name,"".join(lines[i:end])))
 return lines[0],out
def verify(before,after,spec):
 need(pin(before)==spec["before"]and pin(after)==spec["after"],"whole function pins")
 bh,bb=blocks(before);ah,ab=blocks(after)
 need(ah==bh,"ABI, effects, entry")
 names=[n for n,_ in bb];newnames=[n for n,_ in ab]
 at=names.index("made")+1
 need(newnames==names[:at]+["grad_mode"]+names[at:],"original physical block order and one inserted block")
 bd=dict(bb);ad=dict(ab)
 for name in names:
  if name!="made":need(ad[name]==bd[name],"original complete block unchanged: "+name)
 old=bd["made"].splitlines(keepends=True);new=ad["made"].splitlines(keepends=True)
 need(new[:-1]==old[:-1],"original allocation result operations")
 need(old[-1]=="  branch a11 record(made_s,made_source,made_dim,made_kind,made_node) zero()\n","original success and failure edge")
 need(new[-1]=="  branch a11 grad_mode(made_s,made_source,made_dim,made_kind,made_node) zero()\n","only successful forward reaches new check")
 lines=ad["grad_mode"].splitlines()
 need(lines==[
 'block grad_mode(mode_s:mutbuf,mode_source:u64,mode_dim:u64,mode_kind:u64,mode_node:u64)',
 '  mode_at:u64 = const() {"value":4080}',
 '  mode_disabled:u64 = call(mode_s,mode_at) {"function":"r43_local_getw_scan3920v1_12"}',
 '  mode_zero:u64 = const() {"value":0}',
 '  mode_enabled:bool = compare.eq(mode_disabled,mode_zero)',
 '  branch mode_enabled record(mode_s,mode_source,mode_dim,mode_kind,mode_node) done(mode_node)'
 ],"read-only existing mode check with exact record/detached edges")
 need(bd["done"]=="block done(done_node:u64)\n  ret(done_node)\n","original detached return")
 olddefs=set(re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*):(?:mutbuf|readbuf|u64|i64|bool|f32|f64)\b",before.decode()))
 newdefs=re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*):(?:mutbuf|readbuf|u64|i64|bool|f32|f64)\b",ad["grad_mode"])
 need(len(newdefs)==len(set(newdefs))and not set(newdefs)&olddefs,"new function-unique SSA names")
 return {"original_blocks_preserved":len(bb),"new_blocks":1,"new_operations":4,"new_calls":1,"new_writes":0,"original_failure_edge":True,"original_forward_before_mode_read":True,"enabled_path_original":True,"mode_value_domain":"all u64: zero enabled; every nonzero value disabled"}
