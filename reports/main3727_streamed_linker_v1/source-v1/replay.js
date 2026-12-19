async function replayMain3727FrozenSourcePreparation(readBlobRaw,identity){
"use strict";
const need=(ok,label)=>{if(!ok)throw Error("main3727 source preparation replay: "+label);};
const read=async pin=>{const raw=await readBlobRaw(pin.blob);need(typeof raw==="string","complete string input "+pin.blob);const got=identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole input identity "+pin.blob);return raw;};
const P={
 preparation:{blob:"68806c6b4e9050d909c7476b74a1f0b82bd45122",bytes:10046,sha256:"0e147ac890d9b1d76d35c40022b6f02b28d9f1a76aeffee401db69015ce1b1d1"},
 preparation_result:{blob:"e48895e90b277cab2038c8abbfd85165de141b48",bytes:21844,sha256:"a803ea07079b1bb209ebcd9c48d89fc88428f405e374f787f144b0e9486c62e0"},
 grouping:{blob:"346c306107e86c44e5ce01b82b0fbffd33956ad0",bytes:283731,sha256:"ad95267d9945ad7f21c88be2cc2825e9e0523e65965578a9b5a6082c06cc2fc8"},
 facts:{blob:"88048f2aabd560c5ba1b06027228b64b5e3508a0",bytes:1915162,sha256:"71f2b0d7013966453ad1d6338e49b732f210a353d2305f0a37f5b693604b3b81"},
 config:{blob:"6516556a222aff312a6e8f926a6a3b6710f6159d",bytes:1371,sha256:"7467fef0cc8bdd1be9208641427c07c3c0d2d32a27cfbed9530cfb51d8512579"},
 planner:{blob:"70b8bb96a8392336d34b55848dcc6c22911f1873",bytes:32198,sha256:"0b926f7033a70e0d0cc9adde32099914f8f75c16a0ee9bcdcf0bcc478fb72bac"},
 optimized_index:{blob:"a1c5a77238332b0f79f8da98d6ff79ee880cec69",bytes:1342,sha256:"bc060a6c7ffd202852da39ed0616beed7fb7fc04fea417efc197e01d278928c7"},
 source_index:{blob:"c5ea10818523ae7aa9a5409bf66f85b59aeadbe9",bytes:2942,sha256:"936183b5a818cb813a52af013d95ce5512dc579d9ef3d261cbacefe28646ffe8"},
 parser:{blob:"41c4674946d5f7576a7286081368d402195ee2ee",bytes:31169,sha256:"8dcfe6a65b38c264a4eeb652400b9114bdc2586ea053f3a27c26466c2644ae05"},
 builder:{blob:"756e9c48354559a6409340f8c488c0372f64db6e",bytes:18770,sha256:"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},
 rng03:{blob:"bd552c2a9b063d5b4f77b20571647cb2273adeb8",bytes:23515,sha256:"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},
 owners:{blob:"7b6681a65640bdf984fa0870c093929270ca3b47",bytes:19708,sha256:"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},
 original_partition_package:{blob:"34bc55075e71cd0ee76825775effddc100137b08",bytes:150304,sha256:"dcc7fe8fbb7c36ce4f9468a5209a9b9a6256c35640fbf573893ef82da9cc4004"},
 partition_generator:{blob:"3b31f22b09f3f1a6ecb601903c023b5b13450d5d",bytes:6204,sha256:"baa3c773c3b562dda444062b6ce84e72d7e12dafae8c222df2e81516d9398561"},
 partition:{blob:"0d27668a5955db8fff747e7d4ea35d3f698f0044",bytes:12459,sha256:"200f77671c058036c182d0e3f39e43863cebfbb5fd5222f2407338c0c011208d"},
 partition_derivation:{blob:"fd284cbcb146394b18720ce2e1aa2cc22ead8aae",bytes:35427,sha256:"4c1f3d0bc1b380ef4788032e0381d469a42ef310d6db5247d3c24d92acef80e1"},
 complete_plan:{blob:"15540f0a2fa99ba6d5668a56e217c0527c996790",bytes:1913694,sha256:"5b4975cf4d4d2245ac91c040801ee12a51e456c1e979dc16f2a1929f2913198a"}
};
const index=JSON.parse(await read(P.optimized_index)),parts=[];let offset=0;
for(const [ordinal,pin]of index.parts.entries()){
 need(pin.ordinal===ordinal&&pin.offset===offset,"whole original result part order and byte range");
 parts.push(await read(pin));offset+=pin.bytes;
}
const optimized=parts.join("");parts.length=0;
need(offset===index.whole.bytes&&JSON.stringify(identity(optimized))===JSON.stringify(index.whole),"whole original optimization record");
const raws={};
for(const name of ["preparation","preparation_result","grouping","facts","config","planner","source_index","parser","builder","rng03","owners"])raws[name]=await read(P[name]);
const run=new Function("return ("+raws.preparation+");")();
const result=run({factsRaw:raws.facts,configRaw:raws.config,plannerRaw:raws.planner,optimizedRaw:optimized,
 sourceIndexRaw:raws.source_index,scopedParserRaw:raws.parser,ordinaryBuilderRaw:raws.builder,rng03:raws.rng03,owners:raws.owners},identity);
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
need(JSON.stringify(result.report,null,2)+"\n"===raws.preparation_result,"entire168-check result byte equality");
need(JSON.stringify(canonical(result.planned),null,2)+"\n"===raws.grouping,"entire frozen source grouping byte equality");
const original=JSON.parse(await read(P.original_partition_package)),planRaw=await read(P.complete_plan);
const derive=new Function("return ("+await read(P.partition_generator)+");")();
const portable=derive(original.complete_original_affinity_partitioner,planRaw,raws.builder,identity);
need(portable.partitioner===await read(P.partition),"complete actual portable output bytes");
need(JSON.stringify(portable.derivation,null,2)+"\n"===await read(P.partition_derivation),"whole16-edit forward/global/coordinate proof byte equality");
return{schema:"heptatorch.main3727.source-preparation-light-replay.v1",
 status:"PASS_COMPLETE_FROZEN_MAPPING_AND_PORTABLE_DERIVATION_REPLAY",
 complete_inputs:P,complete_mapping_review:result.report,complete_portable_derivation:portable.derivation,
 whole168_check_result_equal:true,whole_grouping_equal:true,whole_partition_and_derivation_equal:true,
 actual_emit_and_reparse_reexecuted:false,Python_executed:false,
 compiler_executed:false,linker_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
