"""Frozen complete-method routing population, without numerical Tensor behavior."""
import hashlib,json
DTYPES=(0,1,2,4,5,6,7,8,9,10,11,12,13,14,15,16,17)
SOURCES=(5,6,7,8)
STATES=(("tracked_enabled",True,True),("tracked_no_grad",False,True),
        ("untracked_enabled",True,False),("untracked_no_grad",False,False))
FORMATS=("none","contiguous","preserve","channels_last","channels_last_3d")
UNKNOWN_FORMATS=("raw4","rawminus1","text","foreign")
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def generate():
 rows=[]
 def add(id,source,target,rank,enabled,requires,format,copy=True,layout="dense",style="kwargs",fault=None):
  rows.append(dict(id=id,source=source,target=target,rank=rank,grad_enabled=enabled,
                   requires_grad=requires,format=format,copy=copy,layout=layout,style=style,fault=fault))
 for source in SOURCES:
  for target in DTYPES:
   for rank in range(7):
    for state,enabled,requires in STATES:
     for format in FORMATS:
      add(f"matrix/{source}/{target}/r{rank}/{state}/{format}",source,target,rank,enabled,requires,format)
 for source in SOURCES:
  for rank in range(7):
   layouts=("dense","channels_last")if rank==4 else("dense","channels_last_3d")if rank==5 else("dense",)
   for state,enabled,requires in STATES:
    for format in FORMATS:
     for layout in layouts:
      add(f"identity/{source}/r{rank}/{state}/{format}/{layout}",source,source,rank,enabled,requires,format,False,layout)
 for source in SOURCES:
  for rank in range(7):
   for state,enabled,requires in STATES:
    for format in UNKNOWN_FORMATS:
     add(f"unknown_format/{source}/r{rank}/{state}/{format}",source,0,rank,enabled,requires,format)
 for source in(0,4):
  for target in DTYPES:
   for rank in(0,4,5,6):
    for state,enabled,requires in STATES:
     for format in("channels_last","channels_last_3d"):
      add(f"real_legacy/{source}/{target}/r{rank}/{state}/{format}",source,target,rank,enabled,requires,format)
 for source in(7,8):
  for enabled in(False,True):
   for style in("dtype_pos","device_dtype_pos","none_device_dtype_pos","tensor_pos","dtype_none"):
    add(f"signature/{source}/{int(enabled)}/{style}",source,source if style=="dtype_none"else 0,4,enabled,True,"channels_last",style=style)
   for style in("unexpected","invalid_first","duplicate_dtype","duplicate_device","duplicate_non_blocking",
                "duplicate_copy","too_many_positional","bad_non_blocking","bad_copy","bad_device"):
    add(f"argument_error/{source}/{int(enabled)}/{style}",source,0,4,enabled,True,"channels_last",style=style)
 for source in(5,6,7,8):
  for target in(0,13):
   for rank in(0,4,5):
    for enabled in(False,True):
     for format in("channels_last","channels_last_3d"):
      for point in("cast","format"):
       for status in(1,2,5,7):
        add(f"native_error/{source}/{target}/r{rank}/{int(enabled)}/{format}/{point}/{status}",
            source,target,rank,enabled,True,format,fault=dict(point=point,status=status))
 for source in(7,8):
  for status in(1,7):
   add(f"release_error/{source}/{status}",source,0,4,False,True,"channels_last",
       fault=dict(point="release",status=status))
 assert len({r["id"]for r in rows})==len(rows)
 return rows
def identity(rows):
 raw=b"".join(enc(r)for r in rows);counts={}
 for r in rows:
  name=r["id"].split("/")[0];counts[name]=counts.get(name,0)+1
 return dict(cases=len(rows),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),groups=counts,
             roles=2,versions=2,complete_method_invocations=4*len(rows))
