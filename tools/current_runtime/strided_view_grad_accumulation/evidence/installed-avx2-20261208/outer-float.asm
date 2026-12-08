
/home/qq/heptatorch-cbbf7222-20261208/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000006ff7a20 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll>:
     6ff7a20:	push   rbp
     6ff7a21:	mov    r10,rdx
     6ff7a24:	mov    r9,rcx
     6ff7a27:	mov    rbp,rsp
     6ff7a2a:	push   r15
     6ff7a2c:	push   r14
     6ff7a2e:	mov    r14,rdi
     6ff7a31:	push   r13
     6ff7a33:	push   r12
     6ff7a35:	push   rbx
     6ff7a36:	mov    rbx,rsi
     6ff7a39:	and    rsp,0xffffffffffffffe0
     6ff7a3d:	sub    rsp,0xa0
     6ff7a44:	mov    QWORD PTR [rsp+0x40],r8
     6ff7a49:	cmp    r8,0x1f
     6ff7a4d:	jle    6ff8653 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xc33>
     6ff7a53:	mov    rcx,r8
     6ff7a56:	mov    r12,QWORD PTR [rdi]
     6ff7a59:	mov    rdi,QWORD PTR [rdi+0x8]
     6ff7a5d:	lea    rax,[rdx+rdx*2]
     6ff7a61:	sub    rcx,0x20
     6ff7a65:	lea    rsi,[rdx*4+0x0]
     6ff7a6d:	mov    QWORD PTR [rsp+0x70],rax
     6ff7a72:	add    rax,rax
     6ff7a75:	shr    rcx,0x5
     6ff7a79:	lea    r15,[rdi+0x80]
     6ff7a80:	add    r12,rsi
     6ff7a83:	mov    QWORD PTR [rsp+0x68],rax
     6ff7a88:	mov    r8,rcx
     6ff7a8b:	shl    rcx,0x7
     6ff7a8f:	mov    rax,rdx
     6ff7a92:	mov    QWORD PTR [rsp+0x98],r15
     6ff7a9a:	add    rcx,r15
     6ff7a9d:	lea    rdx,[r12+rsi*1]
     6ff7aa1:	shl    rax,0x5
     6ff7aa5:	mov    QWORD PTR [rsp+0x20],r8
     6ff7aaa:	mov    QWORD PTR [rsp+0x80],rcx
     6ff7ab2:	mov    rcx,r10
     6ff7ab5:	neg    rcx
     6ff7ab8:	mov    QWORD PTR [rsp+0x78],rax
     6ff7abd:	lea    rax,[r10*8+0x0]
     6ff7ac5:	lea    r15,[rcx*4+0x0]
     6ff7acd:	add    rcx,rcx
     6ff7ad0:	lea    r11,[rdx+rax*1]
     6ff7ad4:	mov    QWORD PTR [rsp+0x18],r14
     6ff7ad9:	mov    QWORD PTR [rsp+0x60],r15
     6ff7ade:	mov    r15,r10
     6ff7ae1:	lea    r13,[r11+rax*1]
     6ff7ae5:	sub    rax,r10
     6ff7ae8:	mov    QWORD PTR [rsp+0x50],rcx
     6ff7aed:	lea    rcx,[r9-0x1]
     6ff7af1:	sub    r15,rsi
     6ff7af4:	add    rsi,r10
     6ff7af7:	bsr    rcx,rcx
     6ff7afb:	mov    QWORD PTR [rsp+0x48],rsi
     6ff7b00:	lea    esi,[rcx+0x1]
     6ff7b03:	mov    QWORD PTR [rsp+0x58],r15
     6ff7b08:	movsxd rcx,esi
     6ff7b0b:	mov    DWORD PTR [rsp+0x38],esi
     6ff7b0f:	mov    esi,0x1
     6ff7b14:	sar    rcx,0x2
     6ff7b18:	shl    esi,cl
     6ff7b1a:	mov    QWORD PTR [rsp+0x30],rcx
     6ff7b1f:	movsxd rsi,esi
     6ff7b22:	mov    QWORD PTR [rsp+0x28],rsi
     6ff7b27:	cmp    r9,0x2
     6ff7b2b:	jle    6ff7f95 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x575>
     6ff7b31:	cmp    DWORD PTR [rsp+0x38],0x13
     6ff7b36:	jle    6ff8002 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5e2>
     6ff7b3c:	mov    r15,QWORD PTR [rsp+0x28]
     6ff7b41:	mov    rcx,QWORD PTR [rsp+0x30]
     6ff7b46:	mov    r8,r15
     6ff7b49:	mov    rsi,rcx
     6ff7b4c:	sub    r15,0x1
     6ff7b50:	cmp    r9,r8
     6ff7b53:	jl     6ff8021 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x601>
     6ff7b59:	mov    r14,r15
     6ff7b5c:	mov    QWORD PTR [rsp+0x90],r13
     6ff7b64:	vxorps xmm11,xmm11,xmm11
     6ff7b69:	vmovaps ymm12,ymm11
     6ff7b6e:	shl    r14,cl
     6ff7b71:	lea    rcx,[rsi+rsi*1]
     6ff7b75:	vmovaps ymm13,ymm11
     6ff7b7a:	shl    r15,cl
     6ff7b7d:	vmovaps ymm15,ymm11
     6ff7b82:	mov    rcx,r8
     6ff7b85:	xor    esi,esi
     6ff7b87:	mov    QWORD PTR [rsp+0x88],r11
     6ff7b8f:	vmovaps ymm8,ymm11
     6ff7b94:	vmovaps ymm9,ymm11
     6ff7b99:	vmovaps ymm10,ymm11
     6ff7b9e:	vmovaps ymm14,ymm11
     6ff7ba3:	vmovaps ymm6,ymm11
     6ff7ba7:	vmovaps ymm7,ymm11
     6ff7bab:	vmovaps ymm4,ymm11
     6ff7baf:	vmovaps ymm5,ymm11
     6ff7bb3:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff7bb8:	mov    r11,rbx
     6ff7bbb:	vxorps xmm3,xmm3,xmm3
     6ff7bbf:	mov    r13,rsi
     6ff7bc2:	imul   r11,rsi
     6ff7bc6:	vmovaps ymm2,ymm3
     6ff7bca:	vmovaps ymm1,ymm3
     6ff7bce:	vmovaps ymm0,ymm3
     6ff7bd2:	add    r11,rdi
     6ff7bd5:	nop    DWORD PTR [rax]
     6ff7bd8:	add    r13,0x1
     6ff7bdc:	vaddps ymm0,ymm0,YMMWORD PTR [r11]
     6ff7be1:	vaddps ymm1,ymm1,YMMWORD PTR [r11+0x20]
     6ff7be7:	vaddps ymm2,ymm2,YMMWORD PTR [r11+0x40]
     6ff7bed:	vaddps ymm3,ymm3,YMMWORD PTR [r11+0x60]
     6ff7bf3:	add    r11,rbx
     6ff7bf6:	cmp    r13,rcx
     6ff7bf9:	jne    6ff7bd8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x1b8>
     6ff7bfb:	lea    r11,[rsi+r8*1]
     6ff7bff:	vaddps ymm5,ymm5,ymm0
     6ff7c03:	vaddps ymm4,ymm4,ymm1
     6ff7c07:	vaddps ymm7,ymm7,ymm2
     6ff7c0b:	mov    rsi,r11
     6ff7c0e:	vaddps ymm6,ymm6,ymm3
     6ff7c12:	test   r14,r11
     6ff7c15:	jne    6ff7c68 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x248>
     6ff7c17:	vaddps ymm14,ymm14,ymm5
     6ff7c1b:	vaddps ymm10,ymm10,ymm4
     6ff7c1f:	vaddps ymm9,ymm9,ymm7
     6ff7c23:	vaddps ymm8,ymm8,ymm6
     6ff7c27:	test   r15,r11
     6ff7c2a:	jne    6ff7fed <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5cd>
     6ff7c30:	vaddps ymm11,ymm11,ymm8
     6ff7c35:	vxorps xmm8,xmm8,xmm8
     6ff7c3a:	vaddps ymm15,ymm15,ymm14
     6ff7c3f:	vaddps ymm13,ymm13,ymm10
     6ff7c44:	vaddps ymm12,ymm12,ymm9
     6ff7c49:	vmovaps ymm10,ymm8
     6ff7c4e:	vmovaps ymm9,ymm8
     6ff7c53:	vmovaps ymm14,ymm8
     6ff7c58:	vmovaps ymm6,ymm8
     6ff7c5c:	vmovaps ymm7,ymm8
     6ff7c60:	vmovaps ymm4,ymm8
     6ff7c64:	vmovaps ymm5,ymm8
     6ff7c68:	add    r11,r8
     6ff7c6b:	add    rcx,r8
     6ff7c6e:	cmp    r9,r11
     6ff7c71:	jge    6ff7bb8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x198>
     6ff7c77:	mov    r13,QWORD PTR [rsp+0x90]
     6ff7c7f:	mov    r11,QWORD PTR [rsp+0x88]
     6ff7c87:	cmp    r9,rsi
     6ff7c8a:	jle    6ff7fd8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x5b8>
     6ff7c90:	mov    rcx,rbx
     6ff7c93:	vxorps xmm1,xmm1,xmm1
     6ff7c97:	imul   rcx,rsi
     6ff7c9b:	vmovaps ymm2,ymm1
     6ff7c9f:	vmovaps ymm0,ymm1
     6ff7ca3:	vmovaps ymm3,ymm1
     6ff7ca7:	add    rcx,rdi
     6ff7caa:	nop    WORD PTR [rax+rax*1+0x0]
     6ff7cb0:	add    rsi,0x1
     6ff7cb4:	vaddps ymm3,ymm3,YMMWORD PTR [rcx]
     6ff7cb8:	vaddps ymm0,ymm0,YMMWORD PTR [rcx+0x20]
     6ff7cbd:	vaddps ymm2,ymm2,YMMWORD PTR [rcx+0x40]
     6ff7cc2:	vaddps ymm1,ymm1,YMMWORD PTR [rcx+0x60]
     6ff7cc7:	add    rcx,rbx
     6ff7cca:	cmp    r9,rsi
     6ff7ccd:	jne    6ff7cb0 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x290>
     6ff7ccf:	vaddps ymm3,ymm5,ymm3
     6ff7cd3:	mov    r14,QWORD PTR [rsp+0x60]
     6ff7cd8:	mov    rcx,r10
     6ff7cdb:	vaddps ymm0,ymm4,ymm0
     6ff7cdf:	mov    r15,QWORD PTR [rsp+0x58]
     6ff7ce4:	neg    rcx
     6ff7ce7:	vaddps ymm2,ymm2,ymm7
     6ff7ceb:	vaddps ymm1,ymm1,ymm6
     6ff7cef:	mov    r8,QWORD PTR [rsp+0x50]
     6ff7cf4:	mov    rdi,QWORD PTR [rsp+0x70]
     6ff7cf9:	vaddps ymm3,ymm3,ymm14
     6ff7cfe:	vaddps ymm0,ymm0,ymm10
     6ff7d03:	mov    rsi,QWORD PTR [rsp+0x68]
     6ff7d08:	vaddps ymm2,ymm2,ymm9
     6ff7d0d:	vaddps ymm1,ymm1,ymm8
     6ff7d12:	vaddps ymm3,ymm3,ymm15
     6ff7d17:	vaddss xmm5,xmm3,DWORD PTR [r12+r14*1]
     6ff7d1d:	vaddps ymm0,ymm0,ymm13
     6ff7d22:	vaddps ymm2,ymm2,ymm12
     6ff7d27:	vaddps ymm1,ymm1,ymm11
     6ff7d2c:	vmovss DWORD PTR [r12+r14*1],xmm5
     6ff7d32:	vshufps xmm5,xmm3,xmm3,0x55
     6ff7d37:	vshufps xmm4,xmm3,xmm3,0xff
     6ff7d3c:	vaddss xmm5,xmm5,DWORD PTR [r12+r15*1]
     6ff7d42:	vmovss DWORD PTR [r12+r15*1],xmm5
     6ff7d48:	vunpckhps xmm5,xmm3,xmm3
     6ff7d4c:	vaddss xmm5,xmm5,DWORD PTR [r12+r8*1]
     6ff7d52:	vextractf128 xmm3,ymm3,0x1
     6ff7d58:	vmovss DWORD PTR [r12+r8*1],xmm5
     6ff7d5e:	vaddss xmm4,xmm4,DWORD PTR [r12+rcx*1]
     6ff7d64:	vmovss DWORD PTR [r12+rcx*1],xmm4
     6ff7d6a:	vmovss xmm4,DWORD PTR [r12]
     6ff7d70:	vaddss xmm4,xmm4,xmm3
     6ff7d74:	vmovss DWORD PTR [r12],xmm4
     6ff7d7a:	vshufps xmm4,xmm3,xmm3,0x55
     6ff7d7f:	vaddss xmm4,xmm4,DWORD PTR [r12+r10*1]
     6ff7d85:	vmovss DWORD PTR [r12+r10*1],xmm4
     6ff7d8b:	vunpckhps xmm4,xmm3,xmm3
     6ff7d8f:	vaddss xmm4,xmm4,DWORD PTR [r12+r10*2]
     6ff7d95:	vshufps xmm3,xmm3,xmm3,0xff
     6ff7d9a:	vmovss DWORD PTR [r12+r10*2],xmm4
     6ff7da0:	vaddss xmm3,xmm3,DWORD PTR [r12+rdi*1]
     6ff7da6:	vmovss DWORD PTR [r12+rdi*1],xmm3
     6ff7dac:	vmovss xmm4,DWORD PTR [rdx]
     6ff7db0:	vshufps xmm3,xmm0,xmm0,0xff
     6ff7db5:	vaddss xmm4,xmm4,xmm0
     6ff7db9:	vmovss DWORD PTR [rdx],xmm4
     6ff7dbd:	vshufps xmm4,xmm0,xmm0,0x55
     6ff7dc2:	vaddss xmm4,xmm4,DWORD PTR [rdx+r10*1]
     6ff7dc8:	vmovss DWORD PTR [rdx+r10*1],xmm4
     6ff7dce:	vunpckhps xmm4,xmm0,xmm0
     6ff7dd2:	vaddss xmm4,xmm4,DWORD PTR [r12+rsi*1]
     6ff7dd8:	vextractf128 xmm0,ymm0,0x1
     6ff7dde:	vmovss DWORD PTR [r12+rsi*1],xmm4
     6ff7de4:	vaddss xmm3,xmm3,DWORD PTR [r12+rax*1]
     6ff7dea:	vmovss DWORD PTR [r12+rax*1],xmm3
     6ff7df0:	vmovss xmm3,DWORD PTR [r11+r14*1]
     6ff7df6:	vaddss xmm3,xmm3,xmm0
     6ff7dfa:	vmovss DWORD PTR [r11+r14*1],xmm3
     6ff7e00:	vshufps xmm3,xmm0,xmm0,0x55
     6ff7e05:	vaddss xmm3,xmm3,DWORD PTR [r11+r15*1]
     6ff7e0b:	vmovss DWORD PTR [r11+r15*1],xmm3
     6ff7e11:	vunpckhps xmm3,xmm0,xmm0
     6ff7e15:	vaddss xmm3,xmm3,DWORD PTR [r11+r8*1]
     6ff7e1b:	vshufps xmm0,xmm0,xmm0,0xff
     6ff7e20:	mov    rcx,QWORD PTR [rsp+0x48]
     6ff7e25:	vmovss DWORD PTR [r11+r8*1],xmm3
     6ff7e2b:	vaddss xmm0,xmm0,DWORD PTR [rdx+rax*1]
     6ff7e30:	vmovss DWORD PTR [rdx+rax*1],xmm0
     6ff7e35:	vmovss xmm3,DWORD PTR [r11]
     6ff7e3a:	vshufps xmm0,xmm2,xmm2,0xff
     6ff7e3f:	vaddss xmm3,xmm3,xmm2
     6ff7e43:	vmovss DWORD PTR [r11],xmm3
     6ff7e48:	vshufps xmm3,xmm2,xmm2,0x55
     6ff7e4d:	vaddss xmm3,xmm3,DWORD PTR [r11+r10*1]
     6ff7e53:	vmovss DWORD PTR [r11+r10*1],xmm3
     6ff7e59:	vunpckhps xmm3,xmm2,xmm2
     6ff7e5d:	vaddss xmm3,xmm3,DWORD PTR [r11+r10*2]
     6ff7e63:	vmovss DWORD PTR [r11+r10*2],xmm3
     6ff7e69:	vaddss xmm0,xmm0,DWORD PTR [r11+rdi*1]
     6ff7e6f:	vmovss DWORD PTR [r11+rdi*1],xmm0
     6ff7e75:	vextractf128 xmm0,ymm2,0x1
     6ff7e7b:	vmovss xmm2,DWORD PTR [r11+r10*4]
     6ff7e81:	vaddss xmm2,xmm2,xmm0
     6ff7e85:	vmovss DWORD PTR [r11+r10*4],xmm2
     6ff7e8b:	vshufps xmm2,xmm0,xmm0,0x55
     6ff7e90:	vaddss xmm2,xmm2,DWORD PTR [r11+rcx*1]
     6ff7e96:	vmovss DWORD PTR [r11+rcx*1],xmm2
     6ff7e9c:	vunpckhps xmm2,xmm0,xmm0
     6ff7ea0:	vaddss xmm2,xmm2,DWORD PTR [r11+rsi*1]
     6ff7ea6:	vshufps xmm0,xmm0,xmm0,0xff
     6ff7eab:	vmovss DWORD PTR [r11+rsi*1],xmm2
     6ff7eb1:	vaddss xmm0,xmm0,DWORD PTR [r11+rax*1]
     6ff7eb7:	vmovss DWORD PTR [r11+rax*1],xmm0
     6ff7ebd:	vmovss xmm2,DWORD PTR [r13+0x0]
     6ff7ec3:	vshufps xmm0,xmm1,xmm1,0xff
     6ff7ec8:	vaddss xmm2,xmm2,xmm1
     6ff7ecc:	vmovss DWORD PTR [r13+0x0],xmm2
     6ff7ed2:	vshufps xmm2,xmm1,xmm1,0x55
     6ff7ed7:	vaddss xmm2,xmm2,DWORD PTR [r13+r10*1+0x0]
     6ff7ede:	vmovss DWORD PTR [r13+r10*1+0x0],xmm2
     6ff7ee5:	vunpckhps xmm2,xmm1,xmm1
     6ff7ee9:	vaddss xmm2,xmm2,DWORD PTR [r13+r10*2+0x0]
     6ff7ef0:	vmovss DWORD PTR [r13+r10*2+0x0],xmm2
     6ff7ef7:	vaddss xmm0,xmm0,DWORD PTR [r13+rdi*1+0x0]
     6ff7efe:	vmovss DWORD PTR [r13+rdi*1+0x0],xmm0
     6ff7f05:	vextractf128 xmm0,ymm1,0x1
     6ff7f0b:	vmovss xmm1,DWORD PTR [r13+r10*4+0x0]
     6ff7f12:	vaddss xmm1,xmm1,xmm0
     6ff7f16:	vmovss DWORD PTR [r13+r10*4+0x0],xmm1
     6ff7f1d:	vshufps xmm1,xmm0,xmm0,0x55
     6ff7f22:	vaddss xmm1,xmm1,DWORD PTR [r13+rcx*1+0x0]
     6ff7f29:	vmovss DWORD PTR [r13+rcx*1+0x0],xmm1
     6ff7f30:	vunpckhps xmm1,xmm0,xmm0
     6ff7f34:	vshufps xmm0,xmm0,xmm0,0xff
     6ff7f39:	vaddss xmm1,xmm1,DWORD PTR [r13+rsi*1+0x0]
     6ff7f40:	mov    rdi,QWORD PTR [rsp+0x78]
     6ff7f45:	vmovss DWORD PTR [r13+rsi*1+0x0],xmm1
     6ff7f4c:	add    r12,rdi
     6ff7f4f:	add    rdx,rdi
     6ff7f52:	add    r11,rdi
     6ff7f55:	vaddss xmm0,xmm0,DWORD PTR [r13+rax*1+0x0]
     6ff7f5c:	mov    rsi,QWORD PTR [rsp+0x98]
     6ff7f64:	vmovss DWORD PTR [r13+rax*1+0x0],xmm0
     6ff7f6b:	add    r13,rdi
     6ff7f6e:	mov    rdi,rsi
     6ff7f71:	cmp    QWORD PTR [rsp+0x80],rsi
     6ff7f79:	je     6ff8060 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x640>
     6ff7f7f:	sub    rsi,0xffffffffffffff80
     6ff7f83:	mov    QWORD PTR [rsp+0x98],rsi
     6ff7f8b:	cmp    r9,0x2
     6ff7f8f:	jg     6ff7b31 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x111>
     6ff7f95:	vxorps xmm11,xmm11,xmm11
     6ff7f9a:	xor    esi,esi
     6ff7f9c:	vmovaps ymm12,ymm11
     6ff7fa1:	vmovaps ymm13,ymm11
     6ff7fa6:	vmovaps ymm15,ymm11
     6ff7fab:	vmovaps ymm8,ymm11
     6ff7fb0:	vmovaps ymm9,ymm11
     6ff7fb5:	vmovaps ymm10,ymm11
     6ff7fba:	vmovaps ymm14,ymm11
     6ff7fbf:	vmovaps ymm6,ymm11
     6ff7fc3:	vmovaps ymm7,ymm11
     6ff7fc7:	vmovaps ymm4,ymm11
     6ff7fcb:	vmovaps ymm5,ymm11
     6ff7fcf:	cmp    r9,rsi
     6ff7fd2:	jg     6ff7c90 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x270>
     6ff7fd8:	vxorps xmm1,xmm1,xmm1
     6ff7fdc:	vmovaps ymm2,ymm1
     6ff7fe0:	vmovaps ymm0,ymm1
     6ff7fe4:	vmovaps ymm3,ymm1
     6ff7fe8:	jmp    6ff7ccf <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2af>
     6ff7fed:	vxorps xmm6,xmm6,xmm6
     6ff7ff1:	vmovaps ymm7,ymm6
     6ff7ff5:	vmovaps ymm4,ymm6
     6ff7ff9:	vmovaps ymm5,ymm6
     6ff7ffd:	jmp    6ff7c68 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x248>
     6ff8002:	mov    r8d,0x10
     6ff8008:	mov    r15d,0xf
     6ff800e:	mov    ecx,0x4
     6ff8013:	mov    esi,0x4
     6ff8018:	cmp    r9,r8
     6ff801b:	jge    6ff7b59 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x139>
     6ff8021:	vxorps xmm8,xmm8,xmm8
     6ff8026:	xor    esi,esi
     6ff8028:	vmovaps ymm9,ymm8
     6ff802d:	vmovaps ymm10,ymm8
     6ff8032:	vmovaps ymm12,ymm8
     6ff8037:	vmovaps ymm15,ymm8
     6ff803c:	vmovaps ymm13,ymm8
     6ff8041:	vmovaps ymm11,ymm8
     6ff8046:	vmovaps ymm5,ymm8
     6ff804a:	vmovaps ymm14,ymm8
     6ff804f:	vmovaps ymm4,ymm8
     6ff8053:	vmovaps ymm6,ymm8
     6ff8057:	vmovaps ymm7,ymm8
     6ff805b:	jmp    6ff7c90 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x270>
     6ff8060:	mov    r8,QWORD PTR [rsp+0x20]
     6ff8065:	mov    r14,QWORD PTR [rsp+0x18]
     6ff806a:	add    r8,0x1
     6ff806e:	mov    rax,r8
     6ff8071:	shl    rax,0x5
     6ff8075:	lea    rdx,[rax+0x7]
     6ff8079:	cmp    QWORD PTR [rsp+0x40],rdx
     6ff807e:	jle    6ff84ea <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xaca>
     6ff8084:	test   r9,r9
     6ff8087:	lea    rdx,[r9+0x3]
     6ff808b:	mov    rsi,r10
     6ff808e:	mov    rcx,QWORD PTR [r14]
     6ff8091:	cmovns rdx,r9
     6ff8095:	imul   rsi,rax
     6ff8099:	mov    QWORD PTR [rsp+0x48],rax
     6ff809e:	lea    rdi,[rbx*4+0x0]
     6ff80a6:	mov    QWORD PTR [rsp+0x98],rax
     6ff80ae:	lea    r8,[rbx+rbx*2]
     6ff80b2:	sar    rdx,0x2
     6ff80b6:	mov    QWORD PTR [rsp+0x38],r14
     6ff80bb:	mov    r15,rdx
     6ff80be:	lea    r12,[rdx-0x1]
     6ff80c2:	lea    rdx,[rdx*4+0x0]
     6ff80ca:	mov    QWORD PTR [rsp+0x88],rdx
     6ff80d2:	lea    rdx,[r10+r10*2]
     6ff80d6:	bsr    r12,r12
     6ff80da:	mov    QWORD PTR [rsp+0x70],rdx
     6ff80df:	lea    rdx,[r10*8+0x0]
     6ff80e7:	mov    QWORD PTR [rsp+0x78],rdx
     6ff80ec:	lea    rdx,[rcx+rsi*1]
     6ff80f0:	lea    rsi,[rsi+r10*4]
     6ff80f4:	lea    r11,[rcx+rsi*1]
     6ff80f8:	mov    rcx,QWORD PTR [r14+0x8]
     6ff80fc:	mov    QWORD PTR [rsp+0x90],rdx
     6ff8104:	lea    r13,[rcx+rax*4]
     6ff8108:	mov    rcx,r15
     6ff810b:	mov    rax,r10
     6ff810e:	imul   rcx,rbx
     6ff8112:	lea    rsi,[rcx*4+0x0]
     6ff811a:	mov    QWORD PTR [rsp+0x80],rsi
     6ff8122:	lea    esi,[r12+0x1]
     6ff8127:	movsxd rcx,esi
     6ff812a:	mov    DWORD PTR [rsp+0x68],esi
     6ff812e:	mov    esi,0x1
     6ff8133:	sar    rcx,0x2
     6ff8137:	shl    esi,cl
     6ff8139:	mov    QWORD PTR [rsp+0x60],rcx
     6ff813e:	movsxd rsi,esi
     6ff8141:	mov    QWORD PTR [rsp+0x58],rsi
     6ff8146:	sub    rsi,0x1
     6ff814a:	mov    QWORD PTR [rsp+0x50],rsi
     6ff814f:	cmp    r9,0xb
     6ff8153:	jle    6ff844b <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xa2b>
     6ff8159:	mov    edx,DWORD PTR [rsp+0x68]
     6ff815d:	mov    rsi,QWORD PTR [rsp+0x60]
     6ff8162:	mov    ecx,0x4
     6ff8167:	mov    r12d,0x10
     6ff816d:	cmp    edx,0x14
     6ff8170:	cmovge r12,QWORD PTR [rsp+0x58]
     6ff8176:	cmovge rcx,rsi
     6ff817a:	mov    r10,rcx
     6ff817d:	mov    ecx,0x4
     6ff8182:	cmovge ecx,esi
     6ff8185:	mov    esi,0xf
     6ff818a:	cmovge rsi,QWORD PTR [rsp+0x50]
     6ff8190:	cmp    r15,r12
     6ff8193:	jl     6ff8614 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xbf4>
     6ff8199:	mov    rdx,rsi
     6ff819c:	mov    QWORD PTR [rsp+0x28],rax
     6ff81a1:	vxorps xmm14,xmm14,xmm14
     6ff81a6:	lea    r14,[r12+r12*1]
     6ff81aa:	shl    rdx,cl
     6ff81ad:	mov    QWORD PTR [rsp+0x20],r9
     6ff81b2:	lea    rcx,[r10+r10*1]
     6ff81b6:	vmovaps ymm13,ymm14
     6ff81bb:	shl    rsi,cl
     6ff81be:	mov    QWORD PTR [rsp+0x30],r11
     6ff81c3:	mov    r10,r12
     6ff81c6:	vmovaps ymm12,ymm14
     6ff81cb:	vmovaps ymm15,ymm14
     6ff81d0:	vmovaps ymm9,ymm14
     6ff81d5:	vmovaps ymm8,ymm14
     6ff81da:	mov    r11,rsi
     6ff81dd:	vmovaps ymm10,ymm14
     6ff81e2:	vmovaps ymm11,ymm14
     6ff81e7:	vmovaps ymm7,ymm14
     6ff81eb:	vmovaps ymm4,ymm14
     6ff81ef:	vmovaps ymm6,ymm14
     6ff81f3:	vmovaps ymm5,ymm14
     6ff81f7:	nop    WORD PTR [rax+rax*1+0x0]
     6ff8200:	mov    r9,r10
     6ff8203:	mov    rax,rdi
     6ff8206:	vxorps xmm3,xmm3,xmm3
     6ff820a:	vmovaps ymm2,ymm3
     6ff820e:	vmovaps ymm1,ymm3
     6ff8212:	vmovaps ymm0,ymm3
     6ff8216:	sub    r9,r12
     6ff8219:	imul   rax,r9
     6ff821d:	mov    rcx,r9
     6ff8220:	add    rax,r13
     6ff8223:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff8228:	add    rcx,0x1
     6ff822c:	vaddps ymm0,ymm0,YMMWORD PTR [rax]
     6ff8230:	vaddps ymm1,ymm1,YMMWORD PTR [rax+rbx*1]
     6ff8235:	mov    rsi,r10
     6ff8238:	vaddps ymm2,ymm2,YMMWORD PTR [rax+rbx*2]
     6ff823d:	vaddps ymm3,ymm3,YMMWORD PTR [rax+r8*1]
     6ff8243:	add    rax,rdi
     6ff8246:	cmp    rcx,r10
     6ff8249:	jne    6ff8228 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x808>
     6ff824b:	vaddps ymm5,ymm5,ymm0
     6ff824f:	vaddps ymm6,ymm6,ymm1
     6ff8253:	vaddps ymm4,ymm4,ymm2
     6ff8257:	vaddps ymm7,ymm7,ymm3
     6ff825b:	test   rdx,r10
     6ff825e:	jne    6ff82b1 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x891>
     6ff8260:	vaddps ymm11,ymm11,ymm5
     6ff8264:	vaddps ymm10,ymm10,ymm6
     6ff8268:	vaddps ymm8,ymm8,ymm4
     6ff826c:	vaddps ymm9,ymm9,ymm7
     6ff8270:	test   r11,r10
     6ff8273:	jne    6ff84a3 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xa83>
     6ff8279:	vaddps ymm14,ymm14,ymm9
     6ff827e:	vxorps xmm9,xmm9,xmm9
     6ff8283:	vaddps ymm15,ymm15,ymm11
     6ff8288:	vaddps ymm12,ymm12,ymm10
     6ff828d:	vaddps ymm13,ymm13,ymm8
     6ff8292:	vmovaps ymm10,ymm9
     6ff8297:	vmovaps ymm8,ymm9
     6ff829c:	vmovaps ymm11,ymm9
     6ff82a1:	vmovaps ymm7,ymm9
     6ff82a5:	vmovaps ymm4,ymm9
     6ff82a9:	vmovaps ymm6,ymm9
     6ff82ad:	vmovaps ymm5,ymm9
     6ff82b1:	lea    r10,[r14+r9*1]
     6ff82b5:	cmp    r15,r10
     6ff82b8:	jge    6ff8200 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x7e0>
     6ff82be:	mov    r11,QWORD PTR [rsp+0x30]
     6ff82c3:	mov    rax,QWORD PTR [rsp+0x28]
     6ff82c8:	mov    r9,QWORD PTR [rsp+0x20]
     6ff82cd:	cmp    r15,rsi
     6ff82d0:	jle    6ff848e <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xa6e>
     6ff82d6:	mov    rcx,rdi
     6ff82d9:	vxorps xmm1,xmm1,xmm1
     6ff82dd:	imul   rcx,rsi
     6ff82e1:	vmovaps ymm2,ymm1
     6ff82e5:	vmovaps ymm3,ymm1
     6ff82e9:	vmovaps ymm0,ymm1
     6ff82ed:	add    rcx,r13
     6ff82f0:	add    rsi,0x1
     6ff82f4:	vaddps ymm0,ymm0,YMMWORD PTR [rcx]
     6ff82f8:	vaddps ymm3,ymm3,YMMWORD PTR [rcx+rbx*1]
     6ff82fd:	vaddps ymm2,ymm2,YMMWORD PTR [rcx+rbx*2]
     6ff8302:	vaddps ymm1,ymm1,YMMWORD PTR [rcx+r8*1]
     6ff8308:	add    rcx,rdi
     6ff830b:	cmp    r15,rsi
     6ff830e:	jne    6ff82f0 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x8d0>
     6ff8310:	vaddps ymm0,ymm5,ymm0
     6ff8314:	vaddps ymm3,ymm6,ymm3
     6ff8318:	mov    rcx,QWORD PTR [rsp+0x88]
     6ff8320:	vaddps ymm2,ymm4,ymm2
     6ff8324:	vaddps ymm1,ymm7,ymm1
     6ff8328:	vaddps ymm0,ymm0,ymm11
     6ff832d:	vaddps ymm3,ymm3,ymm10
     6ff8332:	vaddps ymm2,ymm2,ymm8
     6ff8337:	vaddps ymm1,ymm1,ymm9
     6ff833c:	vaddps ymm0,ymm0,ymm15
     6ff8341:	vaddps ymm3,ymm3,ymm12
     6ff8346:	vaddps ymm2,ymm2,ymm13
     6ff834b:	vaddps ymm1,ymm1,ymm14
     6ff8350:	cmp    r9,rcx
     6ff8353:	jle    6ff8378 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x958>
     6ff8355:	mov    rdx,QWORD PTR [rsp+0x80]
     6ff835d:	lea    rsi,[rdx+r13*1]
     6ff8361:	nop    DWORD PTR [rax+0x0]
     6ff8368:	add    rcx,0x1
     6ff836c:	vaddps ymm0,ymm0,YMMWORD PTR [rsi]
     6ff8370:	add    rsi,rbx
     6ff8373:	cmp    r9,rcx
     6ff8376:	jne    6ff8368 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x948>
     6ff8378:	vaddps ymm0,ymm0,ymm3
     6ff837c:	mov    rsi,QWORD PTR [rsp+0x70]
     6ff8381:	mov    rdx,QWORD PTR [rsp+0x90]
     6ff8389:	add    r13,0x20
     6ff838d:	mov    r14,QWORD PTR [rsp+0x78]
     6ff8392:	mov    rcx,QWORD PTR [rsp+0x98]
     6ff839a:	vaddps ymm0,ymm0,ymm2
     6ff839e:	vaddps ymm0,ymm0,ymm1
     6ff83a2:	vaddss xmm2,xmm0,DWORD PTR [rdx]
     6ff83a6:	vmovss DWORD PTR [rdx],xmm2
     6ff83aa:	vshufps xmm2,xmm0,xmm0,0x55
     6ff83af:	vaddss xmm2,xmm2,DWORD PTR [rdx+rax*1]
     6ff83b4:	vshufps xmm1,xmm0,xmm0,0xff
     6ff83b9:	vmovss DWORD PTR [rdx+rax*1],xmm2
     6ff83be:	vunpckhps xmm2,xmm0,xmm0
     6ff83c2:	vaddss xmm2,xmm2,DWORD PTR [rdx+rax*2]
     6ff83c7:	vextractf128 xmm0,ymm0,0x1
     6ff83cd:	vmovss DWORD PTR [rdx+rax*2],xmm2
     6ff83d2:	vaddss xmm1,xmm1,DWORD PTR [rdx+rsi*1]
     6ff83d7:	vmovss DWORD PTR [rdx+rsi*1],xmm1
     6ff83dc:	vmovss xmm1,DWORD PTR [r11]
     6ff83e1:	add    rdx,r14
     6ff83e4:	mov    QWORD PTR [rsp+0x90],rdx
     6ff83ec:	vaddss xmm1,xmm1,xmm0
     6ff83f0:	vmovss DWORD PTR [r11],xmm1
     6ff83f5:	vshufps xmm1,xmm0,xmm0,0x55
     6ff83fa:	vaddss xmm1,xmm1,DWORD PTR [r11+rax*1]
     6ff8400:	vmovss DWORD PTR [r11+rax*1],xmm1
     6ff8406:	vunpckhps xmm1,xmm0,xmm0
     6ff840a:	vaddss xmm1,xmm1,DWORD PTR [r11+rax*2]
     6ff8410:	vshufps xmm0,xmm0,xmm0,0xff
     6ff8415:	vmovss DWORD PTR [r11+rax*2],xmm1
     6ff841b:	vaddss xmm0,xmm0,DWORD PTR [r11+rsi*1]
     6ff8421:	vmovss DWORD PTR [r11+rsi*1],xmm0
     6ff8427:	lea    rsi,[rcx+0x8]
     6ff842b:	add    r11,r14
     6ff842e:	add    rcx,0xf
     6ff8432:	cmp    QWORD PTR [rsp+0x40],rcx
     6ff8437:	jle    6ff84b8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xa98>
     6ff8439:	mov    QWORD PTR [rsp+0x98],rsi
     6ff8441:	cmp    r9,0xb
     6ff8445:	jg     6ff8159 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x739>
     6ff844b:	vxorps xmm14,xmm14,xmm14
     6ff8450:	xor    esi,esi
     6ff8452:	vmovaps ymm13,ymm14
     6ff8457:	vmovaps ymm12,ymm14
     6ff845c:	vmovaps ymm15,ymm14
     6ff8461:	vmovaps ymm9,ymm14
     6ff8466:	vmovaps ymm8,ymm14
     6ff846b:	vmovaps ymm10,ymm14
     6ff8470:	vmovaps ymm11,ymm14
     6ff8475:	vmovaps ymm7,ymm14
     6ff8479:	vmovaps ymm4,ymm14
     6ff847d:	vmovaps ymm6,ymm14
     6ff8481:	vmovaps ymm5,ymm14
     6ff8485:	cmp    r15,rsi
     6ff8488:	jg     6ff82d6 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x8b6>
     6ff848e:	vxorps xmm1,xmm1,xmm1
     6ff8492:	vmovaps ymm2,ymm1
     6ff8496:	vmovaps ymm3,ymm1
     6ff849a:	vmovaps ymm0,ymm1
     6ff849e:	jmp    6ff8310 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x8f0>
     6ff84a3:	vxorps xmm7,xmm7,xmm7
     6ff84a7:	vmovaps ymm4,ymm7
     6ff84ab:	vmovaps ymm6,ymm7
     6ff84af:	vmovaps ymm5,ymm7
     6ff84b3:	jmp    6ff82b1 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x891>
     6ff84b8:	mov    rdi,QWORD PTR [rsp+0x40]
     6ff84bd:	mov    r10,rax
     6ff84c0:	mov    rax,QWORD PTR [rsp+0x48]
     6ff84c5:	mov    r14,QWORD PTR [rsp+0x38]
     6ff84ca:	lea    rdx,[rdi-0x8]
     6ff84ce:	lea    rcx,[rax+0x7]
     6ff84d2:	sub    rdx,rax
     6ff84d5:	and    rdx,0xfffffffffffffff8
     6ff84d9:	cmp    rdi,rcx
     6ff84dc:	mov    ecx,0x0
     6ff84e1:	cmovle rdx,rcx
     6ff84e5:	lea    rax,[rax+rdx*1+0x8]
     6ff84ea:	mov    rsi,QWORD PTR [rsp+0x40]
     6ff84ef:	cmp    rsi,rax
     6ff84f2:	jle    6ff8602 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xbe2>
     6ff84f8:	test   r9,r9
     6ff84fb:	lea    r8,[r9+0x3]
     6ff84ff:	mov    QWORD PTR [rsp+0x78],r10
     6ff8504:	lea    rdx,[rbx*4+0x0]
     6ff850c:	cmovns r8,r9
     6ff8510:	mov    QWORD PTR [rsp+0x98],rdx
     6ff8518:	mov    rdx,QWORD PTR [r14+0x8]
     6ff851c:	mov    rdi,r8
     6ff851f:	lea    r15,[rdx+rax*4]
     6ff8523:	and    r8,0xfffffffffffffffc
     6ff8527:	sar    rdi,0x2
     6ff852b:	imul   rax,r10
     6ff852f:	add    rax,QWORD PTR [r14]
     6ff8532:	mov    QWORD PTR [rsp+0x88],rdi
     6ff853a:	imul   rdi,rbx
     6ff853e:	mov    r14,rax
     6ff8541:	lea    rax,[rdx+rsi*4]
     6ff8545:	mov    QWORD PTR [rsp+0x90],rax
     6ff854d:	mov    r13,r14
     6ff8550:	mov    r14,r9
     6ff8553:	mov    r12,rdi
     6ff8556:	shl    r12,0x2
     6ff855a:	mov    QWORD PTR [rsp+0x80],r12
     6ff8562:	mov    r12,rbx
     6ff8565:	mov    rbx,r8
     6ff8568:	mov    rsi,QWORD PTR [rsp+0x98]
     6ff8570:	mov    rcx,QWORD PTR [rsp+0x88]
     6ff8578:	mov    rdx,r12
     6ff857b:	mov    rdi,r15
     6ff857e:	call   6ff0e30 <_ZN2at6native12_GLOBAL__N_113multi_row_sumIfLl4ENS1_14CastLoadPolicyIffEEEESt5arrayIT_XT0_EEPKclll>
     6ff8583:	vmovq  r11,xmm0
     6ff8588:	vmovq  rsi,xmm1
     6ff858d:	cmp    r14,rbx
     6ff8590:	jle    6ff85b8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xb98>
     6ff8592:	mov    rax,QWORD PTR [rsp+0x80]
     6ff859a:	lea    rcx,[r15+rax*1]
     6ff859e:	mov    rax,rbx
     6ff85a1:	nop    DWORD PTR [rax+0x0]
     6ff85a8:	add    rax,0x1
     6ff85ac:	vaddss xmm0,xmm0,DWORD PTR [rcx]
     6ff85b0:	add    rcx,r12
     6ff85b3:	cmp    r14,rax
     6ff85b6:	jne    6ff85a8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xb88>
     6ff85b8:	shr    r11,0x20
     6ff85bc:	vmovd  xmm1,esi
     6ff85c0:	shr    rsi,0x20
     6ff85c4:	add    r15,0x4
     6ff85c8:	vmovd  xmm6,r11d
     6ff85cd:	vmovd  xmm7,esi
     6ff85d1:	mov    rax,QWORD PTR [rsp+0x78]
     6ff85d6:	vaddss xmm0,xmm0,xmm6
     6ff85da:	vaddss xmm0,xmm0,xmm1
     6ff85de:	vaddss xmm0,xmm0,xmm7
     6ff85e2:	vaddss xmm0,xmm0,DWORD PTR [r13+0x0]
     6ff85e8:	vmovss DWORD PTR [r13+0x0],xmm0
     6ff85ee:	add    r13,rax
     6ff85f1:	mov    rax,QWORD PTR [rsp+0x90]
     6ff85f9:	cmp    r15,rax
     6ff85fc:	jne    6ff8568 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xb48>
     6ff8602:	vzeroupper
     6ff8605:	lea    rsp,[rbp-0x28]
     6ff8609:	pop    rbx
     6ff860a:	pop    r12
     6ff860c:	pop    r13
     6ff860e:	pop    r14
     6ff8610:	pop    r15
     6ff8612:	pop    rbp
     6ff8613:	ret
     6ff8614:	vxorps xmm14,xmm14,xmm14
     6ff8619:	xor    esi,esi
     6ff861b:	vmovaps ymm13,ymm14
     6ff8620:	vmovaps ymm12,ymm14
     6ff8625:	vmovaps ymm15,ymm14
     6ff862a:	vmovaps ymm11,ymm14
     6ff862f:	vmovaps ymm7,ymm14
     6ff8633:	vmovaps ymm6,ymm14
     6ff8637:	vmovaps ymm5,ymm14
     6ff863b:	vmovaps ymm10,ymm14
     6ff8640:	vmovaps ymm4,ymm14
     6ff8644:	vmovaps ymm9,ymm14
     6ff8649:	vmovaps ymm8,ymm14
     6ff864e:	jmp    6ff82d6 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x8b6>
     6ff8653:	mov    edx,0x7
     6ff8658:	xor    eax,eax
     6ff865a:	jmp    6ff8079 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_22OuterSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_vEENS1_14CastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x659>
     6ff865f:	nop

0000000006ff8660 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll>:
     6ff8660:	push   rbp
     6ff8661:	mov    r9,rcx
     6ff8664:	mov    rbp,rsp
     6ff8667:	push   r15
     6ff8669:	push   r14
     6ff866b:	mov    r14,rdi
     6ff866e:	mov    rdi,rdx
     6ff8671:	push   r13
     6ff8673:	push   r12
     6ff8675:	push   rbx
     6ff8676:	mov    rbx,rsi
     6ff8679:	and    rsp,0xffffffffffffffe0
     6ff867d:	sub    rsp,0x100
     6ff8684:	mov    QWORD PTR [rsp+0x40],r8
     6ff8689:	cmp    r8,0x1f
     6ff868d:	jle    6ff94b8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xe58>
     6ff8693:	mov    rsi,r8
     6ff8696:	mov    r10,QWORD PTR [r14]
     6ff8699:	lea    rax,[rdx+rdx*2]
     6ff869d:	mov    QWORD PTR [rsp+0x18],r14
     6ff86a2:	lea    r11,[rsi-0x20]
     6ff86a6:	mov    r13,QWORD PTR [r14+0x8]
     6ff86aa:	lea    rcx,[rdx*4+0x0]
     6ff86b2:	mov    QWORD PTR [rsp+0x70],rax
     6ff86b7:	mov    rsi,r11
     6ff86ba:	add    rax,rax
     6ff86bd:	add    r10,rcx
     6ff86c0:	mov    QWORD PTR [rsp+0x20],r11
     6ff86c5:	and    rsi,0xffffffffffffffe0
     6ff86c9:	mov    QWORD PTR [rsp+0x68],rax
     6ff86ce:	mov    rax,rdx
     6ff86d1:	lea    rdx,[r10+rcx*1]
     6ff86d5:	add    rsi,0x20
     6ff86d9:	shl    rax,0x5
     6ff86dd:	mov    QWORD PTR [rsp+0x98],0x0
     6ff86e9:	mov    QWORD PTR [rsp+0x80],rsi
     6ff86f1:	mov    rsi,rdi
     6ff86f4:	neg    rsi
     6ff86f7:	mov    QWORD PTR [rsp+0x78],rax
     6ff86fc:	lea    rax,[rdi*8+0x0]
     6ff8704:	lea    r15,[rsi*4+0x0]
     6ff870c:	add    rsi,rsi
     6ff870f:	lea    r8,[rdx+rax*1]
     6ff8713:	mov    QWORD PTR [rsp+0x60],r15
     6ff8718:	mov    r15,rdi
     6ff871b:	lea    r12,[r8+rax*1]
     6ff871f:	sub    rax,rdi
     6ff8722:	sub    r15,rcx
     6ff8725:	mov    QWORD PTR [rsp+0x50],rsi
     6ff872a:	lea    rsi,[rcx+rdi*1]
     6ff872e:	lea    rcx,[r9-0x1]
     6ff8732:	bsr    rcx,rcx
     6ff8736:	mov    QWORD PTR [rsp+0x48],rsi
     6ff873b:	lea    esi,[rcx+0x1]
     6ff873e:	mov    QWORD PTR [rsp+0x58],r15
     6ff8743:	movsxd rcx,esi
     6ff8746:	mov    DWORD PTR [rsp+0x38],esi
     6ff874a:	mov    esi,0x1
     6ff874f:	sar    rcx,0x2
     6ff8753:	shl    esi,cl
     6ff8755:	mov    QWORD PTR [rsp+0x30],rcx
     6ff875a:	movsxd rsi,esi
     6ff875d:	mov    QWORD PTR [rsp+0x28],rsi
     6ff8762:	cmp    r9,0x2
     6ff8766:	jle    6ff91f8 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xb98>
     6ff876c:	cmp    DWORD PTR [rsp+0x38],0x13
     6ff8771:	jle    6ff925b <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xbfb>
     6ff8777:	mov    r15,QWORD PTR [rsp+0x28]
     6ff877c:	mov    rcx,QWORD PTR [rsp+0x30]
     6ff8781:	mov    r11,r15
     6ff8784:	mov    rsi,rcx
     6ff8787:	sub    r15,0x1
     6ff878b:	cmp    r9,r11
     6ff878e:	jl     6ff927a <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xc1a>
     6ff8794:	mov    r14,r15
     6ff8797:	mov    QWORD PTR [rsp+0x90],r12
     6ff879f:	vxorps xmm7,xmm7,xmm7
     6ff87a3:	vpxor  xmm1,xmm1,xmm1
     6ff87a7:	mov    QWORD PTR [rsp+0x88],r8
     6ff87af:	shl    r14,cl
     6ff87b2:	lea    rcx,[rsi+rsi*1]
     6ff87b6:	xor    esi,esi
     6ff87b8:	shl    r15,cl
     6ff87bb:	vmovaps ymm15,ymm7
     6ff87bf:	mov    rcx,r11
     6ff87c2:	vmovaps YMMWORD PTR [rsp+0xa0],ymm7
     6ff87cb:	vmovaps ymm11,ymm7
     6ff87cf:	vmovaps ymm12,ymm7
     6ff87d3:	vmovaps ymm13,ymm7
     6ff87d7:	vmovaps YMMWORD PTR [rsp+0xe0],ymm7
     6ff87e0:	vmovaps ymm14,ymm7
     6ff87e4:	vmovaps ymm9,ymm7
     6ff87e8:	vmovaps ymm10,ymm7
     6ff87ec:	vmovaps YMMWORD PTR [rsp+0xc0],ymm7
     6ff87f5:	vmovaps ymm8,ymm7
     6ff87f9:	vmovaps ymm2,ymm7
     6ff87fd:	nop    DWORD PTR [rax]
     6ff8800:	mov    r8,rbx
     6ff8803:	vxorps xmm6,xmm6,xmm6
     6ff8807:	mov    r12,rsi
     6ff880a:	imul   r8,rsi
     6ff880e:	vmovaps ymm5,ymm6
     6ff8812:	vmovaps ymm4,ymm6
     6ff8816:	vmovaps ymm3,ymm6
     6ff881a:	add    r8,r13
     6ff881d:	nop    DWORD PTR [rax]
     6ff8820:	vmovups ymm0,YMMWORD PTR [r8]
     6ff8825:	add    r12,0x1
     6ff8829:	vcmpunordps ymm0,ymm0,ymm2
     6ff882e:	vpcmpgtd ymm0,ymm1,ymm0
     6ff8832:	vandnps ymm0,ymm0,YMMWORD PTR [r8]
     6ff8837:	vaddps ymm3,ymm3,ymm0
     6ff883b:	vmovups ymm0,YMMWORD PTR [r8+0x20]
     6ff8841:	vcmpunordps ymm0,ymm0,ymm2
     6ff8846:	vpcmpgtd ymm0,ymm1,ymm0
     6ff884a:	vandnps ymm0,ymm0,YMMWORD PTR [r8+0x20]
     6ff8850:	vaddps ymm4,ymm4,ymm0
     6ff8854:	vmovups ymm0,YMMWORD PTR [r8+0x40]
     6ff885a:	vcmpunordps ymm0,ymm0,ymm2
     6ff885f:	vpcmpgtd ymm0,ymm1,ymm0
     6ff8863:	vandnps ymm0,ymm0,YMMWORD PTR [r8+0x40]
     6ff8869:	vaddps ymm5,ymm5,ymm0
     6ff886d:	vmovups ymm0,YMMWORD PTR [r8+0x60]
     6ff8873:	vcmpunordps ymm0,ymm0,ymm2
     6ff8878:	vpcmpgtd ymm0,ymm1,ymm0
     6ff887c:	vandnps ymm0,ymm0,YMMWORD PTR [r8+0x60]
     6ff8882:	add    r8,rbx
     6ff8885:	vaddps ymm6,ymm6,ymm0
     6ff8889:	cmp    r12,rcx
     6ff888c:	jne    6ff8820 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x1c0>
     6ff888e:	add    rsi,r11
     6ff8891:	vaddps ymm8,ymm8,ymm3
     6ff8895:	vaddps ymm7,ymm7,ymm4
     6ff8899:	vaddps ymm10,ymm10,ymm5
     6ff889d:	vaddps ymm9,ymm9,ymm6
     6ff88a1:	test   r14,rsi
     6ff88a4:	jne    6ff8924 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x2c4>
     6ff88a6:	vaddps ymm14,ymm14,ymm8
     6ff88ab:	vaddps ymm13,ymm13,ymm7
     6ff88af:	vaddps ymm12,ymm12,ymm10
     6ff88b4:	vaddps ymm11,ymm11,ymm9
     6ff88b9:	test   r15,rsi
     6ff88bc:	jne    6ff91e0 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xb80>
     6ff88c2:	vaddps ymm7,ymm13,YMMWORD PTR [rsp+0xc0]
     6ff88cb:	vaddps ymm15,ymm15,ymm14
     6ff88d0:	vmovaps YMMWORD PTR [rsp+0xc0],ymm7
     6ff88d9:	vaddps ymm7,ymm12,YMMWORD PTR [rsp+0xe0]
     6ff88e2:	vmovaps YMMWORD PTR [rsp+0xe0],ymm7
     6ff88eb:	vaddps ymm7,ymm11,YMMWORD PTR [rsp+0xa0]
     6ff88f4:	vxorps xmm11,xmm11,xmm11
     6ff88f9:	vmovaps ymm12,ymm11
     6ff88fe:	vmovaps ymm13,ymm11
     6ff8903:	vmovaps ymm14,ymm11
     6ff8908:	vmovaps ymm9,ymm11
     6ff890d:	vmovaps ymm10,ymm11
     6ff8912:	vmovaps ymm8,ymm11
     6ff8917:	vmovaps YMMWORD PTR [rsp+0xa0],ymm7
     6ff8920:	vmovaps ymm7,ymm11
     6ff8924:	add    rcx,r11
     6ff8927:	cmp    r9,rcx
     6ff892a:	jge    6ff8800 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x1a0>
     6ff8930:	mov    r12,QWORD PTR [rsp+0x90]
     6ff8938:	mov    r8,QWORD PTR [rsp+0x88]
     6ff8940:	cmp    r9,rsi
     6ff8943:	jle    6ff9246 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0xbe6>
     6ff8949:	mov    rcx,rbx
     6ff894c:	vxorps xmm1,xmm1,xmm1
     6ff8950:	vpxor  xmm3,xmm3,xmm3
     6ff8954:	imul   rcx,rsi
     6ff8958:	vmovaps ymm2,ymm1
     6ff895c:	vmovaps ymm5,ymm1
     6ff8960:	vmovaps ymm6,ymm1
     6ff8964:	vmovaps ymm4,ymm1
     6ff8968:	add    rcx,r13
     6ff896b:	nop    DWORD PTR [rax+rax*1+0x0]
     6ff8970:	vmovups ymm0,YMMWORD PTR [rcx]
     6ff8974:	add    rsi,0x1
     6ff8978:	vcmpunordps ymm0,ymm0,ymm4
     6ff897d:	vpcmpgtd ymm0,ymm3,ymm0
     6ff8981:	vandnps ymm0,ymm0,YMMWORD PTR [rcx]
     6ff8985:	vaddps ymm6,ymm6,ymm0
     6ff8989:	vmovups ymm0,YMMWORD PTR [rcx+0x20]
     6ff898e:	vcmpunordps ymm0,ymm0,ymm4
     6ff8993:	vpcmpgtd ymm0,ymm3,ymm0
     6ff8997:	vandnps ymm0,ymm0,YMMWORD PTR [rcx+0x20]
     6ff899c:	vaddps ymm5,ymm5,ymm0
     6ff89a0:	vmovups ymm0,YMMWORD PTR [rcx+0x40]
     6ff89a5:	vcmpunordps ymm0,ymm0,ymm4
     6ff89aa:	vpcmpgtd ymm0,ymm3,ymm0
     6ff89ae:	vandnps ymm0,ymm0,YMMWORD PTR [rcx+0x40]
     6ff89b3:	vaddps ymm2,ymm2,ymm0
     6ff89b7:	vmovups ymm0,YMMWORD PTR [rcx+0x60]
     6ff89bc:	vcmpunordps ymm0,ymm0,ymm4
     6ff89c1:	vpcmpgtd ymm0,ymm3,ymm0
     6ff89c5:	vandnps ymm0,ymm0,YMMWORD PTR [rcx+0x60]
     6ff89ca:	add    rcx,rbx
     6ff89cd:	vaddps ymm1,ymm1,ymm0
     6ff89d1:	cmp    r9,rsi
     6ff89d4:	jne    6ff8970 <_ZN2at6native12_GLOBAL__N_120vectorized_outer_sumIfNS1_25OuterNanSumCastLoadPolicyINS_3vec4AVX210VectorizedIfEES7_EENS1_20NanSumCastLoadPolicyIffEENS1_19CastStoreAccumulateIffEEEEvPrPcllll+0x310>
     6ff89d6:	vaddps ymm3,ymm8,ymm6
     6ff89da:	mov    r14,QWORD PTR [rsp+0x60]
     6ff89df:	vaddps ymm0,ymm7,ymm5
     6ff89e3:	mov    rcx,rdi
     6ff89e6:	mov    r15,QWORD PTR [rsp+0x58]
     6ff89eb:	neg    rcx
     6ff89ee:	vaddps ymm2,ymm2,ymm10
     6ff89f3:	vaddps ymm1,ymm1,ymm9
     6ff89f8:	mov    r11,QWORD PTR [rsp+0x50]
     6ff89fd:	mov    rsi,QWORD PTR [rsp+0x70]
     6ff8a02:	sub    r13,0xffffffffffffff80
     6ff8a06:	vaddps ymm3,ymm3,ymm14
     6ff8a0b:	vaddps ymm0,ymm0,ymm13
     6ff8a10:	vaddps ymm0,ymm0,YMMWORD PTR [rsp+0xc0]
     6ff8a19:	vaddps ymm2,ymm2,ymm12
     6ff8a1e:	.byte 0xc5
     6ff8a1f:	in     al,dx
