import base64,hashlib,json,os,stat,struct,sys,zipfile
from pathlib import Path
source=Path(sys.argv[1])
raw=source.read_bytes()
assert len(raw)==11469 and hashlib.sha256(raw).hexdigest()=="9dae62f13f50ce5517fc5e376cbf4de1802c262af4c418cda54f4706f0fb7e0e"
before=source.stat()
rows=[];seen=set()
with zipfile.ZipFile(source) as z:
    assert len(z.infolist())==14
    assert z.comment==b""
    for i in z.infolist():
        n=i.filename
        assert n and not n.startswith("/") and "\\" not in n and "\x00" not in n and all(x not in ("",".","..") for x in n.split("/")) and n not in seen and not i.is_dir()
        seen.add(n)
        assert not i.flag_bits&1 and i.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
        mode=i.external_attr>>16
        assert stat.S_IFMT(mode) in (0,stat.S_IFREG)
        b=z.read(i)
        assert len(b)==i.file_size
        rows.append({"name":n,"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"CRC32":f"{i.CRC:08x}","compress_type":i.compress_type,"compressed_bytes":i.compress_size,"full_UTF8":b.decode("utf-8"),"complete_member_read":True})
assert source.read_bytes()==raw and source.stat()==before
out={"schema":"heptatorch.current4483.finite-owner53062821796.complete-original-artifact-audit.v1","archive":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"base64":base64.b64encode(raw).decode(),"whole_repeated_read_equal":True},"members":rows,"member_count":len(rows),"decoded_bytes":sum(x["bytes"] for x in rows),"all_members_CRC32_checked":True,"model_executed_by_this_reader":False,"native_executed":False,"full_SOURCE_admission":None}
print(json.dumps(out,sort_keys=True,ensure_ascii=True))
