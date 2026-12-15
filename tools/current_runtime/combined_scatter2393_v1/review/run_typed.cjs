"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto"),vm=require("vm");
function need(x,m){if(!x)throw Error(m);}
function pin(b){return {bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),git_blob_sha1:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function read(p){const s=fs.lstatSync(p,{bigint:true});need(s.isFile()&&s.nlink===1n,"regular single-link input "+p);need(fs.realpathSync(p)===p,"exact input "+p);const b=fs.readFileSync(p),a=fs.lstatSync(p,{bigint:true});for(const k of ["dev","ino","mode","nlink","size","mtimeNs","ctimeNs"])need(s[k]===a[k],"stable input "+p);need(BigInt(b.length)===s.size,"complete read "+p);return {bytes:b,physical:Object.fromEntries(["dev","ino","mode","nlink","size","mtimeNs","ctimeNs"].map(k=>[k,s[k].toString()]))};}
const root=path.resolve(process.argv[2]),output=path.resolve(process.argv[3]);
need(process.argv.length===4&&!fs.existsSync(output),"explicit new output");
const inputs={};function bind(rel){const v=read(path.join(root,rel));inputs[rel]={...pin(v.bytes),physical:v.physical};return v.bytes;}
const candidate=bind("generated-v1/aggregate.hepta").toString("utf8"),checker=bind("review/check_typed.js").toString("utf8");
const authored={};for(const name of fs.readdirSync(path.join(root,"generated-v1/authored")).sort()){need(name.endsWith(".hepta"),"authored extension");authored[name.slice(0,-6)]=bind("generated-v1/authored/"+name).toString("utf8");}
const check=vm.runInThisContext(checker+"\ncheckTypedSuccessor",{filename:path.join(root,"review/check_typed.js")});
const result=check(candidate,authored,authored.rankn_slice_scatter60007_previous_command);
need(result.reviewed_bodies===9&&result.full_candidate_functions===2393,"whole combined9 typed census");
for(const [rel,prior] of Object.entries(inputs)){const now=read(path.join(root,rel));need(JSON.stringify({...pin(now.bytes),physical:now.physical})===JSON.stringify(prior),"complete stable reread "+rel);}
const report={schema:"heptatorch.combined-scatter2393.node-typed-receipt.v1",result,inputs,runtime:{execPath:process.execPath,version:process.version,versions:process.versions,argv:process.argv},compiler_executed:false,native_executed:false,Torch_executed:false};
const raw=Buffer.from(JSON.stringify(report,null,2)+"\n");fs.writeFileSync(output,raw,{flag:"wx"});need(fs.readFileSync(output).equals(raw),"whole report readback");
process.stdout.write(JSON.stringify({report:pin(raw),result})+"\n");
