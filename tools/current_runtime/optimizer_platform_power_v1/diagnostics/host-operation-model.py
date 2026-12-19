#!/usr/bin/env python3
"""Finite positive integer-power operation graph from the MIT Arm v23.01 implementation.

This host diagnostic spells out the x86 FMA operation order. Production code
will use HIA integer-backed binary64 operations, including its existing FMA.
"""
import ctypes,json,re,struct
from pathlib import Path
R=Path(__file__).resolve().parent.parent
MASK=(1<<64)-1
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
def value(x):return struct.unpack('<d',struct.pack('<Q',x&MASK))[0]
L=(R/'official-arm/pow-log-data.c').read_text()
LOG=[tuple(float.fromhex(x.strip()) for x in m) for m in re.findall(r'^A\(([^,]+),([^,]+),([^\)]+)\)',L,re.M)]
assert len(LOG)==128
E=(R/'official-arm/exp-data.c').read_text().split('.tab = {',1)[1].split('#elif N == 128',1)[1].split('#elif N == 256',1)[0]
EW=[int(x,16) for x in re.findall(r'0x[0-9a-f]+',E)];assert len(EW)==256
A=[-.5,float.fromhex('0x1.555555555556p-2')*-2,float.fromhex('-0x1.0000000000006p-2')*-2,float.fromhex('0x1.999999959554ep-3')*4,float.fromhex('-0x1.555555529a47ap-3')*4,float.fromhex('0x1.2495b9b4845e9p-3')*-8,float.fromhex('-0x1.0002b8b263fc3p-3')*-8]
C=[float.fromhex(x) for x in ('0x1.ffffffffffdbdp-2','0x1.555555555543cp-3','0x1.55555cf172b91p-5','0x1.1111167a4d017p-7')]
LNHI=float.fromhex('0x1.62e42fefa3800p-1');LNLO=float.fromhex('0x1.ef35793c76730p-45')
INV=float.fromhex('0x1.71547652b82fep0')*128;NH=float.fromhex('-0x1.62e42fefa0000p-8');NL=float.fromhex('-0x1.cf79abc9e3b3ap-47');SHIFT=float.fromhex('0x1.8p52')
lib=ctypes.CDLL('libm.so.6');fma=lib.fma;fma.argtypes=[ctypes.c_double]*3;fma.restype=ctypes.c_double
def log_pair(ix):
 tmp=(ix-0x3fe6955500000000)&MASK;i=(tmp>>45)&127;k=(tmp-(1<<64) if tmp>>63 else tmp)>>52
 iz=(ix-(tmp&0xfff0000000000000))&MASK;z=value(iz);invc,logc,logtail=LOG[i]
 r=fma(z,invc,-1.0);t1=fma(float(k),LNHI,logc);t2=t1+r;lo1=fma(float(k),LNLO,logtail);lo2=(t1-t2)+r
 ar=A[0]*r;ar2=r*ar;ar3=r*ar2;hi=t2+ar2;lo3=fma(ar,r,-ar2);lo4=(t2-hi)+ar2
 u1=fma(r,A[2],A[1]);u2=fma(r,A[4],A[3]);u3=fma(r,A[6],A[5]);u4=fma(ar2,u3,u2);co=fma(ar2,u4,u1)
 lo=fma(ar3,co,((lo1+lo2)+lo3)+lo4);y=hi+lo;return y,(hi-y)+lo
def exp_pair(x,xtail):
 abstop=(word(x)>>52)&2047
 if abstop<969:return 1.0+x
 if abstop>=1033:return 0.0 if x<0 else float('inf')
 special=abstop>=1032
 kd=fma(INV,x,SHIFT);ki=word(kd);kd-=SHIFT
 r=fma(kd,NL,fma(kd,NH,x))+xtail;idx=2*(ki%128);sbits=(EW[idx+1]+(ki<<45))&MASK;tail=value(EW[idx])
 r2=r*r;c23=fma(r,C[1],C[0]);c45=fma(r,C[3],C[2]);tmp=fma(r2*r2,c45,fma(r2,c23,tail+r))
 if not special:
  scale=value(sbits);return fma(scale,tmp,scale)
 if not (ki&0x80000000):
  scale=value(sbits-(1009<<52));return float.fromhex('0x1p1009')*fma(scale,tmp,scale)
 sbits=(sbits+(1022<<52))&MASK;scale=value(sbits);product=scale*tmp;y=scale+product
 if abs(y)<1.0:
  one=-1.0 if y<0 else 1.0;lo=(scale-y)+product;hi=one+y;lo=((one-hi)+y)+lo;y=(hi+lo)-one
  if y==0:y=value(sbits&(1<<63))
 return float.fromhex('0x1p-1022')*y
def power(beta,exponent):
 magnitude=beta&0x7fffffffffffffff
 if magnitude>0x3ff0000000000000 or (beta>>63 and magnitude) or exponent>0xffffffff:return 2,0
 if exponent==0:return 0,word(1.0)
 if magnitude==0:return 0,0
 ix=beta
 if ix>>52==0:ix=(word(value(ix)*float.fromhex('0x1p52'))-(52<<52))&MASK
 hi,lo=log_pair(ix);y=float(exponent);ehi=y*hi;elo=fma(y,lo,fma(y,hi,-ehi))
 return 0,word(exp_pair(ehi,elo))
def main():
 import argparse
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--oracle',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 src=a.oracle;original=json.loads(src.read_text());rows=[]
 for r in original['rows']:
  status,result=power(r['beta_word'],r['exponent']);wanted_status=2 if r['status']==2 else 0
  expected=r['platform_pow_word'] if wanted_status==0 else 0
  if (status,result)!=(wanted_status,expected):rows.append(dict(index=r['index'],beta_word=r['beta_word'],exponent=r['exponent'],status=status,result=result,expected_status=wanted_status,expected=expected))
 report=dict(status='PASS_ALL_PLATFORM_WORDS' if not rows else 'FAIL',cases=len(original['rows']),differences=rows,negative_zero_contract='canonical positive zero for beta power, identical to existing pow192 contract',HIA_executed=False,fixed_Torch_qualified=False)
 a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='differences'}));print(json.dumps(rows[:20]))
if __name__=='__main__':main()
