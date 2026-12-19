#!/usr/bin/env python3
"""Compare native public power results with exact rational and directed decimal arithmetic."""
import argparse, hashlib, json, math, random, struct, subprocess, time
import _pydecimal as decimal
from fractions import Fraction
from pathlib import Path
ONE=0x3ff0000000000000
TOP=1<<63
NATIVE='1a0cc1eeb0e3ef0c02a812e2826256c9f45345477ab6e3f42fc0fb8667e39153'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
def number(w):return struct.unpack('<d',struct.pack('<Q',w))[0]
def endpoint(words):
    a,b,c,e=words;m=a+(b<<64)+(c<<128)
    if not m:return Fraction(0)
    shift=e-4096-191
    return Fraction(m<<shift) if shift>=0 else Fraction(m,1<<-shift)
def body(cases):return b'HTPOW192'+struct.pack('<3Q',1,len(cases),32+16*len(cases))+b''.join(struct.pack('<2Q',*c) for c in cases)
def owner(frame):return b'HTOWNR01'+struct.pack('<Q',len(frame))+frame
def decimal_value(fraction,ctx):return ctx.divide(decimal.Decimal(fraction.numerator),decimal.Decimal(fraction.denominator))
def plan():
    rng=random.Random(0x192064);cases=[]
    betas=[0,TOP,1,2,(1<<52)-1,1<<52,ONE,ONE-1,ONE-2,ONE-3]+[word(x) for x in (.1,.2,.5,.75,.9,.99,.999,.9999,.99999)]
    steps=[0,1,2,3,4,31,32,63,64,127,128,255,256,511,512,1022,1023,1024,1073,1074,1075,1076,65535,16777215,2147483647,4294967295]
    cases.extend((b,n) for b in betas for n in steps)
    for k in range(1,53):
        for n in [2,3,31,32,255,1024,65535,4294967295]:cases.append((ONE-(1<<k),n))
    for _ in range(1500):cases.append((rng.randrange(0x3fe0000000000000,ONE),rng.randrange(1,4097)))
    for _ in range(1500):cases.append((ONE-rng.randrange(1,1<<24),rng.randrange(1,1<<32)))
    for _ in range(1000):cases.append((rng.randrange(ONE+1),rng.choice(steps)))
    for _ in range(700):
        b=rng.randrange(0x3fe0000000000000,ONE);threshold=int(-1074/math.log2(number(b)))
        cases.append((b,max(0,min(4294967295,threshold+rng.randrange(-2,3)))))
    for n in range(1060,1087):
        for b in [word(.5)-1,word(.5),word(.5)+1]:cases.append((b,n))
    invalid=[TOP|1,word(-.5),word(-1.),ONE+1,word(2.),word(math.inf),word(-math.inf),0x7ff8000000000001,0x7ff0000000000001,0xfff8000000000001]
    cases.extend((b,n) for b in invalid for n in [0,1,2,4294967295])
    cases.extend((b,n) for b in [0,TOP,1,ONE-1,ONE] for n in [1<<32,(1<<64)-1])
    return list(dict.fromkeys(cases))

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--native',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
    a.output.mkdir(exist_ok=False,parents=True);native=a.native.read_bytes();assert pin(native)['sha256']==NATIVE
    cases=plan();(a.output/'plan.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
    batches=[cases[i:i+256] for i in range(0,len(cases),256)];frames=[body(c) for c in batches]
    empty=body([]);malformed=[b'',b'HTPOW192',empty[:31],b'BADMAGIC'+empty[8:],empty[:8]+struct.pack('<Q',2)+empty[16:],empty[:-1],empty+b'\0']
    malformed += [b'HTPOW192'+struct.pack('<3Q',1,count,32) for count in [1,4097,(1<<64)-1,1<<60]]
    request=b''.join(owner(x) for x in frames+malformed+[empty,body([(ONE-1,4294967295)])]);(a.output/'request.bin').write_bytes(request)
    started=time.monotonic();p=subprocess.run([str(a.native)],input=request,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
    (a.output/'response.bin').write_bytes(p.stdout);(a.output/'stderr.bin').write_bytes(p.stderr)
    report=dict(schema='heptatorch.pow192.actual-public-qualification.v1',status='RUNNING',native=pin(native),cases=len(cases),frames=len(frames)+len(malformed)+2,process=dict(returncode=p.returncode,both_eof=True,stderr=pin(p.stderr),stdout=pin(p.stdout),stdin=pin(request),wall_seconds=time.monotonic()-started),rows=[],optimizer_step_connected=False)
    def save(): (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    save()
    try:
        assert p.returncode==0 and not p.stderr
        pos=0;responses=[]
        while pos<len(p.stdout):
            assert p.stdout[pos:pos+8]==b'HTOWNS01';length=struct.unpack_from('<Q',p.stdout,pos+8)[0];pos+=16;payload=p.stdout[pos:pos+length];assert len(payload)==length;responses.append(payload);pos+=length
        assert len(responses)==len(frames)+len(malformed)+2 and pos==len(p.stdout)
        for index,raw in enumerate(responses):
            magic,version,status,count,length=struct.unpack_from('<5Q',raw);assert magic==int.from_bytes(b'HTPW192R','little') and version==1 and length==len(raw)==40+112*count
            expected_status=100 if len(frames)<=index<len(frames)+len(malformed) else 0;assert status==expected_status
            if expected_status:assert count==0
        assert struct.unpack_from('<Q',responses[-2],24)[0]==0
        native_rows=[]
        for batch,response in zip(batches,responses):
            assert struct.unpack_from('<Q',response,24)[0]==len(batch)
            native_rows.extend(struct.unpack_from('<14Q',response,40+112*j) for j in range(len(batch)))
        assert len(native_rows)==len(cases)
        ctx=decimal.Context(prec=256,Emin=-999999999999999999,Emax=999999999999999999)
        floor=ctx.copy();floor.rounding=decimal.ROUND_FLOOR;ceil=ctx.copy();ceil.rounding=decimal.ROUND_CEILING
        counts=dict(accepted=0,ambiguous=0,invalid=0,exact_rational=0,decimal_enclosure=0,libm_difference=0,underflow=0)
        for i,((b,n),fields) in enumerate(zip(cases,native_rows)):
            rb,rn,status,result,rounded_lower,rounded_upper=fields[:6];assert (rb,rn)==(b,n)
            magnitude=b&(TOP-1);valid=(not b&TOP or magnitude==0) and magnitude<=ONE and n<=0xffffffff
            if not valid:
                assert status==2 and result==rounded_lower==rounded_upper==0;counts['invalid']+=1;continue
            assert status in (0,3);lower=endpoint(fields[6:10]);upper=endpoint(fields[10:14]);assert 0<=lower<=upper<=1
            assert word(float(lower))==rounded_lower and word(float(upper))==rounded_upper
            value=abs(number(b));beta=Fraction.from_float(value)
            if n<=2048:
                exact=beta**n;assert lower<=exact<=upper
                expected=word(float(exact));counts['exact_rational']+=1;oracle='exact_rational'
            else:
                dec=decimal.Decimal.from_float(value);lo=floor.power(dec,decimal.Decimal(n));hi=ceil.power(dec,decimal.Decimal(n))
                dl=decimal_value(lower,ceil);du=decimal_value(upper,floor)
                assert dl<=lo and hi<=du,(i,'enclosure',str(dl),str(lo),str(hi),str(du))
                expected=word(float(ctx.power(dec,decimal.Decimal(n))));counts['decimal_enclosure']+=1;oracle='python_directed_decimal256'
            if status==0:
                assert rounded_lower==rounded_upper==result==expected,(i,b,n,fields,expected);counts['accepted']+=1
            else:
                assert rounded_lower!=rounded_upper and result==0;counts['ambiguous']+=1
            if result==0 and status==0:counts['underflow']+=1
            platform=word(value**n)
            if platform!=expected:counts['libm_difference']+=1
            report['rows'].append(dict(index=i,beta_word=b,exponent=n,status=status,result_word=result,expected_word=expected,oracle=oracle,platform_pow_word=platform,interval=fields[6:14]))
        last=struct.unpack_from('<14Q',responses[-1],40);assert last[:2]==(ONE-1,4294967295) and last[2]==0
        assert a.native.read_bytes()==native
        report.update(status='PASS_NATIVE_PUBLIC_POWER_ENCLOSURES',counts=counts,oracle_backend=decimal.__file__,oracle_source=pin(Path(decimal.__file__).read_bytes()),malformed_frames_rejected=len(malformed),native_unchanged=True,complete_stream_consumed=True,rounding_mode='nearest ties to even; only matching outward bounds accepted')
    except BaseException as error:
        report.update(status='FAIL',error_type=type(error).__name__,error=str(error));save();raise
    save();print(json.dumps({k:v for k,v in report.items() if k!='rows'},sort_keys=True))

if __name__=='__main__':main()
