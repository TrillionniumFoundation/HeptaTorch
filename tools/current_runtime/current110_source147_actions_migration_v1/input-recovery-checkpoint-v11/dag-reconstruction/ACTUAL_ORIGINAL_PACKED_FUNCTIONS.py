def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,1);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,"complete compressed inverse")
 return dict(compressed=put(p,data),decoded=pin(raw))
