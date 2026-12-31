"use strict";
const fs=require("fs"),path=require("path"),crypto=require("crypto"),vm=require("vm");
function pin(b){return{bytes:b.length,sha256:crypto.createHash("sha256").update(b).digest("hex"),sha1:crypto.createHash("sha1").update(b).digest("hex"),git_blob_sha:crypto.createHash("sha1").update(Buffer.from("blob "+b.length+"\0")).update(b).digest("hex")};}
function need(v,m){if(!v)throw Error(m);}
const root=__dirname,output=process.argv[2];need(output,"usage: node RUN_SOURCE_BRANCH_CHECK.js NEW_OUTPUT_DIRECTORY");need(!fs.existsSync(output),"fresh output directory required");
const controller=fs.readFileSync(path.join(root,"CHECK_CPP_SCALAR_TYPEMETA_BRANCHES.js"));
need(pin(controller).git_blob_sha==="84bbad5f1bde7e9cca6714e7e8917122cd1950b2","exact frozen source checker");
const bundle=fs.readFileSync(path.join(root,"SOURCE_INPUTS.json"));need(pin(bundle).git_blob_sha==="90b3238cb131f51eb4bd12d5aa23956fc24f3e6f","exact complete source bundle");
const context=vm.createContext({sources:JSON.parse(bundle.toString("utf8")),hashesUTF8:s=>pin(Buffer.from(s,"utf8"))});
const result=new vm.Script(controller.toString("utf8")+"\ncheckCppScalarFrontend(sources, hashesUTF8);").runInContext(context,{timeout:30000});
fs.mkdirSync(output);for(const [name,value] of [["REPORT.json",result.report],["PROOF.json",result.proof]]){const raw=Buffer.from(JSON.stringify(value,null,2)+"\n");fs.writeFileSync(path.join(output,name),raw,{flag:"wx"});need(fs.readFileSync(path.join(output,name)).equals(raw),"full output readback");if(name==="PROOF.json")need(pin(raw).sha256==="9408b88bb7d4df11f2fb7d277a6f22b05f7125a22ec5d266c9b20991341d3929","exact whole proof replay");}
process.stdout.write(JSON.stringify({status:"PASS_SOURCE_SCOPE_ONLY",actual_cpp_executed:false,native_executed:false})+"\n");
