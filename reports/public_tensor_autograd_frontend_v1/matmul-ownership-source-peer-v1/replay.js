async function replayCurrent3777MatmulOwnership(packet,readBlob){
 const identityRaw=await readBlob(packet.identity.blob_sha),U=new Function(identityRaw)();
 function eq(raw,pin){const a=U.identity(raw);if(a.bytes!==pin.bytes||a.sha256!==pin.sha256)throw Error("complete input identity "+pin.blob_sha);}
 eq(identityRaw,packet.identity);const inputs={};for(const k of ["program","input","expected","plan"]){inputs[k]=await readBlob(packet[k].blob_sha);eq(inputs[k],packet[k]);}
 const fn=new Function("return ("+inputs.program+");")(),result=fn(JSON.parse(inputs.input),inputs.plan,U),raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==inputs.expected)throw Error("entire independent source peer is not byte equal");
 return result;
}