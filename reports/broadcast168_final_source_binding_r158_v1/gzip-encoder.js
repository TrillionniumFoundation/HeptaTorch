(function gzipFixed(input){
 if(!(input instanceof Uint8Array)||input.length>16777216)throw Error("bounded bytes required");
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const bytes=[31,139,8,0,0,0,0,0,2,255];let bits=0,used=0;
 function write(value,n){for(let k=0;k<n;k++){bits|=((value>>>k)&1)<<used;if(++used===8){bytes.push(bits);bits=0;used=0;}}}
 function reverse(v,n){let r=0;for(let i=0;i<n;i++){r=(r<<1)|(v&1);v>>>=1;}return r;}
 function symbol(s){let code,n;if(s<=143){code=48+s;n=8;}else if(s<=255){code=400+s-144;n=9;}else if(s<=279){code=s-256;n=7;}else{code=192+s-280;n=8;}write(reverse(code,n),n);}
 const heads=new Int32Array(65536);heads.fill(-1);const previous=new Int32Array(input.length);previous.fill(-1);
 function hash(p){return ((input[p]*251+input[p+1])*251+input[p+2])&65535;}
 function insert(p){if(p+2<input.length){const h=hash(p);previous[p]=heads[h];heads[h]=p;}}
 write(3,3);let p=0,literals=0,matches=0,matchedBytes=0,maxDistance=0;
 while(p<input.length){
  let best=0,distance=0;
  if(p+2<input.length){
   let q=heads[hash(p)],tries=0;const available=Math.min(258,input.length-p);
   while(q>=0&&p-q<=32768&&tries++<64){
    if(input[q]===input[p]&&input[q+1]===input[p+1]&&input[q+2]===input[p+2]){
     let n=3;while(n<available&&input[q+n]===input[p+n])n++;
     if(n>best){best=n;distance=p-q;if(n===available)break;}
    }
    q=previous[q];
   }
  }
  if(best>=3){
   let l=0;while(l+1<lb.length&&lb[l+1]<=best)l++;
   symbol(257+l);write(best-lb[l],le[l]);
   let d=0;while(d+1<db.length&&db[d+1]<=distance)d++;
   write(reverse(d,5),5);write(distance-db[d],de[d]);
   for(let j=0;j<best;j++)insert(p+j);p+=best;matches++;matchedBytes+=best;maxDistance=Math.max(maxDistance,distance);
  }else{symbol(input[p]);insert(p);p++;literals++;}
 }
 symbol(256);if(used)bytes.push(bits);
 const table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0);table[i]=c>>>0;}
 let crc=0xffffffff;for(const value of input)crc=(crc>>>8)^table[(crc^value)&255];crc=(crc^0xffffffff)>>>0;
 for(const value of [crc,input.length>>>0])for(let i=0;i<4;i++)bytes.push((value>>>(8*i))&255);
 return {bytes:new Uint8Array(bytes),statistics:{input_bytes:input.length,gzip_bytes:bytes.length,literals,matches,matched_bytes:matchedBytes,max_distance:maxDistance,one_fixed_huffman_block:true}};
})