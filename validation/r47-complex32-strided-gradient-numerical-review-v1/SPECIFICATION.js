function binary16Specification() {
 const lattice=Array.from({length:0x7c00},(_,w)=>{const e=w>>>10,f=w&1023;return e===0?f:(1024+f)*2**(e-1);});
 const nan=w=>(w&32767)>31744;
 function sum(a,b) {
  if(!Number.isInteger(a)||a<0||a>65535||!Number.isInteger(b)||b<0||b>65535)throw Error("F16 input domain");
  const am=a&32767,bm=b&32767;
  if(nan(b))return b|512;
  if(nan(a))return a|512;
  if(am===31744&&bm===31744&&((a^b)&32768))return 65024;
  if(am===31744)return a;
  if(bm===31744)return b;
  const exact=(a&32768?-1:1)*lattice[am]+(b&32768?-1:1)*lattice[bm];
  if(exact===0)return a===32768&&b===32768?32768:0;
  const sign=exact<0?32768:0,v=Math.abs(exact);
  if(!Number.isSafeInteger(v))throw Error("integer lattice precision");
  if(v>=65520*2**24)return sign|31744;
  let lo=0,hi=31743;
  while(lo<hi){const m=(lo+hi+1)>>>1;if(lattice[m]<=v)lo=m;else hi=m-1;}
  if(lattice[lo]===v||lo===31743)return sign|lo;
  const dl=v-lattice[lo],du=lattice[lo+1]-v;
  return sign|(dl<du?lo:du<dl?lo+1:(lo&1)?lo+1:lo);
 }
 const packed=(a,b)=>BigInt(sum(Number(a&65535n),Number(b&65535n)))|(BigInt(sum(Number((a>>16n)&65535n),Number((b>>16n)&65535n)))<<16n);
 const power=e=>{const w=lattice.indexOf(2**(e+24));if(w<0)throw Error("unrepresentable power");return w;};
 return {sum,packed,power,nan,quiet:w=>nan(w)&&!!(w&512)};
}
