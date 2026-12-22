"""Generate only finite literal inputs and geometry; no expected tensor or gradient arithmetic."""
import json,struct
SCENARIOS=("identity_tracked","dense_tracked","transpose_tracked","offset_gapped_tracked","overlap_tracked","empty_tracked","identity_no_grad_created","identity_untracked")
def generate():
 out=[]
 for dtype in("float32","float64"):
  fmt="<f"if dtype=="float32"else"<d"
  def pack(values):return b"".join(struct.pack(fmt,x)for x in values).hex()
  for rank in(5,64):
   prefix=[1]*(rank-2)
   for name in SCENARIOS:
    if name in("identity_tracked","identity_no_grad_created","identity_untracked"):
     base=[1]*rank;shape=[1]*rank;stride=[1]*rank;offset=0;values=[1.5];seed=[1.25]
    elif name=="dense_tracked":
     base=prefix+[2,3];shape=base;stride=[6]*(rank-2)+[3,1];offset=0;values=[1.0,2.0,3.0,4.0,5.0,6.0];seed=[1.0,1.25,1.5,1.75,2.0,2.25]
    elif name=="transpose_tracked":
     base=prefix+[2,3];shape=prefix+[3,2];stride=[6]*(rank-2)+[1,3];offset=0;values=[1.0,2.0,3.0,4.0,5.0,6.0];seed=[1.0,1.25,1.5,1.75,2.0,2.25]
    elif name=="offset_gapped_tracked":
     base=prefix+[2,4];shape=prefix+[2,2];stride=[8]*(rank-2)+[4,2];offset=1;values=[1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0];seed=[1.0,1.25,1.5,1.75]
    elif name=="overlap_tracked":
     base=prefix+[1,3];shape=prefix+[2,3];stride=[3]*(rank-2)+[0,1];offset=0;values=[1.0,2.0,3.0];seed=[1.0,1.25,1.5,1.75,2.0,2.25]
    elif name=="empty_tracked":
     base=prefix+[2,3];shape=prefix+[0,3];stride=[6]*(rank-2)+[3,1];offset=0;values=[1.0,2.0,3.0,4.0,5.0,6.0];seed=[]
    out.append({"id":"rankn-asstrided-"+dtype+"-"+str(rank)+"-"+name,"dtype":dtype,
      "scenario":{"name":name,"rank":rank},"base_shape":base,"view_shape":shape,"view_stride":stride,
      "offset":offset,"base_raw_hex":pack(values),"seed_raw_hex":pack(seed),
      "requires_grad":name!="identity_untracked","no_grad_create":name=="identity_no_grad_created"})
 return out
if __name__=="__main__":print(json.dumps(generate(),sort_keys=True,indent=2))
