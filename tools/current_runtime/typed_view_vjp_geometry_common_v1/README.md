# Live typed geometry VJP213

This independent candidate extends the explicit live Half/BF16 view-VJP export with positive-stride repeated view addresses and conservatively nonoverlapping noncanonical bases. It is separate from frozen212 and from214.

The new request is `[213,1,1,view,base,seed,0,0]`. All original AD-parent,strict leaf,rank5–64,dtype,nonempty/count/resource and independent ordinary-seed checks are inherited byte-for-byte from212. The original tail's canonical-base/view-span/nonoverlap restriction is replaced by an explicit geometry classifier. Nonoverlapping base+view uses existing209. A canonical base with positive varying-axis view strides uses existing208. Both numerical kernels remain unchanged.

The bridge creates two independent ordinary noAD descriptors with copied full geometry and retained Storage/Version. It does not clear or temporarily rewrite original AD fields. It exports a new independent noAD gradient,then drops both temporary descriptors through the existing public-drop/shared-GC lifecycle. A failed command relies on the existing complete Owner transaction rollback.

The exact1988 parent is inverted byte-for-byte;all1987 non-dispatch bodies,including212 and the sharedGC/private-base gateway,remain unchanged. Only the outer dispatcher routes213. Function count1994 is a source inventory.

Expected additional original24 supported indices are7,8,19,20. Zero-stride varying view axes6/18,empty9/21,seed alias10/22,and shape errors11/23 remain outside this candidate. This expectation is not runtime acceptance. Source composition and cold build alone do not qualify numerical behavior. Fresh private-reference numerical/full17-field comparisons and complete Owner/raw replay are required separately.

Automatic backward,tape scheduling,leaf-gradient accumulation,multiedge accumulation,higher derivatives and full PyTorch closure are not claimed.
