"""Taller de la carrera: piezas en numpy (Y arriba, frente -Z, metros), materiales con desgaste y horneado en Cycles a un solo atlas.
El biselado de los cantos, la mugre en las esquinas, el polvo de abajo y la pintura gastada se hornean; la malla queda liviana."""
import sys, os, math, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D+'/../../ruta/m3d')
import kit; from kit import V, nrm, rx, ry, rz, cr, Mesh, grid, tube, lathe, glb, pi
from PIL import Image
import bpy, bmesh
from mathutils import Vector
a2b = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1); b2a = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
lin = lambda c: tuple(((x/255 if x > 1 else x)+.055)**2.4/1.055**2.4 if (x/255 if x > 1 else x) > .04045 else (x/255 if x > 1 else x)/12.92 for x in c)

# ---------- piezas: devuelven (v, f). Los sólidos se cierran y la normal se arregla sola ----------
def caja(c, s, R=np.eye(3), b=.015):
    """caja con cantos achaflanados"""
    h = np.asarray(s, float)/2; b = min(b, h.min()*.6); P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): q = V(sx, sy, sz)*h; P += [q-V(0, sy*b, sz*b), q-V(sx*b, 0, sz*b), q-V(sx*b, sy*b, 0)]
    return casco(np.array(P)@R.T+np.asarray(c, float))
def casco(P):
    from scipy.spatial import ConvexHull
    h = ConvexHull(P, qhull_options='QJ Pp'); u, i = np.unique(h.simplices, return_inverse=True); f = i.reshape(-1, 3); v = P[u]; T_ = v[f]; m = np.einsum('ij,ij->i', np.cross(T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0]), T_.mean(1)-v.mean(0)) < 0; f[m] = f[m][:, ::-1]; return v, f
def suaviza(P, n):
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return cr(t, P, np.linspace(0, t[-1], n)) if len(P) > 2 else P
def uvm(P):
    """uv en metros de una rejilla (m,k,3): largo medio de cada fila y columna"""
    P = np.asarray(P, float); m, k = P.shape[:2]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; return np.stack(np.meshgrid(u, v), -1).reshape(-1, 2)
def tubo(P, r, k=8, n=0):
    P = suaviza(P, n) if n else np.asarray(P, float)
    if np.ndim(r) and len(r) != len(P): q = np.asarray(r, float); q = np.stack([np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(q)), c) for c in q.reshape(len(q), -1).T], 1); r = [float(x[0]) if q.shape[1] == 1 else tuple(x) for x in q]
    v, _, f = tube(P, r if np.ndim(r) else [r]*len(P), k); return v, f, uvm(v.reshape(-1, k+1, 3))[f]
def torno(prof, c=(0, 0, 0), eje=(0, 1, 0), k=20):
    """perfil [(r, altura)] alrededor del eje"""
    e = nrm(V(*eje)); a = nrm(np.cross(e, (0, 0, 1) if abs(e[2]) < .9 else (1, 0, 0))); b = np.cross(e, a); th = np.linspace(0, 2*pi, k+1)
    v, _, f = grid([[V(*c)+e*y+r*(a*np.cos(t)+b*np.sin(t)) for t in th] for r, y in prof]); n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); fr = (n@e).sum(); rad = v[f].mean(1)-V(*c); rad = rad-np.outer(rad@e, e)
    if (fr if abs(fr) > .15*np.linalg.norm(n, axis=1).sum() else np.einsum('ij,ij->', n, rad)) < 0: f = f[:, ::-1]      # abierto: mira hacia el eje que se pidió
    return v, f, uvm(v.reshape(-1, k+1, 3))[f]
def rejilla(P): v, _, f = grid(np.asarray(P, float)); return v, f, uvm(P)[f]
def concha(P, g):
    """lámina con grosor a partir de una rejilla de puntos"""
    P = np.asarray(P, float); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = nrm(np.cross(du, dv)); Q = P-N*g; v1, f1, u1 = rejilla(P); v2, f2, u2 = rejilla(Q); m, k = P.shape[:2]
    bd = [i for i in range(k)]+[i*k+k-1 for i in range(1, m)]+[(m-1)*k+i for i in range(k-2, -1, -1)]+[i*k for i in range(m-2, 0, -1)]; n = len(v1); f = list(f1)+[t[::-1]+n for t in f2]; tam = u1.reshape(-1, 2).max(0); uu = list(u1)+list(u2[:, ::-1]*.6+[tam[0]*1.05, 0]); x = 0.; y = -.05
    for i in range(len(bd)): a, b = bd[i], bd[(i+1) % len(bd)]; f += [(b, a, a+n), (b, a+n, b+n)]; d = np.linalg.norm(v1[a]-v1[b]); uu += [np.array([(x+d, y), (x, y), (x, y-g)]), np.array([(x+d, y), (x, y-g), (x+d, y-g)])]; x, y = (0., y-g*1.6) if x > .9 else (x+d, y)
    return np.concatenate([v1, v2]), np.array(f), np.array(uu)
def placa(pts, g, O=(0, 0, 0), U=(1, 0, 0), W=(0, 1, 0), b=0.):
    """silueta 2D (puntos en sentido cualquiera) con grosor g centrado, en el plano U,W; b: chaflán"""
    from mathutils.geometry import tessellate_polygon
    p = np.asarray(pts, float); U, W = nrm(V(*U)), nrm(V(*W)); N = np.cross(U, W); n = len(p); T = np.array(tessellate_polygon([[Vector((x, y, 0)) for x, y in p]]))
    c = p.mean(0); q = p.copy()
    if b:
        a = np.roll(p, 1, 0); d = np.roll(p, -1, 0); t1 = nrm(p-a); t2 = nrm(d-p); area = np.sum(p[:, 0]*d[:, 1]-d[:, 0]*p[:, 1]); s = np.sign(area); n1 = np.stack([-t1[:, 1], t1[:, 0]], 1)*s; n2 = np.stack([-t2[:, 1], t2[:, 0]], 1)*s; bi = nrm(n1+n2); q = p+bi*(b/np.maximum((bi*n1).sum(1), .4))[:, None]
    lay = [(q, -g/2), (p, -g/2+b), (p, g/2-b), (q, g/2)] if b else [(p, -g/2), (p, g/2)]
    v = np.concatenate([V(*O)+x[:, :1]*U+x[:, 1:]*W+N*h for x, h in lay]); f = [tuple(t[::-1]) for t in T]+[tuple(t+(len(lay)-1)*n) for t in T]
    for l in range(len(lay)-1):
        for i in range(n): j = (i+1) % n; f += [(l*n+i, l*n+j, (l+1)*n+j), (l*n+i, (l+1)*n+j, (l+1)*n+i)]
    return v, np.array(f)
def anillos(R):
    """sólido por anillos cerrados (m, k, 3) con tapas"""
    R = np.asarray(R, float); m, k = R.shape[:2]; v = np.concatenate([R.reshape(-1, 3), R[0].mean(0)[None], R[-1].mean(0)[None]]); f = []
    for i in range(m-1):
        for j in range(k): a, b = i*k+j, i*k+(j+1) % k; f += [(a, b, b+k), (a, b+k, a+k)]
    for j in range(k): f += [(m*k, (j+1) % k, j), (m*k+1, (m-1)*k+j, (m-1)*k+(j+1) % k)]
    return v, np.array(f)
def rect(w, h, r, k=4):
    """rectángulo redondeado en 2D (4k+4 puntos)"""
    r = min(r, w/2-1e-4, h/2-1e-4); return np.array([(sx*(w/2-r)+r*np.cos(a), sy*(h/2-r)+r*np.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(a0+np.linspace(0, 90, k+1))])
def cojin(c, s, R=np.eye(3), n=6, e=4.5):
    """cojín abombado (superelipsoide)"""
    P = []
    for i in range(n+1):
        a = pi*(i/n-.5)
        for t in np.linspace(0, 2*pi, 2*n, endpoint=False): d = V(np.cos(a)*np.cos(t), np.sin(a), np.cos(a)*np.sin(t)); P.append(d/np.linalg.norm(d, e))
    v, f = anillos(np.array(P).reshape(n+1, 2*n, 3)); return v*np.asarray(s, float)/2@R.T+np.asarray(c, float), f

# ---------- materiales ----------
class Nodos:
    def __init__(s, n): s.m = bpy.data.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.L = s.t.links
    def n(s, ty, ins=None, **kw):
        x = s.t.nodes.new(ty)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in (ins or {}).items(): s.pon(x.inputs[k], v)
        return x
    def pon(s, i, v):
        if hasattr(v, 'links') or isinstance(v, bpy.types.NodeSocket): s.L.new(v, i)
        else: i.default_value = v
    def ma(s, op, a, b=0., c=0., clamp=False): return s.n('ShaderNodeMath', {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]
    def rampa(s, x, a, b): return s.n('ShaderNodeMapRange', {'Value': x, 'From Min': a, 'From Max': b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mez(s, f, a, b, tipo='MIX'): x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=tipo); s.pon(x.inputs[0], f); s.pon(x.inputs[6], a); s.pon(x.inputs[7], b); return x.outputs[2]
    def ruido(s, esc, det=5., co=None, dist=0.): return s.n('ShaderNodeTexNoise', {'Scale': esc, 'Detail': det, 'Distortion': dist, **({'Vector': co} if co else {})}).outputs[0]
MATS = {}
def mat(nom, base=(200, 200, 200), rug=.5, met=0., var=.10, mugre=.6, polvo=.35, gasto=0., cgasto=(120, 116, 110), relieve=.0, fino=60., img=None, tinte=None, bisel=.012, alto=.75, raya=0., emite=0., oc=.6, cpolvo=(118, 88, 60), extra=None):
    """gasto: pintura saltada en los cantos; polvo: tierra abajo y encima; mugre: oscuro en rincones; relieve: grano fino; extra(N, co)->(color, altura) para dibujos propios"""
    N = Nodos(nom); co = N.n('ShaderNodeTexCoord').outputs['Object']; geo = N.n('ShaderNodeNewGeometry'); c4 = lambda c: (*lin(c), 1)
    n1 = N.ruido(2.3, 6, co); n2 = N.ruido(13., 6, co); n3 = N.ruido(fino, 3, co); hx = None
    if img:
        im = bpy.data.images.load(img, check_existing=True); tx = N.n('ShaderNodeTexImage', {'Vector': N.n('ShaderNodeUVMap', uv_map='viejo').outputs[0]}, image=im); col = tx.outputs[0]; hx = N.n('ShaderNodeRGBToBW', {0: col}).outputs[0]
        if tinte: col = N.mez(1., col, c4(tinte), 'MULTIPLY')
    elif extra: col, hx = extra(N, co)
    else: col = c4(base)
    k = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', N.ma('ADD', n1, N.ma('MULTIPLY', n2, .5)), .75), 2*var, 1.); cc = N.n('ShaderNodeCombineColor', {0: k, 1: k, 2: k}).outputs[0]; col = N.mez(1., col, cc, 'MULTIPLY'); r = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', n2, .5), .25, rug); mt = met
    bi = N.n('ShaderNodeBevel', {'Radius': bisel}, samples=8)
    if raya:
        mp = N.n('ShaderNodeMapping', {'Vector': co, 'Scale': (3., 3., 90.)}).outputs[0]; ry_ = N.rampa(N.ruido(4., 4, mp), .66, .72); col = N.mez(N.ma('MULTIPLY', ry_, raya), col, c4(cgasto)); r = N.ma('ADD', r, N.ma('MULTIPLY', ry_, .12))
    if gasto:
        b2 = N.n('ShaderNodeBevel', {'Radius': max(bisel*1.7, .016)}, samples=8).outputs[0]; dt = N.n('ShaderNodeVectorMath', {0: b2, 1: geo.outputs['True Normal']}, operation='DOT_PRODUCT').outputs[1]; e = N.rampa(N.ma('SUBTRACT', 1., dt), .02, .16)
        g = N.rampa(N.ma('ADD', N.ma('MULTIPLY', e, .55), N.ma('MULTIPLY', N.ma('ADD', n2, n3), .42)), 1.02-.30*gasto, 1.07-.30*gasto); col = N.mez(g, col, N.mez(N.rampa(n3, .4, .6), c4(cgasto), c4(tuple(x*.55 for x in cgasto)))); r = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', .6, r), g, r)
    ao = N.n('ShaderNodeAmbientOcclusion', {'Distance': .16}, samples=12).outputs['AO']; inv = N.ma('SUBTRACT', 1., ao)
    gm = N.ma('MULTIPLY', N.rampa(N.ma('ADD', inv, N.ma('MULTIPLY', N.ma('SUBTRACT', n2, .5), .7)), .30, .85), mugre, clamp=True); col = N.mez(gm, col, c4((38, 29, 22))); r = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', .85, r), gm, r)
    if polvo:
        P = N.n('ShaderNodeSeparateXYZ', {0: geo.outputs['Position']}).outputs; ab = N.rampa(P[2], alto, .05); nz = N.n('ShaderNodeSeparateXYZ', {0: geo.outputs['Normal']}).outputs[2]; en = N.ma('MULTIPLY', N.rampa(nz, .55, 1.), .35)
        q = N.ma('MULTIPLY', N.rampa(N.ma('ADD', N.ma('MAXIMUM', ab, en), N.ma('MULTIPLY', N.ma('SUBTRACT', N.ma('ADD', n2, n1), 1.), .9)), .15, 1.05), polvo, clamp=True); col = N.mez(q, col, c4(cpolvo)); r = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', .92, r), q, r)
        if met: mt = N.ma('MULTIPLY', met, N.ma('SUBTRACT', 1., N.ma('MAXIMUM', q, gm)))
    a2 = N.n('ShaderNodeAmbientOcclusion', {'Distance': .45}, samples=16).outputs['AO']; aa = N.ma('MULTIPLY', N.ma('POWER', a2, .8), N.ma('POWER', ao, .5)); s = N.ma('MULTIPLY_ADD', N.ma('SUBTRACT', aa, 1.), oc, 1.); cs = N.n('ShaderNodeCombineColor', {0: s, 1: N.ma('MULTIPLY', s, N.ma('MULTIPLY_ADD', s, .04, .96)), 2: N.ma('MULTIPLY', s, N.ma('MULTIPLY_ADD', s, .08, .92))}).outputs[0]
    col = N.mez(1., col, cs, 'MULTIPLY'); h = N.ma('MULTIPLY', n3, relieve)
    if hx is not None: h = N.ma('ADD', h, N.ma('MULTIPLY', hx, max(relieve, .3)))
    bu = N.n('ShaderNodeBump', {'Height': h, 'Strength': 1., 'Distance': .012, 'Normal': bi.outputs[0]}).outputs[0]
    orm = N.n('ShaderNodeCombineColor', {0: aa, 1: N.ma('MAXIMUM', N.ma('MINIMUM', r, 1.), .06), 2: mt}).outputs[0]
    N.color, N.orm, N.normal = col, orm, bu; N.em = N.n('ShaderNodeEmission'); N.pr = N.n('ShaderNodeBsdfPrincipled'); N.L.new(bu, N.pr.inputs['Normal']); N.out = N.n('ShaderNodeOutputMaterial'); N.tex = N.n('ShaderNodeTexImage'); MATS[nom] = N; return nom

# ---------- modelo ----------
class Modelo:
    """junta piezas por nodo y material; hornea; reparte otra vez por nodo"""
    def __init__(s): s.p = []; s.piv = {}; s.pad = {}; s.lib = {}
    def nodo(s, n, piv=(0, 0, 0), padre=None):
        s.piv[n] = V(*piv)
        if padre: s.pad[n] = padre
    def add(s, nodo, vf, mat, uv=None, peso=1., duro=38, caja_uv=1., cierra=True, hacia=None):
        """uv: por vértice (para imágenes); si falta, proyección de caja con caja_uv repeticiones por metro. peso: cuánta textura recibe"""
        v, f = np.asarray(vf[0], float), np.asarray(vf[1], int); par = np.asarray(vf[2]) if len(vf) > 2 else None
        if hacia is not None and (np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]])@V(*hacia)).sum() < 0: f = f[:, ::-1]; par = par[:, ::-1] if par is not None else None
        s.p.append(dict(n=nodo, v=v, f=f, m=mat, uv=uv, k=peso, d=duro, c=caja_uv, z=cierra, u=par)); return s
    def espejo(s, nodo, vf, mat, **k):
        s.add(nodo, vf, mat, **k); v, f = vf[:2]; uv = k.pop('uv', None); s.add(nodo, (v*V(-1, 1, 1), np.asarray(f)[:, ::-1])+((vf[2][:, ::-1],) if len(vf) > 2 else ()), mat, uv=uv, **k)
    def arma(s):
        bm = bmesh.new(); names = sorted({p['m'] for p in s.p}); s.nod = sorted({p['n'] for p in s.p}); lu = bm.loops.layers.uv.new('viejo'); l1 = bm.loops.layers.uv.new('UVMap'); lg = bm.faces.layers.int.new('par'); lp = bm.faces.layers.int.new('nodo'); lk = bm.faces.layers.float.new('peso'); 
        for p in s.p:
            vs = [bm.verts.new(x) for x in a2b(p['v'])]; fs = []; ix = []
            iu = []
            for it, t in enumerate(p['f']):
                try: F = bm.faces.new([vs[i] for i in t])
                except ValueError: continue
                fs.append(F); ix.append(t); iu.append(it); F.material_index = names.index(p['m']); F[lp] = s.nod.index(p['n']); F[lk] = p['k']; F.smooth = True
            bm.normal_update()
            for F, t, it in zip(fs, ix, iu):
                if p['u'] is not None:
                    F[lg] = 1
                    for l, q in zip(F.loops, p['u'][it]): l[l1].uv = q
                nn = np.abs(b2a(np.array(F.normal))); ax = int(nn.argmax()); o = [i for i in range(3) if i != ax]
                for l, i in zip(F.loops, t): l[lu].uv = p['uv'][i] if p['uv'] is not None else (p['v'][i][o[0] if ax != 0 else 2]*p['c'], p['v'][i][o[1] if ax != 0 else 1]*p['c'])
            r = bmesh.ops.remove_doubles(bm, verts=vs, dist=1e-5); fs = [F for F in fs if F.is_valid]
            if p['z']: bmesh.ops.recalc_face_normals(bm, faces=fs)
            for F in fs:
                for e in F.edges:
                    if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(p['d']): e.smooth = False
        me = bpy.data.meshes.new('todo'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('todo', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        for n in names: me.materials.append(MATS[n].m)
        s.ob = ob; s.names = names; return ob
    def uv(s, margen=.004, ang=62):
        ob = s.ob; ob.data.uv_layers.active = ob.data.uv_layers['UVMap']; ob.data.uv_layers['UVMap'].active_render = True; n_ = len(ob.data.polygons); g_ = np.empty(n_, np.int32); ob.data.attributes['par'].data.foreach_get('value', g_); g_ = np.array(g_)
        bpy.context.tool_settings.mesh_select_mode = (False, False, True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); ob.data.polygons.foreach_set('select', g_ == 0); bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=0., correct_aspect=False, scale_to_bounds=False); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT'); me = ob.data; bm = bmesh.new(); bm.from_mesh(me); L = bm.loops.layers.uv['UVMap']; k = bm.faces.layers.float['peso']; vis = set()
        for f0 in bm.faces:                                        # islas: tamaño según el peso
            if f0 in vis: continue
            isl = []; pila = [f0]; vis.add(f0)
            while pila:
                f = pila.pop(); isl.append(f)
                for l in f.loops:
                    for g in l.edge.link_faces:
                        if g in vis: continue
                        a = {l2.vert: l2[L].uv for l2 in f.loops}; b = {l2.vert: l2[L].uv for l2 in g.loops}
                        if all((a[x]-b[x]).length < 1e-5 for x in l.edge.verts): vis.add(g); pila.append(g)
            w = max(f[k] for f in isl)
            for f in isl:
                for l in f.loops: l[L].uv *= w
        bm.to_mesh(me); bm.free(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margen, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
        u = np.empty(len(me.loops)*2); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2); print('uv', u.min(0).round(3), u.max(0).round(3))
    def hornea(s, W, H, muestras=16):
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = False; sc.render.bake.margin = 8; sc.render.bake.use_clear = True; s.ob.data.uv_layers.active = s.ob.data.uv_layers['UVMap']; R = {}
        for ch in ('color', 'orm', 'normal'):
            im = bpy.data.images.new('h_'+ch, W, H, float_buffer=False); im.colorspace_settings.name = 'sRGB' if ch == 'color' else 'Non-Color'
            for n in s.names:
                N = MATS[n]; N.tex.image = im; N.t.nodes.active = N.tex; N.tex.select = True
                for l in list(N.out.inputs[0].links): N.L.remove(l)
                if ch == 'normal': N.L.new(N.pr.outputs[0], N.out.inputs[0])
                else: N.pon(N.em.inputs[0], getattr(N, ch)); N.L.new(N.em.outputs[0], N.out.inputs[0])
            sc.cycles.samples = muestras if ch != 'normal' else max(8, muestras//2); bpy.ops.object.bake(type='NORMAL' if ch == 'normal' else 'EMIT'); a = np.empty(W*H*4, np.float32); im.pixels.foreach_get(a); R[ch] = (np.clip(a.reshape(H, W, 4)[::-1, :, :3], 0, 1)*255+.5).astype(np.uint8); bpy.data.images.remove(im)
        s.tex = R; return R
    def saca(s, ob=None, uvf=lambda u: u):
        """malla final por nodo, con normales por esquina y uv (v hacia abajo, como glTF)"""
        me = (ob or s.ob).data; me.calc_loop_triangles(); nt = len(me.loop_triangles); lt = np.empty(nt*3, int); me.loop_triangles.foreach_get('loops', lt); pi_ = np.empty(nt, int); me.loop_triangles.foreach_get('polygon_index', pi_); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); cn = np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); u = np.empty(len(me.loops)*2); me.uv_layers['UVMap'].data.foreach_get('uv', u); u = u.reshape(-1, 2); nd = np.empty(len(me.polygons), int); me.attributes['nodo'].data.foreach_get('value', nd); out = {}
        for i, n in enumerate(s.nod):
            l = lt.reshape(-1, 3)[nd[pi_] == i].ravel()
            if not len(l): continue
            X = np.concatenate([b2a(co[vi[l]]).round(5), b2a(cn[l]).round(3), u[l].round(6)], 1); q, iv = np.unique(X, axis=0, return_inverse=True); M = Mesh(); uu = uvf(np.stack([q[:, 6], 1-q[:, 7]], 1)); M.add(q[:, :3], uu, iv.reshape(-1, 3), n, n=nrm(q[:, 3:6])); out[n] = M
        return out
    def reduce(s, razon):
        """copia liviana; razon: número o {nodo: razón}"""
        obs = []
        o = s.ob.copy(); o.data = s.ob.data.copy(); bpy.context.scene.collection.objects.link(o); total = {}
        for i, n in enumerate(s.nod):
            r = razon.get(n, razon.get('*', .3)) if isinstance(razon, dict) else razon; q = s.ob.copy(); q.data = s.ob.data.copy(); bpy.context.scene.collection.objects.link(q); bm = bmesh.new(); bm.from_mesh(q.data); lp = bm.faces.layers.int['nodo']; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[lp] != i], context='FACES'); bm.to_mesh(q.data); bm.free(); md = q.modifiers.new('d', 'DECIMATE'); md.ratio = r; md.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); ev = q.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); q.modifiers.clear(); q.data = me; total.update({n: s.saca(q)[n]})
            bpy.data.objects.remove(q)
        bpy.data.objects.remove(o); return total
def limpia(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
def img(a, q=86, lado=None):
    r = a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); r = r.resize(lado, Image.LANCZOS) if lado else r; r.q = q; return r
def material(n='carrera', esc=1., doble=False, i=(0, 1, 2)):
    return {'name': n, 'doubleSided': doble, 'pbrMetallicRoughness': {'baseColorTexture': {'index': i[0]}, 'metallicRoughnessTexture': {'index': i[2]}, 'metallicFactor': 1, 'roughnessFactor': 1}, 'occlusionTexture': {'index': i[2], 'strength': .8}, 'normalTexture': {'index': i[1], 'scale': esc}}
