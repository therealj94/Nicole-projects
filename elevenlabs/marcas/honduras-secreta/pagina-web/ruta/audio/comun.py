"""Utilidades comunes del audio de Ruta Catracha (ffmpeg + numpy)."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
PAG = AQUI.parent.parent
SND = PAG / "borrador/snd/ruta"
EL = PAG.parents[2] / "el.py"
TMP = Path(os.environ.get("RUTA_TMP", "/tmp/claude-0/-home-user-Nicole-projects/dd5b2fc2-184e-5514-b789-f8432119b327/scratchpad/ruta_audio"))
SR = 44100

def el(*a, intentos=5):
    import time
    for i in range(intentos):
        r = subprocess.run([sys.executable, str(EL), *map(str, a)], capture_output=True, text=True)
        if r.returncode == 0: return
        time.sleep(4 * (i + 1))
    raise RuntimeError((r.stderr or r.stdout)[-600:])

def leer(p, ch=1):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(b, np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x

def escribir(x, p, kbps):
    ch = 1 if x.ndim == 1 else x.shape[1]
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-i", "-", "-map_metadata", "-1",
                    "-c:a", "libmp3lame", "-b:a", f"{kbps}k", str(p)], input=x.astype(np.float32).tobytes(), check=True)

def lufs(x):
    """Sonoridad integrada; los clips cortos se repiten para que la medida sea válida."""
    ch = 1 if x.ndim == 1 else x.shape[1]
    n = max(1, int(np.ceil(4 * SR / len(x))))
    y = np.concatenate([x] * n)
    e = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    v = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", e)[-1]
    return float(v)

def recorta(x, umbral=-45, antes=.02, despues=.08, umbral_fin=None):
    m = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    w = int(.01 * SR); n = len(m) // w
    r = np.sqrt((m[:n * w].reshape(n, w) ** 2).mean(1))
    ok = np.where(r > r.max() * 10 ** (umbral / 20))[0]
    ok2 = ok if umbral_fin is None else np.where(r > r.max() * 10 ** (umbral_fin / 20))[0]
    a = max(0, int(ok[0] * w - antes * SR)); b = min(len(x), int((ok2[-1] + 1) * w + despues * SR))
    return x[a:b].copy()

def fundido(x, ini=.004, fin=.03):
    x = x.copy(); a, b = int(ini * SR), int(fin * SR)
    ra, rb = np.linspace(0, 1, a), np.linspace(1, 0, b) ** 1.5
    if x.ndim > 1: ra, rb = ra[:, None], rb[:, None]
    x[:a] *= ra; x[-b:] *= rb
    return x

def limita(x, techo=.80):
    """Limitador con anticipación (5 ms) y recuperación de 60 ms; sin recorte duro."""
    m = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    if m.max() <= techo: return x
    g = np.minimum(1, techo / np.maximum(m, 1e-9)); la = int(.005 * SR)
    h = 32; n = int(np.ceil(len(g) / h)); gb = np.array([g[i * h:(i + 1) * h].min() for i in range(n)])
    k = la // h + 1; gb = np.array([gb[max(0, i - 1):i + k + 1].min() for i in range(n)])
    rel = np.exp(-h / (.06 * SR)); s = 1.0
    for i in range(n):
        s = min(gb[i], 1 - (1 - s) * rel); gb[i] = s
    g2 = np.interp(np.arange(len(g)), np.arange(n) * h + h / 2, gb)
    y = x * (g2 if x.ndim == 1 else g2[:, None])
    return np.clip(y, -techo, techo)

def nivela(x, objetivo, techo=.80):
    for _ in range(4):
        d = objetivo - lufs(x)
        if abs(d) < .3: break
        x = limita(x * 10 ** (d / 20), techo)
    return limita(x, techo)

def dur(p): return round(len(leer(p)) / SR, 2)

MARGEN = .1  # s de música repetida antes y después del bucle: el empalme no depende del relleno del mp3
def con_margen(x):
    k = int(MARGEN * SR); return np.concatenate([x[-k:], x, x[:k]])
