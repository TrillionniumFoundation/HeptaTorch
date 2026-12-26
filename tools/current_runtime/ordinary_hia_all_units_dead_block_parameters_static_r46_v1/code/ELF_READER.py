import struct
def elf_section_symbols(raw,wanted):
 off=struct.unpack_from("<Q",raw,40)[0];stride,count,si=struct.unpack_from("<HHH",raw,58);sh=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)for i in range(count)]
 names=raw[sh[si][4]:sh[si][4]+sh[si][5]]
 def word(tab,at):return tab[at:tab.index(b"\0",at)].decode()
 out={"text_bytes":0,"symbols":[]}
 for h in sh:
  if h[2]&4:out["text_bytes"]+=h[5]
  if h[1]==2:
   t=sh[h[6]];tab=raw[t[4]:t[4]+t[5]]
   for at in range(h[4],h[4]+h[5],h[9]):
    no,typ,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,at);name=word(tab,no)
    if any(n in name for n in wanted):out["symbols"].append({"name":name,"bytes":size,"value":value,"section":section,"type":typ})
 return out

def elf_relocation_stream(raw):
 off=struct.unpack_from("<Q",raw,40)[0];stride,count=struct.unpack_from("<HH",raw,58)
 sh=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*stride)for i in range(count)]
 records=[]
 for h in sh:
  if h[1]!=4:continue
  require(h[9]==24 and h[5]%24==0,"malformed ELF RELA")
  sym=sh[h[6]];tabh=sh[sym[6]];tab=raw[tabh[4]:tabh[4]+tabh[5]]
  require(sym[9]==24,"unexpected ELF symbol entry")
  for at in range(h[4],h[4]+h[5],24):
   loc,info,addend=struct.unpack_from("<QQq",raw,at);si=info>>32;kind=info&0xffffffff
   so=sym[4]+si*sym[9];no,typ,other,section,value,size=struct.unpack_from("<IBBHQQ",raw,so)
   name=tab[no:tab.index(b"\0",no)].decode()
   records.append(dict(offset=loc,symbol=name,type=kind,addend=addend,symbol_section=section,symbol_type=typ))
 return records

