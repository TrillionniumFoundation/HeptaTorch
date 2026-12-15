import struct,json,hashlib,re,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native");out=Path("/data/heptatorch-1b03-add2281-native-symbol-binding-v2");out.mkdir(exist_ok=False)
(out/"producer.py").write_text(sys.argv[1])
binary=(root/"heptatorch").read_bytes();assert hashlib.sha256(binary).hexdigest()=="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
eh=struct.unpack_from("<16sHHIQQQIHHHHHH",binary);assert eh[1:4]==(2,62,1)
ph=[struct.unpack_from("<IIQQQQQQ",binary,eh[5]+i*eh[9])for i in range(eh[10])]
def va(off):
 rows=[p for p in ph if p[0]==1 and p[2]<=off<p[2]+p[5]]
 assert len(rows)==1;return rows[0][3]+off-rows[0][2]
def zstr(raw,off):return raw[off:raw.index(0,off)].decode()
objects=[]
for p in sorted(root.glob("*.o")):
 raw=p.read_bytes();h=struct.unpack_from("<16sHHIQQQIHHHHHH",raw);assert h[1:4]==(1,62,1)
 sh=[struct.unpack_from("<IIQQQQIIQQ",raw,h[6]+i*h[11])for i in range(h[12])]
 names=raw[sh[h[13]][4]:sh[h[13]][4]+sh[h[13]][5]]
 textindices=[i for i,s in enumerate(sh)if zstr(names,s[0])==".text"];assert len(textindices)==1;ti=textindices[0];ts=sh[ti];text=raw[ts[4]:ts[4]+ts[5]]
 symboltables={};relocations=[]
 for si,s in enumerate(sh):
  if s[1]!=2:continue
  strings=sh[s[6]];strings=raw[strings[4]:strings[4]+strings[5]];symbols=[]
  assert s[9]==24
  for at in range(s[4],s[4]+s[5],24):
   n,info,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,at)
   symbols.append(dict(name=zstr(strings,n),info=info,other=other,section=section,value=value,size=size))
  symboltables[si]=symbols
 for s in sh:
  if s[1]!=4 or s[7]!=ti:continue
  assert s[9]==24
  for at in range(s[4],s[4]+s[5],24):
   off,info,add=struct.unpack_from("<QQq",raw,at);kind=info&0xffffffff;symbol=symboltables[s[6]][info>>32]
   width={0:0,1:8,2:4,4:4,10:4,11:4}[kind];relocations.append(dict(offset=off,kind=kind,addend=add,width=width,symbol=symbol))
 mask=bytearray(len(text))
 for r in relocations:
  assert r["offset"]+r["width"]<=len(text);mask[r["offset"]:r["offset"]+r["width"]]=b"\1"*r["width"]
 runs=[];start=0
 for i,v in enumerate(mask+b"\1"):
  if v:
   if i-start>=24:runs.append((i-start,start))
   start=i+1
 base=None;anchor_evidence=None
 if not relocations:
  at=binary.find(text)
  if at>=0 and binary.find(text,at+1)<0:base=at;anchor_evidence=dict(offset=0,bytes=len(text),native_offset=at)
 else:
  for n,a in sorted(runs,reverse=True):
   for delta in sorted({0,max(0,(n-min(n,512))//2),max(0,n-min(n,512))}):
    anchor=text[a+delta:a+delta+min(n-delta,512)];at=binary.find(anchor)
    if at>=0 and binary.find(anchor,at+1)<0:
     candidate=at-a-delta
     if candidate>=0 and candidate+len(text)<=len(binary)and all(mask[i]or v==binary[candidate+i]for i,v in enumerate(text)):
      base=candidate;anchor_evidence=dict(offset=a+delta,bytes=len(anchor),native_offset=at);break
   if base is not None:break
 assert base is not None and base>=0 and base+len(text)<=len(binary),p.name
 assert all(mask[i]or value==binary[base+i]for i,value in enumerate(text)),p.name
 symbols=[x for rows in symboltables.values()for x in rows]
 objects.append(dict(name=p.name,path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),text_section=ti,text_bytes=len(text),file_offset=base,address=va(base),symbols=symbols,relocations=relocations,anchor_evidence=anchor_evidence))
 (out/"objects.json").write_text(json.dumps(objects,sort_keys=True,indent=2)+"\n")
definitions={}
for o in objects:
 for s in o["symbols"]:
  if s["name"]and s["section"]==o["text_section"]:
   value=o["address"]+s["value"]
   if s["info"]>>4:
    assert s["name"]not in definitions or definitions[s["name"]]==value
    definitions[s["name"]]=value
owner=next(x for x in objects if x["name"]=="owners.o");unresolved=[];verified=[]
for r in owner["relocations"]:
 s=r["symbol"]
 if r["kind"]==0:continue
 if s["section"]==owner["text_section"]:target=owner["address"]+s["value"]
 elif s["section"]==0 and s["name"]in definitions:target=definitions[s["name"]]
 else:unresolved.append(r);continue
 value=target+r["addend"]
 if r["kind"]in(2,4):value-=owner["address"]+r["offset"]
 expected=(value&((1<<(8*r["width"]))-1)).to_bytes(r["width"],"little")
 assert binary[owner["file_offset"]+r["offset"]:owner["file_offset"]+r["offset"]+r["width"]]==expected
 verified.append(r)
functions=[]
for s in owner["symbols"]:
 if s["section"]==owner["text_section"]and s["info"]&15==2:
  a=owner["file_offset"]+s["value"];b=a+s["size"];body=binary[a:b]
  functions.append(dict(name=s["name"],bytes=s["size"],file_offset=a,address=va(a),sha256=hashlib.sha256(body).hexdigest(),syscall_return_addresses=[va(a+i+2)for i in range(len(body)-1)if body[i:i+2]==b"\x0f\x05"]))
report=dict(status="PASS_ALL_OWNER_TEXT_AND_RELOCATIONS_BOUND"if not unresolved else"INCOMPLETE_UNRESOLVED_RELOCATIONS",native_sha256=hashlib.sha256(binary).hexdigest(),objects=objects,owner_relocations_verified=len(verified),unresolved=unresolved,owner_functions=functions)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");(out/"producer.py").write_text(sys.argv[1])
print(json.dumps(dict(status=report["status"],objects=len(objects),owner_relocations_verified=len(verified),unresolved=unresolved,functions=functions),sort_keys=True))
