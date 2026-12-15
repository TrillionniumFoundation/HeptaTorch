#!/usr/bin/env python3
"""Full physical decoder for bound typed gradients, retaining all original layout predicates."""
import itertools,math,struct
import adview_observer
from adview_observer import BASE_ZERO_WORDS
from observer import need,WIDTH,TAG,UNION_TAG,GEOMETRY_MAGIC

class Memory(adview_observer.Memory):
    def _base_layout(self, token, *, public=None):
        seen = self._ad_layout(token)
        node = seen['descriptor']
        need(all(node[word] == 0 for word in BASE_ZERO_WORDS if word not in (45, 48, 49)),
             "all exact base-only zero fields and no gradient/history/view payload")
        need(node[53] == node[54] == 0, "base steady-state traversal scratch is clear")
        need(node[11] == node[75] and node[26] == node[11] + node[75],
             "independent graph edge and ViewInfo base retains sum exactly")
        need(node[75] < self.q(8) and node[77] < self.q(8),
             "bounded real base retain/scratch counts")
        if public is not None:
            need(type(public) is bool and node[25] == int(public), "exact base public wrapper lifetime")
        need(node[25] != 0 or node[26] != 0,
             "a private base remains live only while real references own it")
        seen.update(role='AD-base', graph_incoming=node[11],
                    total_incoming=node[26], viewinfo_incoming=node[75])
        return seen

    def _gradient_layout(self, token):
        public = self.row(1, token)
        index = public[6]
        node = self.node(index)
        need(node[24] == token and node[25] in (0, 1) and node[30] == node[38] == 1,
             "real public Tensor owns a live descriptor")
        rank, count, dtype = node[0], node[1], node[72]
        need(rank <= 64 and dtype in WIDTH, "declared rank and dtype")
        geometry_hold = 0
        geometry_bytes = 0
        if rank <= 4:
            shape = list(node[12:12+rank])
            strides = list(node[16:16+rank])
        else:
            need(node[12] == UNION_TAG and node[15:20] == (index, node[40], rank, 0, 0),
                 "complete descriptor geometry union identity")
            geometry_hold, geometry_bytes = node[13:15]
            need(geometry_bytes == 64+16*rank, "exact geometry allocation length")
            hold = self.row(6, geometry_hold)
            need(hold[3:] == (1, 4, index, node[40], geometry_bytes), "private geometry hold record")
            storage, raw_geometry = self.storage(hold[2])
            # Storage's weak count includes its one implicit weak reference
            # while a strong owner exists; field7 marks expired Storage.
            need(storage[3] == geometry_bytes and storage[5] == storage[6] == 1 and storage[7] == 0,
                 "geometry Storage has one strong owner, one implicit weak reference and is unexpired")
            words = struct.unpack("<" + "Q" * (geometry_bytes // 8), raw_geometry)
            need(words[:8] == (GEOMETRY_MAGIC, 1, rank, index, node[40], count, geometry_bytes, 0),
                 "complete geometry header binds owner and incarnation")
            shape = list(words[8:8+rank])
            strides = list(words[8+rank:])
        need(math.prod(shape) == count, "independent logical size product")
        storage, physical = self.storage(node[27])
        version = self.row(3, node[28])
        width = WIDTH[dtype]
        need(node[29] % width == 0, "aligned element offset")
        offset = node[29] // width
        logical = bytearray()
        for coordinates in itertools.product(*(range(size) for size in shape)):
            at = width*(offset + sum(i*s for i, s in zip(coordinates, strides)))
            need(0 <= at <= len(physical)-width, "every observed logical address fits physical Storage")
            logical.extend(physical[at:at+width])
        need(node[3] == node[4] == node[5] == node[51] == node[83] == 0,
             "noAD Tensor has no operation, requires-grad, history, view or base edge")
        return dict(token=token, node=index, incarnation=node[40], dtype=dtype, rank=rank,
                    shape=shape, strides=strides, numel=count, offset=offset,
                    width=width, logical_hex=logical.hex(), physical_hex=physical.hex(),
                    storage=node[27], version_handle=node[28], version=version[2],
                    storage_bytes=len(physical), storage_references=storage[5],
                    geometry_hold=geometry_hold, geometry_bytes=geometry_bytes,
                    requires_grad=False, is_view=False)

    def gradient(self,token,*,public=None):
        seen=self._gradient_layout(token);node=self.node(seen["node"]);row=self.row(1,token)
        allowed={0,1,2,8,12,13,14,15,16,17,24,25,26,27,28,30,38,40,50,72}
        need(all(node[i]==0 for i in range(84)if i not in allowed),"every unassigned gradient descriptor word is zero")
        need(5<=seen["rank"]<=64 and seen["dtype"]in(5,6)and seen["width"]==2 and 0<seen["numel"]<=262144,"bounded typed gradient shape")
        need(node[8]==seen["node"]and node[40]!=0 and node[26]==node[50]and node[50]in(0,1),"real gradient root/incarnation and exact binding retain count")
        need(node[25]!=0 or node[50]==1,"private gradient is actually owned by leaf binding")
        if public is not None:need(node[25]==int(public),"exact gradient wrapper lifetime")
        stride=1
        for size,step in zip(reversed(seen["shape"]),reversed(seen["strides"])):
            need(step==stride,"complete contiguous gradient stride vector");stride*=size
        need(seen["offset"]==0 and seen["storage_bytes"]==2*seen["numel"],"exact raw16 gradient allocation")
        storage,_=self.storage(node[27]);version=self.row(3,node[28])
        need(row[2:5]==(node[27],node[28],0)and node[2]==TAG+storage[2]and version[3]>0,"full Tensor/Storage/Version/pointer binding")
        seen.update(role="typed-gradient",public_count=node[25],gradient_references=node[50],total_incoming=node[26],descriptor=list(node))
        return seen

    def base(self,token,*,public=None):
        seen=self._base_layout(token,public=public);node=self.node(seen["node"])
        if node[45]==0:need(node[48]==node[49]==0,"absent real leaf gradient has no pointer or incarnation")
        else:
            need(node[45]==1 and node[48]!=seen["node"],"exact distinct real leaf gradient binding")
            g=self.node(node[48]);grad=self.gradient(g[24])
            need(grad["incarnation"]==node[49]and grad["gradient_references"]==1,"leaf binding owns exact gradient incarnation")
            need((seen["dtype"],seen["shape"])==(grad["dtype"],grad["shape"]),"complete leaf/gradient dtype and rankN shape")
            need(seen["storage"]!=grad["storage"]and seen["version_handle"]!=grad["version_handle"],"independent actual gradient Storage and Version")
        seen.update(gradient_node=node[48],gradient_incarnation=node[49],gradient_present=bool(node[45]))
        return seen

