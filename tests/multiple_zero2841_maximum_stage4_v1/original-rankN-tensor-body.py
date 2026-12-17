    def tensor(memory,token):
        row=memory.row(1,token);node=memory.node(row[6])
        need(node[24]==token and node[25]&0xffffffff>0 and node[30]==node[38]==1,
             "whole live public descriptor generation and ownership")
        rank,count,dtype=node[0],node[1],node[72]
        need(rank<=64 and dtype in (5,6),"finite rank-N typed descriptor")
        if rank<=4:
            shape=list(node[12:12+rank]);strides=list(node[16:16+rank])
        else:
            index=row[6]
            need(node[12]==decoder.UNION_TAG and node[15:20]==(index,node[40],rank,0,0),
                 "complete rank-N geometry union identity")
            geometry_hold,geometry_bytes=node[13:15]
            need(geometry_bytes==64+16*rank,"exact rank-N geometry allocation length")
            hold=memory.row(6,geometry_hold)
            need(hold[3:]==(1,4,index,node[40],geometry_bytes),"complete private geometry hold")
            geometry_storage,geometry_raw=memory.storage(hold[2])
            need(geometry_storage[3]==geometry_bytes and geometry_storage[5]==geometry_storage[6]==1
                 and geometry_storage[7]==0,"one strong geometry owner and its implicit weak reference")
            words=struct.unpack("<"+"Q"*(geometry_bytes//8),geometry_raw)
            need(words[:8]==(decoder.GEOMETRY_MAGIC,1,rank,index,node[40],count,geometry_bytes,0),
                 "complete geometry header binds exact descriptor and incarnation")
            shape=list(words[8:8+rank]);strides=list(words[8+rank:])
        need(math.prod(shape)==count,"complete scalar or inline shape")
        storage,physical=memory.storage(node[27]);version=memory.row(3,node[28])
        need(node[29]%2==0,"complete aligned typed offset")
        data=bytearray()
        for coordinates in itertools.product(*(range(x) for x in shape)):
            at=node[29]+2*sum(i*s for i,s in zip(coordinates,strides))
            need(0<=at<=len(physical)-2,"each actual physical typed address")
            data.extend(physical[at:at+2])
        return dict(hex=data.hex(),version=version[2],descriptor_words=list(node),
            tensor_row_words=list(row),storage_row_words=list(storage),
            version_row_words=list(version),shape=shape,strides=strides,
            token=token,node=row[6],full_storage_hex=physical.hex(),physical_offset=node[29]//2)
