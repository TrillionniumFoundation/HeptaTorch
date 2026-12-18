#!/usr/bin/env python3
"""Add an integer Q60 tanh core to the exact F32 math v2 source."""
import argparse,hashlib,importlib.util,json,re,sys
from fractions import Fraction
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10935987,sha256="1fe8abafa0ad4c2d38bc29ebb724cf6ce73227bfbd7cbec8c3759b0ab5495ec4")
NAMES=("ranknf32nonleafmath_q60mul","ranknf32nonleafmath_q60ratio","ranknf32nonleafmath_tanh_word")
CHANGED="ranknf32nonleafmath_forward_word"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def nearest(n,d):
 q,r=divmod(n,d);return q+int(2*r>d or (2*r==d and q&1))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 S=load(HERE/"basis-source-checker.py","original_whole_source");C=load(HERE/"basis-call-checker.py","original_whole_calls")
 inputs={}
 def capture(path):
  b=S.read(path);inputs[str(path.resolve())]=pin(b);return b
 census=json.loads(capture(HERE/"source-index.json"))
 need(set(census)=={x.name for x in HERE.iterdir() if x.is_file()}-{"source-index.json"},"all and only frozen source inputs")
 for n,w in census.items():need(pin(capture(HERE/n))==w,"whole source pin "+n)
 raw=capture(a.parent);need(pin(raw)==PARENT,"exact whole F32 math v2 parent")
 old=S.functions(raw);need(len(old)==3338 and not(set(NAMES)&set(old)),"exact original inventory and new names")
 before=capture(HERE/"basis-forward-v2.hepta");need(old[CHANGED]==before,"whole original forward function")
 replacement=b'{"function":"ranknf32nonleafmath_tanh_word"}';original=b'{"function":"tanhf"}'
 after_forward=S.once(before,original,replacement)
 need(S.once(after_forward,replacement,original)==before,"complete original forward inverse")
 kernels=capture(HERE/"kernels.hepta");new=S.functions(kernels)
 need(tuple(new)==NAMES and b"".join(new.values())==kernels,"entire three integer helpers")
 q=1<<60;c=[Fraction(1)]
 for n in range(1,10):c.append(-sum(c[i]*c[n-1-i] for i in range(n))/(2*n+1))
 constants=[nearest(abs(f.numerator)*q,f.denominator) for f in c]
 expected=json.loads(capture(HERE/"coefficients.json"))
 observed=[dict(order=2*i+1,numerator=str(f.numerator),denominator=str(f.denominator),abs_q60=str(constants[i])) for i,f in enumerate(c)]
 need(expected==observed,"all mathematical constants independently regenerated from tanh differential equation")
 tanh=new[NAMES[2]]
 for i in range(1,10):
  need(('  c%d:u64 = const() {"value":%d}\n'%(i,constants[i])).encode() in tanh,"each complete Q60 coefficient instruction")
 for i in range(1,9):need(constants[i]>nearest(constants[i+1],64),"positive Horner interval")
 next_coefficient=-sum(c[i]*c[9-i] for i in range(10))/21
 remainder=abs(next_coefficient)*Fraction(1,8)**21
 need(remainder<Fraction(1,1<<75),"first omitted alternating term on reduced interval")
 # These exact integer bounds cover every intermediate in the new mul and ratio.
 need((2**32-1)**2<2**64 and 3*(2**32-1)<2**34,"32-bit limbs and cross carry do not overflow")
 need(4*q<2**63 and q*q<=2**120,"Q60 product and doubled remainder widths")
 for exponent in range(115,131):
  count=max(0,exponent-123);shift=exponent-90-count
  need(0<=count<=7 and 25<=shift<=33,"all finite reduction shifts and doubling counts")
 need(sum(Fraction(20)**n/__import__("math").factorial(n) for n in range(21))>2**26,"saturation bound without a host exponential")
 for name,body in new.items():
  need(not re.search(rb"readbuf|mutbuf|f64|float|memory_|getw|putw",body),"integer core has no floating or memory dependency")
  need(set(m[1].decode() for m in S.CALL.finditer(body))<=set(NAMES),"closed pure integer call graph")
 source=S.once(raw,before,after_forward)+kernels;current=S.functions(source)
 need(len(current)==3341 and set(current)==set(old)|set(NAMES),"exact additive census")
 need([n for n in old if old[n]!=current[n]]==[CHANGED],"all other 3337 parent functions unchanged")
 need(source.endswith(kernels) and S.once(source[:-len(kernels)],after_forward,before)==raw,"whole parent source inverse")
 for n,b in current.items():S.check_function(n,b)
 external=C.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
 need(S.external(current)==S.external(old),"unchanged exact external dependency set")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 delta=after_forward+kernels;(a.output/"complete-delta.hepta").write_bytes(delta)
 inverse=dict(parent=PARENT,changed=CHANGED,whole_before=before.decode(),whole_after=after_forward.decode(),new_functions=list(NAMES),complete_original_function_inverse=True,whole_parent_inverse=True)
 save(a.output/"inverse.json",inverse)
 need(all(pin(S.read(p))==w for p,w in inputs.items()),"all complete source inputs unchanged")
 report=dict(schema="heptatorch.f32-tanh-q60.source.r140.v1",status="PASS_COMPLETE_SOURCE_ONLY",parent=PARENT,source=pin(source),functions=3341,changed=[CHANGED],added=list(NAMES),unchanged_parent_functions=3337,whole_parent_inverse=True,all_SSA_checked=True,all_calls_and_arity_checked=True,native_call_DAG_checked=True,external_calls=external,delta=pin(delta),mathematical_constants=observed,reduced_interval="0 <= u < 1/8",first_omitted_term_bound=dict(numerator=str(remainder.numerator),denominator=str(remainder.denominator)),implementation="u64 integer Q60 Horner, double-angle reconstruction, direct ties-to-even binary32 packing",float64_used=False,expected_tensor_words_embedded=False,native_executed=False,numerical_qualified=False,full_pytorch_rewrite_complete=False,all_inputs_unchanged=True,inputs=inputs)
 save(a.output/"report.json",report);print(json.dumps({k:report[k] for k in ("status","source","functions","changed","added")}),flush=True)
if __name__=="__main__":main()
