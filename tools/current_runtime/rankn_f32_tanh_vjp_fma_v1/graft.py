"""Replace one complete F32 tanh VJP; preserve every other original3395 byte."""
import hashlib,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
NAME="ranknf32nonleafmath_vjp_word"
PARENT=dict(bytes=11117635,sha256="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")
OLD=dict(bytes=1145,sha256="e6b02edef6f695c62f3a541035f3c1662833a3997282c11ca5475953f2d51c0f")
FMA=dict(bytes=9358,sha256="b831013b4f0efb0e617dcb31820d90cf50547a1b5e080fca2735c0880ad77807")
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",re.M)
BEFORE="  tanh_square:u64 = call(tanh_saved_output,tanh_saved_output) {\"function\":\"mulf\"}\n  tanh_derivative:u64 = call(tanh_one,tanh_square) {\"function\":\"subf\"}".encode()
AFTER="  tanh_sign:u64 = const() {\"value\":2147483648}\n  tanh_negative:u64 = bit.xor(tanh_saved_output,tanh_sign)\n  tanh_derivative:u64 = call(tanh_negative,tanh_saved_output,tanh_one) {\"function\":\"fmaf\"}".encode()
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def functions(raw):
 rows=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in rows}
 need(len(rows)==len(result)==len(re.findall(rb"^fn ",raw,re.M))==3395,"all3395 unique complete functions")
 return result
def bodies():
 old=(HERE/"basis-vjp.hepta").read_bytes();new=(HERE/"vjp.hepta").read_bytes()
 need(pin(old)==OLD and old.count(BEFORE)==1,"complete frozen old VJP")
 need(new==old.replace(BEFORE,AFTER,1) and new.count(AFTER)==1 and new.replace(AFTER,BEFORE,1)==old,"whole original VJP forward/inverse")
 need(new[new.index(b"block sigmoid("):]==old[old.index(b"block sigmoid("):],"complete original sigmoid block")
 need(new.count(b'  tanh_result:u64 = call(tanh_gradient,tanh_derivative) {"function":"mulf"}')==1,"unchanged separate outer gradient multiply")
 return old,new
def validate(parent,candidate):
 need(pin(parent)==PARENT,"whole exact original3395 source")
 old,new=bodies();before,after=functions(parent),functions(candidate)
 need(list(before)==list(after) and before[NAME]==old and after[NAME]==new,"entire ordered population and complete VJP bodies")
 need([n for n in before if before[n]!=after[n]]==[NAME],"one and only one complete function changed")
 need(parent.count(old)==candidate.count(new)==1 and candidate.replace(new,old,1)==parent,"entire original parent recovered byte for byte")
 need(candidate==parent.replace(old,new,1),"all header separators and unrelated bytes preserved")
 need(pin(before["fmaf"])==FMA and after["fmaf"]==before["fmaf"],"unchanged complete existing software fused primitive")
 return dict(parent=pin(parent),source=pin(candidate),functions=3395,changed=[NAME],added=[],
  whole_parent_inverse=True,all3394_other_functions_unchanged=True,whole_original_vjp_inverse=True,
  sigmoid_block_unchanged=True,outer_gradient_multiply_unchanged=True,old_body=old.decode(),new_body=new.decode(),
  old_body_identity=pin(old),new_body_identity=pin(new),existing_fmaf=FMA,numerically_qualified=False)
def generate(parent):
 old,new=bodies()
 need(pin(parent)==PARENT and parent.count(old)==1,"single fixed complete parent replacement")
 source=parent.replace(old,new,1)
 return source,validate(parent,source)

