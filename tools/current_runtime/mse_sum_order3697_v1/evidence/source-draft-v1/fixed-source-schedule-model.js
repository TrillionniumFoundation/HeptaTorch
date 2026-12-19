module.exports = function oracle(words){
const b=new ArrayBuffer(4),d=new DataView(b);
const val=w=>{d.setUint32(0,Number(w),true);return d.getFloat32(0,true);};
const bits=x=>{d.setFloat32(0,x,true);return BigInt(d.getUint32(0,true));};
const add=(a,c)=>{if((a&0x7fffffffn)>0x7f800000n)return a|0x400000n;if((c&0x7fffffffn)>0x7f800000n)return c|0x400000n;if((a&0x7fffffffn)===0x7f800000n&&(c&0x7fffffffn)===0x7f800000n&&a!==c)return 0xffc00000n;return bits(val(a)+val(c));};
function multi(size,width){const power=Math.max(4,Math.floor((size>1?Math.ceil(Math.log2(size)):0)/4)),step=2**power;
const acc=Array.from({length:4},()=>Array.from({length:4},()=>Array(width).fill(0n)));let i=0;
const load=()=>{for(let k=0;k<4;k++)for(let lane=0;lane<width;lane++)acc[0][k][lane]=add(acc[0][k][lane],words[(i*4+k)*width+lane]);i++;};
while(i+step<=size){for(let j=0;j<step;j++)load();for(let j=1;j<4;j++){for(let k=0;k<4;k++)for(let lane=0;lane<width;lane++){acc[j][k][lane]=add(acc[j][k][lane],acc[j-1][k][lane]);acc[j-1][k][lane]=0n;}const mask=(step-1)*2**(j*power);if((BigInt(i)&BigInt(mask))!==0n)break;}}
while(i<size)load();
for(let j=1;j<4;j++)for(let k=0;k<4;k++)for(let lane=0;lane<width;lane++)acc[0][k][lane]=add(acc[0][k][lane],acc[j][k][lane]);
return acc[0];}
if(words.length<8){const q=Math.floor(words.length/4),p=multi(q,1);for(let i=q*4;i<words.length;i++)p[0][0]=add(p[0][0],words[i]);for(let k=1;k<4;k++)p[0][0]=add(p[0][0],p[k][0]);return add(0n,p[0][0]);}
const vectors=Math.floor(words.length/8),q=Math.floor(vectors/4),p=multi(q,8);let i=q*4;
for(;i<vectors;i++)for(let lane=0;lane<8;lane++)p[0][lane]=add(p[0][lane],words[i*8+lane]);
for(let k=1;k<4;k++)for(let lane=0;lane<8;lane++)p[0][lane]=add(p[0][lane],p[k][lane]);
let a=0n;for(let k=i*8;k<words.length;k++)a=add(a,words[k]);
for(const partial of p[0])a=add(partial,a);
return add(0n,a);
};
