#!/usr/bin/env python3
"""Bounded, read-only ZIP/PAX evidence inspection. Never executes archived files."""
import argparse,codecs,decimal,hashlib,json,os,pathlib,re,resource,sqlite3,stat,struct,sys,zipfile
CHUNK=262144
MAX_CENTRAL=4194304
MAX_MANIFEST=134217728
MAX_VALUE=1048576
MAX_SELECTION=268435456
MAX_PAX=65536
MAX_PAX_HEADERS=8
MAX_PATH=4096
TOP=("SHA256SUMS","manifest.json","native-evidence.tar")

def need(value,message):
    if not value: raise ValueError(message)

def unique_object(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,"duplicate JSON object key")
        result[key]=value
    return result

def dumps(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=True,separators=(",",":"))

def stable_identity(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_uid,st.st_gid)

def pin_file(path,maximum=None):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link local input")
    if maximum is not None: need(before.st_size<=maximum,"local input size bound")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW);digest=hashlib.sha256();total=0
    with os.fdopen(fd,"rb",buffering=0) as stream:
        need(stable_identity(os.fstat(stream.fileno()))==stable_identity(before),"stable opened local input")
        while True:
            raw=stream.read(CHUNK)
            if not raw: break
            total+=len(raw);digest.update(raw)
        need(stable_identity(os.fstat(stream.fileno()))==stable_identity(before),"stable full local input")
    need(stable_identity(path.lstat())==stable_identity(before) and total==before.st_size,"stable local input path")
    return {"bytes":total,"sha256":digest.hexdigest()}

def exclusive(path):
    return os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb",buffering=0)

def write_json(path,value):
    with exclusive(path) as stream:
        stream.write((dumps(value)+"\n").encode());os.fsync(stream.fileno())

def exact(stream,size):
    need(0<=size<=CHUNK,"bounded exact read")
    pieces=[];left=size
    while left:
        raw=stream.read(left)
        need(type(raw) is bytes and 0<len(raw)<=left,"complete original stream extent")
        pieces.append(raw);left-=len(raw)
    return b"".join(pieces)

def relative(name):
    need(type(name) is str and name and "\0" not in name and not name.startswith("/")
         and not any(x in ("",".","..") for x in name.split("/")),"normalized relative archive path")
    need(len(os.fsencode(name))<=MAX_PATH,"archive path length bound")
    return os.fsencode(name)

def zip_gate(path):
    size=path.stat().st_size
    with path.open("rb",buffering=0) as stream:
        take=min(size,65557);stream.seek(size-take);tail=exact(stream,take)
        pos=tail.rfind(b"PK\x05\x06")
        need(pos>=0 and len(tail)-pos>=22,"complete ZIP end directory")
        e=struct.unpack_from("<4s4H2LH",tail,pos)
        _,disk,cd_disk,on_disk,entries,cd_size,cd_offset,comment=e
        need(pos+22+comment==len(tail) and disk==cd_disk==0,"single disk exact ZIP EOF")
        eocd=size-take+pos
        if entries==65535 or on_disk==65535 or cd_size==4294967295 or cd_offset==4294967295:
            need(eocd>=20,"ZIP64 locator available");stream.seek(eocd-20)
            sig,zdisk,zoff,disks=struct.unpack("<4sLQL",exact(stream,20))
            need(sig==b"PK\x06\x07" and zdisk==0 and disks==1 and 0<=zoff<eocd-20,"bounded single disk ZIP64")
            stream.seek(zoff);z=struct.unpack("<4sQ2H2L4Q",exact(stream,56))
            need(z[0]==b"PK\x06\x06" and 44<=z[1]<=4096 and zoff+12+z[1]==eocd-20
                 and z[4]==z[5]==0,"bounded complete ZIP64 record")
            on_disk,entries,cd_size,cd_offset=z[6:]
        need(entries==on_disk==3 and 0<cd_size<=MAX_CENTRAL and cd_offset+cd_size<=eocd,
             "three top entries with bounded central directory before parser")
    return {"entries":entries,"central_bytes":cd_size,"central_offset":cd_offset}

def copy_zip_member(archive,info,target,cap):
    need(info.file_size<=cap,"whole ZIP member cap before read")
    digest=hashlib.sha256();total=0
    with archive.open(info,"r") as source,exclusive(target) as output:
        while True:
            raw=source.read(min(CHUNK,info.file_size-total+1))
            if not raw: break
            need(total+len(raw)<=info.file_size,"ZIP member bounded before write")
            output.write(raw);digest.update(raw);total+=len(raw)
        os.fsync(output.fileno())
    need(total==info.file_size,"ZIP member complete CRC and EOF")
    return {"bytes":total,"sha256":digest.hexdigest()}

class JSONValues:
    def __init__(self,stream):
        self.stream=stream;self.buffer="";self.pos=0;self.eof=False
        self.codec=codecs.getincrementaldecoder("utf-8")("strict")
        self.decoder=json.JSONDecoder(object_pairs_hook=unique_object,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
    def refill(self):
        need(not self.eof,"JSON incomplete at EOF")
        if self.pos:
            self.buffer=self.buffer[self.pos:];self.pos=0
        raw=self.stream.read(65536)
        self.eof=not raw
        self.buffer+=self.codec.decode(raw,final=self.eof)
    def whitespace(self):
        while True:
            while self.pos<len(self.buffer) and self.buffer[self.pos] in " \t\r\n": self.pos+=1
            if self.pos<len(self.buffer) or self.eof:return
            self.refill()
    def char(self,wanted):
        self.whitespace();need(self.pos<len(self.buffer) and self.buffer[self.pos]==wanted,"exact JSON delimiter "+wanted);self.pos+=1
    def peek(self):
        self.whitespace()
        return self.buffer[self.pos] if self.pos<len(self.buffer) else None
    def value(self,cap=MAX_VALUE):
        self.whitespace()
        while True:
            need(len(self.buffer)-self.pos<=cap,"bounded individual manifest value")
            try:
                value,end=self.decoder.raw_decode(self.buffer,self.pos)
                if end==len(self.buffer) and not self.eof:
                    self.refill();continue
                self.pos=end;return value
            except json.JSONDecodeError:
                need(not self.eof,"complete JSON value")
                self.refill()
    def finish(self):
        self.whitespace();need(self.eof and self.pos==len(self.buffer),"full manifest EOF")

def member_schema(row):
    common={"path","mode","uid","gid","mtime_ns","kind"}
    need(type(row) is dict and common<=row.keys(),"full member record")
    key=relative(row["path"])
    need(type(row["mode"]) is str and re.fullmatch(r"[0-7]{4}",row["mode"]),"exact member permission")
    need(all(type(row[k]) is int and row[k]>=0 for k in ("uid","gid")) and type(row["mtime_ns"]) is int,"lossless member integers")
    if row["kind"]=="directory":need(set(row)==common,"directory exact record")
    elif row["kind"]=="symlink":
        need(set(row)==common|{"target","target_sha256"} and type(row["target"]) is str
             and "\0" not in row["target"] and len(os.fsencode(row["target"]))<=MAX_PATH,"symlink record")
        need(hashlib.sha256(os.fsencode(row["target"])).hexdigest()==row["target_sha256"],"complete original link target hash")
    else:
        need(row["kind"]=="file" and set(row) in (common|{"size","sha256"},common|{"size","sha256","hardlink_to"})
             and type(row["size"]) is int and row["size"]>=0
             and type(row["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",row["sha256"]),"regular file exact record")
        if "hardlink_to" in row:relative(row["hardlink_to"])
    return key

def parse_manifest(path,db):
    db.execute("CREATE TABLE members(seq INTEGER PRIMARY KEY,path BLOB UNIQUE NOT NULL,record TEXT NOT NULL)")
    headers={};count=0;kinds={"file":0,"directory":0,"symlink":0};logical=0
    with path.open("rb",buffering=0) as stream:
        reader=JSONValues(stream);reader.char("{");first=True
        while reader.peek()!="}":
            if not first:reader.char(",")
            first=False;key=reader.value();need(type(key) is str and key not in headers,"unique top manifest key");reader.char(":")
            if key=="members":
                headers[key]=True;reader.char("[");first_member=True
                while reader.peek()!="]":
                    if not first_member:reader.char(",")
                    first_member=False;row=reader.value();name=member_schema(row)
                    need(count<1000000,"member population cap")
                    if "hardlink_to" in row:
                        previous=db.execute("SELECT record FROM members WHERE path=?",(os.fsencode(row["hardlink_to"]),)).fetchone()
                        need(previous is not None,"hardlink points to earlier original record")
                        other=json.loads(previous[0])
                        need(other["kind"]=="file" and (other["size"],other["sha256"])==(row["size"],row["sha256"]),"hardlink full content identity")
                    db.execute("INSERT INTO members VALUES(?,?,?)",(count,name,dumps(row)))
                    count+=1;kinds[row["kind"]]+=1;logical+=row.get("size",0)
                reader.char("]")
            else:headers[key]=reader.value(cap=8388608)
        reader.char("}");reader.finish()
    need(set(headers)=={"schema","qualification","source_roots","requested_inputs","missing_inputs","archive","members"},"exact original packer manifest fields")
    need(headers["schema"]=="heptatorch-evidence-archive-v1" and headers["qualification"]=="transport-only","original archive schema")
    a=headers["archive"]
    need(type(a) is dict and set(a)=={"path","size","sha256"} and a["path"]=="native-evidence.tar"
         and type(a["size"]) is int and a["size"]>0 and a["size"]%512==0
         and re.fullmatch(r"[0-9a-f]{64}",a["sha256"]),"complete original TAR identity")
    need(type(headers["requested_inputs"]) is list and type(headers["missing_inputs"]) is list and type(headers["source_roots"]) is dict,"original inclusion and missing boundary")
    db.commit()
    return headers,{"members":count,"kinds":kinds,"logical_file_bytes":logical}

def numeric(raw):
    if raw[0]&128:
        value=int.from_bytes(raw,"big",signed=False)
        value-=1<<(len(raw)*8-1)
    else:
        value=int(raw.rstrip(b"\0 ").lstrip(b" ") or b"0",8)
    need(value>=0,"nonnegative original tar numeric")
    return value

def field(raw):
    value=raw.split(b"\0",1)[0]
    return value.decode("utf-8","surrogateescape")

def pax_values(raw):
    need(len(raw)<=MAX_PAX,"PAX cap before parser")
    result={};at=0
    while at<len(raw):
        space=raw.find(b" ",at,at+24)
        need(space>at and raw[at:space].isdigit(),"PAX length prefix")
        length=int(raw[at:space]);need(length>space-at+3 and at+length<=len(raw),"PAX declared exact extent")
        record=raw[space+1:at+length]
        need(record.endswith(b"\n") and b"=" in record,"PAX bounded complete record")
        key,value=record[:-1].split(b"=",1);key=key.decode("ascii")
        need(key in {"mtime","path","linkpath","uid","gid","size"} and key not in result,"only original packer PAX fields")
        need(len(value)<=MAX_PATH if key in ("path","linkpath") else len(value)<=128,"bounded individual PAX value")
        result[key]=value.decode("utf-8","surrogateescape");at+=length
    return result

class WholeStream:
    def __init__(self,source,size):
        self.source=source;self.size=size;self.total=0;self.digest=hashlib.sha256()
    def read(self,n):
        need(type(n) is int and 0<n<=CHUNK,"bounded stream call")
        raw=self.source.read(min(n,self.size-self.total+1))
        need(type(raw) is bytes and self.total+len(raw)<=self.size,"complete TAR hard cap before header/parser")
        self.digest.update(raw);self.total+=len(raw);return raw

def selected_targets(db,selections):
    need(type(selections) is list and len(selections)<=4096 and len(set(selections))==len(selections),"bounded unique explicit selection")
    targets={};mapping=[];total=0
    for path in selections:
        row=db.execute("SELECT seq,record FROM members WHERE path=?",(relative(path),)).fetchone()
        need(row is not None,"selected path explicitly exists")
        seq,encoded=row;record=json.loads(encoded)
        need(record["kind"]=="file","selected bodies are regular files or their recorded hardlinks")
        resolved=record
        while "hardlink_to" in resolved:
            parent=db.execute("SELECT record FROM members WHERE path=?",(os.fsencode(resolved["hardlink_to"]),)).fetchone()
            need(parent is not None,"hardlink recorded target")
            resolved=json.loads(parent[0])
        target=resolved["path"]
        if target not in targets:
            filename="selected/%08d.bin"%len(targets);targets[target]={"file":filename,"record":resolved}
            total+=resolved["size"]
        mapping.append({"path":path,"original_record":record,"body_file":targets[target]["file"]})
    need(total<=MAX_SELECTION,"bounded selected complete bodies")
    return targets,mapping,total

def scan_tar(source,size,wanted_sha,db,out,selections):
    targets,mapping,selected_bytes=selected_targets(db,selections)
    (out/"selected").mkdir(mode=0o700)
    stream=WholeStream(source,size);seq=0;pax={};pax_count=0;extensions=[];selected_done=set()
    with exclusive(out/"tar-verified-members.jsonl") as ledger:
        while True:
            offset=stream.total;raw=exact(stream,512)
            if raw==bytes(512):
                need(exact(stream,512)==bytes(512),"two complete TAR zero EOF headers")
                while True:
                    block=stream.read(CHUNK)
                    if not block:break
                    need(not any(block),"complete original zero TAR trailer")
                need(not pax,"no dangling original PAX header")
                break
            need(numeric(raw[148:156])==sum(raw[:148])+8*32+sum(raw[156:]),"raw TAR checksum before semantic parsing")
            need(raw[257:263]==b"ustar\0" and raw[263:265]==b"00","original POSIX PAX tar format")
            kind=raw[156:157];payload=numeric(raw[124:136]);name=field(raw[:100])
            prefix=field(raw[345:500])
            if prefix:name=prefix+"/"+name
            link=field(raw[157:257])
            if kind==b"x":
                need(payload<=MAX_PAX and pax_count<MAX_PAX_HEADERS,"raw PAX header limits before allocation")
                data=exact(stream,payload);padding=(-payload)%512
                if padding:need(exact(stream,padding)==bytes(padding),"zero PAX padding")
                extension=pax_values(data);need(not set(extension)&pax.keys(),"no duplicate pending PAX field")
                pax.update(extension);pax_count+=1
                extensions.append({"offset":offset,"header_sha256":hashlib.sha256(raw).hexdigest(),"bytes":payload,"sha256":hashlib.sha256(data).hexdigest()})
                continue
            need(kind in (b"0",b"\0",b"1",b"2",b"5"),"only original packer member types")
            name=pax.get("path",name);link=pax.get("linkpath",link)
            if kind==b"5" and name.endswith("/"):name=name[:-1]
            relative(name)
            if "size" in pax:need(pax["size"].isdigit(),"decimal PAX size");payload=int(pax["size"])
            expected=db.execute("SELECT path,record FROM members WHERE seq=?",(seq,)).fetchone()
            need(expected is not None and expected[0]==os.fsencode(name),"complete TAR member order and identity")
            row=json.loads(expected[1]);mode=numeric(raw[100:108]);uid=numeric(raw[108:116]);gid=numeric(raw[116:124])
            if "uid" in pax:need(pax["uid"].isdigit(),"decimal PAX uid");uid=int(pax["uid"])
            if "gid" in pax:need(pax["gid"].isdigit(),"decimal PAX gid");gid=int(pax["gid"])
            need("mtime" in pax,"original packer exact nanosecond PAX")
            exact_time=decimal.Decimal(pax["mtime"])*decimal.Decimal(1000000000)
            need(exact_time==exact_time.to_integral_exact() and int(exact_time)==row["mtime_ns"],"lossless original mtime_ns")
            need(mode==int(row["mode"],8) and uid==row["uid"] and gid==row["gid"],"original mode and owner fields")
            observed={"sequence":seq,"offset":offset,"path":name,"record":row,"header_sha256":hashlib.sha256(raw).hexdigest(),"PAX":extensions}
            output=None;digest=hashlib.sha256();read=0
            if row["kind"]=="directory":need(kind==b"5" and payload==0,"directory exact type and extent")
            elif row["kind"]=="symlink":need(kind==b"2" and payload==0 and link==row["target"],"original symlink metadata; never followed")
            elif "hardlink_to" in row:need(kind==b"1" and payload==0 and link==row["hardlink_to"],"original hardlink metadata; never materialized")
            else:
                need(kind in (b"0",b"\0") and payload==row["size"],"complete regular member extent")
                if name in targets:output=exclusive(out/targets[name]["file"])
                try:
                    while read<payload:
                        block=exact(stream,min(CHUNK,payload-read));digest.update(block);read+=len(block)
                        if output is not None:output.write(block)
                    need(digest.hexdigest()==row["sha256"],"every complete original file SHA")
                    if output is not None:os.fsync(output.fileno());selected_done.add(name)
                finally:
                    if output is not None:output.close()
                observed["actual_sha256"]=digest.hexdigest()
            padding=(-payload)%512
            if padding:need(exact(stream,padding)==bytes(padding),"zero original TAR data padding")
            ledger.write((dumps(observed)+"\n").encode());seq+=1;pax={};pax_count=0;extensions=[]
        os.fsync(ledger.fileno())
    count=db.execute("SELECT COUNT(*) FROM members").fetchone()[0]
    need(seq==count and selected_done==set(targets),"entire manifest and selected body population")
    need(stream.total==size and stream.digest.hexdigest()==wanted_sha,"full TAR SHA including all padding and EOF")
    return {"members":seq,"tar_bytes":stream.total,"tar_sha256":stream.digest.hexdigest(),"selected_unique_bodies":len(targets),"selected_bytes":selected_bytes,"selection":mapping}

def inspect(zip_path,out,expected,phase,selections):
    need(phase in ("metadata","scan"),"explicit inspection phase")
    out.mkdir(mode=0o700)
    actual=pin_file(zip_path)
    need(actual=={"bytes":expected["bytes"],"sha256":expected["sha256"]},"whole frozen ZIP identity")
    gate=zip_gate(zip_path)
    report={"schema":"heptatorch.original2019.bounded-zip-pax-inspection.v1","zip":actual,"zip_gate":gate,"phase":phase,"product_executed":False,"qualification":"transport-only"}
    with zipfile.ZipFile(zip_path,"r") as archive:
        rows=archive.infolist()
        need(tuple(sorted(r.filename for r in rows))==TOP and all(not r.is_dir() and not r.flag_bits&1 and r.compress_type in (0,8) and stat.S_IFMT(r.external_attr>>16) in (0,stat.S_IFREG) for r in rows),"exact three regular unencrypted original top names")
        by_name={r.filename:r for r in rows}
        v=os.statvfs(out);need(v.f_bavail*v.f_frsize>=by_name["manifest.json"].file_size*4+MAX_SELECTION+134217728,"actual local metadata/selection disk reserve")
        manifest_pin=copy_zip_member(archive,by_name["manifest.json"],out/"manifest.json",MAX_MANIFEST)
        checks_pin=copy_zip_member(archive,by_name["SHA256SUMS"],out/"SHA256SUMS",65536)
        checks=(out/"SHA256SUMS").read_text("ascii")
        expected_checks=re.fullmatch(r"([0-9a-f]{64})  native-evidence.tar\n([0-9a-f]{64})  manifest.json\n",checks)
        need(expected_checks is not None and expected_checks[2]==manifest_pin["sha256"],"complete original SHA256SUMS and manifest")
        db=sqlite3.connect(out/"members.sqlite");os.chmod(out/"members.sqlite",0o600)
        try:
            db.execute("PRAGMA journal_mode=DELETE");db.execute("PRAGMA cache_size=-8192");db.execute("PRAGMA temp_store=FILE")
            headers,population=parse_manifest(out/"manifest.json",db)
            a=headers["archive"]
            need(a["size"]==by_name["native-evidence.tar"].file_size and a["sha256"]==expected_checks[1],"original whole inner TAR size and SHA bindings")
            report.update(manifest=manifest_pin,checksums=checks_pin,headers=headers,population=population)
            if phase=="scan":
                with archive.open(by_name["native-evidence.tar"],"r") as tarstream:
                    report["scan"]=scan_tar(tarstream,a["size"],a["sha256"],db,out,selections)
            else:need(selections==[],"metadata phase claims no selected body")
        finally:db.close()
    report.update(status="PASS_COMPLETE_ORIGINAL_"+("METADATA" if phase=="metadata" else "ZIP_TAR_AND_SELECTED_BODIES"),max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,new_numerical_qualification=False)
    write_json(out/"result.json",report)
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip",type=pathlib.Path,required=True)
    parser.add_argument("--output",type=pathlib.Path,required=True)
    parser.add_argument("--config",type=pathlib.Path,required=True)
    parser.add_argument("--phase",choices=["metadata","scan"],required=True)
    args=parser.parse_args();config=json.loads(args.config.read_text(),object_pairs_hook=unique_object)
    need(set(config)=={"zip","selected_paths"},"exact transport configuration")
    result=inspect(args.zip,args.output,config["zip"],args.phase,config["selected_paths"])
    print(dumps(result))
if __name__=="__main__":main()
