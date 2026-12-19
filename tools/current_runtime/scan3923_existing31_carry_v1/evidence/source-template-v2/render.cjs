"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
if(process.argv.length!==6)throw Error("usage: node render.cjs <actual-projected-bytes> <actual-projected-sha256> <actual-function-count> <new-output.py>");
const bytes=Number(process.argv[2]),sha256=process.argv[3],functions=Number(process.argv[4]);
if(!Number.isSafeInteger(bytes)||bytes<=0||!/^[0-9a-f]{64}$/.test(sha256)||!Number.isSafeInteger(functions)||functions<3716)throw Error("fixed actual current projected source required");
const raw=fs.readFileSync(path.join(__dirname,"carry.py.in"));if(raw.length!==18195||crypto.createHash("sha256").update(raw).digest("hex")!=="22a63930b7c8f1aabdf8f26fdd7fb0561534ac4528ab8c5065f523834478246d")throw Error("whole template pin");
let out=raw.toString("utf8");for(const [a,b]of [["@@FIXED_CURRENT_PROJECTION_PIN@@","dict(bytes="+bytes+",sha256='"+sha256+"')"],["@@FIXED_CURRENT_FUNCTION_COUNT@@",String(functions)]]){if(out.split(a).length!==2)throw Error("exact template position");out=out.replace(a,b);}
fs.writeFileSync(process.argv[5],out,{flag:"wx",mode:0o644});const result=Buffer.from(out);process.stdout.write(JSON.stringify({status:"PREPARED_NOT_EXECUTED",bytes:result.length,sha256:crypto.createHash("sha256").update(result).digest("hex"),current_projected_source:{bytes,sha256},current_functions:functions,native_executed:false})+"\n");
