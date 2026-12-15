#!/usr/bin/env python3
"""Full original mixed-view/gradient decoder plus an explicit two-edge Add role."""
import inspect,struct,textwrap
from pathlib import Path
import support,observer223,gradient_observer
from observer import TAG
need=support.need
MAGIC_ADD=0x4849414341323234
old=inspect.getsource(gradient_observer.Memory._gradient_layout)
before='need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,\n             "noAD Tensor has no operation, requires-grad, history, view or base edge")'
after='need(node[3] == node[51] == node[83] == 0 and node[4] == node[5] == 1,\n             "Add Tensor has requires-grad and op1, without view or base fields")'
need(old.count(before)==1,"complete original noAD geometry/Storage/Version primitive")
changed=old.replace(before,after,1)
need(changed.count(after)==1 and changed.replace(after,before)==old,"whole physical decoder method inverse")
namespace=dict(gradient_observer.__dict__)
exec(compile(textwrap.dedent(changed),str(Path(__file__))+":Add-physical-role","exec",dont_inherit=True,optimize=0),namespace)
class Memory(observer223.Memory):
    _add_layout=namespace["_gradient_layout"]
    def add(self,token,*,public=None):
        p=self._add_layout(token);n=self.node(p["node"]);row=self.row(1,token)
        allowed={0,1,2,4,5,6,7,8,9,10,12,13,14,15,16,17,24,25,27,28,30,34,38,40,72}
        need(all(n[i]==0 for i in range(84)if i not in allowed),"all unassigned Add history/gradient/scratch/ViewInfo words zero")
        need(5<=p["rank"]<=64 and p["dtype"]in(5,6)and 1<p["numel"]<=262144 and p["offset"]==0
             and p["storage_bytes"]==2*p["numel"],"complete bounded canonical Add allocation")
        need(n[4]==n[5]==n[9]==n[10]==n[25]==n[30]==n[38]==1 and n[8]==p["node"]and n[40]>0,
             "real public terminal Add with exactly two enabled graph edges and no incoming edge")
        if public is not None:need(public is True,"terminal Add has one real public owner")
        stride=1
        for size,step in zip(reversed(p["shape"]),reversed(p["strides"])):
            need(step==stride,"every canonical singleton and nonsingleton Add stride");stride*=size
        hold=self.row(6,n[34]);storage,raw=self.storage(hold[2])
        need(hold[3:]==(1,0,0,0,0)and storage[3]==64 and storage[5:8]==(1,1,0),"private exactly64-byte Add provenance Hold")
        parents=[self.node(n[6]),self.node(n[7])]
        words=struct.unpack("<8Q",raw)
        need(words==(MAGIC_ADD,1,p["node"],p["incarnation"],n[6],parents[0][40],n[7],parents[1][40]),
             "all8 Add metadata words bind exact self and both immediate parent incarnations")
        for index,parent in enumerate(parents):
            view=self.view(parent[24])
            need(view["node"]==n[6+index]and view["incarnation"]<p["incarnation"],"both real older retained view parents")
            need(parent[26]>=(2 if n[6]==n[7]else 1)and parent[11]==parent[75]==0,"both incoming edges counted with duplicate multiplicity")
            need((view["dtype"],view["shape"])==(p["dtype"],p["shape"]),"both full dtype and shape equal Add")
            need(view["storage"]!=p["storage"]and view["version_handle"]!=p["version_handle"],"fresh Add owns independent data and Version")
        data,_=self.storage(n[27]);version=self.row(3,n[28])
        need(row[2:5]==(n[27],n[28],0)and n[2]==TAG+data[2]and data[5:8]==(1,1,0)and version[3]==1,
             "complete real Tensor/data pointer and unique Storage/Version ownership")
        p.update(role="AD-terminal-Add",requires_grad=True,is_view=False,public_count=n[25],total_incoming=n[26],
            graph_incoming=n[11],graph_parents=[n[6],n[7]],graph_edge_flags=[n[9],n[10]],
            chain_hold=n[34],chain_storage=hold[2],chain_words=list(words),descriptor=list(n))
        return p
ADMISSION=dict(complete_original_geometry_decoder_method_inverse=True,
    original_method_sha256=support.sha(old.encode()),Add_method_sha256=support.sha(changed.encode()),
    original_mixed_view_gradient_decoders_unchanged=True,all_two_real_edges_and_provenance_fields_required=True)
