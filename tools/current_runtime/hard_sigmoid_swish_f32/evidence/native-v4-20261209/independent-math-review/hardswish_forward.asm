
/home/qq/heptatorch-cbbf7222-20261208/hard-activations-libcpu-research-v2/disassembly/hardswish_forward.code.bin:     file format binary


Disassembly of section .data:

0000000007d69860 <.data>:
 7d69860:	55                   	push   rbp
 7d69861:	48 89 f8             	mov    rax,rdi
 7d69864:	48 89 e5             	mov    rbp,rsp
 7d69867:	41 57                	push   r15
 7d69869:	41 56                	push   r14
 7d6986b:	49 89 ce             	mov    r14,rcx
 7d6986e:	41 55                	push   r13
 7d69870:	41 54                	push   r12
 7d69872:	49 89 d4             	mov    r12,rdx
 7d69875:	53                   	push   rbx
 7d69876:	48 83 e4 e0          	and    rsp,0xffffffffffffffe0
 7d6987a:	48 83 ec 68          	sub    rsp,0x68
 7d6987e:	4c 89 44 24 60       	mov    QWORD PTR [rsp+0x60],r8
 7d69883:	48 8b 52 08          	mov    rdx,QWORD PTR [rdx+0x8]
 7d69887:	4c 8b 06             	mov    r8,QWORD PTR [rsi]
 7d6988a:	48 8b 7e 08          	mov    rdi,QWORD PTR [rsi+0x8]
 7d6988e:	48 83 fa 04          	cmp    rdx,0x4
 7d69892:	0f 84 78 04 00 00    	je     0x7d69d10
 7d69898:	48 85 d2             	test   rdx,rdx
 7d6989b:	75 0b                	jne    0x7d698a8
 7d6989d:	49 83 3c 24 04       	cmp    QWORD PTR [r12],0x4
 7d698a2:	0f 84 c0 07 00 00    	je     0x7d6a068
 7d698a8:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d698ae:	7f 10                	jg     0x7d698c0
 7d698b0:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d698b4:	5b                   	pop    rbx
 7d698b5:	41 5c                	pop    r12
 7d698b7:	41 5d                	pop    r13
 7d698b9:	41 5e                	pop    r14
 7d698bb:	41 5f                	pop    r15
 7d698bd:	5d                   	pop    rbp
 7d698be:	c3                   	ret
 7d698bf:	90                   	nop
 7d698c0:	49 8b 74 24 10       	mov    rsi,QWORD PTR [r12+0x10]
 7d698c5:	49 8b 0c 24          	mov    rcx,QWORD PTR [r12]
 7d698c9:	48 89 74 24 38       	mov    QWORD PTR [rsp+0x38],rsi
 7d698ce:	49 8b 74 24 18       	mov    rsi,QWORD PTR [r12+0x18]
 7d698d3:	48 89 74 24 30       	mov    QWORD PTR [rsp+0x30],rsi
 7d698d8:	4d 85 f6             	test   r14,r14
 7d698db:	7e d3                	jle    0x7d698b0
 7d698dd:	4d 8d 7e ff          	lea    r15,[r14-0x1]
 7d698e1:	4c 8b 48 08          	mov    r9,QWORD PTR [rax+0x8]
 7d698e5:	4c 89 c6             	mov    rsi,r8
 7d698e8:	4c 8b 40 10          	mov    r8,QWORD PTR [rax+0x10]
 7d698ec:	4d 89 fb             	mov    r11,r15
 7d698ef:	48 8b 00             	mov    rax,QWORD PTR [rax]
 7d698f2:	45 31 d2             	xor    r10d,r10d
 7d698f5:	4c 89 7c 24 48       	mov    QWORD PTR [rsp+0x48],r15
 7d698fa:	48 c7 44 24 50 00 00 	mov    QWORD PTR [rsp+0x50],0x0
 7d69901:	00 00 
 7d69903:	4c 0f af d9          	imul   r11,rcx
 7d69907:	48 85 c9             	test   rcx,rcx
 7d6990a:	48 8d 58 03          	lea    rbx,[rax+0x3]
 7d6990e:	48 89 5c 24 10       	mov    QWORD PTR [rsp+0x10],rbx
 7d69913:	4c 89 d3             	mov    rbx,r10
 7d69916:	49 0f 48 db          	cmovs  rbx,r11
 7d6991a:	49 83 c3 03          	add    r11,0x3
 7d6991e:	48 85 c9             	test   rcx,rcx
 7d69921:	48 89 5c 24 08       	mov    QWORD PTR [rsp+0x8],rbx
 7d69926:	bb 03 00 00 00       	mov    ebx,0x3
 7d6992b:	4c 0f 48 db          	cmovs  r11,rbx
 7d6992f:	4c 0f af fa          	imul   r15,rdx
 7d69933:	48 85 d2             	test   rdx,rdx
 7d69936:	4c 89 1c 24          	mov    QWORD PTR [rsp],r11
 7d6993a:	4d 8d 59 03          	lea    r11,[r9+0x3]
 7d6993e:	4d 8d 67 03          	lea    r12,[r15+0x3]
 7d69942:	4d 0f 48 d7          	cmovs  r10,r15
 7d69946:	4c 89 5c 24 f8       	mov    QWORD PTR [rsp-0x8],r11
 7d6994b:	4d 8d 58 03          	lea    r11,[r8+0x3]
 7d6994f:	49 0f 49 dc          	cmovns rbx,r12
 7d69953:	4c 89 5c 24 f0       	mov    QWORD PTR [rsp-0x10],r11
 7d69958:	4c 8d 3c d5 00 00 00 	lea    r15,[rdx*8+0x0]
 7d6995f:	00 
 7d69960:	4c 89 54 24 a0       	mov    QWORD PTR [rsp-0x60],r10
 7d69965:	48 89 5c 24 a8       	mov    QWORD PTR [rsp-0x58],rbx
 7d6996a:	4c 89 f3             	mov    rbx,r14
 7d6996d:	48 c1 eb 03          	shr    rbx,0x3
 7d69971:	48 89 5c 24 58       	mov    QWORD PTR [rsp+0x58],rbx
 7d69976:	48 8d 1c cd 00 00 00 	lea    rbx,[rcx*8+0x0]
 7d6997d:	00 
 7d6997e:	48 89 5c 24 d0       	mov    QWORD PTR [rsp-0x30],rbx
 7d69983:	48 8d 1c 95 00 00 00 	lea    rbx,[rdx*4+0x0]
 7d6998a:	00 
 7d6998b:	48 89 5c 24 e0       	mov    QWORD PTR [rsp-0x20],rbx
 7d69990:	48 8d 1c 8d 00 00 00 	lea    rbx,[rcx*4+0x0]
 7d69997:	00 
 7d69998:	48 89 5c 24 d8       	mov    QWORD PTR [rsp-0x28],rbx
 7d6999d:	48 8d 1c 52          	lea    rbx,[rdx+rdx*2]
 7d699a1:	48 89 5c 24 c8       	mov    QWORD PTR [rsp-0x38],rbx
 7d699a6:	48 8d 1c 49          	lea    rbx,[rcx+rcx*2]
 7d699aa:	48 89 5c 24 c0       	mov    QWORD PTR [rsp-0x40],rbx
 7d699af:	4c 89 f3             	mov    rbx,r14
 7d699b2:	48 83 e3 f8          	and    rbx,0xfffffffffffffff8
 7d699b6:	48 89 5c 24 e8       	mov    QWORD PTR [rsp-0x18],rbx
 7d699bb:	4c 89 f3             	mov    rbx,r14
 7d699be:	83 e3 07             	and    ebx,0x7
 7d699c1:	48 89 5c 24 b8       	mov    QWORD PTR [rsp-0x48],rbx
 7d699c6:	48 83 eb 01          	sub    rbx,0x1
 7d699ca:	48 89 5c 24 b0       	mov    QWORD PTR [rsp-0x50],rbx
 7d699cf:	48 83 7c 24 48 02    	cmp    QWORD PTR [rsp+0x48],0x2
 7d699d5:	0f 86 95 07 00 00    	jbe    0x7d6a170
 7d699db:	4c 8b 14 24          	mov    r10,QWORD PTR [rsp]
 7d699df:	48 8b 5c 24 08       	mov    rbx,QWORD PTR [rsp+0x8]
 7d699e4:	4e 8d 1c 16          	lea    r11,[rsi+r10*1]
 7d699e8:	48 01 f3             	add    rbx,rsi
 7d699eb:	48 39 5c 24 10       	cmp    QWORD PTR [rsp+0x10],rbx
 7d699f0:	41 0f 92 c4          	setb   r12b
 7d699f4:	49 39 c3             	cmp    r11,rax
 7d699f7:	41 0f 92 c2          	setb   r10b
 7d699fb:	45 09 d4             	or     r12d,r10d
 7d699fe:	48 39 5c 24 f8       	cmp    QWORD PTR [rsp-0x8],rbx
 7d69a03:	41 0f 92 c2          	setb   r10b
 7d69a07:	4d 39 cb             	cmp    r11,r9
 7d69a0a:	41 0f 92 c5          	setb   r13b
 7d69a0e:	45 09 ea             	or     r10d,r13d
 7d69a11:	45 21 e2             	and    r10d,r12d
 7d69a14:	48 39 5c 24 f0       	cmp    QWORD PTR [rsp-0x10],rbx
 7d69a19:	41 0f 92 c4          	setb   r12b
 7d69a1d:	4d 39 c3             	cmp    r11,r8
 7d69a20:	41 0f 92 c5          	setb   r13b
 7d69a24:	45 09 ec             	or     r12d,r13d
 7d69a27:	45 84 e2             	test   r10b,r12b
 7d69a2a:	0f 84 40 07 00 00    	je     0x7d6a170
 7d69a30:	4c 8b 54 24 a8       	mov    r10,QWORD PTR [rsp-0x58]
 7d69a35:	49 01 fa             	add    r10,rdi
 7d69a38:	49 39 da             	cmp    r10,rbx
 7d69a3b:	48 8b 5c 24 a0       	mov    rbx,QWORD PTR [rsp-0x60]
 7d69a40:	41 0f 92 c2          	setb   r10b
 7d69a44:	48 01 fb             	add    rbx,rdi
 7d69a47:	49 39 db             	cmp    r11,rbx
 7d69a4a:	41 0f 92 c3          	setb   r11b
 7d69a4e:	45 08 d3             	or     r11b,r10b
 7d69a51:	0f 84 19 07 00 00    	je     0x7d6a170
 7d69a57:	48 83 7c 24 48 06    	cmp    QWORD PTR [rsp+0x48],0x6
 7d69a5d:	0f 86 93 07 00 00    	jbe    0x7d6a1f6
 7d69a63:	48 8b 5c 24 e0       	mov    rbx,QWORD PTR [rsp-0x20]
 7d69a68:	48 89 74 24 18       	mov    QWORD PTR [rsp+0x18],rsi
 7d69a6d:	49 89 fa             	mov    r10,rdi
 7d69a70:	49 89 f3             	mov    r11,rsi
 7d69a73:	4c 89 4c 24 40       	mov    QWORD PTR [rsp+0x40],r9
 7d69a78:	c4 e2 7d 18 20       	vbroadcastss ymm4,DWORD PTR [rax]
 7d69a7d:	45 31 ed             	xor    r13d,r13d
 7d69a80:	4c 8d 24 3b          	lea    r12,[rbx+rdi*1]
 7d69a84:	48 8b 5c 24 d8       	mov    rbx,QWORD PTR [rsp-0x28]
 7d69a89:	4c 89 44 24 28       	mov    QWORD PTR [rsp+0x28],r8
 7d69a8e:	c4 c2 7d 18 19       	vbroadcastss ymm3,DWORD PTR [r9]
 7d69a93:	48 89 7c 24 20       	mov    QWORD PTR [rsp+0x20],rdi
 7d69a98:	49 89 c1             	mov    r9,rax
 7d69a9b:	c4 c2 7d 18 10       	vbroadcastss ymm2,DWORD PTR [r8]
 7d69aa0:	48 8b 44 24 d0       	mov    rax,QWORD PTR [rsp-0x30]
 7d69aa5:	48 01 f3             	add    rbx,rsi
 7d69aa8:	48 8b 7c 24 c8       	mov    rdi,QWORD PTR [rsp-0x38]
 7d69aad:	4c 8b 44 24 c0       	mov    r8,QWORD PTR [rsp-0x40]
 7d69ab2:	c4 c1 7a 10 04 54    	vmovss xmm0,DWORD PTR [r12+rdx*2]
 7d69ab8:	c4 c1 7a 10 0c 24    	vmovss xmm1,DWORD PTR [r12]
 7d69abe:	49 83 c5 01          	add    r13,0x1
 7d69ac2:	c4 c3 79 21 04 3c 10 	vinsertps xmm0,xmm0,DWORD PTR [r12+rdi*1],0x10
 7d69ac9:	c4 c3 71 21 0c 14 10 	vinsertps xmm1,xmm1,DWORD PTR [r12+rdx*1],0x10
 7d69ad0:	4d 01 fc             	add    r12,r15
 7d69ad3:	48 8b 74 24 58       	mov    rsi,QWORD PTR [rsp+0x58]
 7d69ad8:	c5 f0 16 c8          	vmovlhps xmm1,xmm1,xmm0
 7d69adc:	c4 c1 7a 10 04 52    	vmovss xmm0,DWORD PTR [r10+rdx*2]
 7d69ae2:	c4 c3 79 21 2c 3a 10 	vinsertps xmm5,xmm0,DWORD PTR [r10+rdi*1],0x10
 7d69ae9:	c4 c1 7a 10 02       	vmovss xmm0,DWORD PTR [r10]
 7d69aee:	c4 c3 79 21 04 12 10 	vinsertps xmm0,xmm0,DWORD PTR [r10+rdx*1],0x10
 7d69af5:	4d 01 fa             	add    r10,r15
 7d69af8:	c5 f8 16 c5          	vmovlhps xmm0,xmm0,xmm5
 7d69afc:	c4 e3 7d 18 c1 01    	vinsertf128 ymm0,ymm0,xmm1,0x1
 7d69b02:	c5 fc 58 cc          	vaddps ymm1,ymm0,ymm4
 7d69b06:	c5 e4 5f c9          	vmaxps ymm1,ymm3,ymm1
 7d69b0a:	c5 ec 5d c9          	vminps ymm1,ymm2,ymm1
 7d69b0e:	c5 fc 59 c1          	vmulps ymm0,ymm0,ymm1
 7d69b12:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d69b16:	c4 c1 7a 11 03       	vmovss DWORD PTR [r11],xmm0
 7d69b1b:	c4 c3 79 17 04 0b 01 	vextractps DWORD PTR [r11+rcx*1],xmm0,0x1
 7d69b22:	c4 c3 79 17 04 4b 02 	vextractps DWORD PTR [r11+rcx*2],xmm0,0x2
 7d69b29:	c4 83 79 17 04 03 03 	vextractps DWORD PTR [r11+r8*1],xmm0,0x3
 7d69b30:	c4 e3 7d 19 c0 01    	vextractf128 xmm0,ymm0,0x1
 7d69b36:	49 01 c3             	add    r11,rax
 7d69b39:	c5 fa 11 03          	vmovss DWORD PTR [rbx],xmm0
 7d69b3d:	c4 e3 79 17 04 0b 01 	vextractps DWORD PTR [rbx+rcx*1],xmm0,0x1
 7d69b44:	c4 e3 79 17 04 4b 02 	vextractps DWORD PTR [rbx+rcx*2],xmm0,0x2
 7d69b4b:	c4 a3 79 17 04 03 03 	vextractps DWORD PTR [rbx+r8*1],xmm0,0x3
 7d69b52:	48 01 c3             	add    rbx,rax
 7d69b55:	49 39 f5             	cmp    r13,rsi
 7d69b58:	0f 85 54 ff ff ff    	jne    0x7d69ab2
 7d69b5e:	48 8b 5c 24 e8       	mov    rbx,QWORD PTR [rsp-0x18]
 7d69b63:	4c 89 c8             	mov    rax,r9
 7d69b66:	4c 8b 44 24 28       	mov    r8,QWORD PTR [rsp+0x28]
 7d69b6b:	4c 8b 4c 24 40       	mov    r9,QWORD PTR [rsp+0x40]
 7d69b70:	48 8b 7c 24 20       	mov    rdi,QWORD PTR [rsp+0x20]
 7d69b75:	48 8b 74 24 18       	mov    rsi,QWORD PTR [rsp+0x18]
 7d69b7a:	49 39 de             	cmp    r14,rbx
 7d69b7d:	0f 84 4e 01 00 00    	je     0x7d69cd1
 7d69b83:	48 83 7c 24 b0 02    	cmp    QWORD PTR [rsp-0x50],0x2
 7d69b89:	4c 8b 54 24 b8       	mov    r10,QWORD PTR [rsp-0x48]
 7d69b8e:	0f 86 76 06 00 00    	jbe    0x7d6a20a
 7d69b94:	48 89 5c 24 40       	mov    QWORD PTR [rsp+0x40],rbx
 7d69b99:	49 89 db             	mov    r11,rbx
 7d69b9c:	4c 89 db             	mov    rbx,r11
 7d69b9f:	c4 c2 79 18 09       	vbroadcastss xmm1,DWORD PTR [r9]
 7d69ba4:	c4 c2 79 18 18       	vbroadcastss xmm3,DWORD PTR [r8]
 7d69ba9:	4c 0f af d9          	imul   r11,rcx
 7d69bad:	48 0f af da          	imul   rbx,rdx
 7d69bb1:	4e 8d 24 1e          	lea    r12,[rsi+r11*1]
 7d69bb5:	48 01 fb             	add    rbx,rdi
 7d69bb8:	4c 8d 2c 13          	lea    r13,[rbx+rdx*1]
 7d69bbc:	c5 fa 10 13          	vmovss xmm2,DWORD PTR [rbx]
 7d69bc0:	c4 c1 7a 10 44 15 00 	vmovss xmm0,DWORD PTR [r13+rdx*1+0x0]
 7d69bc7:	c4 c3 69 21 55 00 10 	vinsertps xmm2,xmm2,DWORD PTR [r13+0x0],0x10
 7d69bce:	c4 c3 79 21 44 55 00 	vinsertps xmm0,xmm0,DWORD PTR [r13+rdx*2+0x0],0x10
 7d69bd5:	10 
 7d69bd6:	c5 e8 16 c0          	vmovlhps xmm0,xmm2,xmm0
 7d69bda:	c4 e2 79 18 10       	vbroadcastss xmm2,DWORD PTR [rax]
 7d69bdf:	c5 e8 58 d0          	vaddps xmm2,xmm2,xmm0
 7d69be3:	c5 f0 5f ca          	vmaxps xmm1,xmm1,xmm2
 7d69be7:	c5 e0 5d c9          	vminps xmm1,xmm3,xmm1
 7d69beb:	c5 f8 59 c1          	vmulps xmm0,xmm0,xmm1
 7d69bef:	c5 f8 5e c3          	vdivps xmm0,xmm0,xmm3
 7d69bf3:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d69bf9:	4d 8d 1c 4c          	lea    r11,[r12+rcx*2]
 7d69bfd:	c4 c3 79 17 04 0c 01 	vextractps DWORD PTR [r12+rcx*1],xmm0,0x1
 7d69c04:	c4 c3 79 17 04 4c 02 	vextractps DWORD PTR [r12+rcx*2],xmm0,0x2
 7d69c0b:	c4 c3 79 17 04 0b 03 	vextractps DWORD PTR [r11+rcx*1],xmm0,0x3
 7d69c12:	41 f6 c2 03          	test   r10b,0x3
 7d69c16:	0f 84 b5 00 00 00    	je     0x7d69cd1
 7d69c1c:	48 8b 5c 24 40       	mov    rbx,QWORD PTR [rsp+0x40]
 7d69c21:	49 83 e2 fc          	and    r10,0xfffffffffffffffc
 7d69c25:	49 01 da             	add    r10,rbx
 7d69c28:	48 89 d3             	mov    rbx,rdx
 7d69c2b:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d69c30:	49 89 cb             	mov    r11,rcx
 7d69c33:	4d 8d 62 01          	lea    r12,[r10+0x1]
 7d69c37:	49 0f af da          	imul   rbx,r10
 7d69c3b:	4d 0f af da          	imul   r11,r10
 7d69c3f:	c5 fa 10 14 1f       	vmovss xmm2,DWORD PTR [rdi+rbx*1]
 7d69c44:	c5 ea 58 08          	vaddss xmm1,xmm2,DWORD PTR [rax]
 7d69c48:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d69c4c:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d69c51:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d69c55:	c5 fa 59 c2          	vmulss xmm0,xmm0,xmm2
 7d69c59:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d69c5d:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d69c63:	4d 39 e6             	cmp    r14,r12
 7d69c66:	7e 69                	jle    0x7d69cd1
 7d69c68:	48 01 d3             	add    rbx,rdx
 7d69c6b:	c4 c1 7a 10 09       	vmovss xmm1,DWORD PTR [r9]
 7d69c70:	49 01 cb             	add    r11,rcx
 7d69c73:	49 83 c2 02          	add    r10,0x2
 7d69c77:	c5 fa 10 04 1f       	vmovss xmm0,DWORD PTR [rdi+rbx*1]
 7d69c7c:	c5 fa 58 10          	vaddss xmm2,xmm0,DWORD PTR [rax]
 7d69c80:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d69c84:	c4 c1 7a 10 10       	vmovss xmm2,DWORD PTR [r8]
 7d69c89:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d69c8d:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d69c91:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d69c95:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d69c9b:	4d 39 d6             	cmp    r14,r10
 7d69c9e:	7e 31                	jle    0x7d69cd1
 7d69ca0:	4c 8d 14 17          	lea    r10,[rdi+rdx*1]
 7d69ca4:	c4 c1 7a 10 09       	vmovss xmm1,DWORD PTR [r9]
 7d69ca9:	49 01 cb             	add    r11,rcx
 7d69cac:	c4 c1 7a 10 04 1a    	vmovss xmm0,DWORD PTR [r10+rbx*1]
 7d69cb2:	c5 fa 58 10          	vaddss xmm2,xmm0,DWORD PTR [rax]
 7d69cb6:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d69cba:	c4 c1 7a 10 10       	vmovss xmm2,DWORD PTR [r8]
 7d69cbf:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d69cc3:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d69cc7:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d69ccb:	c4 a1 7a 11 04 1e    	vmovss DWORD PTR [rsi+r11*1],xmm0
 7d69cd1:	4c 8b 54 24 30       	mov    r10,QWORD PTR [rsp+0x30]
 7d69cd6:	48 83 44 24 50 01    	add    QWORD PTR [rsp+0x50],0x1
 7d69cdc:	48 8b 5c 24 50       	mov    rbx,QWORD PTR [rsp+0x50]
 7d69ce1:	4c 01 d7             	add    rdi,r10
 7d69ce4:	4c 8b 54 24 38       	mov    r10,QWORD PTR [rsp+0x38]
 7d69ce9:	4c 01 d6             	add    rsi,r10
 7d69cec:	4c 8b 54 24 60       	mov    r10,QWORD PTR [rsp+0x60]
 7d69cf1:	4c 39 d3             	cmp    rbx,r10
 7d69cf4:	0f 85 d5 fc ff ff    	jne    0x7d699cf
 7d69cfa:	c5 f8 77             	vzeroupper
 7d69cfd:	48 8d 65 d8          	lea    rsp,[rbp-0x28]
 7d69d01:	5b                   	pop    rbx
 7d69d02:	41 5c                	pop    r12
 7d69d04:	41 5d                	pop    r13
 7d69d06:	41 5e                	pop    r14
 7d69d08:	41 5f                	pop    r15
 7d69d0a:	5d                   	pop    rbp
 7d69d0b:	c3                   	ret
 7d69d0c:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d69d10:	49 83 3c 24 04       	cmp    QWORD PTR [r12],0x4
 7d69d15:	0f 85 8d fb ff ff    	jne    0x7d698a8
 7d69d1b:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d69d21:	0f 8e 89 fb ff ff    	jle    0x7d698b0
 7d69d27:	48 8d 51 f0          	lea    rdx,[rcx-0x10]
 7d69d2b:	49 89 fb             	mov    r11,rdi
 7d69d2e:	4c 8d 69 f1          	lea    r13,[rcx-0xf]
 7d69d32:	4d 89 c7             	mov    r15,r8
 7d69d35:	48 c7 44 24 58 00 00 	mov    QWORD PTR [rsp+0x58],0x0
 7d69d3c:	00 00 
 7d69d3e:	48 83 e2 f0          	and    rdx,0xfffffffffffffff0
 7d69d42:	4c 89 e3             	mov    rbx,r12
 7d69d45:	48 8d 7a 10          	lea    rdi,[rdx+0x10]
 7d69d49:	48 89 7c 24 48       	mov    QWORD PTR [rsp+0x48],rdi
 7d69d4e:	49 83 fe 0f          	cmp    r14,0xf
 7d69d52:	0f 8e ca 04 00 00    	jle    0x7d6a222
 7d69d58:	31 d2                	xor    edx,edx
 7d69d5a:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d69d60:	48 8b 48 18          	mov    rcx,QWORD PTR [rax+0x18]
 7d69d64:	c4 c1 7c 10 4c 93 20 	vmovups ymm1,YMMWORD PTR [r11+rdx*4+0x20]
 7d69d6b:	c5 fc 28 01          	vmovaps ymm0,YMMWORD PTR [rcx]
 7d69d6f:	48 8b 48 20          	mov    rcx,QWORD PTR [rax+0x20]
 7d69d73:	c4 c1 7c 58 14 93    	vaddps ymm2,ymm0,YMMWORD PTR [r11+rdx*4]
 7d69d79:	c5 fc 28 21          	vmovaps ymm4,YMMWORD PTR [rcx]
 7d69d7d:	48 8b 48 28          	mov    rcx,QWORD PTR [rax+0x28]
 7d69d81:	c5 f4 58 c0          	vaddps ymm0,ymm1,ymm0
 7d69d85:	c5 ec 5f dc          	vmaxps ymm3,ymm2,ymm4
 7d69d89:	c5 ec c2 d4 03       	vcmpunordps ymm2,ymm2,ymm4
 7d69d8e:	c5 e4 56 da          	vorps  ymm3,ymm3,ymm2
 7d69d92:	c5 fc 28 11          	vmovaps ymm2,YMMWORD PTR [rcx]
 7d69d96:	c5 e4 5d ea          	vminps ymm5,ymm3,ymm2
 7d69d9a:	c5 e4 c2 da 03       	vcmpunordps ymm3,ymm3,ymm2
 7d69d9f:	c5 d4 56 eb          	vorps  ymm5,ymm5,ymm3
 7d69da3:	c5 fc 5f dc          	vmaxps ymm3,ymm0,ymm4
 7d69da7:	c5 fc c2 c4 03       	vcmpunordps ymm0,ymm0,ymm4
 7d69dac:	c5 e4 56 c0          	vorps  ymm0,ymm3,ymm0
 7d69db0:	c5 fc 5d da          	vminps ymm3,ymm0,ymm2
 7d69db4:	c5 fc c2 c2 03       	vcmpunordps ymm0,ymm0,ymm2
 7d69db9:	c5 e4 56 d8          	vorps  ymm3,ymm3,ymm0
 7d69dbd:	c5 f4 59 cb          	vmulps ymm1,ymm1,ymm3
 7d69dc1:	c4 c1 54 59 04 93    	vmulps ymm0,ymm5,YMMWORD PTR [r11+rdx*4]
 7d69dc7:	c5 f4 5e ca          	vdivps ymm1,ymm1,ymm2
 7d69dcb:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d69dcf:	c4 c1 7c 11 4c 97 20 	vmovups YMMWORD PTR [r15+rdx*4+0x20],ymm1
 7d69dd6:	c4 c1 7c 11 04 97    	vmovups YMMWORD PTR [r15+rdx*4],ymm0
 7d69ddc:	48 83 c2 10          	add    rdx,0x10
 7d69de0:	49 39 d5             	cmp    r13,rdx
 7d69de3:	0f 8f 77 ff ff ff    	jg     0x7d69d60
 7d69de9:	48 8b 7c 24 48       	mov    rdi,QWORD PTR [rsp+0x48]
 7d69dee:	48 89 fa             	mov    rdx,rdi
 7d69df1:	49 39 fe             	cmp    r14,rdi
 7d69df4:	0f 8e 46 02 00 00    	jle    0x7d6a040
 7d69dfa:	4d 89 f0             	mov    r8,r14
 7d69dfd:	48 8b 48 10          	mov    rcx,QWORD PTR [rax+0x10]
 7d69e01:	48 8b 70 08          	mov    rsi,QWORD PTR [rax+0x8]
 7d69e05:	48 89 54 24 38       	mov    QWORD PTR [rsp+0x38],rdx
 7d69e0a:	49 29 d0             	sub    r8,rdx
 7d69e0d:	48 8b 38             	mov    rdi,QWORD PTR [rax]
 7d69e10:	4d 8d 48 ff          	lea    r9,[r8-0x1]
 7d69e14:	4c 89 4c 24 30       	mov    QWORD PTR [rsp+0x30],r9
 7d69e19:	49 83 f9 02          	cmp    r9,0x2
 7d69e1d:	0f 86 9d 03 00 00    	jbe    0x7d6a1c0
 7d69e23:	49 39 d6             	cmp    r14,rdx
 7d69e26:	0f 8e 94 03 00 00    	jle    0x7d6a1c0
 7d69e2c:	4c 8d 0c 95 00 00 00 	lea    r9,[rdx*4+0x0]
 7d69e33:	00 
 7d69e34:	4f 8d 14 b7          	lea    r10,[r15+r14*4]
 7d69e38:	4f 8d 24 0f          	lea    r12,[r15+r9*1]
 7d69e3c:	4c 89 4c 24 40       	mov    QWORD PTR [rsp+0x40],r9
 7d69e41:	4c 8d 4e 04          	lea    r9,[rsi+0x4]
 7d69e45:	4c 89 64 24 50       	mov    QWORD PTR [rsp+0x50],r12
 7d69e4a:	4d 89 d4             	mov    r12,r10
 7d69e4d:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d69e52:	41 0f 93 c2          	setae  r10b
 7d69e56:	4c 39 e6             	cmp    rsi,r12
 7d69e59:	4c 89 64 24 20       	mov    QWORD PTR [rsp+0x20],r12
 7d69e5e:	41 0f 93 c1          	setae  r9b
 7d69e62:	45 09 ca             	or     r10d,r9d
 7d69e65:	4c 8d 49 04          	lea    r9,[rcx+0x4]
 7d69e69:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d69e6e:	41 0f 93 c1          	setae  r9b
 7d69e72:	4c 39 e1             	cmp    rcx,r12
 7d69e75:	0f 93 44 24 28       	setae  BYTE PTR [rsp+0x28]
 7d69e7a:	44 0f b6 64 24 28    	movzx  r12d,BYTE PTR [rsp+0x28]
 7d69e80:	45 09 e1             	or     r9d,r12d
 7d69e83:	4c 8b 64 24 50       	mov    r12,QWORD PTR [rsp+0x50]
 7d69e88:	45 21 d1             	and    r9d,r10d
 7d69e8b:	4c 8b 54 24 40       	mov    r10,QWORD PTR [rsp+0x40]
 7d69e90:	4f 8d 54 13 04       	lea    r10,[r11+r10*1+0x4]
 7d69e95:	4d 29 d4             	sub    r12,r10
 7d69e98:	49 83 fc 18          	cmp    r12,0x18
 7d69e9c:	41 0f 97 c2          	seta   r10b
 7d69ea0:	45 84 d1             	test   r9b,r10b
 7d69ea3:	0f 84 17 03 00 00    	je     0x7d6a1c0
 7d69ea9:	4c 8b 64 24 20       	mov    r12,QWORD PTR [rsp+0x20]
 7d69eae:	4c 8d 4f 04          	lea    r9,[rdi+0x4]
 7d69eb2:	4c 39 4c 24 50       	cmp    QWORD PTR [rsp+0x50],r9
 7d69eb7:	41 0f 93 c1          	setae  r9b
 7d69ebb:	4c 39 e7             	cmp    rdi,r12
 7d69ebe:	41 0f 93 c2          	setae  r10b
 7d69ec2:	45 08 ca             	or     r10b,r9b
 7d69ec5:	0f 84 f5 02 00 00    	je     0x7d6a1c0
 7d69ecb:	48 83 7c 24 30 06    	cmp    QWORD PTR [rsp+0x30],0x6
 7d69ed1:	0f 86 5b 03 00 00    	jbe    0x7d6a232
 7d69ed7:	4c 8b 4c 24 40       	mov    r9,QWORD PTR [rsp+0x40]
 7d69edc:	c4 e2 7d 18 27       	vbroadcastss ymm4,DWORD PTR [rdi]
 7d69ee1:	4d 89 c2             	mov    r10,r8
 7d69ee4:	c4 e2 7d 18 0e       	vbroadcastss ymm1,DWORD PTR [rsi]
 7d69ee9:	c4 e2 7d 18 11       	vbroadcastss ymm2,DWORD PTR [rcx]
 7d69eee:	49 c1 ea 03          	shr    r10,0x3
 7d69ef2:	4d 01 d9             	add    r9,r11
 7d69ef5:	4c 8b 64 24 50       	mov    r12,QWORD PTR [rsp+0x50]
 7d69efa:	c4 c1 5c 58 01       	vaddps ymm0,ymm4,YMMWORD PTR [r9]
 7d69eff:	c5 f4 5f c0          	vmaxps ymm0,ymm1,ymm0
 7d69f03:	c5 ec 5d c0          	vminps ymm0,ymm2,ymm0
 7d69f07:	c4 c1 7c 59 01       	vmulps ymm0,ymm0,YMMWORD PTR [r9]
 7d69f0c:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d69f10:	c4 c1 7c 11 04 24    	vmovups YMMWORD PTR [r12],ymm0
 7d69f16:	49 83 fa 01          	cmp    r10,0x1
 7d69f1a:	74 21                	je     0x7d69f3d
 7d69f1c:	c4 c1 7c 10 59 20    	vmovups ymm3,YMMWORD PTR [r9+0x20]
 7d69f22:	c5 dc 58 e3          	vaddps ymm4,ymm4,ymm3
 7d69f26:	c5 f4 5f c4          	vmaxps ymm0,ymm1,ymm4
 7d69f2a:	c5 ec 5d c0          	vminps ymm0,ymm2,ymm0
 7d69f2e:	c5 e4 59 c0          	vmulps ymm0,ymm3,ymm0
 7d69f32:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d69f36:	c4 c1 7c 11 44 24 20 	vmovups YMMWORD PTR [r12+0x20],ymm0
 7d69f3d:	4d 89 c1             	mov    r9,r8
 7d69f40:	49 83 e1 f8          	and    r9,0xfffffffffffffff8
 7d69f44:	4c 01 ca             	add    rdx,r9
 7d69f47:	41 f6 c0 07          	test   r8b,0x7
 7d69f4b:	0f 84 ef 00 00 00    	je     0x7d6a040
 7d69f51:	4d 29 c8             	sub    r8,r9
 7d69f54:	4d 8d 50 ff          	lea    r10,[r8-0x1]
 7d69f58:	49 83 fa 02          	cmp    r10,0x2
 7d69f5c:	76 49                	jbe    0x7d69fa7
 7d69f5e:	4c 8b 54 24 38       	mov    r10,QWORD PTR [rsp+0x38]
 7d69f63:	c4 e2 79 18 0f       	vbroadcastss xmm1,DWORD PTR [rdi]
 7d69f68:	c4 e2 79 18 06       	vbroadcastss xmm0,DWORD PTR [rsi]
 7d69f6d:	c4 e2 79 18 11       	vbroadcastss xmm2,DWORD PTR [rcx]
 7d69f72:	4d 01 ca             	add    r10,r9
 7d69f75:	4d 89 c1             	mov    r9,r8
 7d69f78:	c4 81 70 58 0c 93    	vaddps xmm1,xmm1,XMMWORD PTR [r11+r10*4]
 7d69f7e:	49 83 e1 fc          	and    r9,0xfffffffffffffffc
 7d69f82:	4c 01 ca             	add    rdx,r9
 7d69f85:	41 83 e0 03          	and    r8d,0x3
 7d69f89:	c5 f8 5f c1          	vmaxps xmm0,xmm0,xmm1
 7d69f8d:	c5 e8 5d c0          	vminps xmm0,xmm2,xmm0
 7d69f91:	c4 81 78 59 04 93    	vmulps xmm0,xmm0,XMMWORD PTR [r11+r10*4]
 7d69f97:	c5 f8 5e c2          	vdivps xmm0,xmm0,xmm2
 7d69f9b:	c4 81 78 11 04 97    	vmovups XMMWORD PTR [r15+r10*4],xmm0
 7d69fa1:	0f 84 99 00 00 00    	je     0x7d6a040
 7d69fa7:	c4 c1 7a 10 14 93    	vmovss xmm2,DWORD PTR [r11+rdx*4]
 7d69fad:	c5 ea 58 0f          	vaddss xmm1,xmm2,DWORD PTR [rdi]
 7d69fb1:	4c 8d 04 95 00 00 00 	lea    r8,[rdx*4+0x0]
 7d69fb8:	00 
 7d69fb9:	c5 fa 10 06          	vmovss xmm0,DWORD PTR [rsi]
 7d69fbd:	4c 8d 4a 01          	lea    r9,[rdx+0x1]
 7d69fc1:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d69fc5:	c5 fa 10 09          	vmovss xmm1,DWORD PTR [rcx]
 7d69fc9:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d69fcd:	c5 fa 59 c2          	vmulss xmm0,xmm0,xmm2
 7d69fd1:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d69fd5:	c4 81 7a 11 04 07    	vmovss DWORD PTR [r15+r8*1],xmm0
 7d69fdb:	4d 39 ce             	cmp    r14,r9
 7d69fde:	7e 60                	jle    0x7d6a040
 7d69fe0:	c4 81 7a 10 44 03 04 	vmovss xmm0,DWORD PTR [r11+r8*1+0x4]
 7d69fe7:	c5 fa 58 17          	vaddss xmm2,xmm0,DWORD PTR [rdi]
 7d69feb:	48 83 c2 02          	add    rdx,0x2
 7d69fef:	c5 fa 10 0e          	vmovss xmm1,DWORD PTR [rsi]
 7d69ff3:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d69ff7:	c5 fa 10 11          	vmovss xmm2,DWORD PTR [rcx]
 7d69ffb:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d69fff:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d6a003:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d6a007:	c4 81 7a 11 44 07 04 	vmovss DWORD PTR [r15+r8*1+0x4],xmm0
 7d6a00e:	49 39 d6             	cmp    r14,rdx
 7d6a011:	7e 2d                	jle    0x7d6a040
 7d6a013:	c4 81 7a 10 44 03 08 	vmovss xmm0,DWORD PTR [r11+r8*1+0x8]
 7d6a01a:	c5 fa 58 17          	vaddss xmm2,xmm0,DWORD PTR [rdi]
 7d6a01e:	c5 fa 10 0e          	vmovss xmm1,DWORD PTR [rsi]
 7d6a022:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d6a026:	c5 fa 10 11          	vmovss xmm2,DWORD PTR [rcx]
 7d6a02a:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d6a02e:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d6a032:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d6a036:	c4 81 7a 11 44 07 08 	vmovss DWORD PTR [r15+r8*1+0x8],xmm0
 7d6a03d:	0f 1f 00             	nop    DWORD PTR [rax]
 7d6a040:	48 83 44 24 58 01    	add    QWORD PTR [rsp+0x58],0x1
 7d6a046:	4c 03 7b 10          	add    r15,QWORD PTR [rbx+0x10]
 7d6a04a:	48 8b 7c 24 58       	mov    rdi,QWORD PTR [rsp+0x58]
 7d6a04f:	4c 03 5b 18          	add    r11,QWORD PTR [rbx+0x18]
 7d6a053:	48 39 7c 24 60       	cmp    QWORD PTR [rsp+0x60],rdi
 7d6a058:	0f 84 9c fc ff ff    	je     0x7d69cfa
 7d6a05e:	e9 eb fc ff ff       	jmp    0x7d69d4e
 7d6a063:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
 7d6a068:	48 83 7c 24 60 00    	cmp    QWORD PTR [rsp+0x60],0x0
 7d6a06e:	0f 8e 3c f8 ff ff    	jle    0x7d698b0
 7d6a074:	49 8d 56 f0          	lea    rdx,[r14-0x10]
 7d6a078:	48 8b 5c 24 60       	mov    rbx,QWORD PTR [rsp+0x60]
 7d6a07d:	48 8d 49 f1          	lea    rcx,[rcx-0xf]
 7d6a081:	4c 89 c6             	mov    rsi,r8
 7d6a084:	48 83 e2 f0          	and    rdx,0xfffffffffffffff0
 7d6a088:	45 31 db             	xor    r11d,r11d
 7d6a08b:	4c 8d 52 10          	lea    r10,[rdx+0x10]
 7d6a08f:	c5 fa 10 07          	vmovss xmm0,DWORD PTR [rdi]
 7d6a093:	c4 e2 7d 18 d8       	vbroadcastss ymm3,xmm0
 7d6a098:	49 83 fe 0f          	cmp    r14,0xf
 7d6a09c:	0f 8e 70 01 00 00    	jle    0x7d6a212
 7d6a0a2:	31 d2                	xor    edx,edx
 7d6a0a4:	0f 1f 40 00          	nop    DWORD PTR [rax+0x0]
 7d6a0a8:	4c 8b 40 18          	mov    r8,QWORD PTR [rax+0x18]
 7d6a0ac:	c4 c1 64 58 00       	vaddps ymm0,ymm3,YMMWORD PTR [r8]
 7d6a0b1:	4c 8b 40 20          	mov    r8,QWORD PTR [rax+0x20]
 7d6a0b5:	c4 c1 7c 28 10       	vmovaps ymm2,YMMWORD PTR [r8]
 7d6a0ba:	4c 8b 40 28          	mov    r8,QWORD PTR [rax+0x28]
 7d6a0be:	c5 fc 5f ca          	vmaxps ymm1,ymm0,ymm2
 7d6a0c2:	c5 fc c2 c2 03       	vcmpunordps ymm0,ymm0,ymm2
 7d6a0c7:	c4 c1 7c 28 10       	vmovaps ymm2,YMMWORD PTR [r8]
 7d6a0cc:	c5 f4 56 c8          	vorps  ymm1,ymm1,ymm0
 7d6a0d0:	c5 f4 5d c2          	vminps ymm0,ymm1,ymm2
 7d6a0d4:	c5 f4 c2 ca 03       	vcmpunordps ymm1,ymm1,ymm2
 7d6a0d9:	c5 fc 56 c1          	vorps  ymm0,ymm0,ymm1
 7d6a0dd:	c5 e4 59 c0          	vmulps ymm0,ymm3,ymm0
 7d6a0e1:	c5 fc 5e c2          	vdivps ymm0,ymm0,ymm2
 7d6a0e5:	c5 fc 11 04 96       	vmovups YMMWORD PTR [rsi+rdx*4],ymm0
 7d6a0ea:	c5 fc 11 44 96 20    	vmovups YMMWORD PTR [rsi+rdx*4+0x20],ymm0
 7d6a0f0:	48 83 c2 10          	add    rdx,0x10
 7d6a0f4:	48 39 ca             	cmp    rdx,rcx
 7d6a0f7:	7c af                	jl     0x7d6a0a8
 7d6a0f9:	4d 39 d6             	cmp    r14,r10
 7d6a0fc:	7e 4c                	jle    0x7d6a14a
 7d6a0fe:	c5 fa 10 07          	vmovss xmm0,DWORD PTR [rdi]
 7d6a102:	4c 89 d2             	mov    rdx,r10
 7d6a105:	4c 8b 68 10          	mov    r13,QWORD PTR [rax+0x10]
 7d6a109:	4c 8b 48 08          	mov    r9,QWORD PTR [rax+0x8]
 7d6a10d:	4c 8b 00             	mov    r8,QWORD PTR [rax]
 7d6a110:	eb 0a                	jmp    0x7d6a11c
 7d6a112:	66 0f 1f 44 00 00    	nop    WORD PTR [rax+rax*1+0x0]
 7d6a118:	c5 fa 10 07          	vmovss xmm0,DWORD PTR [rdi]
 7d6a11c:	c4 c1 7a 58 10       	vaddss xmm2,xmm0,DWORD PTR [r8]
 7d6a121:	c4 c1 7a 10 09       	vmovss xmm1,DWORD PTR [r9]
 7d6a126:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d6a12a:	c4 c1 7a 10 55 00    	vmovss xmm2,DWORD PTR [r13+0x0]
 7d6a130:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d6a134:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d6a138:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d6a13c:	c5 fa 11 04 96       	vmovss DWORD PTR [rsi+rdx*4],xmm0
 7d6a141:	48 83 c2 01          	add    rdx,0x1
 7d6a145:	49 39 d6             	cmp    r14,rdx
 7d6a148:	7f ce                	jg     0x7d6a118
 7d6a14a:	49 83 c3 01          	add    r11,0x1
 7d6a14e:	49 03 74 24 10       	add    rsi,QWORD PTR [r12+0x10]
 7d6a153:	49 03 7c 24 18       	add    rdi,QWORD PTR [r12+0x18]
 7d6a158:	4c 39 db             	cmp    rbx,r11
 7d6a15b:	0f 84 99 fb ff ff    	je     0x7d69cfa
 7d6a161:	e9 29 ff ff ff       	jmp    0x7d6a08f
 7d6a166:	66 2e 0f 1f 84 00 00 	cs nop WORD PTR [rax+rax*1+0x0]
 7d6a16d:	00 00 00 
 7d6a170:	48 89 f3             	mov    rbx,rsi
 7d6a173:	49 89 fb             	mov    r11,rdi
 7d6a176:	45 31 d2             	xor    r10d,r10d
 7d6a179:	0f 1f 80 00 00 00 00 	nop    DWORD PTR [rax+0x0]
 7d6a180:	c4 c1 7a 10 13       	vmovss xmm2,DWORD PTR [r11]
 7d6a185:	c5 ea 58 08          	vaddss xmm1,xmm2,DWORD PTR [rax]
 7d6a189:	49 83 c2 01          	add    r10,0x1
 7d6a18d:	49 01 d3             	add    r11,rdx
 7d6a190:	c4 c1 7a 10 01       	vmovss xmm0,DWORD PTR [r9]
 7d6a195:	c5 fa 5f c1          	vmaxss xmm0,xmm0,xmm1
 7d6a199:	c4 c1 7a 10 08       	vmovss xmm1,DWORD PTR [r8]
 7d6a19e:	c5 f2 5d c0          	vminss xmm0,xmm1,xmm0
 7d6a1a2:	c5 fa 59 c2          	vmulss xmm0,xmm0,xmm2
 7d6a1a6:	c5 fa 5e c1          	vdivss xmm0,xmm0,xmm1
 7d6a1aa:	c5 fa 11 03          	vmovss DWORD PTR [rbx],xmm0
 7d6a1ae:	48 01 cb             	add    rbx,rcx
 7d6a1b1:	4d 39 d6             	cmp    r14,r10
 7d6a1b4:	75 ca                	jne    0x7d6a180
 7d6a1b6:	e9 16 fb ff ff       	jmp    0x7d69cd1
 7d6a1bb:	0f 1f 44 00 00       	nop    DWORD PTR [rax+rax*1+0x0]
 7d6a1c0:	c4 c1 7a 10 04 93    	vmovss xmm0,DWORD PTR [r11+rdx*4]
 7d6a1c6:	c5 fa 58 17          	vaddss xmm2,xmm0,DWORD PTR [rdi]
 7d6a1ca:	c5 fa 10 0e          	vmovss xmm1,DWORD PTR [rsi]
 7d6a1ce:	c5 f2 5f ca          	vmaxss xmm1,xmm1,xmm2
 7d6a1d2:	c5 fa 10 11          	vmovss xmm2,DWORD PTR [rcx]
 7d6a1d6:	c5 ea 5d c9          	vminss xmm1,xmm2,xmm1
 7d6a1da:	c5 fa 59 c1          	vmulss xmm0,xmm0,xmm1
 7d6a1de:	c5 fa 5e c2          	vdivss xmm0,xmm0,xmm2
 7d6a1e2:	c4 c1 7a 11 04 97    	vmovss DWORD PTR [r15+rdx*4],xmm0
 7d6a1e8:	48 83 c2 01          	add    rdx,0x1
 7d6a1ec:	49 39 d6             	cmp    r14,rdx
 7d6a1ef:	7f cf                	jg     0x7d6a1c0
 7d6a1f1:	e9 4a fe ff ff       	jmp    0x7d6a040
 7d6a1f6:	48 c7 44 24 40 00 00 	mov    QWORD PTR [rsp+0x40],0x0
 7d6a1fd:	00 00 
 7d6a1ff:	4d 89 f2             	mov    r10,r14
 7d6a202:	45 31 db             	xor    r11d,r11d
 7d6a205:	e9 92 f9 ff ff       	jmp    0x7d69b9c
 7d6a20a:	49 89 da             	mov    r10,rbx
 7d6a20d:	e9 16 fa ff ff       	jmp    0x7d69c28
 7d6a212:	4d 85 f6             	test   r14,r14
 7d6a215:	0f 8e 2f ff ff ff    	jle    0x7d6a14a
 7d6a21b:	31 d2                	xor    edx,edx
 7d6a21d:	e9 e3 fe ff ff       	jmp    0x7d6a105
 7d6a222:	4d 85 f6             	test   r14,r14
 7d6a225:	0f 8e 15 fe ff ff    	jle    0x7d6a040
 7d6a22b:	31 d2                	xor    edx,edx
 7d6a22d:	e9 c8 fb ff ff       	jmp    0x7d69dfa
 7d6a232:	45 31 c9             	xor    r9d,r9d
 7d6a235:	e9 24 fd ff ff       	jmp    0x7d69f5e
