async function prepareOriginal16Current3884Host(packet,readBlobRawString){
"use strict";
const NS="tools/main3884_original_adam16_actual50519250634_relay_v1/";
const WF=".github/workflows/hia-main3884-original-adam16-actual50519250634-relay.yml";
const FIXED={
  "identity.js": {
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "utf8.js": {
    "bytes": 2921,
    "sha256": "8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"
  },
  "json.js": {
    "bytes": 2852,
    "sha256": "92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"
  },
  "codec.js": {
    "bytes": 9401,
    "sha256": "a6af879dfd7b1c5ffd27bbc6c3c421d28980f0ebbefb47363adb60f3f38b82b9"
  },
  "stream-sha.js": {
    "bytes": 2750,
    "sha256": "8885be89988acbe99a1cc0fd6d19b9bcf53e1c4eaa8e867e7756414a2d1a7934"
  },
  "chunk-receiver.js": {
    "bytes": 54859,
    "sha256": "338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76"
  },
  "gzip-tar.js": {
    "bytes": 10556,
    "sha256": "5c8063ceba6f5cfcb68a71b58125b91a95f580f0e99cd8911fa677343a797dc8"
  },
  "case-wire.js": {
    "bytes": 7539,
    "sha256": "df517b013b44b5d1d2d56676c35507967f745a0b81335ad90d8a332004263f69"
  },
  "receive.js": {
    "bytes": 43451,
    "sha256": "87b155a262bd83c0e8f51eb128d5aa576f46f56d1a3f43be065263c91b0be9d5"
  }
};
const need=(v,m)=>{if(!v)throw Error("original16 current3884 prepared host: "+m);};
need(packet&&packet.schema==="heptatorch.main3884.original-adam16.actual50519250634.host-source-input.v1"
 &&packet.namespace===NS.slice(0,-1)&&packet.workflow===WF&&packet.producing_run===50519250634
 &&packet.producing_head==="b1d15f41d054d6cc8d5175d20418855ca3018f92"
 &&packet.actual_relay_tuple===null&&packet.actual_archive_received===false
 &&packet.complete_files&&typeof readBlobRawString==="function","fixed source-only input; actual tuple supplied separately");
const raws={},readbacks=[];
const identityPin=packet.complete_files[NS+"identity.js"];
need(identityPin&&identityPin.bytes===2494&&identityPin.sha256==="df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
 &&/^[0-9a-f]{40}$/.test(identityPin.blob),"fixed independent identity implementation pin");
const identityRaw=await readBlobRawString(identityPin.blob);
need(typeof identityRaw==="string"&&identityRaw.length===2494,"whole identity text");
const U=new Function(identityRaw)();
need(JSON.stringify(U.identity(identityRaw))===JSON.stringify(FIXED["identity.js"]),"whole fixed identity source");
for(const[path,want]of Object.entries(packet.complete_files)){
 need((path.startsWith(NS)||path===WF)&&want&&/^[0-9a-f]{40}$/.test(want.blob)
  &&Number.isSafeInteger(want.bytes)&&want.bytes>=0&&/^[0-9a-f]{64}$/.test(want.sha256),"complete source pin "+path);
 const raw=path===NS+"identity.js"?identityRaw:await readBlobRawString(want.blob);
 need(typeof raw==="string"&&JSON.stringify(U.identity(raw))===JSON.stringify({bytes:want.bytes,sha256:want.sha256}),"whole current source "+path);
 raws[path]=raw;readbacks.push({path,blob:want.blob,identity:U.identity(raw)});
}
for(const[name,want]of Object.entries(FIXED))need(raws[NS+name]&&JSON.stringify(U.identity(raws[NS+name]))===JSON.stringify(want),"exact reviewed host implementation "+name);
const factory=raw=>new Function("return ("+raw+");")();
const UTF8=factory(raws[NS+"utf8.js"])(),codec=factory(raws[NS+"codec.js"])();
const parseJSON=new Function(raws[NS+"json.js"])(),streamSHA=factory(raws[NS+"stream-sha.js"])();
const api=factory(raws[NS+"receive.js"])(U,UTF8,codec,parseJSON,streamSHA,
 factory(raws[NS+"chunk-receiver.js"]),factory(raws[NS+"gzip-tar.js"]),factory(raws[NS+"case-wire.js"]),raws);
return Object.freeze({api,complete_source_readbacks:Object.freeze(readbacks.map(r=>Object.freeze(r))),
 actual_relay_received:false,actual_archive_received:false,archived_code_executed:false,
 Python_executed:false,native_executed:false,Torch_executed:false,qualification:"SOURCE_ONLY"});
}
