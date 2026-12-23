"""Pinned ordinary-file archive restoration for the F64 partition qualification."""
import base64,io,lzma,tarfile
def restore(c,contract,output):
 chunks=[]
 for row in contract["parts"]:
  raw=c.read(c.relative(c.HERE,row["path"]),row);c.require(raw.endswith(b"\n")and b"\n"not in raw[:-1],"canonical base64")
  chunks.append(raw[:-1])
 packed=base64.b64decode(b"".join(chunks),validate=True);c.require(c.pin(packed)==contract["compressed"],"complete archive compressed bytes")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=dec.decompress(packed,max_length=contract["tar"]["bytes"]+1)
 c.require(dec.eof and not dec.unused_data and c.pin(raw)==contract["tar"],"complete one archive stream")
 members=contract["members"];output.mkdir(mode=0o700,parents=True,exist_ok=False)
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  rows=archive.getmembers();c.require([r.name for r in rows]==sorted(members)and len(rows)==contract["member_count"],"exact complete archive membership")
  for row in rows:
   wanted=members[row.name];c.require(row.isfile()and not row.pax_headers and row.mode==0o600 and row.uid==row.gid==row.mtime==0 and row.uname==row.gname==""and row.size==wanted["bytes"],"ordinary deterministic archive file")
   data=archive.extractfile(row).read();c.require(c.pin(data)=={k:wanted[k]for k in("bytes","sha256")},"whole archive member");c.write(c.relative(output,row.name),data)
 c.require(c.membership(output)==sorted(members),"restored complete member set")
 return output
