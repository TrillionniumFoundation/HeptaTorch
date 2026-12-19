function gzipFixedExact(input) {
 if(!(input instanceof Uint8Array)||input.length>33554432) throw Error("bounded full gzip input");
 const out=[31,139,8,0,0,0,0,0,0,255]; let acc=0,nbits=0;
 function bits(value,width){if(width<0||width>16||value<0||value>=2**width)throw Error("deflate bit field");acc|=value<<nbits;nbits+=width;while(nbits>=8){out.push(acc&255);acc>>>=8;nbits-=8;}}
 function reverse(value,width){let r=0;for(let k=0;k<width;k++){r=(r<<1)|(value&1);value>>>=1;}return r;}
 function literal(symbol){if(symbol<0||symbol>287)throw Error("fixed symbol");let c,w;if(symbol<144){c=48+symbol;w=8;}else if(symbol<256){c=400+symbol-144;w=9;}else if(symbol<280){c=symbol-256;w=7;}else{c=192+symbol-280;w=8;}bits(reverse(c,w),w);}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const head=new Int32Array(65536);head.fill(-1);const prev=new Int32Array(input.length);prev.fill(-1);
 const hash=i=>((input[i]*251+input[i+1])*251+input[i+2])&65535;
 function insert(i){if(i+2<input.length){const h=hash(i);prev[i]=head[h];head[h]=i;}}
 bits(3,3);
 for(let i=0;i<input.length;){
  let best=0,distance=0;
  if(i+2<input.length){const max=Math.min(258,input.length-i);let p=head[hash(i)],steps=0;
   while(p>=0&&i-p<=32768&&steps++<128){
    if(input[p]===input[i]&&input[p+1]===input[i+1]&&input[p+2]===input[i+2]&&(best<max&&input[p+best]===input[i+best])){
     let n=3;while(n<max&&input[p+n]===input[i+n])n++;
     if(n>best){best=n;distance=i-p;if(n===max)break;}
    }
    p=prev[p];
   }
  }
  if(best>=3){let lc=0;while(lc+1<lb.length&&lb[lc+1]<=best)lc++;literal(257+lc);bits(best-lb[lc],le[lc]);
   let dc=0;while(dc+1<db.length&&db[dc+1]<=distance)dc++;bits(reverse(dc,5),5);bits(distance-db[dc],de[dc]);
   for(let j=0;j<best;j++)insert(i+j);i+=best;
  }else{literal(input[i]);insert(i);i++;}
 }
 literal(256);if(nbits){out.push(acc&255);acc=0;nbits=0;}
 const table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0);table[i]=c>>>0;}
 let crc=0xffffffff;for(const b of input)crc=(crc>>>8)^table[(crc^b)&255];crc=(crc^0xffffffff)>>>0;
 for(const value of [crc,input.length>>>0])for(let j=0;j<4;j++)out.push((value>>>(8*j))&255);
 return Uint8Array.from(out);
}
