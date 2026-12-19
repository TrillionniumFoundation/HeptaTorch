function receiveCombined22OriginalDiagnostic(args){
 const U=new Function(args.complete_identity_source)();
 const need=(ok,m)=>{if(!ok)throw Error("combined22 complete receiving entry: "+m);};
 need(JSON.stringify(U.identity(args.complete_identity_source))===JSON.stringify({bytes:2494,sha256:"df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"}),"whole original identity factory");
 need(JSON.stringify(U.identity(args.complete_host_source))===JSON.stringify({bytes:39465,sha256:"337bbf7c885dfbc9ddf8a9c51b9b4fb974a697dcc1d3bfb7b09146778d639157"}),"whole fixed strict host");
 need(JSON.stringify(U.identity(args.complete_source_input_raw))===JSON.stringify({bytes:1455168,sha256:"502a5ec5c2d322d2120aeb0712c4100a5763bff050ce33eb0b9aa1568c18b843"}),"all complete fixed source inputs");
 const factory=new Function(args.complete_host_source+"\nreturn createCombined22OriginalReceiptStdoutHost;")();
 return factory(JSON.parse(args.complete_source_input_raw),U).receive(args.actual);
}
