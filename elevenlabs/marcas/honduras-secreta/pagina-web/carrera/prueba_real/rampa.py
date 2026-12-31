"""obj_rampa.glb: tablones sobre patas, luz horneada. Origen en el centro del borde bajo; sube hacia -Z (Blender +Y). python rampa.py madera.webp salida.glb"""
import bpy, sys, math, random
from mathutils import Vector
MA, SA = sys.argv[-2:]; L, A, W = 8., 2., 4.; random.seed(5); alt = lambda y: A*max(y/L, 0)**1.3
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
img = bpy.data.images.load(MA); m = bpy.data.materials.new('rampa'); m.use_nodes = True; n = m.node_tree.nodes; k = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .62
t = n.new('ShaderNodeTexImage'); t.image = img; uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'foto'; k.new(uv.outputs[0], t.inputs[0]); at = n.new('ShaderNodeVertexColor'); at.layer_name = 'tono'; mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; k.new(t.outputs[0], mx.inputs[6]); k.new(at.outputs[0], mx.inputs[7]); k.new(mx.outputs[2], b.inputs['Base Color'])
V, Fa, U, C = [], [], [], []
def viga(p, q, w, h, tono, seg=1, curva=None, arr=Vector((0, 0, 1))):
    """barra de p a q (centros), ancho w y alto h; con curva, sigue la pendiente"""
    p, q = Vector(p), Vector(q); t0, t1 = random.choice(((112, 266), (274, 427), (2, 104))); fl = random.random() < .5; largo = min(1, (q-p).length/7.5); u0_ = random.uniform(0, 1-largo); d = (q-p).length; ej = (q-p).normalized(); x = ej.cross(arr).normalized() if abs(ej.dot(arr)) < .95 else Vector((1, 0, 0)); z = x.cross(ej); base = len(V); R = []
    for i in range(seg+1):
        c = p.lerp(q, i/seg); 
        if curva: c.z = curva(c.y)
        R.append([c+x*sx*w/2+z*sz*h/2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    def cara(P, uvs, f): i = len(V); V.extend(P); Fa.append(tuple(range(i, i+4))); U.extend(uvs); C.extend([[c*f for c in tono]]*4)
    for i in range(seg):
        for j in range(4):
            a, c = R[i], R[i+1]; j2 = (j+1) % 4; k_ = 1 if j % 2 == 0 else min(1, h/w*1.2); v0, v1 = 1-t0/512, 1-(t0+(t1-t0)*k_)/512; s0, s1 = (u0_+largo*e/seg for e in (i, i+1)); s0, s1 = (1-s0, 1-s1) if fl else (s0, s1); cara([a[j], a[j2], c[j2], c[j]], [(s0, v0), (s0, v1), (s1, v1), (s1, v0)], 1 if j % 2 == 0 else .8)
    for r, f in ((R[0], (0, 3, 2, 1)), (R[-1], (0, 1, 2, 3))): cara([r[j] for j in f], [(.5+.08*a, 1-(t0+(t1-t0)*b_)/512) for a, b_ in ((0, 0), (0, 1), (1, 1), (1, 0))], .72)
ns = 5; an = W/ns
for i in range(ns):
    x = (i-(ns-1)/2)*an; g = random.uniform(.86, 1.08); v = random.uniform(-.0, .10); viga((x, -.05 if i % 2 else .03, 0), (x+random.uniform(-.02, .02), L+v, 0), an-.055, .12, (g, g*.98, g*.94), 16, lambda y, e=random.uniform(-.012, .012): alt(y)-.06+e)
os_ = (.62, .55, .46)
for s in (-1, 1):
    x = s*(W/2-.28); viga((x, .9, 0), (x, L-.1, 0), .16, .20, os_, 8, lambda y: alt(y)-.23)
    for y in (3.4, 5.6, 7.75): viga((x+s*alt(y)*.42, y, -.02), (x, y, alt(y)-.14), .24, .24, (.80, .71, .60), arr=Vector((0, 1, 0)))      # patas abiertas: se ven desde atrás y arriba
    viga((s*(W/2-.06), .05, 0), (s*(W/2-.06), L+.05, 0), .13, .20, (.78, .16, .10), 16, lambda y: alt(y)+.07)                             # guarda pintada
    for i in range(7): y = .7+i*1.12; viga((s*(W/2-.06), y, 0), (s*(W/2-.06), y+.5, 0), .142, .212, (1.5, 1.45, 1.3), 2, lambda y: alt(y)+.07)
    viga((x+s*.45, 3.5, .22), (x+s*.45, 7.7, alt(7.7)-.45), .07, .17, os_)
for y, z in ((7.75, alt(7.75)-.32), (5.6, alt(5.6)-.30), (3.4, alt(3.4)-.28), (7.75, .42)): viga((-W/2+.02, y+.13, z), (W/2-.02, y+.13, z), .08, .18, os_)
viga((-W/2+.3, 7.9, .5), (W/2-.3, 7.9, alt(7.75)-.42), .07, .15, os_)
me = bpy.data.meshes.new('rampa'); me.from_pydata(V, [], Fa); u = me.uv_layers.new(name='foto'); 
for i, c in enumerate(U): u.data[i].uv = c
ca = me.color_attributes.new('tono', 'FLOAT_COLOR', 'CORNER')
for i, c in enumerate(C): ca.data[i].color = (*c, 1)
me.materials.append(m); o = bpy.data.objects.new('rampa', me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
me.uv_layers.new(name='horno'); me.uv_layers.active = me.uv_layers['horno']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.03)); pi = bpy.context.object; mp = bpy.data.materials.new('p'); mp.use_nodes = True; mp.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .095, .088, 1); pi.data.materials.append(mp)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.93, .95, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
su = bpy.data.lights.new('sol', 'SUN'); su.energy = 1.5; su.angle = .12; su.color = (1, .92, .80); so = bpy.data.objects.new('sol', su); so.rotation_euler = Vector((34, -62, -78)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
im = bpy.data.images.new('luz', 1024, 1024); nt = n.new('ShaderNodeTexImage'); nt.image = im; n.active = nt; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='COMBINED', margin=6)
im.filepath_raw = SA.replace('.glb', '.png'); im.file_format = 'PNG'; im.save()
for x in list(n): n.remove(x) if x.type not in ('OUTPUT_MATERIAL',) else 0
e = n.new('ShaderNodeEmission'); t = n.new('ShaderNodeTexImage'); t.image = im; k.new(t.outputs[0], e.inputs[0]); bg = n.new('ShaderNodeBsdfPrincipled'); k.new(t.outputs[0], bg.inputs['Base Color']); bg.inputs['Roughness'].default_value = 1; k.new(bg.outputs[0], n['Material Output'].inputs[0]); n.remove(e)
me.uv_layers.remove(me.uv_layers['foto']); me.color_attributes.remove(me.color_attributes['tono']); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
bpy.ops.export_scene.gltf(filepath=SA, use_selection=True, export_format='GLB', export_image_format='WEBP', export_image_quality=88, export_animations=False)
print('tri', sum(len(p.vertices)-2 for p in me.polygons))
if len(sys.argv) > 3 and '--ver' in sys.argv:
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(60); co = bpy.data.objects.new('c', cam); co.location = (5.2, -5, 2.3); co.rotation_euler = (math.radians(81), 0, math.radians(26)); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = sc.render.resolution_y = 640; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = SA.replace('.glb', '_ver.png'); bpy.ops.render.render(write_still=True)
