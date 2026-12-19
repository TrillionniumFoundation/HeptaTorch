"""Public stdout metadata and ordinary public identities only; no Owner capture."""
import math,struct
import common,cases,protocol,wire
FIELDS=("dtype","element_size","incarnation","is_leaf","is_view")
SCOPE=dict(protocol="HTINSP01",version=1,cases=156,payload_fields=list(FIELDS),legacy_request="HTORCH03",
    old_query2_refusal_required=True,normal_public_stdio_only=True,raw_memory_access=False,
    original14_qualification=False,Owner_qualification=False,full35_qualification=False,
    Storage_serialization_qualification=False,Torch_reference_executed=False)
class Observer:
    def __init__(self,session):self.session=session;self.checks=0
    def check(self,rule,actual,expected):
        self.checks+=1
        if actual!=expected:raise AssertionError(dict(rule=rule,actual=actual,expected=expected))
    def request(self,raw):return wire.parse(self.session.exchange(raw))
    def one(self,*command):
        status,rows=self.request(wire.packet([command]));self.check("ordinary public acceptance",status,0)
        self.check("complete ordinary single response",[r["opcode"] for r in rows],[command[0]])
        return rows[0]
    def create(self,c):
        raw=bytes.fromhex(c["storage_hex"]);words=[c["dtype"],c["rank"],c["offset"],c["storage_elements"],*c["shape"],*c["strides"]]
        geo=struct.pack("<"+"Q"*len(words),*words)
        row=self.one(147,1,1,wire.Payload(geo),len(geo),wire.Payload(raw),len(raw),0)
        common.need(row["value"]>0 and not row["payload"],"ordinary returned public Tensor handle")
        return row["value"]
    def snapshot(self,handle):
        q=self.one(147,1,2,handle);self.check("rankN query handle",q["value"],handle)
        common.need(len(q["payload"])>=112 and len(q["payload"])%8==0,"entire rankN query")
        w=struct.unpack("<"+"Q"*(len(q["payload"])//8),q["payload"]);rank=w[2]
        self.check("rankN schema",w[0],1);self.check("full geometry words",len(w),14+2*rank)
        common.need(0<=rank<=64 and w[1] in cases.WIDTH and w[9] in (0,1) and w[10] in (0,1),"ordinary declared fields")
        typed=self.one(96,handle,0);self.check("whole existing typed metadata size",len(typed["payload"]),32)
        t=struct.unpack("<4Q",typed["payload"])
        self.check("legacy typed dtype/width",list(t[:2]),[w[1],cases.WIDTH[w[1]]])
        common.need(t[2]>0 and t[3] in (0,1),"actual incarnation and leaf predicate")
        data=self.one(147,1,3,handle);self.check("whole logical byte count",len(data["payload"]),w[3]*cases.WIDTH[w[1]])
        return dict(query=list(w),typed=list(t),logical_hex=data["payload"].hex())
    def inspect(self,handle,expected):
        status,rows=self.request(protocol.inspection(handle));self.check("explicit v1 metadata status",status,0)
        self.check("explicit v1 response opcode",[r["opcode"] for r in rows],[96])
        row=rows[0];self.check("explicit v1 dtype result",row["value"],expected["typed"][0])
        self.check("all five words returned",len(row["payload"]),40)
        actual=list(struct.unpack("<5Q",row["payload"]))
        self.check("direct five fields match existing ordinary public reads",actual,expected["typed"]+[expected["query"][10]])
        return dict(zip(FIELDS,actual))
    def refused(self,raw,expected):
        status,rows=self.request(raw);self.check("complete expected refusal",status,expected);self.check("no returned records on refusal",rows,[])
    def release(self,handle):
        row=self.one(147,1,5,handle);self.check("public release result",[row["value"],row["payload"]],[1,b""])
    def case(self,c):
        self.check("literal declared population item",c,cases.population()[c["index"]])
        source=self.create(c);before=self.snapshot(source)
        q=before["query"];self.check("exact original factory geometry",q[1:6],[c["dtype"],c["rank"],math.prod(c["shape"]),c["offset"],c["storage_elements"]])
        self.check("full shape and stride",q[14:],c["shape"]+c["strides"])
        self.check("whole logical contents",before["logical_hex"],cases.logical_bytes(c).hex())
        self.check("factory leaf and nonview",before["typed"][3:]+[q[10]],[1,0])
        observed=self.inspect(source,before)
        self.refused(wire.packet([(96,source,2)]),7)
        for pos in range(5):
            for value in (1,(1<<64)-1):
                reserved=[0]*5;reserved[pos]=value
                self.refused(protocol.inspection(source,reserved=tuple(reserved)),7)
        for version in (0,2,(1<<64)-1):self.refused(protocol.inspection(source,version=version),100)
        for count in (0,2):self.refused(protocol.inspection(source,count=count),100)
        for size in (32,95,97,104):self.refused(protocol.inspection(source,declared_size=size),100)
        for query in (0,1,3):self.refused(protocol.inspection(source,query=query),7)
        for opcode in (0,97,147):self.refused(protocol.inspection(source,opcode=opcode),7)
        self.check("all public data and identities unchanged after reads/refusals",self.snapshot(source),before)
        rank=c["rank"];last=max(0,rank-1)
        viewrow=self.one(159,1,1,source,0,last,0,0);view=viewrow["value"]
        common.need(view>0 and view!=source and not viewrow["payload"],"distinct ordinary transpose view")
        v=self.snapshot(view);shape=list(c["shape"]);strides=list(c["strides"])
        if rank:shape[0],shape[-1]=shape[-1],shape[0];strides[0],strides[-1]=strides[-1],strides[0]
        self.check("view geometry",v["query"][14:],shape+strides)
        self.check("view logical contents",v["logical_hex"],cases.logical_bytes(c,shape,strides).hex())
        self.check("direct existing view flag",v["query"][10],1)
        self.check("shared actual Storage/Version identities",v["query"][6:9],q[6:9])
        view_observed=self.inspect(view,v)
        self.release(source)
        self.check("view ordinary lifetime after public base release",self.snapshot(view),v)
        self.check("view metadata stable after base release",self.inspect(view,v),view_observed)
        old_status,old_rows=self.request(wire.packet([(96,source,0)]))
        new_status,new_rows=self.request(protocol.inspection(source))
        common.need(old_status!=0 and new_status!=0,"stale public handle refused")
        self.check("stale handle preserves existing lookup error",new_status,old_status)
        self.check("stale handle no records",[old_rows,new_rows],[[],[]])
        self.release(view)
        return dict(index=c["index"],name=c["name"],source=observed,view=view_observed,
            public_reads_unchanged=True,legacy_query2_status=7,stale_status=old_status,checks=self.checks)
