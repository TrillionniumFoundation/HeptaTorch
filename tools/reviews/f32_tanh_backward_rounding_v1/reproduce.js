"use strict";
// Exact arithmetic reproducer for the retained 3395 strict failure.
const result = (()=>{
function parse(bits){let s=(bits>>>31)?-1n:1n,ex=(bits>>>23)&255,frac=bits&8388607;if(ex===255)throw Error("nonfinite");return {n:s*BigInt(ex?8388608+frac:frac),e:ex?ex-150:-149};}
function plus(a,b){let e=Math.min(a.e,b.e);return {n:(a.n<<BigInt(a.e-e))+(b.n<<BigInt(b.e-e)),e};}
function times(a,b){return {n:a.n*b.n,e:a.e+b.e};}
function nearest(n,shift){if(shift<=0)return n<<BigInt(-shift);let s=BigInt(shift),q=n>>s,r=n-(q<<s),half=1n<<(s-1n);return q+(r>half||(r===half&&(q&1n))?1n:0n);}
function word(a){const sign=a.n<0?0x80000000:0,n=a.n<0?-a.n:a.n;if(!n)return sign;let len=n.toString(2).length,E=len-1+a.e;if(E>127)return (sign|0x7f800000)>>>0;let m;if(E< -126){m=nearest(n,-a.e-149);if(m>=8388608n)return (sign|0x00800000)>>>0;return (sign|Number(m))>>>0;}m=nearest(n,len-24);if(m===16777216n){m>>=1n;E++;}if(E>127)return (sign|0x7f800000)>>>0;return (sign|((E+127)<<23)|(Number(m)-8388608))>>>0;}
const controls=[[{n:16777217n,e:-24},0x3f800000],[{n:16777219n,e:-24},0x3f800002],[{n:1n,e:-150},0],[{n:3n,e:-150},2],[{n:-3n,e:-150},0x80000002],[{n:0xffffffn,e:104},0x7f7fffff],[{n:0x1ffffffn,e:103},0x7f800000]];
for(const [exact,expected] of controls)if(word(exact)!==expected)throw Error("IEEE round-to-nearest-even control");
const neg=a=>({n:-a.n,e:a.e}),hex=x=>"0x"+(x>>>0).toString(16).padStart(8,"0"),one=parse(0x3f800000);
const ys=[0x3dfeacc9,0xbe7acbf5,0x3eec9a9f,0x3f22991f,0xbf0dfa3f,0x3eb77a9f],gs=[{n:1n,e:-2},{n:-1n,e:-3},{n:-11n,e:-5},{n:11n,e:-4},{n:-21n,e:-5},{n:-29n,e:-5}],native=[0x3e7c0a93,0xbdf0a4d0,0xbe8a6a30,0x3ed1ff8a,0xbee8a721,0xbf4a34e1],oracle=[...native.slice(0,5),0xbf4a34e0];
const cases=ys.map((y,i)=>{const a=parse(y),square=times(a,a),roundedSquare=word(square),exactComplement=plus(one,neg(square)),fusedComplement=word(exactComplement),splitComplement=word(plus(one,neg(parse(roundedSquare)))),fused=word(times(gs[i],parse(fusedComplement))),split=word(times(gs[i],parse(splitComplement)));return {index:i,y:hex(y),upstream_gradient:{numerator:gs[i].n.toString(),power_of_two:gs[i].e},exact_y_squared:{numerator:square.n.toString(),power_of_two:square.e},rounded_y_squared:hex(roundedSquare),exact_one_minus_y_squared:{numerator:exactComplement.n.toString(),power_of_two:exactComplement.e},fused_derivative:hex(fusedComplement),split_derivative:hex(splitComplement),fused_gradient:hex(fused),split_gradient:hex(split),actual_native:hex(native[i]),original_Torch:hex(oracle[i]),split_reproduces_observed_native:split===native[i],fused_reproduces_original_Torch:fused===oracle[i]};});
return {schema:"heptatorch.f32-tanh-backward.exact-rounding-analysis.v1",arithmetic:"BigInt exact dyadic rationals; independent round-to-nearest ties-to-even binary32 encoding",inputs_source:"Original 3395 nonleaf16 strict failure; original source and results retained in fcbf2d6d8d0b991d61799afb296d1fbad3cbaea6",all_split_match:cases.every(x=>x.split_reproduces_observed_native),all_fused_match:cases.every(x=>x.fused_reproduces_original_Torch),cases};
})();
if (!result.all_split_match || !result.all_fused_match) throw new Error("original observations not reproduced");
console.log(JSON.stringify(result, null, 2));
