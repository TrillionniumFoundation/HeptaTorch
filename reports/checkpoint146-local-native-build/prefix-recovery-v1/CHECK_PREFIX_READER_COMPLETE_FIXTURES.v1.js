function(C,U){
"use strict";
function need(x,m){if(!x)throw Error(m);}
const rows=[];function pass(name,body){const detail=body();rows.push({name,status:"PASS",detail});}
function rejects(name,body){let error=null;try{body();}catch(e){error=String(e);}need(error!==null,"mutant accepted: "+name);rows.push({name,status:"REJECTED",error});}
function cat(...aa){const n=aa.reduce((s,a)=>s+a.length,0),out=new Uint8Array(n);let p=0;for(const a of aa){out.set(a,p);p+=a.length;}return out;}
function u32(n){return Uint8Array.from([n&255,n>>>8&255,n>>>16&255,n>>>24&255]);}
function writer(){let a=[],p=0;return {bits(v,n){for(let i=0;i<n;i++){a[p>>>3]=(a[p>>>3]||0)|(((v>>>i)&1)<<(p&7));p++;}},code(v,n){for(let i=n-1;i>=0;i--){a[p>>>3]=(a[p>>>3]||0)|(((v>>>i)&1)<<(p&7));p++;}},get(){return Uint8Array.from(a);}};}
function fs(w,s){if(s<144)w.code(48+s,8);else if(s<256)w.code(400+s-144,9);else if(s<280)w.code(s-256,7);else w.code(192+s-280,8);}
function gz(d,plain,optional=false){let header=Uint8Array.from([31,139,8,optional?30:0,0,0,0,0,0,255]);if(optional){header=cat(header,Uint8Array.from([3,0,7,8,9]),U.bytes("fixture.bin\0comment\0"));const h=C.crc32(header);header=cat(header,Uint8Array.from([h&255,h>>>8&255]));}return cat(header,d,u32(C.crc32(plain)),u32(plain.length));}
function zlib(d,plain){let a=1,b=0;for(const q of plain){a=(a+q)%65521;b=(b+a)%65521;}return cat(Uint8Array.from([120,1]),d,Uint8Array.from([b>>>8,b&255,a>>>8,a&255]));}
function stored(plain){const n=plain.length;return cat(Uint8Array.from([1,n&255,n>>>8,~n&255,~n>>>8&255]),plain);}
const first=U.bytes("prefix safety"),sd=stored(first),fixtures=[{name:"stored",plain:first,d:sd}];
const fw=writer();fw.bits(3,3);for(const b of U.bytes("abc"))fs(fw,b);fs(fw,260);fw.code(2,5);fs(fw,256);fixtures.push({name:"fixed-overlap-backreference",plain:U.bytes("abcabcabc"),d:fw.get()});
const dw=writer();dw.bits(5,3);dw.bits(0,5);dw.bits(0,5);dw.bits(14,4);const ord=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],cl=new Array(19).fill(0);cl[0]=1;cl[1]=2;cl[18]=2;for(let i=0;i<18;i++)dw.bits(cl[ord[i]],3);dw.code(3,2);dw.bits(54,7);dw.code(2,2);dw.code(3,2);dw.bits(127,7);dw.code(3,2);dw.bits(41,7);dw.code(2,2);dw.code(2,2);for(let i=0;i<3;i++)dw.code(0,1);dw.code(1,1);fixtures.push({name:"dynamic-huffman",plain:U.bytes("AAA"),d:dw.get()});
let cuts=0;for(const f of fixtures){pass(f.name+"-original-strict-zlib-crosscheck",()=>{const a=U.inflate(zlib(f.d,f.plain),f.plain.length);need(U.to64(a)===U.to64(f.plain),"strict oracle differs");return{bytes:a.length,raw_deflate_base64:U.to64(f.d)};});for(const opt of [false,true])pass(f.name+(opt?"-optional-header":"-plain-header"),()=>{const g=gz(f.d,f.plain,opt),full=C.gzipPrefix(g,f.plain.length);need(full.gzip_CRC32_ISIZE_single_stream_EOF_verified&&U.to64(full.output)===U.to64(f.plain),"full gzip differs");for(let k=0;k<g.length;k++){const p=C.gzipPrefix(g.subarray(0,k),f.plain.length);need(!p.gzip_stream_complete&&!p.gzip_CRC32_ISIZE_single_stream_EOF_verified&&p.stop!==null,"incomplete stream labelled full");need(p.decoded_bytes<=f.plain.length,"prefix length");for(let i=0;i<p.output.length;i++)need(p.output[i]===f.plain[i],"invalid complete decoded prefix");cuts++;}return{gzip_bytes:g.length,every_byte_prefix_checked:true};});}
const good=gz(sd,first),mut=(off,value)=>{const a=good.slice();a[off]=value;return a;};
rejects("gzip-reserved-flags",()=>C.gzipPrefix(mut(3,224),first.length));
rejects("gzip-wrong-method",()=>C.gzipPrefix(mut(2,7),first.length));
rejects("gzip-corrupt-CRC32",()=>C.gzipPrefix(mut(good.length-8,good[good.length-8]^1),first.length));
rejects("gzip-corrupt-ISIZE",()=>C.gzipPrefix(mut(good.length-4,0),first.length));
rejects("gzip-trailing-byte",()=>C.gzipPrefix(cat(good,Uint8Array.from([0])),first.length));
rejects("gzip-second-stream",()=>C.gzipPrefix(cat(good,good),first.length));
rejects("stored-LEN-NLEN",()=>C.gzipPrefix(mut(13,good[13]^1),first.length));
rejects("exact-complete-output-size",()=>C.gzipPrefix(good,first.length+1));
rejects("decoded-cap-overflow",()=>C.gzipPrefix(good,first.length-1));
rejects("reserved-block-type",()=>C.gzipPrefix(gz(Uint8Array.from([7]),new Uint8Array()),0));
const iw=writer();iw.bits(3,3);fs(iw,257);iw.code(0,5);fs(iw,256);
rejects("backreference-before-output",()=>C.gzipPrefix(gz(iw.get(),U.bytes("AAA")),3));
const oh=gz(sd,first,true);oh[10+5+20]^=1;
rejects("optional-header-CRC16",()=>C.gzipPrefix(oh,first.length));
function badTree(length){const w=writer();w.bits(5,3);w.bits(0,5);w.bits(0,5);w.bits(14,4);const c=new Array(19).fill(0);c[0]=c[1]=c[18]=length;for(let i=0;i<18;i++)w.bits(c[ord[i]],3);return gz(w.get(),new Uint8Array());}
rejects("oversubscribed-Huffman-tree",()=>C.gzipPrefix(badTree(1),0));
rejects("incomplete-code-length-tree",()=>C.gzipPrefix(badTree(2),0));
function header(name,n){const a=new Uint8Array(512);function put(p,s){a.set(U.bytes(s),p);}put(0,name);put(100,"0000600\0");put(108,"0000000\0");put(116,"0000000\0");put(124,n.toString(8).padStart(11,"0")+"\0");put(136,"00000000000\0");put(148,"        ");a[156]=48;put(257,"ustar\0");put(263,"00");let sum=0;for(const b of a)sum+=b;put(148,sum.toString(8).padStart(6,"0")+"\0 ");return a;}
function record(name,body){return cat(header(name,body.length),body,new Uint8Array((512-body.length%512)%512));}
const tar=cat(record("MANIFEST.json",U.bytes("{}\n")),record("objects/body",first),new Uint8Array(1024));
pass("tar-complete-and-every-byte-prefix",()=>{const full=C.tarPrefix(tar);need(full.tar_end_observed&&full.members.length===2,"full tar");for(let k=0;k<tar.length;k++){const p=C.tarPrefix(tar.subarray(0,k));for(const m of p.members){need(m.padded_end<=k,"partial member accepted");need(full.members.some(x=>JSON.stringify(x)===JSON.stringify(m)),"member mismatch");}}return{bytes:tar.length,cuts:tar.length};});
const th=tar.slice();th[0]^=1;rejects("tar-header-checksum",()=>C.tarPrefix(th));
const tp=tar.slice();tp[512+3]=1;rejects("tar-nonzero-padding",()=>C.tarPrefix(tp));
rejects("tar-path-traversal",()=>C.tarPrefix(record("../bad",first)));
rejects("tar-duplicate-member",()=>C.tarPrefix(cat(record("same",first),record("same",first))));
return{schema:"heptatorch.pure-v8-prefix-codec-tests.v1",status:"PASS",fixtures:fixtures.map(x=>({name:x.name,plain_base64:U.to64(x.plain),raw_deflate_base64:U.to64(x.d)})),gzip_byte_prefixes_checked:cuts,tar_byte_prefixes_checked:tar.length,positive_cases:rows.filter(x=>x.status==="PASS").length,negative_cases:rows.filter(x=>x.status==="REJECTED").length,rows,whole_native_capsule_CRC_qualified:false,native_executed:false,local_or_H_process_started:false};
}