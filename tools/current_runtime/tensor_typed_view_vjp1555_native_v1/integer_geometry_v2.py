#!/usr/bin/env python3
"""Independent integer geometry and exact-word projection for frozen wire166.
This module does not execute HIA, Torch, a compiler, subprocesses, or a float VJP.
"""
import hashlib,itertools,math,struct
SNAPSHOT_KEYS=frozenset(("shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"))
DTYPE_NAMES={5:"torch.float16",6:"torch.bfloat16"}
U64=(1<<64)-1
def need(value,message):
 if not value:raise ValueError(message)
def uint(value,name,maximum=U64):
 need(type(value)is int and 0<=value<=maximum,name);return value
def coords(shape):
 return itertools.product(*(range(x)for x in shape))
def canonical_strides(shape):
 step=1;result=[]
 for n in reversed(shape):result.append(step);step*=max(n,1)
 return list(reversed(result))
def contiguous(shape,strides):
 if math.prod(shape)==0:return True
 step=1
 for size,stride in zip(reversed(shape),reversed(strides)):
  if size!=1:
   if stride!=step:return False
   step*=size
 return True
def checked_layout(shape,strides,offset,width,storage_bytes,label):
 need(isinstance(shape,list)and isinstance(strides,list)and len(shape)==len(strides)<=64,label+" rank/shape/strides")
 for size in shape:uint(size,label+" dimension",(1<<63)-1)
 for stride in strides:uint(stride,label+" element stride",(1<<63)-1)
 uint(offset,label+" byte offset");uint(storage_bytes,label+" storage bytes")
 need(type(width)is int and width==2 and offset%width==0 and storage_bytes%width==0,label+" exact Half/BF16 width/offset units")
 count=math.prod(shape);need(count<=262144,label+" finite element bound")
 addresses=[offset+width*sum(i*s for i,s in zip(index,strides))for index in coords(shape)]
 need(all(0<=p and p+width<=storage_bytes for p in addresses),label+" full in-bounds logical address enumeration")
 return addresses
def validate_snapshot(value,label):
 need(type(value)is dict and set(value)==SNAPSHOT_KEYS,label+" complete17 snapshot")
 need(value["dtype"]in DTYPE_NAMES.values()and value["element_width"]==2,label+" dtype and width")
 raw=bytes.fromhex(value["physical_hex"]);logical=bytes.fromhex(value["logical_hex"])
 need(raw.hex()==value["physical_hex"]and logical.hex()==value["logical_hex"],label+" canonical full hexadecimal")
 need(len(raw)==value["storage_bytes"]and len(raw)<=524288,label+" complete bounded physical storage")
 addresses=checked_layout(value["shape"],value["strides"],value["storage_offset"],2,len(raw),label)
 need(type(value["numel"])is int and value["numel"]==len(addresses)and len(logical)==2*len(addresses),label+" exact logical size")
 need(b"".join(raw[p:p+2]for p in addresses)==logical,label+" logical bytes independently reconstructed from physical storage")
 uint(value["version"],label+" Version")
 need(type(value["requires_grad"])is int and value["requires_grad"]in(0,1),label+" requires-grad")
 for field in("is_leaf","contiguous","channels_last","is_view","base_is_none"):need(type(value[field])is bool,label+" "+field)
 need(value["grad_fn"]is None or isinstance(value["grad_fn"],str),label+" observed grad_fn")
 need(value["contiguous"]==contiguous(value["shape"],value["strides"]),label+" independent contiguous geometry")
 need(5<=len(value["shape"])<=64,label+" frozen rank5..64 snapshot domain")
 need(value["channels_last"]is False,label+" rank5..64 channels-last")
 return dict(physical_sha256=hashlib.sha256(raw).hexdigest(),logical_sha256=hashlib.sha256(logical).hexdigest(),logical_elements=len(addresses))
def validate_descriptor(g,label):
 need(type(g)is dict and set(g)=={"dtype","shape","strides","storage_offset_elements","storage_elements","physical_hex"},label+" frozen descriptor schema")
 need(type(g["dtype"])is int and g["dtype"]in(5,6),label+" dtype")
 uint(g["storage_elements"],label+" storage element count",262144)
 raw=bytes.fromhex(g["physical_hex"]);need(raw.hex()==g["physical_hex"]and len(raw)==2*g["storage_elements"]and len(raw)<=524288,label+" whole physical words")
 addresses=checked_layout(g["shape"],g["strides"],2*g["storage_offset_elements"],2,len(raw),label)
 return raw,addresses
def project(spec):
 """Return exact seed words at complete base logical positions for12 declared cases.
Unsupported labels have no manufactured numerical expected output.
"""
 need(spec["operation"]=="typed_view_seeded_vjp"and spec["implementation_domain"]in("supported","unsupported"),"frozen operation/domain")
 base,view,seed=spec["base"],spec["view"],spec["seed"]
 base_raw,base_addresses=validate_descriptor(base,"base");seed_raw,seed_addresses=validate_descriptor(seed,"seed")
 need(type(view)is dict and set(view)=={"shape","strides","storage_offset_elements"},"view descriptor")
 view_addresses=checked_layout(view["shape"],view["strides"],2*view["storage_offset_elements"],2,len(base_raw),"view")
 common=dict(base_logical_addresses_bytes=base_addresses,view_logical_addresses_bytes=view_addresses,seed_logical_addresses_bytes=seed_addresses,base_storage_offset_bytes=2*base["storage_offset_elements"])
 if spec["implementation_domain"]=="unsupported":
  return dict(common,numerical_expected=None,scope="implementation-domain refusal; Torch outcome must be preserved independently")
 need(5<=len(base["shape"])<=64 and 5<=len(view["shape"])<=64 and contiguous(base["shape"],base["strides"]),"bounded contiguous rankN base")
 need(0<len(view_addresses)<=len(base_addresses)<=262144 and len(set(base_addresses))==len(base_addresses),"finite injective base")
 need(base["dtype"]==seed["dtype"]and seed["shape"]==view["shape"]and not spec["seed_alias"],"same dtype/shape and independent seed contract")
 need(len(set(view_addresses))==len(view_addresses)and len(seed_addresses)==len(view_addresses),"injective view; seed overlap allowed as readonly geometry")
 positions={address:index for index,address in enumerate(base_addresses)}
 need(all(address in positions for address in view_addresses),"complete view containment relative to base storage_offset")
 result=bytearray(2*len(base_addresses));selected=[]
 for address,seed_address in zip(view_addresses,seed_addresses):
  position=positions[address];result[2*position:2*position+2]=seed_raw[seed_address:seed_address+2];selected.append(position)
 selected_set=set(selected)
 return dict(common,selected_base_logical_indices=selected,zero_base_logical_indices=[i for i in range(len(base_addresses))if i not in selected_set],numerical_expected=bytes(result).hex(),expected_dtype=DTYPE_NAMES[base["dtype"]],expected_shape=base["shape"],normalized_export_strides=canonical_strides(base["shape"]),scope="finite injective explicit seeded VJP; raw words and positive-zero unselected positions")
