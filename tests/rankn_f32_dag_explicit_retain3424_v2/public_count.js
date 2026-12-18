function decodeOriginalPublicCount(raw){
 if(typeof raw!=="string"||!/^(0|[1-9][0-9]*)$/.test(raw))throw Error("original public-count codec requires a canonical u64 word");
 const word=BigInt(raw);if(word>18446744073709551615n)throw Error("original public-count codec requires a u64 word");
 if(word===1n)return 1n;
 const low=word&4294967295n;
 return (word>>32n)===1n&&low>=2n?low:0n;
}