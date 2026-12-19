async function replayStreamedLinkerNativePreparation(readBlobRaw, identity){
"use strict";
const PINS={
  "subject": {
    "blob": "4beca47f2740a30a0164dd03fd8c1a1f5b5aa843",
    "bytes": 251763,
    "sha256": "eb544a00e9e86452e41b5afb56bfc4fef1ed02897361e76a6c96a0af8f614d15"
  },
  "architecture": {
    "blob": "ab391f25099e6de9556976356f37bbc2724a1564",
    "bytes": 1381059,
    "sha256": "b50a1663d0281cfe88dec369f994cc4adbda255cc302f9d2fbb52198ecaf9575"
  },
  "additional": {
    "blob": "4bb837cf795353e94cbfedbca43c56a0331ceda9",
    "bytes": 138823,
    "sha256": "37ef848eb2249842ec082679292ce0875c8ab2a73a404bd5bf051a146f583556"
  },
  "published": {
    "blob": "4961ff8d80a49590dd0aa099437012a434e12a3e",
    "bytes": 345808,
    "sha256": "3ca25bc4ac7689ff965e4a1f2b00982c484b849b2843a9940d530ff4bbdd36d7"
  },
  "wip1": {
    "blob": "a915196e22ec1622edfd62f0203febcb1e6cd58c",
    "bytes": 55432,
    "sha256": "dd2a343d044dccbdee658d1a2489b9972405ebe48e1540e9278a6a5dc26b7120"
  },
  "delta": {
    "blob": "381fb4e933d82c800aee44d563f7cf240dd02e75",
    "bytes": 121977,
    "sha256": "977a670f1d1a379fda093bbe5b223670397540b38994c7a1f9fc2d900dab408a"
  },
  "fixture": {
    "blob": "c2814e77294180306a5fa4674ddf850c21722c2d",
    "bytes": 1919306,
    "sha256": "392d7495e467f4b61d6a8fd2df6d72d256d309ee3e8e84384c657835b7ad83a6"
  },
  "program": {
    "blob": "955f29e5e40617f34ed68b504ba11bdb0cbf0bf3",
    "bytes": 24432,
    "sha256": "f6cc6b3737bdd93a4f9b93acfa5bbdde4b6393ccab0835f662cb4b849e3ecca3"
  },
  "expected": {
    "blob": "f814ca2334d7aa861aa0fe91a29c5d7fa29de637",
    "bytes": 131037,
    "sha256": "a7abbb8865c805aa19fee29e15f60cd26f20bb59b5fdedb65aa57d4057679939"
  },
  "correction": {
    "blob": "5aa3500d06fb53fe6162a8aa9ac1708224d9f291",
    "bytes": 54518,
    "sha256": "d73d48953e3722e202c2d195584f02d49fe2ee1d76ad49f1fe93418ba39883d9"
  }
};

function need(v,m){if(!v)throw Error("SOURCE_REPLAY_REFUSED: "+m);}
const raw={}, input={}, received=[];
for(const [name,pin]of Object.entries(PINS)){
 const content=await readBlobRaw(pin.blob);
 need(typeof content==="string","complete raw blob "+name);
 const actual=identity(content);
 need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"complete dependency identity "+name);
 received.push({name,...pin});
 if(name==="program"||name==="expected")raw[name]=content;
 else if(name==="correction"){
 const correction=JSON.parse(content);
 need(correction.complete_corrected_program===raw.program,"whole reviewed program correction endpoint");
 let current=correction.complete_original_program;const ledger=[];
 for(const e of correction.complete_edits){
 const at=current.indexOf(e.before);
 need(at>=0&&current.indexOf(e.before,at+e.before.length)<0,"one whole reviewer correction");
 const next=current.slice(0,at)+e.after+current.slice(at+e.before.length);
 need(next.replace(e.after,e.before)===current&&next.slice(0,at)+e.before+next.slice(at+e.after.length)===current,"reviewer whole global and coordinate inverse");
 ledger.push({...e,at});current=next;
 }
 need(current===raw.program,"whole corrected reviewer restored");
 for(const e of ledger.reverse()){need(current.slice(e.at,e.at+e.after.length)===e.after,"reverse reviewer interval");current=current.slice(0,e.at)+e.before+current.slice(e.at+e.after.length);}
 need(current===correction.complete_original_program,"whole first reviewer recovered");
 }else input[name]=JSON.parse(content);
}
const reviewer=new Function("return ("+raw.program+");")();
const result=reviewer(input,identity);
const text=JSON.stringify(result,null,2)+"\n";
need(text===raw.expected,"entire936-check source-review result byte equality");
return{schema:"heptatorch.streamed-linker.native-source-replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",qualification:"HOLD_PENDING_NATIVE_EXECUTION",complete_received_dependencies:received,complete_result:result,complete_result_identity:identity(text),complete_author_result_bytes_equal:true,complete_reviewer_correction_dual_inverse:true,Python_executed:false,HIA_compiler_executed:false,native_executed:false,Torch_executed:false};
}