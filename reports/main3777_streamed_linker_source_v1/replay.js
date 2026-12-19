async function replayMain3777PortableSource(fetchBlob, U) {
 const loaderPin={blob:"8b234b4f50ca0cd420915262be5d4f5d9c9d6117",bytes:794,sha256:"f6240c2685ead27439c4bfec7438d42af75d44ac98cc948d5df75efac549c114"};
 const reviewerPin={blob:"36e6b191693dce85bf3dfa1e0e1b4b8492704a25",bytes:9843,sha256:"9d47ce99cb213a02633e82b408c0810f1dfc7693e780a7a1518f7e6eb278b3d9"};
 const expectedPin={blob:"522e4db29c590d211d92f85aa9ed0dea860a78f8",bytes:61873,sha256:"81f1b10a2405978e1222ddce1027cdac95fac8492f460f273b3e429e6a3dd6db"};
 async function read(pin){const raw=await fetchBlob(pin.blob),id=typeof raw==="string"?U.identity(raw):{};if(id.bytes!==pin.bytes||id.sha256!==pin.sha256)throw Error("exact complete replay input "+pin.blob);return raw;}
 const load=new Function("return ("+await read(loaderPin)+");")();
 const review=new Function("return ("+await read(reviewerPin)+");")();
 const input=await load(fetchBlob,U.identity),result=review(input,U.identity);
 const raw=JSON.stringify(result,null,2)+"\n",expected=await read(expectedPin);
 if(raw!==expected)throw Error("complete actual replay result differs");
 return result;
}