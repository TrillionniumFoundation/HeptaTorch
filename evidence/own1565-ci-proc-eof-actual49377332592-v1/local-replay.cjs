const fs=require("fs"),path=require("path"),crypto=require("crypto");
const base=__dirname;
const raw=fs.readFileSync(path.join(base,"local-replay-inputs.json"),"utf8");
const p=JSON.parse(raw);
const pins={
 receiver:["8c0fb8e8a0772989167d1715df7079b6ddfba9fb","1316522efbbf1dae5058afebeab289a19e99f9f07c8f5a8dd500f936d9b1335f"],
 utils:["0e57025ac07e4286e443006fe0df98ee0cef9a3e","ae785dec31aa066f5eeacc547f852f89518478e8247324559d79f6dbc9b0195e"],
 lossless:["439ea641d2e1d646ea23c4272504cfc0cd11f1fa","ad4b5882a3e4b239070c84716e33afc2cdf7d3141d67de553a55dba20e47c342"],
 pyjson:["3f069e9e39eb6dd87a681f3fd00474878c21bff9",null],
 source_review:["849fe010e693f7b215ec985fe83b5f646709589d","b83bbefff4b1c232f81adaab8dbbd87e6812ed118842f75a72b550ac23416888"],
 log:["6aaed96401b640ca41359142f9c4afd0bce345e0","e84112828b1410c3d65665ef2dbd88e61bbcb2d1d5db48c5ea5eb42bb4e61f46"]
};
function need(v,m){if(!v)throw Error(m)}
for(const[key,[git,sha]]of Object.entries(pins)){
 const data=Buffer.from(p[key],"utf8");
 need(crypto.createHash("sha1").update(Buffer.from("blob "+data.length+"\0")).update(data).digest("hex")===git,"whole Git input "+key);
 if(sha)need(crypto.createHash("sha256").update(data).digest("hex")===sha,"whole SHA input "+key);
}
const U=Function(p.utils)(),L=Function(p.lossless+"\nreturn losslessJson;")(),py=Function(p.pyjson)(),receive=Function(p.receiver)();
const modules=JSON.parse(p.source_review).modules;
const sources=Object.fromEntries(Object.entries(modules).map(([k,v])=>[k,v.text]));
const started=Date.now();
const result=receive(p.log,JSON.parse(p.run),JSON.parse(p.jobs),p.head,U,L,py,sources);
const resultText=JSON.stringify(result.result,null,2)+"\n";
need(resultText===p.expected_result,"complete actual receiver result byte equality");
fs.writeFileSync(path.join(base,"local-receiver-result.json"),resultText,{flag:"wx",mode:0o600});
fs.writeFileSync(path.join(base,"local-received-new-bodies.json"),JSON.stringify(result.bodies_base64,null,2)+"\n",{flag:"wx",mode:0o600});
fs.writeFileSync(path.join(base,"local-received-manifest.json"),JSON.stringify(result.manifest,null,2)+"\n",{flag:"wx",mode:0o600});
const report={schema:"heptatorch.proc-repair.local-node-replay.v1",status:"PASS_COMPLETE_ORIGINAL_RECEIVER_REPLAY",
 node:process.version,elapsed_ms:Date.now()-started,run:49377332592,job:151966211794,
 result_sha256:crypto.createHash("sha256").update(resultText).digest("hex"),
 full_original_result_equal:true,full_new_bodies:Object.keys(result.bodies_base64).length,
 scope:"original evidence only; no product processes"};
fs.writeFileSync(path.join(base,"local-node-replay-report.json"),JSON.stringify(report,null,2)+"\n",{flag:"wx",mode:0o600});
console.log(JSON.stringify(report));
