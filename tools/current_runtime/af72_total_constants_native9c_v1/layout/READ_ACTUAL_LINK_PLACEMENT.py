"""Read the two completed64-object requests and reproduce only linker placement."""
import argparse,hashlib,json,struct,time
from pathlib import Path
MASK=(1<<64)-1
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def aligned(x,a):return (((x+a)&MASK)-1)&((-a)&MASK)
def observe(root):
 b=(root/"build.json").read_bytes();report=json.loads(b);request=(root/"link.request.bin").read_bytes()
 assert report["status"]=="PASS_NATIVE_BUILD_ONLY" and len(report["units"])==64
 link=[p for p in report["processes"] if p["name"]=="link"];assert len(link)==1
 assert pin(request)=={"bytes":link[0]["input_bytes"],"sha256":link[0]["input_sha256"]}
 assert request[:8]==b"HIACGS01"
 count,entry_len,reserved=struct.unpack_from("<3Q",request,8);assert count==64 and reserved==0
 cursor=32+entry_len;assert request[32:cursor]==b"step"
 text_end=4096;data_end=0;objects=[];all_sections=[]
 for index,unit in enumerate(report["units"]):
  n=struct.unpack_from("<Q",request,cursor)[0];cursor+=8;obj=request[cursor:cursor+n];cursor+=n
  assert len(obj)==n==unit["object_bytes"] and hashlib.sha256(obj).hexdigest()==unit["object_sha256"]
  assert obj[:6]==b"\x7fELF\x02\x01"
  h=struct.unpack_from("<16sHHIQQQIHHHHHH",obj,0);assert h[1]==1 and h[2]==62 and h[11]==64
  off,num,names_index=h[6],h[12],h[13];assert 0<num<=4096 and names_index<num and off+num*64<=len(obj)
  headers=[struct.unpack_from("<IIQQQQIIQQ",obj,off+i*64) for i in range(num)]
  strings=headers[names_index];names=obj[strings[4]:strings[4]+strings[5]];placements=[]
  for sindex,s in enumerate(headers):
   typ,flags,size=s[1],s[2],s[5];align=s[8] or 1
   assert 0<align<=4096 and align&(align-1)==0
   if typ!=8:assert s[4]+size<=len(obj)
   name_end=names.find(b"\0",s[0]);assert name_end>=0
   label=names[s[0]:name_end].decode()
   if flags&2:
    # The actual objects contain no allocated NOTE sections. The general f7
    # NOTE validation path is deliberately not reimplemented by this reader.
    assert typ in (1,8) and flags&~7==0 and flags&5!=5 and not(typ==8 and flags&4)
    data=bool(flags&1);prior=data_end if data else text_end;start=aligned(prior,align)
    assert start<=16777216 and size<=16777216-start
    end=start+size
    if data:data_end=end
    else:text_end=end
    row={"object_index":index,"unit":unit["name"],"section_index":sindex,"section":label,"type":typ,
         "flags":flags,"alignment":align,"bytes":size,"domain":"data" if data else "text",
         "prior_end":prior,"placed_start":start,"placed_end":end,"padding":start-prior}
    placements.append(row);all_sections.append(row)
  objects.append({"index":index,"name":unit["name"],"object":pin(obj),"source_sha256":unit["source_sha256"],"placements":placements})
 assert cursor==len(request)
 data_start=aligned(text_end,4096);image_bytes=data_start+data_end
 image=(root/"heptatorch").read_bytes();assert len(image)==image_bytes==report["native_bytes"]
 assert hashlib.sha256(image).hexdigest()==report["native_sha256"]
 h=struct.unpack_from("<16sHHIQQQIHHHHHH",image,0)
 ph=[struct.unpack_from("<IIQQQQQQ",image,h[5]+i*h[9]) for i in range(h[10])]
 loads=[x for x in ph if x[0]==1];assert len(loads)==1 and loads[0][5]==loads[0][6]==image_bytes
 return {"build":pin(b),"request":pin(request),"image":pin(image),"objects":objects,
         "all_allocated_sections":all_sections,"text_end":text_end,"data_start":data_start,"data_extent":data_end,
         "padding_before_data":data_start-text_end,"exact_f0_size":image_bytes,
         "additional_text_end_reduction_for_one_page":text_end-(data_start-4096),
         "actual_native_execution_repeated":False,"general_linker_or_machine_semantics_claimed":False}
def main():
 a=argparse.ArgumentParser();a.add_argument("--before",type=Path,required=True);a.add_argument("--after",type=Path,required=True)
 a.add_argument("--output",type=Path,required=True);x=a.parse_args();x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 before=observe(x.before);after=observe(x.after)
 r={"schema":"heptatorch.actual64-object.f0-f1-f11-placement-only.v1","status":"PASS","before":before,"after":after,
    "text_end_delta":after["text_end"]-before["text_end"],"data_extent_delta":after["data_extent"]-before["data_extent"],
    "allocated_image_delta":after["image"]["bytes"]-before["image"]["bytes"],"elapsed_seconds":time.monotonic()-start,
    "all_original14_limits_unchanged":True,"native_executed":False,"runtime_qualification":False}
 raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();(x.output/"REPORT.json").write_bytes(raw)
 print(json.dumps({"status":"PASS","report":pin(raw),"before_text_end":before["text_end"],"after_text_end":after["text_end"],
 "data_extent":after["data_extent"],"padding":after["padding_before_data"],
 "text_end_reduction_for_one_page":after["additional_text_end_reduction_for_one_page"]}))
if __name__=="__main__":main()
