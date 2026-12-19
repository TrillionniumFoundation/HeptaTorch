"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),vm=require("node:vm");
if(process.argv.length!==4)throw Error("usage: node review-integrated.cjs <complete-checkout> <new-output.json>");
const root=path.resolve(process.argv[2]),prefix="tools/current_runtime/floating_scan_autograd3924_v1/";
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const pin=s=>{const b=Buffer.from(s);return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_sha:crypto.createHash("sha1").update(Buffer.concat([Buffer.from("blob "+b.length),Buffer.from([0]),b])).digest("hex")};};
const source={"source-index.json":read(prefix+"source-v2/source-index.json")};
for(const n of Object.keys(JSON.parse(source["source-index.json"]).files))source[n]=read(prefix+"source-v2/"+n);
const control_manifest=read(prefix+"control-prepared-v2/publication-manifest.json"),control={};
for(const r of JSON.parse(control_manifest).files)control[r.path.split("/").at(-1)]=read(r.path);
const projection=Object.fromEntries(["prepare.py","whole-preparation-inverse.json"].map(n=>[n,read(prefix+"projection-prepared-v2/"+n)]));
const original_portable=fs.readFileSync(path.join(__dirname,"original-input32-portable.py"),"utf8");
const check=vm.runInNewContext(fs.readFileSync(path.join(__dirname,"review-integrated.js"),"utf8")+"\nreviewIntegrated3924",Object.create(null),{timeout:1000});
const result=check({source,control,projection,control_manifest,original_portable},pin);
fs.writeFileSync(process.argv[3],JSON.stringify(result,null,2)+"\n",{flag:"wx",mode:0o644});
console.log(JSON.stringify({status:result.status,native_executed:false,Python_execution:false}));

