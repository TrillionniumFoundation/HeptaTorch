# Fixed I64 argmin / argmax reference inputs

This folder freezes independent CPU I64 index-reduction inputs before observing candidate HIA output. It covers rank0 through64, C/transpose/gapped/offset/broadcast/overlapping layouts, nonempty/singleton/empty dimensions, signed I64 extrema, repeated extrema and extra all-equal tensors, optional dimensions and keepdim. Every legal axis and its negative form is represented through rank8; higher ranks use explicit representative axes. The signed I64 axis endpoints are included as invalid dimension inputs.

The reference records all17 original snapshot fields, including output version and complete logical/physical bytes. The fixed upstream source contains a size-one early-fill path; its observable result is measured rather than inferred. Ties are independently observed from the official fixed wheel.

The entire previous source-custody wrapper is preserved by an exact inverse. The original11 package checks and all12567 installed-file checks remain required. The inventory commit31a77fc9... and actual wheel commitd0f2af8... retain their original explicit distinction. This reference alone qualifies no HIA implementation and closes no full upstream API.

The pinned PyTorch source excerpts are retained with the exact upstream LICENSE. No native candidate or HIA interpreter is executed by reference preparation.
