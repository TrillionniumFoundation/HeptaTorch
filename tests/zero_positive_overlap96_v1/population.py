def geometry(dtype,rank,pattern,layout,suite):
    patterns={
        "one_triple":([3],[3,3],[1,1]),
        "two_holes":([3,3],[2,3],[2,2]),
        "three_triple":([2,3,5],[3,3],[1,1]),
        "separated_two":([3,17],[3,4],[2,1]),
    }
    extents,positive_sizes,positive_strides=patterns[pattern]
    if pattern=="separated_two":
        axes=[0,rank-2];positive_axes=[1,rank-1]
    else:
        axes=[i*(rank-3)//max(1,len(extents)-1)for i in range(len(extents))]
        positive_axes=[rank-2,rank-1]
    need(len(axes)==len(set(axes)) and axes==sorted(axes)
         and not set(axes).intersection(positive_axes),
         "distinct broadcast axes and disjoint two positive overlap axes")
    shape=[1]*rank
    for axis,extent in zip(axes,extents):shape[axis]=extent
    for axis,size in zip(positive_axes,positive_sizes):shape[axis]=size
    count=math.prod(shape)
    offset=1
    base_count=max(count+3,offset+sum((n-1)*s for n,s in zip(positive_sizes,positive_strides))+4)
    strides=[base_count+i for i in range(rank)]
    for axis in axes:strides[axis]=0
    for axis,stride in zip(positive_axes,positive_strides):strides[axis]=stride
    addresses=[sum(i*s for i,s in zip(x,positive_strides))
               for x in itertools.product(*(range(n)for n in positive_sizes))]
    need(len(set(addresses))<len(addresses) and all(s>0 for s in positive_strides),
         "actual residual positive-stride overlap remains after every zero reduction")
    return dict(id=f"d{dtype}-r{rank}-{pattern}-{layout}-{suite}",
        dtype=dtype,rank=rank,shape=[1]*(rank-1)+[base_count],
        base_strides=[base_count]*(rank-1)+[1],view_shape=shape,view_strides=strides,
        offset=offset,depth=3 if len(axes)>=2 else 1,hidden=len(axes)>=2,clear=True,
        geometry="zero-axis-with-residual-positive-overlap",zero_axes=axes,zero_extents=extents,
        positive_axes=positive_axes,positive_sizes=positive_sizes,positive_strides=positive_strides,
        axis=axes[0],extent=extents[0],suite=suite,prefix=1,tail=math.prod(positive_sizes),
        seed_layout=layout,pattern=pattern)

def cases():
    ranks={"one_triple":(3,4,64),"two_holes":(4,5,64),
           "three_triple":(5,8,64),"separated_two":(4,5,64)}
    rows=[geometry(dtype,rank,pattern,layout,suite)
          for dtype in (5,6)for pattern,choices in ranks.items()for rank in choices
          for layout in ("holes","offset_contiguous")for suite in ("finite","special")]
    need(len(rows)==96 and len({row["id"]for row in rows})==96,
         "complete 96 positive-overlap populations with one/two/three zero axes")
    need(all(len(row["shape"])==len(row["view_shape"])==row["rank"]
             and math.prod(row["view_shape"])<=4096 for row in rows),
         "complete rank3/4/5/8/64 geometries and bounded logical domain")
    return rows

def seed_words(case,step):
    half=case["dtype"]==5
    one=0x3c00 if half else 0x3f80
    large=0x6800 if half else 0x4380
    infinity=0x7c00 if half else 0x7f80
    quiet=0x7e00 if half else 0x7fc0
    payload_mask=0x1ff if half else 0x3f
    axes=case["zero_axes"];result=[]
    for coordinates in itertools.product(*(range(n)for n in case["view_shape"])):
        x=[coordinates[i]for i in axes]
        positive=[coordinates[i]for i in case["positive_axes"]]
        q=positive[0]*case["positive_sizes"][1]+positive[1]
        if case["suite"]=="finite":
            if step==0:
                if len(x)==1:
                    # At positive address two, ordered typed adds visit
                    # large, one, -large. Rounding each add differs from
                    # a flattened float32 scatter followed by one cast.
                    target=large if q==2 else large|0x8000 if q==6 else one
                    word=target if x[0]==0 else 0
                elif q%3==0:
                    # Complete each zero-axis reduction and cast before
                    # the next reduction or residual overlap scatter.
                    if any(x[1:-1]):word=0
                    elif x[0]==0 and x[-1]==0:word=large
                    elif x[0]==0 and x[-1]==1:word=one
                    elif x[0]==1 and x[-1]==0:word=large|0x8000
                    else:word=0
                else:
                    word=(one|(0x8000 if q%2 else 0))if not any(x)else 0
            elif step==1:
                word=0 if all(v==n-1 for v,n in zip(x,case["zero_extents"]))and q%2 else 0x8000
            else:
                word=(1+q%3)|(0x8000 if (sum(x)+q)%3==1 else 0)
        elif case["suite"]=="special":
            payload=1+((7*q+3*sum(x[:-1]))%(payload_mask-1))
            if step==0:
                if x[-1]==0:word=quiet|payload|(0x8000 if q%2 else 0)
                elif x[-1]==1:word=quiet|((payload+1)&payload_mask)|(0x8000 if q%2==0 else 0)
                else:word=0
            elif step==1:
                if x[-1]==0:word=infinity|(0x8000 if (x[0]+q)%2 else 0)
                elif x[-1]==1:word=infinity|(0 if (x[0]+q)%2 else 0x8000)
                else:word=0
            else:
                if x[-1]==0:word=infinity|payload
                elif x[-1]==case["zero_extents"][-1]-1:word=quiet|payload|0x8000
                else:word=0
        else:raise AssertionError("fixed independent zero-positive-overlap suite")
        result.append(word)
    need(len(result)==math.prod(case["view_shape"]),"complete seed word population")
    return result
