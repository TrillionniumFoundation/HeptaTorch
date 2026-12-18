function fixedGzipBytes(input){
 const out=[31,139,8,0,0,0,0,0,0,255];let hold=0,n=0;
 function bits(v,k){hold|=v<<n;n+=k;while(n>=8){out.push(hold&255);hold>>>=8;n-=8;}}
 function rev(v,k){let r=0;for(let i=0;i<k;i++){r=(r<<1)|(v&1);v>>>=1;}return r;}
 function sym(s){if(s<144)bits(rev(s+48,8),8);else if(s<256)bits(rev(s-144+400,9),9);else if(s<280)bits(rev(s-256,7),7);else bits(rev(s-280+192,8),8);}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const head=new Int32Array(65536);head.fill(-1);const prev=new Int32Array(32768);prev.fill(-1);
 function hash(p){return ((input[p]*251+input[p+1])*251+input[p+2])&65535;}
 function insert(p){if(p+2<input.length){let h=hash(p);prev[p&32767]=head[h];head[h]=p;}}
 bits(3,3);
 for(let p=0;p<input.length;){
  let best=0,dist=0;
  if(p+2<input.length){
   let q=head[hash(p)],steps=0,max=Math.min(258,input.length-p);
   while(q>=0&&p-q<=32768&&q<p&&steps++<48){
    if(input[q]===input[p]&&input[q+best]===input[p+best]){
     let l=0;while(l<max&&input[q+l]===input[p+l])l++;
     if(l>=3&&l>best){best=l;dist=p-q;if(best===max)break;}
    }
    let next=prev[q&32767];if(next>=q)break;q=next;
   }
  }
  if(best>=3){
   let k=0;while(k<28&&lb[k+1]<=best)k++;sym(257+k);if(le[k])bits(best-lb[k],le[k]);
   let d=0;while(d<29&&db[d+1]<=dist)d++;bits(rev(d,5),5);if(de[d])bits(dist-db[d],de[d]);
   for(let j=0;j<best;j++)insert(p+j);p+=best;
  }else{sym(input[p]);insert(p);p++;}
 }
 sym(256);if(n)out.push(hold&255);
 let crc=0xffffffff;for(const b of input){crc^=b;for(let j=0;j<8;j++)crc=(crc>>>1)^((crc&1)?0xedb88320:0);}crc=(crc^0xffffffff)>>>0;
 for(let k=0;k<4;k++)out.push((crc>>>(k*8))&255);
 for(let k=0;k<4;k++)out.push((input.length>>>(k*8))&255);
 return new Uint8Array(out);
}
function base64EncodeBytes(a){const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";const pieces=[];for(let p=0;p<a.length;p+=3072){let s="",end=Math.min(a.length,p+3072);for(let i=p;i<end;i+=3){const n=(a[i]<<16)|((a[i+1]||0)<<8)|(a[i+2]||0);s+=abc[(n>>>18)&63]+abc[(n>>>12)&63]+(i+1<a.length?abc[(n>>>6)&63]:"=")+(i+2<a.length?abc[n&63]:"=");}pieces.push(s);}return pieces.join("");}
