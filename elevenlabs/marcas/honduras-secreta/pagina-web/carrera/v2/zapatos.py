"""Quita la franja lateral de los tenis (se parecía a la de una marca real) en cosas/gente.webp. Correr después de prepara.py"""
import cv2,numpy as np
A=cv2.imread('cosas/gente.webp',-1);H,W=A.shape[:2];m=np.zeros((H,W),np.uint8)
for ox,oy,P in[(1536,380,[(1000,292),(1020,268),(1045,264),(1080,248),(1081,276),(1050,287),(1012,296)]),(1536,380,[(1150,260),(1167,260),(1178,283),(1210,303),(1206,318),(1178,305),(1153,288)]),(512,750,[(1012,700),(1035,678),(1060,670),(1092,655),(1093,682),(1060,694),(1022,705)]),(512,750,[(1164,666),(1180,666),(1192,690),(1226,708),(1220,724),(1185,710),(1166,694)])]:
    cv2.fillPoly(m,[np.round([(ox+x/3,oy+y/3) for x,y in P]).astype(np.int32)],1)
for ox,oy,P in[(1840,452,[(340,160),(425,110),(432,148),(360,175)]),(828,956,[(225,195),(372,118),(384,160),(250,208)]),(828,956,[(700,150),(722,150),(775,222),(745,235)])]:
    cv2.fillPoly(m,[np.round([(ox+x/9,oy+y/9) for x,y in P]).astype(np.int32)],1)
c=A[...,:3];cl=cv2.dilate(((c.max(2)>48)&(m>0)&(A[...,3]>40)).astype(np.uint8),np.ones((3,3)))*m;q=cv2.GaussianBlur(cl.astype(np.float32),(0,0),.7)[...,None]
A[...,:3]=np.clip(c*(1-q)+np.array([24,22,22.])*q,0,255);cv2.imwrite('cosas/gente.webp',A,[cv2.IMWRITE_WEBP_QUALITY,90])
