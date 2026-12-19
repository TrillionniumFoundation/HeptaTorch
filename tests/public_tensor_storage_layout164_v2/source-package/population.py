"""Full prior156 layouts and independently declared empty/capacity cases."""
import cases
def population():
    plans=[dict(kind='layout',case=c)for c in cases.population()]
    for dtype,width in cases.WIDTH.items():
        plans.append(dict(kind='layout',case=dict(index=len(plans),name='dtype%d-truly-empty-storage'%dtype,
            dtype=dtype,width=width,rank=1,shape=[0],strides=[1],offset=0,storage_elements=0,
            storage_hex='',layout='truly_empty',requires_grad=False)))
    plans += [dict(kind='capacity',name='exact-maximum-public-response',shape_x=[16,1],shape_y=[1,16383],elements=262128,status=0),
              dict(kind='capacity',name='one-MiB-Storage-exceeds-response',shape_x=[512,1],shape_y=[1,512],elements=262144,status=3)]
    if len(plans)!=164:raise ValueError('all156 original layouts plus6 true-empty and2 response boundaries')
    return plans
