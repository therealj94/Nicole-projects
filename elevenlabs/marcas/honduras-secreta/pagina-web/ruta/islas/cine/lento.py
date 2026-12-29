"""Cámara lenta suave a 24 cuadros: crea los intermedios con flujo óptico (mucho más rápido que minterpolate)."""
import cv2, subprocess as sp
import numpy as np
def lento(ent, sal, ini, n, v):
    c = cv2.VideoCapture(ent); k0 = round(ini * 24); c.set(cv2.CAP_PROP_POS_FRAMES, k0); fin = int(np.ceil(n * v)) + 2; F = []
    for _ in range(fin):
        ok, x = c.read()
        if not ok: break
        F.append(x)
    h, w = F[0].shape[:2]; D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); g = lambda x: cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    p = sp.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', sal], stdin=sp.PIPE); u = -1
    for i in range(n):
        q = min(i * v, len(F) - 1); k = int(q); t = q - k
        if t < .04 or k + 1 >= len(F): o = F[k]
        else:
            if k != u:
                a, b = g(F[k]), g(F[k + 1]); A = cv2.resize(D.calc(a, b, None), (w, h)) * 2; B = cv2.resize(D.calc(b, a, None), (w, h)) * 2; u = k
            M = (1 - t) * A - t * B                                   # movimiento en el instante t, mezcla de ida y vuelta
            x = cv2.remap(F[k], gx - t * M[..., 0], gy - t * M[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); y = cv2.remap(F[k + 1], gx + (1 - t) * M[..., 0], gy + (1 - t) * M[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            o = cv2.addWeighted(x, 1 - t, y, t, 0)
        p.stdin.write(o.tobytes())
    p.stdin.close(); p.wait()
