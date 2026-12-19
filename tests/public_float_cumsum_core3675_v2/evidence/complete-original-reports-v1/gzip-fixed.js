// Deterministic gzip encoder used for these complete original reports.
export default function gzipFixed(a) {
 const out=[31,139,8,0,0,0,0,0,0,255];let acc=0,held=0;
 function bits(v,n){acc|=v<<held;held+=n;while(held>=8){out.push(acc&255);acc>>>=8;held-=8;}}
 function rev(v,n){let r=0;for(let i=0;i<n;i++){r=(r<<1)|(v&1);v>>>=1;}return r;}
 function lit(c){let v,n;if(c<=143){v=48+c;n=8;}else if(c<=255){v=400+c-144;n=9;}else if(c<=279){v=c-256;n=7;}else{v=192+c-280;n=8;}bits(rev(v,n),n);}
 const lb=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258];
 const le=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0];
 const db=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
 const de=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
 const head=new Int32Array(65536),prev=new Int32Array(a.length);head.fill(-1);prev.fill(-1);
 function hash(p){return ((a[p]*251)^(a[p+1]*31)^a[p+2])&65535;}
 function add(p){if(p+2<a.length){const h=hash(p);prev[p]=head[h];head[h]=p;}}
 bits(1,1);bits(1,2);
 let p=0;while(p<a.length){let best=2,distance=0;
  if(p+2<a.length){let c=head[hash(p)],tries=0;const low=Math.max(0,p-32768),limit=Math.min(258,a.length-p);
   while(c>=low&&c<p&&tries++<64){if(a[c]===a[p]&&a[c+1]===a[p+1]&&a[c+best]===a[p+best]){let n=2;while(n<limit&&a[c+n]===a[p+n])n++;if(n>best){best=n;distance=p-c;if(n===limit)break;}}c=prev[c];}
  }
  if(best>=3){let i=lb.length-1;while(lb[i]>best)i--;lit(257+i);bits(best-lb[i],le[i]);let j=db.length-1;while(db[j]>distance)j--;bits(rev(j,5),5);bits(distance-db[j],de[j]);for(let k=0;k<best;k++)add(p+k);p+=best;}
  else{lit(a[p]);add(p);p++;}
 }
 lit(256);if(held)out.push(acc&255);
 const table=new Uint32Array(256);for(let i=0;i<256;i++){let c=i;for(let j=0;j<8;j++)c=(c>>>1)^((c&1)?0xedb88320:0);table[i]=c>>>0;}
 let crc=0xffffffff;for(const b of a)crc=(crc>>>8)^table[(crc^b)&255];crc=(crc^0xffffffff)>>>0;
 for(const v of [crc,a.length>>>0])for(let k=0;k<4;k++)out.push((v>>>(k*8))&255);
 return new Uint8Array(out);
};
