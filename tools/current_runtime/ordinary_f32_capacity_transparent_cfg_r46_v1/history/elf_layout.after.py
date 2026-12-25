def elf_layout(b):
 assert b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",b,18)[0]==62
 off=struct.unpack_from("<Q",b,40)[0];esz,n,si=struct.unpack_from("<HHH",b,58)
 assert esz==64 and off+esz*n<=len(b)and si<n
 hs=[struct.unpack_from("<IIQQQQIIQQ",b,off+i*esz)for i in range(n)]
 def window(h):
  assert h[4]+h[5]<=len(b);return b[h[4]:h[4]+h[5]]
 def name(raw,pos):
  assert pos<len(raw);return raw[pos:raw.index(b"\0",pos)].decode()
 names=window(hs[si]);textsecs=[h for h in hs if name(names,h[0])==".text"];assert len(textsecs)==1
 result={"text_bytes":textsecs[0][5],"target_symbols":[]}
 for h in hs:
  if h[1]!=2:continue
  assert h[9]==24 and h[5]%24==0 and h[6]<n
  strings=window(hs[h[6]]);sym=window(h)
  for pos in range(0,len(sym),24):
   nm,info,other,index,value,size=struct.unpack_from("<IBBHQQ",sym,pos)
   label=name(strings,nm)
   if info&15==2 and index!=0 and label in S["changed_functions"]:result["target_symbols"].append({"name":label,"section":index,"value":value,"bytes":size})
 return result
