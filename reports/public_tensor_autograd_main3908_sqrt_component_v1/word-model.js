function createMain3908SqrtWordModel(){
"use strict";
const MASK=0xffffffffn,SIGN=0x80000000n,INF=0x7f800000n,QNAN=0x7fc00000n;
function word(x){if(!Number.isSafeInteger(x)||x<0||x>0xffffffff)throw Error("binary32 word");return BigInt(x);}
function out(x){return Number(x&MASK);}
function shrjam(a,n){if(n===0n)return a;if(n>=64n)return a===0n?0n:1n;return(a>>n)|((a&((1n<<n)-1n))===0n?0n:1n);}
function packf(sign,e,m){
 if(m===0n)return out(sign);
 let steps=0;while(m>=134217728n){if(++steps>64)throw Error("pack normalization bound");m=shrjam(m,1n);e++;}
 while(m<67108864n){if(++steps>128)throw Error("pack lower normalization bound");m<<=1n;e--;}
 if(e<898n){m=shrjam(m,898n-e);e=898n;}
 const rest=m&7n;let sig=m>>3n;
 if(rest>4n||(rest===4n&&(sig&1n)!==0n))sig++;
 if(sig>=16777216n){sig>>=1n;e++;}
 if(e>=1152n)return out(sign|INF);
 return out(sign|(sig>=8388608n?((e-897n)<<23n)|(sig&8388607n):sig));
}
function normalized(w){
 let e=(w>>23n)&255n,m=w&8388607n;
 if(e!==0n)m|=8388608n;else e=1n;
 e+=897n;let steps=0;
 while(m<8388608n){if(m===0n||++steps>23)throw Error("nonzero binary32 normalization");m<<=1n;e--;}
 return{e,m};
}
function isqrt64(n){
 if(n<0n||n>0xffffffffffffffffn)throw Error("isqrt64 input");
 let rest=n,result=0n,bit=1n<<62n,steps=0;
 while(bit>rest){bit>>=2n;if(++steps>32)throw Error("isqrt initial bound");}
 steps=0;while(bit!==0n){if(++steps>32)throw Error("isqrt loop bound");const trial=result+bit;if(rest>=trial){rest-=trial;result=(result>>1n)+bit;}else result>>=1n;bit>>=2n;}
 return result;
}
function sqrtWord(x){
 const w=word(x),a=w&0x7fffffffn;
 if(a>INF)return out(QNAN);
 if(a===0n)return out(w);
 if((w&SIGN)!==0n)return out(QNAN);
 if(a===INF)return out(w);
 let {e,m}=normalized(w);
 if((e&1n)!==0n){m<<=1n;e--;}
 const radicand=m<<29n,root=isqrt64(radicand),sticky=root*root===radicand?root:root|1n;
 return packf(0n,(e>>1n)+512n,sticky);
}
function mulWord(x,y){
 const a=word(x),b=word(y),s=(a^b)&SIGN,aa=a&0x7fffffffn,bb=b&0x7fffffffn;
 if(aa>INF||bb>INF)return out(QNAN);
 if(aa===INF||bb===INF)return out(aa===0n||bb===0n?QNAN:s|INF);
 if(aa===0n||bb===0n)return out(s);
 const A=normalized(a),B=normalized(b);return packf(s,A.e+B.e-1024n,shrjam(A.m*B.m,20n));
}
function divWord(x,y){
 const a=word(x),b=word(y),s=(a^b)&SIGN,aa=a&0x7fffffffn,bb=b&0x7fffffffn;
 if(aa>INF||bb>INF)return out(QNAN);
 if(aa===INF)return out(bb===INF?QNAN:s|INF);
 if(bb===INF)return out(s);
 if(bb===0n)return out(aa===0n?QNAN:s|INF);
 if(aa===0n)return out(s);
 const A=normalized(a),B=normalized(b);let e=A.e+1024n-B.e,m=A.m;
 if(m<B.m){m<<=1n;e--;}
 const n=m<<26n,q=n/B.m,r=n%B.m;
 return packf(s,e,r===0n?q:q|1n);
}
function bits(value){
 if(typeof value!=="number"||!Number.isFinite(value)||!Object.is(Math.fround(value),value))throw Error("finite exact binary32 literal");
 const d=new DataView(new ArrayBuffer(4));d.setFloat32(0,value,true);return d.getUint32(0,true);
}
function value(x){const d=new DataView(new ArrayBuffer(4));d.setUint32(0,Number(word(x)),true);return d.getFloat32(0,true);}
function hexWords(xs){return xs.map(x=>{let w=Number(word(x));return [0,8,16,24].map(s=>((w>>>s)&255).toString(16).padStart(2,"0")).join("");}).join("");}
function dyadic(x){const w=word(x),a=w&0x7fffffffn,e=Number((a>>23n)&255n),m=a&8388607n;if(e===255)throw Error("finite dyadic");return{negative:(w&SIGN)!==0n,n:e===0?m:m|8388608n,e:e===0?-149:e-150};}
function cmp(n,a,m,b){const e=Math.min(a,b),x=n<<BigInt(a-e),y=m<<BigInt(b-e);return x<y?-1:x>y?1:0;}
function roundRatio(n,d,p,negative){
 if(n<0n||d<=0n||!Number.isSafeInteger(p))throw Error("positive exact ratio");
 const sign=negative?0x80000000:0;if(n===0n)return sign;
 let e=n.toString(2).length-d.toString(2).length+p;
 if(cmp(n,p,d,e)<0)e--;
 if(cmp(n,p,d,e+1)>=0)e++;
 if(e>127)return (sign+0x7f800000)>>>0;
 const scale=e<-126?149:23-e;
 let nn=n,dd=d,k=p+scale;if(k>=0)nn<<=BigInt(k);else dd<<=BigInt(-k);
 let q=nn/dd,r=nn%dd;const twice=r*2n;if(twice>dd||(twice===dd&&(q&1n)!==0n))q++;
 if(e<-126)return (sign+Number(q))>>>0;
 if(q>=16777216n){q>>=1n;e++;}
 if(e>127)return (sign+0x7f800000)>>>0;
 return (sign+((e+127)*8388608)+Number(q&8388607n))>>>0;
}
function exactSqrtReference(x){
 const w=Number(word(x)),a=w&0x7fffffff;
 if(a>0x7f800000)return 0x7fc00000;
 if(a===0)return w;
 if(w>=0x80000000)return 0x7fc00000;
 if(a===0x7f800000)return w;
 const X=dyadic(w);let lo=0,hi=0x7f7fffff,steps=0;
 while(lo<hi){if(++steps>31)throw Error("sqrt bisection bound");const mid=Math.floor((lo+hi+1)/2),v=dyadic(mid);if(cmp(v.n*v.n,2*v.e,X.n,X.e)<=0)lo=mid;else hi=mid-1;}
 const L=dyadic(lo),H=dyadic(lo+1),e=Math.min(L.e,H.e);
 const sum=(L.n<<BigInt(L.e-e))+(H.n<<BigInt(H.e-e));
 const side=cmp(X.n,X.e,sum*sum,2*(e-1));
 return side<0?lo:side>0?lo+1:(lo&1)===0?lo:lo+1;
}
function exactMulReference(a,b){
 const A=dyadic(a),B=dyadic(b);return roundRatio(A.n*B.n,1n,A.e+B.e,A.negative!==B.negative);
}
function exactDivReference(a,b){
 const A=dyadic(a),B=dyadic(b);if(B.n===0n)throw Error("finite denominator reference excludes zero");return roundRatio(A.n,B.n,A.e-B.e,A.negative!==B.negative);
}
function exactAddReference(a,b){
 const A=dyadic(a),B=dyadic(b),e=Math.min(A.e,B.e);
 const n=(A.negative?-A.n:A.n)<<BigInt(A.e-e),m=(B.negative?-B.n:B.n)<<BigInt(B.e-e),s=n+m;
 if(s===0n)return A.n===0n&&B.n===0n&&A.negative&&B.negative?0x80000000:0;
 return roundRatio(s<0n?-s:s,1n,e,s<0n);
}
return{sqrtWord,mulWord,divWord,bits,value,hexWords,exactSqrtReference,exactMulReference,exactDivReference,exactAddReference,
 scope:"NON_NATIVE bounded mathematical source model; no native HIA or Torch invocation, no runtime qualification"};
}
