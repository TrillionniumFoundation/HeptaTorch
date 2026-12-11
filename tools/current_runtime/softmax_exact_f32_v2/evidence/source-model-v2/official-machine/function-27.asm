
/home/qq/heptatorch-work/20261210-96be4b2d/oracle-replicas/parallel-v2/oracle/lib/python3.12/site-packages/torch/lib/libtorch_cpu.so:     file format elf64-x86-64


Disassembly of section .text:

0000000007249b70 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll>:
     7249b70:	4c 8d 54 24 08       	lea    r10,[rsp+0x8]
     7249b75:	48 83 e4 e0          	and    rsp,0xffffffffffffffe0
     7249b79:	48 89 d0             	mov    rax,rdx
     7249b7c:	41 ff 72 f8          	push   QWORD PTR [r10-0x8]
     7249b80:	55                   	push   rbp
     7249b81:	48 89 e5             	mov    rbp,rsp
     7249b84:	41 57                	push   r15
     7249b86:	41 56                	push   r14
     7249b88:	41 55                	push   r13
     7249b8a:	41 54                	push   r12
     7249b8c:	41 52                	push   r10
     7249b8e:	53                   	push   rbx
     7249b8f:	48 83 c4 80          	add    rsp,0xffffffffffffff80
     7249b93:	48 39 d6             	cmp    rsi,rdx
     7249b96:	48 89 7d 80          	mov    QWORD PTR [rbp-0x80],rdi
     7249b9a:	48 0f 4d c6          	cmovge rax,rsi
     7249b9e:	48 89 75 88          	mov    QWORD PTR [rbp-0x78],rsi
     7249ba2:	48 89 85 78 ff ff ff 	mov    QWORD PTR [rbp-0x88],rax
     7249ba9:	0f 8c 49 01 00 00    	jl     7249cf8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x188>
     7249baf:	e9 9f 06 00 00       	jmp    724a253 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x6e3>
     7249bb4:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
     7249bb8:	c5 fd 6f 0d 40 06 84 	vmovdqa ymm1,YMMWORD PTR [rip+0xb840640]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     7249bbf:	0b 
     7249bc0:	c4 c1 79 6e d6       	vmovd  xmm2,r14d
     7249bc5:	c4 e2 7d 58 d2       	vpbroadcastd ymm2,xmm2
     7249bca:	c5 ed 66 d9          	vpcmpgtd ymm3,ymm2,ymm1
     7249bce:	c4 c2 65 2c 1f       	vmaskmovps ymm3,ymm3,YMMWORD PTR [r15]
     7249bd3:	49 83 fe 01          	cmp    r14,0x1
     7249bd7:	0f 8e 25 07 00 00    	jle    724a302 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x792>
     7249bdd:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
     7249be1:	c4 e3 79 17 5d b0 01 	vextractps DWORD PTR [rbp-0x50],xmm3,0x1
     7249be8:	c5 fa 7f 65 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm4
     7249bed:	c5 fa 7f 65 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm4
     7249bf2:	c5 e4 58 45 b0       	vaddps ymm0,ymm3,YMMWORD PTR [rbp-0x50]
     7249bf7:	49 83 fe 02          	cmp    r14,0x2
     7249bfb:	0f 84 8f 05 00 00    	je     724a190 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x620>
     7249c01:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249c05:	c4 e3 79 17 5d b0 02 	vextractps DWORD PTR [rbp-0x50],xmm3,0x2
     7249c0c:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249c11:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249c16:	c5 fc 58 45 b0       	vaddps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249c1b:	49 83 fe 03          	cmp    r14,0x3
     7249c1f:	0f 84 6b 05 00 00    	je     724a190 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x620>
     7249c25:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249c29:	c4 e3 79 17 5d b0 03 	vextractps DWORD PTR [rbp-0x50],xmm3,0x3
     7249c30:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249c35:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249c3a:	c5 fc 58 45 b0       	vaddps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249c3f:	49 83 fe 04          	cmp    r14,0x4
     7249c43:	0f 84 47 05 00 00    	je     724a190 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x620>
     7249c49:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
     7249c4d:	c4 e3 7d 19 db 01    	vextractf128 xmm3,ymm3,0x1
     7249c53:	c5 fa 7f 65 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm4
     7249c58:	c5 fa 11 5d b0       	vmovss DWORD PTR [rbp-0x50],xmm3
     7249c5d:	c5 fa 7f 65 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm4
     7249c62:	c5 fc 58 45 b0       	vaddps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249c67:	49 83 fe 05          	cmp    r14,0x5
     7249c6b:	0f 84 1f 05 00 00    	je     724a190 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x620>
     7249c71:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
     7249c75:	c4 e3 79 17 5d b0 01 	vextractps DWORD PTR [rbp-0x50],xmm3,0x1
     7249c7c:	c5 fa 7f 65 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm4
     7249c81:	c5 fa 7f 65 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm4
     7249c86:	c5 fc 58 45 b0       	vaddps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249c8b:	49 83 fe 06          	cmp    r14,0x6
     7249c8f:	0f 84 fb 04 00 00    	je     724a190 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x620>
     7249c95:	c5 e9 ef d2          	vpxor  xmm2,xmm2,xmm2
     7249c99:	c4 e3 79 17 5d b0 02 	vextractps DWORD PTR [rbp-0x50],xmm3,0x2
     7249ca0:	41 be 07 00 00 00    	mov    r14d,0x7
     7249ca6:	c5 fa 7f 55 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm2
     7249cab:	c5 fa 7f 55 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm2
     7249cb0:	c5 fc 58 45 b0       	vaddps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249cb5:	c5 fa 10 15 2b 7c 0b 	vmovss xmm2,DWORD PTR [rip+0xb0b7c2b]        # 123018e8 <_ZZN3ska8detailv34log2EmE5table+0x228>
     7249cbc:	0b 
     7249cbd:	c5 ea 5e c0          	vdivss xmm0,xmm2,xmm0
     7249cc1:	c4 c1 79 6e d6       	vmovd  xmm2,r14d
     7249cc6:	c4 e2 7d 58 d2       	vpbroadcastd ymm2,xmm2
     7249ccb:	c4 e2 7d 18 c0       	vbroadcastss ymm0,xmm0
     7249cd0:	c5 ed 66 d1          	vpcmpgtd ymm2,ymm2,ymm1
     7249cd4:	c4 c2 6d 2c 0f       	vmaskmovps ymm1,ymm2,YMMWORD PTR [r15]
     7249cd9:	c5 f4 59 c0          	vmulps ymm0,ymm1,ymm0
     7249cdd:	c4 c2 6d 2e 07       	vmaskmovps YMMWORD PTR [r15],ymm2,ymm0
     7249ce2:	48 83 45 88 01       	add    QWORD PTR [rbp-0x78],0x1
     7249ce7:	48 8b 45 88          	mov    rax,QWORD PTR [rbp-0x78]
     7249ceb:	48 39 85 78 ff ff ff 	cmp    QWORD PTR [rbp-0x88],rax
     7249cf2:	0f 84 58 05 00 00    	je     724a250 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x6e0>
     7249cf8:	48 8b 4d 80          	mov    rcx,QWORD PTR [rbp-0x80]
     7249cfc:	48 8b 55 88          	mov    rdx,QWORD PTR [rbp-0x78]
     7249d00:	48 8b 41 08          	mov    rax,QWORD PTR [rcx+0x8]
     7249d04:	4c 8b 30             	mov    r14,QWORD PTR [rax]
     7249d07:	48 8b 01             	mov    rax,QWORD PTR [rcx]
     7249d0a:	49 0f af d6          	imul   rdx,r14
     7249d0e:	4c 8b 20             	mov    r12,QWORD PTR [rax]
     7249d11:	48 8b 41 10          	mov    rax,QWORD PTR [rcx+0x10]
     7249d15:	48 c1 e2 02          	shl    rdx,0x2
     7249d19:	49 01 d4             	add    r12,rdx
     7249d1c:	48 03 10             	add    rdx,QWORD PTR [rax]
     7249d1f:	49 89 d7             	mov    r15,rdx
     7249d22:	49 83 fe 07          	cmp    r14,0x7
     7249d26:	0f 8f 9c 02 00 00    	jg     7249fc8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x458>
     7249d2c:	c5 fd 6f 0d cc 04 84 	vmovdqa ymm1,YMMWORD PTR [rip+0xb8404cc]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     7249d33:	0b 
     7249d34:	c4 c1 79 6e d6       	vmovd  xmm2,r14d
     7249d39:	c4 e2 7d 58 d2       	vpbroadcastd ymm2,xmm2
     7249d3e:	c5 ed 66 c1          	vpcmpgtd ymm0,ymm2,ymm1
     7249d42:	c4 c2 7d 2c 1c 24    	vmaskmovps ymm3,ymm0,YMMWORD PTR [r12]
     7249d48:	49 83 fe 01          	cmp    r14,0x1
     7249d4c:	0f 8e aa 03 00 00    	jle    724a0fc <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x58c>
     7249d52:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249d56:	c4 e3 79 17 5d b0 01 	vextractps DWORD PTR [rbp-0x50],xmm3,0x1
     7249d5d:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249d62:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249d67:	c5 e4 5f 45 b0       	vmaxps ymm0,ymm3,YMMWORD PTR [rbp-0x50]
     7249d6c:	c5 e4 c2 65 b0 03    	vcmpunordps ymm4,ymm3,YMMWORD PTR [rbp-0x50]
     7249d72:	c5 fc 56 c4          	vorps  ymm0,ymm0,ymm4
     7249d76:	49 83 fe 02          	cmp    r14,0x2
     7249d7a:	0f 84 28 04 00 00    	je     724a1a8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x638>
     7249d80:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
     7249d84:	c4 e3 79 17 5d b0 02 	vextractps DWORD PTR [rbp-0x50],xmm3,0x2
     7249d8b:	c5 fa 7f 65 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm4
     7249d90:	c5 fa 7f 65 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm4
     7249d95:	c5 fc 5f 65 b0       	vmaxps ymm4,ymm0,YMMWORD PTR [rbp-0x50]
     7249d9a:	c5 fc c2 45 b0 03    	vcmpunordps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249da0:	c5 dc 56 c0          	vorps  ymm0,ymm4,ymm0
     7249da4:	49 83 fe 03          	cmp    r14,0x3
     7249da8:	0f 84 fa 03 00 00    	je     724a1a8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x638>
     7249dae:	c5 d9 ef e4          	vpxor  xmm4,xmm4,xmm4
     7249db2:	c4 e3 79 17 5d b0 03 	vextractps DWORD PTR [rbp-0x50],xmm3,0x3
     7249db9:	c5 fa 7f 65 b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm4
     7249dbe:	c5 fa 7f 65 c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm4
     7249dc3:	c5 fc 5f 65 b0       	vmaxps ymm4,ymm0,YMMWORD PTR [rbp-0x50]
     7249dc8:	c5 fc c2 45 b0 03    	vcmpunordps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249dce:	c5 dc 56 c0          	vorps  ymm0,ymm4,ymm0
     7249dd2:	49 83 fe 04          	cmp    r14,0x4
     7249dd6:	0f 84 cc 03 00 00    	je     724a1a8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x638>
     7249ddc:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249de0:	c4 e3 7d 19 db 01    	vextractf128 xmm3,ymm3,0x1
     7249de6:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249deb:	c5 fa 11 5d b0       	vmovss DWORD PTR [rbp-0x50],xmm3
     7249df0:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249df5:	c5 fc 5f 65 b0       	vmaxps ymm4,ymm0,YMMWORD PTR [rbp-0x50]
     7249dfa:	c5 fc c2 45 b0 03    	vcmpunordps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249e00:	c5 dc 56 c0          	vorps  ymm0,ymm4,ymm0
     7249e04:	49 83 fe 05          	cmp    r14,0x5
     7249e08:	0f 84 9a 03 00 00    	je     724a1a8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x638>
     7249e0e:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249e12:	c4 e3 79 17 5d b0 01 	vextractps DWORD PTR [rbp-0x50],xmm3,0x1
     7249e19:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249e1e:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249e23:	c5 fc 5f 65 b0       	vmaxps ymm4,ymm0,YMMWORD PTR [rbp-0x50]
     7249e28:	c5 fc c2 45 b0 03    	vcmpunordps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249e2e:	c5 dc 56 c0          	vorps  ymm0,ymm4,ymm0
     7249e32:	49 83 fe 06          	cmp    r14,0x6
     7249e36:	0f 84 6c 03 00 00    	je     724a1a8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x638>
     7249e3c:	c5 d1 ef ed          	vpxor  xmm5,xmm5,xmm5
     7249e40:	c4 e3 79 17 5d b0 02 	vextractps DWORD PTR [rbp-0x50],xmm3,0x2
     7249e47:	c5 fa 7f 6d b4       	vmovdqu XMMWORD PTR [rbp-0x4c],xmm5
     7249e4c:	c5 fa 7f 6d c0       	vmovdqu XMMWORD PTR [rbp-0x40],xmm5
     7249e51:	c5 fc 5f 5d b0       	vmaxps ymm3,ymm0,YMMWORD PTR [rbp-0x50]
     7249e56:	c5 fc c2 45 b0 03    	vcmpunordps ymm0,ymm0,YMMWORD PTR [rbp-0x50]
     7249e5c:	c5 e4 56 d8          	vorps  ymm3,ymm3,ymm0
     7249e60:	c4 e2 7d 18 db       	vbroadcastss ymm3,xmm3
     7249e65:	4c 89 fb             	mov    rbx,r15
     7249e68:	c5 fc 29 5d 90       	vmovaps YMMWORD PTR [rbp-0x70],ymm3
     7249e6d:	c5 ed 66 d1          	vpcmpgtd ymm2,ymm2,ymm1
     7249e71:	c4 c2 6d 2c 04 24    	vmaskmovps ymm0,ymm2,YMMWORD PTR [r12]
     7249e77:	c5 fc 5c 45 90       	vsubps ymm0,ymm0,YMMWORD PTR [rbp-0x70]
     7249e7c:	c5 fd 7f 95 50 ff ff 	vmovdqa YMMWORD PTR [rbp-0xb0],ymm2
     7249e83:	ff 
     7249e84:	e8 67 ed dc f9       	call   1018bf0 <Sleef_expf8_u10@plt>
     7249e89:	c5 fd 6f 95 50 ff ff 	vmovdqa ymm2,YMMWORD PTR [rbp-0xb0]
     7249e90:	ff 
     7249e91:	c4 e2 6d 2e 03       	vmaskmovps YMMWORD PTR [rbx],ymm2,ymm0
     7249e96:	48 8b 45 80          	mov    rax,QWORD PTR [rbp-0x80]
     7249e9a:	48 8b 40 08          	mov    rax,QWORD PTR [rax+0x8]
     7249e9e:	4c 8b 30             	mov    r14,QWORD PTR [rax]
     7249ea1:	4c 89 f6             	mov    rsi,r14
     7249ea4:	4c 89 f7             	mov    rdi,r14
     7249ea7:	48 c1 fe 3f          	sar    rsi,0x3f
     7249eab:	48 c1 ee 3d          	shr    rsi,0x3d
     7249eaf:	49 8d 04 36          	lea    rax,[r14+rsi*1]
     7249eb3:	83 e0 07             	and    eax,0x7
     7249eb6:	48 29 f0             	sub    rax,rsi
     7249eb9:	48 29 c7             	sub    rdi,rax
     7249ebc:	49 83 fe 07          	cmp    r14,0x7
     7249ec0:	0f 8e f2 fc ff ff    	jle    7249bb8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x48>
     7249ec6:	4c 89 f6             	mov    rsi,r14
     7249ec9:	c4 c1 7c 10 07       	vmovups ymm0,YMMWORD PTR [r15]
     7249ece:	48 83 e6 f8          	and    rsi,0xfffffffffffffff8
     7249ed2:	48 83 fe 08          	cmp    rsi,0x8
     7249ed6:	0f 84 d5 02 00 00    	je     724a1b1 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x641>
     7249edc:	b8 08 00 00 00       	mov    eax,0x8
     7249ee1:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
     7249ee8:	c4 c1 7c 58 04 87    	vaddps ymm0,ymm0,YMMWORD PTR [r15+rax*4]
     7249eee:	48 83 c0 08          	add    rax,0x8
     7249ef2:	48 39 f0             	cmp    rax,rsi
     7249ef5:	7c f1                	jl     7249ee8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x378>
     7249ef7:	48 83 ee 09          	sub    rsi,0x9
     7249efb:	48 c1 ee 03          	shr    rsi,0x3
     7249eff:	48 8d 46 02          	lea    rax,[rsi+0x2]
     7249f03:	4c 89 f6             	mov    rsi,r14
     7249f06:	4c 8d 04 c5 00 00 00 	lea    r8,[rax*8+0x0]
     7249f0d:	00 
     7249f0e:	4c 29 c6             	sub    rsi,r8
     7249f11:	4d 8d 47 20          	lea    r8,[r15+0x20]
     7249f15:	48 85 f6             	test   rsi,rsi
     7249f18:	7e 15                	jle    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     7249f1a:	48 c1 e0 05          	shl    rax,0x5
     7249f1e:	4c 01 f8             	add    rax,r15
     7249f21:	48 83 fe 07          	cmp    rsi,0x7
     7249f25:	0f 8e 9a 02 00 00    	jle    724a1c5 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x655>
     7249f2b:	c5 fc 58 00          	vaddps ymm0,ymm0,YMMWORD PTR [rax]
     7249f2f:	c4 e3 7d 06 c8 01    	vperm2f128 ymm1,ymm0,ymm0,0x1
     7249f35:	c5 fa 10 15 ab 79 0b 	vmovss xmm2,DWORD PTR [rip+0xb0b79ab]        # 123018e8 <_ZZN3ska8detailv34log2EmE5table+0x228>
     7249f3c:	0b 
     7249f3d:	c5 f4 58 c0          	vaddps ymm0,ymm1,ymm0
     7249f41:	c4 e3 7d 04 c8 4e    	vpermilps ymm1,ymm0,0x4e
     7249f47:	c5 f4 58 c8          	vaddps ymm1,ymm1,ymm0
     7249f4b:	c4 e3 7d 04 c1 b1    	vpermilps ymm0,ymm1,0xb1
     7249f51:	c5 fc 58 c1          	vaddps ymm0,ymm0,ymm1
     7249f55:	c5 ea 5e c0          	vdivss xmm0,xmm2,xmm0
     7249f59:	48 83 ef 01          	sub    rdi,0x1
     7249f5d:	c4 e2 7d 18 c0       	vbroadcastss ymm0,xmm0
     7249f62:	4c 89 f8             	mov    rax,r15
     7249f65:	48 c1 ef 03          	shr    rdi,0x3
     7249f69:	48 89 fe             	mov    rsi,rdi
     7249f6c:	48 c1 e6 05          	shl    rsi,0x5
     7249f70:	4c 01 c6             	add    rsi,r8
     7249f73:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
     7249f78:	c5 fc 59 08          	vmulps ymm1,ymm0,YMMWORD PTR [rax]
     7249f7c:	48 83 c0 20          	add    rax,0x20
     7249f80:	c5 fc 11 48 e0       	vmovups YMMWORD PTR [rax-0x20],ymm1
     7249f85:	48 39 c6             	cmp    rsi,rax
     7249f88:	75 ee                	jne    7249f78 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x408>
     7249f8a:	48 83 c7 01          	add    rdi,0x1
     7249f8e:	48 8d 04 fd 00 00 00 	lea    rax,[rdi*8+0x0]
     7249f95:	00 
     7249f96:	49 29 c6             	sub    r14,rax
     7249f99:	4d 85 f6             	test   r14,r14
     7249f9c:	0f 8e 40 fd ff ff    	jle    7249ce2 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x172>
     7249fa2:	48 c1 e7 05          	shl    rdi,0x5
     7249fa6:	49 01 ff             	add    r15,rdi
     7249fa9:	49 83 fe 07          	cmp    r14,0x7
     7249fad:	0f 8e 9d 01 00 00    	jle    724a150 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x5e0>
     7249fb3:	c4 c1 7c 59 07       	vmulps ymm0,ymm0,YMMWORD PTR [r15]
     7249fb8:	c4 c1 7c 11 07       	vmovups YMMWORD PTR [r15],ymm0
     7249fbd:	e9 20 fd ff ff       	jmp    7249ce2 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x172>
     7249fc2:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
     7249fc8:	4c 89 f7             	mov    rdi,r14
     7249fcb:	c4 c1 7c 10 04 24    	vmovups ymm0,YMMWORD PTR [r12]
     7249fd1:	48 83 e7 f8          	and    rdi,0xfffffffffffffff8
     7249fd5:	48 83 ff 08          	cmp    rdi,0x8
     7249fd9:	0f 84 1a 02 00 00    	je     724a1f9 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x689>
     7249fdf:	b8 08 00 00 00       	mov    eax,0x8
     7249fe4:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
     7249fe8:	c4 c1 7c 5f 0c 84    	vmaxps ymm1,ymm0,YMMWORD PTR [r12+rax*4]
     7249fee:	c4 c1 7c c2 04 84 03 	vcmpunordps ymm0,ymm0,YMMWORD PTR [r12+rax*4]
     7249ff5:	48 83 c0 08          	add    rax,0x8
     7249ff9:	c5 f4 56 c0          	vorps  ymm0,ymm1,ymm0
     7249ffd:	48 39 f8             	cmp    rax,rdi
     724a000:	7c e6                	jl     7249fe8 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x478>
     724a002:	48 83 ef 09          	sub    rdi,0x9
     724a006:	48 c1 ef 03          	shr    rdi,0x3
     724a00a:	48 8d 47 02          	lea    rax,[rdi+0x2]
     724a00e:	4c 89 f7             	mov    rdi,r14
     724a011:	4c 8d 04 c5 00 00 00 	lea    r8,[rax*8+0x0]
     724a018:	00 
     724a019:	4c 29 c7             	sub    rdi,r8
     724a01c:	48 85 ff             	test   rdi,rdi
     724a01f:	7e 22                	jle    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a021:	48 c1 e0 05          	shl    rax,0x5
     724a025:	4c 01 e0             	add    rax,r12
     724a028:	48 83 ff 07          	cmp    rdi,0x7
     724a02c:	0f 8e d9 01 00 00    	jle    724a20b <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x69b>
     724a032:	c5 fc 10 08          	vmovups ymm1,YMMWORD PTR [rax]
     724a036:	c5 fc 5f d1          	vmaxps ymm2,ymm0,ymm1
     724a03a:	c5 fc c2 c1 03       	vcmpunordps ymm0,ymm0,ymm1
     724a03f:	c5 ec 56 c0          	vorps  ymm0,ymm2,ymm0
     724a043:	c4 e3 7d 06 d0 01    	vperm2f128 ymm2,ymm0,ymm0,0x1
     724a049:	4c 89 f3             	mov    rbx,r14
     724a04c:	c5 fc 5f ca          	vmaxps ymm1,ymm0,ymm2
     724a050:	c5 fc c2 c2 03       	vcmpunordps ymm0,ymm0,ymm2
     724a055:	48 83 e3 f8          	and    rbx,0xfffffffffffffff8
     724a059:	c5 f4 56 c8          	vorps  ymm1,ymm1,ymm0
     724a05d:	c4 e3 7d 04 d1 4e    	vpermilps ymm2,ymm1,0x4e
     724a063:	c5 f4 5f c2          	vmaxps ymm0,ymm1,ymm2
     724a067:	c5 f4 c2 ca 03       	vcmpunordps ymm1,ymm1,ymm2
     724a06c:	c5 fc 56 c1          	vorps  ymm0,ymm0,ymm1
     724a070:	c4 e3 7d 04 c8 b1    	vpermilps ymm1,ymm0,0xb1
     724a076:	c5 fc 5f d9          	vmaxps ymm3,ymm0,ymm1
     724a07a:	c5 fc c2 c1 03       	vcmpunordps ymm0,ymm0,ymm1
     724a07f:	c5 e4 56 d8          	vorps  ymm3,ymm3,ymm0
     724a083:	c4 e2 7d 18 eb       	vbroadcastss ymm5,xmm3
     724a088:	45 31 ed             	xor    r13d,r13d
     724a08b:	c5 fc 29 6d 90       	vmovaps YMMWORD PTR [rbp-0x70],ymm5
     724a090:	c4 81 7c 10 34 ac    	vmovups ymm6,YMMWORD PTR [r12+r13*4]
     724a096:	c5 cc 5c 45 90       	vsubps ymm0,ymm6,YMMWORD PTR [rbp-0x70]
     724a09b:	e8 50 eb dc f9       	call   1018bf0 <Sleef_expf8_u10@plt>
     724a0a0:	c4 81 7c 11 04 af    	vmovups YMMWORD PTR [r15+r13*4],ymm0
     724a0a6:	49 83 c5 08          	add    r13,0x8
     724a0aa:	4c 39 eb             	cmp    rbx,r13
     724a0ad:	7f e1                	jg     724a090 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x520>
     724a0af:	48 83 eb 01          	sub    rbx,0x1
     724a0b3:	48 c1 eb 03          	shr    rbx,0x3
     724a0b7:	48 83 c3 01          	add    rbx,0x1
     724a0bb:	48 8d 04 dd 00 00 00 	lea    rax,[rbx*8+0x0]
     724a0c2:	00 
     724a0c3:	49 29 c6             	sub    r14,rax
     724a0c6:	4d 85 f6             	test   r14,r14
     724a0c9:	0f 8e c7 fd ff ff    	jle    7249e96 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x326>
     724a0cf:	48 c1 e3 05          	shl    rbx,0x5
     724a0d3:	49 01 dc             	add    r12,rbx
     724a0d6:	4c 01 fb             	add    rbx,r15
     724a0d9:	49 83 fe 07          	cmp    r14,0x7
     724a0dd:	0f 8e 8d 00 00 00    	jle    724a170 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x600>
     724a0e3:	c4 c1 7c 10 04 24    	vmovups ymm0,YMMWORD PTR [r12]
     724a0e9:	c5 fc 5c 45 90       	vsubps ymm0,ymm0,YMMWORD PTR [rbp-0x70]
     724a0ee:	e8 fd ea dc f9       	call   1018bf0 <Sleef_expf8_u10@plt>
     724a0f3:	c5 fc 11 03          	vmovups YMMWORD PTR [rbx],ymm0
     724a0f7:	e9 9a fd ff ff       	jmp    7249e96 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x326>
     724a0fc:	4c 89 f7             	mov    rdi,r14
     724a0ff:	4c 89 f3             	mov    rbx,r14
     724a102:	48 c1 ff 3f          	sar    rdi,0x3f
     724a106:	48 c1 ef 3d          	shr    rdi,0x3d
     724a10a:	49 8d 04 3e          	lea    rax,[r14+rdi*1]
     724a10e:	83 e0 07             	and    eax,0x7
     724a111:	48 29 f8             	sub    rax,rdi
     724a114:	48 29 c3             	sub    rbx,rax
     724a117:	48 85 db             	test   rbx,rbx
     724a11a:	0f 8f 63 ff ff ff    	jg     724a083 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x513>
     724a120:	49 83 fe 01          	cmp    r14,0x1
     724a124:	0f 84 36 fd ff ff    	je     7249e60 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x2f0>
     724a12a:	c5 fa 10 1d b6 77 0b 	vmovss xmm3,DWORD PTR [rip+0xb0b77b6]        # 123018e8 <_ZZN3ska8detailv34log2EmE5table+0x228>
     724a131:	0b 
     724a132:	c4 e2 7d 2c 02       	vmaskmovps ymm0,ymm0,YMMWORD PTR [rdx]
     724a137:	c5 e2 5e c0          	vdivss xmm0,xmm3,xmm0
     724a13b:	49 83 fe 01          	cmp    r14,0x1
     724a13f:	0f 85 9d fb ff ff    	jne    7249ce2 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x172>
     724a145:	e9 81 fb ff ff       	jmp    7249ccb <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x15b>
     724a14a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
     724a150:	c4 c1 79 6e d6       	vmovd  xmm2,r14d
     724a155:	c5 fd 6f 0d a3 00 84 	vmovdqa ymm1,YMMWORD PTR [rip+0xb8400a3]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     724a15c:	0b 
     724a15d:	c4 e2 7d 58 d2       	vpbroadcastd ymm2,xmm2
     724a162:	e9 69 fb ff ff       	jmp    7249cd0 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x160>
     724a167:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
     724a16e:	00 00 
     724a170:	c4 c1 79 6e d6       	vmovd  xmm2,r14d
     724a175:	c5 fd 6f 0d 83 00 84 	vmovdqa ymm1,YMMWORD PTR [rip+0xb840083]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     724a17c:	0b 
     724a17d:	c4 e2 7d 58 d2       	vpbroadcastd ymm2,xmm2
     724a182:	e9 e6 fc ff ff       	jmp    7249e6d <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x2fd>
     724a187:	66 0f 1f 84 00 00 00 	nop    WORD PTR [rax+rax*1+0x0]
     724a18e:	00 00 
     724a190:	c5 fa 10 1d 50 77 0b 	vmovss xmm3,DWORD PTR [rip+0xb0b7750]        # 123018e8 <_ZZN3ska8detailv34log2EmE5table+0x228>
     724a197:	0b 
     724a198:	c5 e2 5e c0          	vdivss xmm0,xmm3,xmm0
     724a19c:	e9 2a fb ff ff       	jmp    7249ccb <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x15b>
     724a1a1:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
     724a1a8:	c5 f8 28 d8          	vmovaps xmm3,xmm0
     724a1ac:	e9 af fc ff ff       	jmp    7249e60 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x2f0>
     724a1b1:	4c 89 f6             	mov    rsi,r14
     724a1b4:	4d 8d 47 20          	lea    r8,[r15+0x20]
     724a1b8:	48 83 ee 08          	sub    rsi,0x8
     724a1bc:	4c 89 c0             	mov    rax,r8
     724a1bf:	0f 84 6a fd ff ff    	je     7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a1c5:	c5 f9 6e ce          	vmovd  xmm1,esi
     724a1c9:	c4 e2 7d 58 c9       	vpbroadcastd ymm1,xmm1
     724a1ce:	c5 f5 66 0d 2a 00 84 	vpcmpgtd ymm1,ymm1,YMMWORD PTR [rip+0xb84002a]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     724a1d5:	0b 
     724a1d6:	c4 e2 75 2c 08       	vmaskmovps ymm1,ymm1,YMMWORD PTR [rax]
     724a1db:	c5 f4 58 c8          	vaddps ymm1,ymm1,ymm0
     724a1df:	48 83 fe 07          	cmp    rsi,0x7
     724a1e3:	0f 87 0e 01 00 00    	ja     724a2f7 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x787>
     724a1e9:	48 8d 0d 44 ba 84 0b 	lea    rcx,[rip+0xb84ba44]        # 12a95c34 <_ZN6caffe2L19scalarTypeItemSizesE+0x4f4>
     724a1f0:	48 63 04 b1          	movsxd rax,DWORD PTR [rcx+rsi*4]
     724a1f4:	48 01 c8             	add    rax,rcx
     724a1f7:	ff e0                	jmp    rax
     724a1f9:	4c 89 f7             	mov    rdi,r14
     724a1fc:	49 8d 44 24 20       	lea    rax,[r12+0x20]
     724a201:	48 83 ef 08          	sub    rdi,0x8
     724a205:	0f 84 38 fe ff ff    	je     724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a20b:	c5 f9 6e cf          	vmovd  xmm1,edi
     724a20f:	c4 e2 7d 58 c9       	vpbroadcastd ymm1,xmm1
     724a214:	c5 f5 66 0d e4 ff 83 	vpcmpgtd ymm1,ymm1,YMMWORD PTR [rip+0xb83ffe4]        # 12a8a200 <_ZTSSt19_Sp_counted_deleterIPZN5torch9serialize12InputArchive9load_fromERKSt8functionIFmmPvmEERKS3_IFmvEESt8optionalIN3c106DeviceEEE10OurAdapterSt14default_deleteISH_ESaIvELN9__gnu_cxx12_Lock_policyE2EE+0x4c0>
     724a21b:	0b 
     724a21c:	c4 e2 75 2c 08       	vmaskmovps ymm1,ymm1,YMMWORD PTR [rax]
     724a221:	c5 fc 5f d1          	vmaxps ymm2,ymm0,ymm1
     724a225:	c5 fc c2 c9 03       	vcmpunordps ymm1,ymm0,ymm1
     724a22a:	c5 ec 56 c9          	vorps  ymm1,ymm2,ymm1
     724a22e:	48 83 ff 07          	cmp    rdi,0x7
     724a232:	0f 87 b4 00 00 00    	ja     724a2ec <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x77c>
     724a238:	48 8d 0d 15 ba 84 0b 	lea    rcx,[rip+0xb84ba15]        # 12a95c54 <_ZN6caffe2L19scalarTypeItemSizesE+0x514>
     724a23f:	48 63 04 b9          	movsxd rax,DWORD PTR [rcx+rdi*4]
     724a243:	48 01 c8             	add    rax,rcx
     724a246:	ff e0                	jmp    rax
     724a248:	0f 1f 84 00 00 00 00 	nop    DWORD PTR [rax+rax*1+0x0]
     724a24f:	00 
     724a250:	c5 f8 77             	vzeroupper
     724a253:	48 83 ec 80          	sub    rsp,0xffffffffffffff80
     724a257:	5b                   	pop    rbx
     724a258:	41 5a                	pop    r10
     724a25a:	41 5c                	pop    r12
     724a25c:	41 5d                	pop    r13
     724a25e:	41 5e                	pop    r14
     724a260:	41 5f                	pop    r15
     724a262:	5d                   	pop    rbp
     724a263:	49 8d 62 f8          	lea    rsp,[r10-0x8]
     724a267:	c3                   	ret
     724a268:	c4 e3 7d 0c c1 7f    	vblendps ymm0,ymm0,ymm1,0x7f
     724a26e:	e9 d0 fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a273:	c4 e3 7d 0c c1 3f    	vblendps ymm0,ymm0,ymm1,0x3f
     724a279:	e9 c5 fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a27e:	c4 e3 7d 0c c1 1f    	vblendps ymm0,ymm0,ymm1,0x1f
     724a284:	e9 ba fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a289:	c4 e3 7d 0c c1 0f    	vblendps ymm0,ymm0,ymm1,0xf
     724a28f:	e9 af fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a294:	c4 e3 7d 0c c1 07    	vblendps ymm0,ymm0,ymm1,0x7
     724a29a:	e9 a4 fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a29f:	c4 e3 7d 0c c1 03    	vblendps ymm0,ymm0,ymm1,0x3
     724a2a5:	e9 99 fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a2aa:	c4 e3 7d 0c c1 7f    	vblendps ymm0,ymm0,ymm1,0x7f
     724a2b0:	e9 7a fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2b5:	c4 e3 7d 0c c1 3f    	vblendps ymm0,ymm0,ymm1,0x3f
     724a2bb:	e9 6f fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2c0:	c4 e3 7d 0c c1 1f    	vblendps ymm0,ymm0,ymm1,0x1f
     724a2c6:	e9 64 fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2cb:	c4 e3 7d 0c c1 0f    	vblendps ymm0,ymm0,ymm1,0xf
     724a2d1:	e9 59 fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2d6:	c4 e3 7d 0c c1 07    	vblendps ymm0,ymm0,ymm1,0x7
     724a2dc:	e9 4e fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2e1:	c4 e3 7d 0c c1 03    	vblendps ymm0,ymm0,ymm1,0x3
     724a2e7:	e9 43 fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a2ec:	c4 e3 7d 0c c1 01    	vblendps ymm0,ymm0,ymm1,0x1
     724a2f2:	e9 4c fd ff ff       	jmp    724a043 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x4d3>
     724a2f7:	c4 e3 7d 0c c1 01    	vblendps ymm0,ymm0,ymm1,0x1
     724a2fd:	e9 2d fc ff ff       	jmp    7249f2f <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3bf>
     724a302:	c5 f8 28 c3          	vmovaps xmm0,xmm3
     724a306:	c5 fa 10 1d da 75 0b 	vmovss xmm3,DWORD PTR [rip+0xb0b75da]        # 123018e8 <_ZZN3ska8detailv34log2EmE5table+0x228>
     724a30d:	0b 
     724a30e:	4d 8d 47 20          	lea    r8,[r15+0x20]
     724a312:	c5 e2 5e c0          	vdivss xmm0,xmm3,xmm0
     724a316:	48 85 ff             	test   rdi,rdi
     724a319:	0f 8f 3a fc ff ff    	jg     7249f59 <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x3e9>
     724a31f:	e9 17 fe ff ff       	jmp    724a13b <_ZZN2at6native12_GLOBAL__N_120_vec_softmax_lastdimIfEENSt9enable_ifIX9is_same_vIT_NS_10OpMathTypeIS4_E4typeEEEvE4typeEPKS4_PS4_llENKUlllE_clEll+0x5cb>
