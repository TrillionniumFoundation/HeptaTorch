"""One existing query function; all other source bytes are retained."""
import hashlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def apply(raw,S,reverse=False):
 if type(raw)is not bytes or type(reverse)is not bool:raise TypeError("whole bytes and explicit direction")
 a=S["after"if reverse else"before"];b=S["before"if reverse else"after"]
 old=a["whole_utf8"].encode();new=b["whole_utf8"].encode()
 assert pin(old)=={k:a[k]for k in("bytes","sha256")}and pin(new)=={k:b[k]for k in("bytes","sha256")}
 assert old.splitlines()[0]==new.splitlines()[0]and raw.count(old)==1
 at=raw.index(old);out=raw[:at]+new+raw[at+len(old):]
 assert out.count(new)==1 and out.replace(new,old,1)==raw
 return out,dict(before=pin(raw),after=pin(out),offset=at,removed_bytes=len(old),inserted_bytes=len(new),whole_forward_inverse=True,all_other_bytes_identical=True)
