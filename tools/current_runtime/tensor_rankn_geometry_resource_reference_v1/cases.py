"""Three independent fixed F32 reference inputs for resource refusal/recovery; original1998 unchanged."""
import hashlib,json
def rows():
 word="0000403f"
 return [
  dict(index=0,family="fixed64KiB-data-pressure",dtype=0,dtype_name="float32",width=4,rank=5,shape=[16384,1,1,1,1],strides=[1,1,1,1,1],offset=0,physical_hex=word*16384,requires_grad=False),
  dict(index=1,family="fixed256KiB-descriptor-page-preload",dtype=0,dtype_name="float32",width=4,rank=1,shape=[65536],strides=[1],offset=0,physical_hex=word*65536,requires_grad=False),
  dict(index=2,family="original-max-broadcast-copy",dtype=0,dtype_name="float32",width=4,rank=5,shape=[64,262144,1,1,1],strides=[0,0,0,0,0],offset=0,physical_hex=word,requires_grad=False)]
def digest(values):return hashlib.sha256(json.dumps(values,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
