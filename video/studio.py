"""Offscreen product photography. World units are mm, Z is up."""

import moderngl as gl, numpy as np, trimesh as tm
from math import sin, cos, radians
from PIL import Image

W, H = 1920, 1080
ctx = gl.create_standalone_context()
ms = ctx.framebuffer(
    ctx.renderbuffer((W, H), 4, samples=4, dtype="f2"),
    ctx.depth_renderbuffer((W, H), samples=4),
)
tex = ctx.texture((W, H), 4, dtype="f2")
flat = ctx.framebuffer(tex)
out = ctx.simple_framebuffer((W, H))
prog = ctx.program(
    vertex_shader="""#version 330
in vec3 pos, normal, color;
uniform mat4 model;
uniform vec3 shift;
out vec3 n, v, albedo;
void main(){
 v=(model*vec4(pos,1)).xyz;
 n=mat3(model)*normal;
 albedo=color;
 float z=1.-v.z/2.45;
 gl_Position=vec4(v.x*1.125+shift.x*z,-v.y*2.+shift.y*z,-v.z*.55,z);
}""",
    fragment_shader="""#version 330
in vec3 n,v,albedo;
uniform vec3 tint;
uniform float strength,sweep;
out vec4 frag;
void main(){
 vec3 N=normalize(n), V=normalize(vec3(0,0,2.45)-v);
 if(dot(N,V)<0.)N=-N;
 vec3 R=reflect(-V,N);
 float rim=pow(1.-max(0.,dot(V,N)),3.);
 float key=max(0.,dot(N,normalize(vec3(-.52,.86,.45))));
 float fill=max(0.,dot(N,normalize(vec3(.7,-.1,.5))));
 vec3 base=albedo*(.47+.72*key+.38*fill);
 float strip=pow(max(0.,dot(R,normalize(vec3(-.45,.83,.32)))),12.);
 float edge=pow(max(0.,dot(N,normalize(vec3(.6,.64,-.55)))),4.);
 vec3 light=vec3(.76,.86,1.)*(.19*strip+.11*key*key+.38*rim)+vec3(.32,.77,.86)*edge*.6;
 light+=vec3(.15,.32,.58)*pow(max(0.,-N.x),6.);
 float softbox=exp(-pow(abs(R.x-.36*R.y-sweep)*4.,2.))*max(R.z+.5,0.);
 light+=vec3(.11,.135,.16)*softbox;
 frag=vec4((base+light)*tint+albedo*strength,.52+v.z*.42);
}""",
)
post = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
""",
    fragment_shader="""#version 330
in vec2 uv;
uniform sampler2D photo;
uniform vec2 spot;
out vec4 frag;
void main(){
 vec2 p=(uv-spot)*vec2(1.55,1.);
 vec3 bg=vec3(.013,.021,.044)+vec3(.082,.128,.19)*exp(-dot(p,p)*3.)+vec3(.012,.02,.038)*(1.-uv.y);
 vec4 a=texture(photo,uv);
 float ao=0.,edge=0.;
 if(a.a>.1){
  for(int i=0;i<16;i++){
   float u=float(i)*2.4;
   vec2 delta=vec2(cos(u),sin(u))/vec2(1920,1080);
   float z=texture(photo,uv+delta*(2.+float(i)*1.35)).a-a.a;
   ao+=smoothstep(.002,.023,z)*(1.-smoothstep(.045,.22,z));
   if(i<6)edge+=step(.04,a.a-texture(photo,uv+delta*1.4).a);
  }
 }
 vec3 col=a.rgb*(1.-ao*.046)+edge*.039*vec3(.62,.84,1.);
 col=mix(bg,col,smoothstep(.0,.33,a.a));
 frag=vec4(col,1.);
}""",
)
screen = ctx.vertex_array(post, [])


def rot(i, a):
    m = np.eye(3)
    j = (i + 1) % 3
    k = (i + 2) % 3
    a = radians(a)
    m[j, j] = m[k, k] = cos(a)
    m[j, k] = -sin(a)
    m[k, j] = sin(a)
    return m


def X(a):
    return rot(0, a)


def Y(a):
    return rot(1, a)


def Z(a):
    return rot(2, a)


def rgb(s):
    return (
        np.array(list(bytes.fromhex(s.lstrip("#")))) / 255
        if isinstance(s, str)
        else np.asarray(s)
    )


def begin(az, el, span, center=(960, 540), target=(0, 0, 0), roll=0):
    global view, loc, focus, scale
    ms.use()
    ms.clear()
    ctx.enable(gl.DEPTH_TEST)
    view = Z(roll) @ X(el - 90) @ Z(-az)
    loc = np.array(center)
    focus = np.asarray(target)
    scale = span
    prog["shift"].value = (*((loc - [960, 540]) / [960, 540]), 0)
    post["spot"].value = tuple(loc / [1920, 1080])


def project(p):
    x, y, z = view @ (np.array(p) - focus) / scale
    return loc + np.array([x, -y]) * 1080 / (1 - z / 2.45)


def finish():
    ctx.copy_framebuffer(flat, ms)
    out.use()
    ctx.disable(gl.DEPTH_TEST)
    tex.use()
    screen.render(vertices=3)
    return Image.frombytes("RGB", (W, H), out.read(components=3, alignment=1))


def item(tris, c):
    a = np.asarray(tris, dtype="f")
    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-10)
    return np.concatenate(
        [a, np.broadcast_to(n[:, None, :], a.shape), np.broadcast_to(rgb(c), a.shape)],
        axis=2,
    ).astype("f")


objects = {}


def make(k, *items):
    buf = ctx.buffer(np.concatenate(items).tobytes())
    objects[k] = ctx.vertex_array(prog, [(buf, "3f 3f 3f", "pos", "normal", "color")])


def draw(k, p=(0, 0, 0), r=np.eye(3), s=1, c=(1, 1, 1), glow=0):
    m = np.eye(4)
    m[:3, :3] = view @ r * s / scale
    m[:3, 3] = view @ (np.asarray(p) - focus) / scale
    prog["model"].write(m.T.astype("f").tobytes())
    prog["tint"].value = tuple(rgb(c))
    prog["strength"].value = glow
    objects[k].render()


def solid(shape, c, p=(0, 0, 0)):
    return item(shape.triangles + p, c)


def cube(size, c, p):
    return solid(tm.creation.box(size), c, p)


def coil(r, h, c, p):
    return solid(tm.creation.cylinder(r, h, sections=72), c, p)


def ball(size, c, p):
    return solid(tm.creation.icosphere(subdivisions=3).apply_scale(size), c, p)


def wire(a, b, r, c):
    return solid(tm.creation.cylinder(r, segment=[a, b], sections=16), c)


def load():
    raw = dict(np.load("video/parts.npz"))

    def B(i):
        return (raw["B" + str(i)][:, :, [0, 2, 1]] - [26.11, 12.39, 0.3]) * [1, 1, -1]

    for k, i in [("A", 0), ("Alid", 1), ("B", 7), ("Blid", 4)]:
        a = B(i) if k[0] == "B" else raw["A" + str(i)] - [26.63, 12.39, 0.81]
        make(k, item(a, "222938" if len(k) == 1 else "313844"))
    make("led", item(B(8), "ee772c"))
    make(
        "rx",
        item(B(14) + [0, 0, 3.3], "2a716c"),
        item(B(5) + [0, 0, 3.3], "252537"),
        item(B(10) + [0, 0, 3.3], "c3bcb0"),
    )
    a = []
    for k, v in raw.items():
        if not k.startswith("I"):
            continue
        idx = int(k[1:])
        col = (
            "7256bf"
            if idx == 0
            else "2a283b"
            if np.ptp(v, axis=(0, 1)).max() > 1.8
            else "d8bf7c"
        )
        a.append(
            item((v - [12.7, 8.89, 0.78]) @ X(-90).T + [-11.58, -19.25, -5.2], col)
        )
    make("imu", *a)
    make("proto", item(B(13), "238489"))
    gold = "dbab55"
    a = []
    for k, v in raw.items():
        if not k.startswith("F"):
            continue
        i = int(k[1:])
        size = np.ptp(v, axis=(0, 1))
        col = (
            "175759"
            if i == 0
            else "b5c2c8"
            if i in (39, 40, 42, 158) or size.max() < 1.5
            else gold
            if size[2] < 0.22
            else "262834"
        )
        a.append(
            item((v - [25.4, 11.43, 0.78]) * [-1, -1, 1] + [1.23, -0.96, -1.9], col)
        )
    for j in (-1, 1):
        for x in np.arange(-22, 25, 2.54):
            a.append(
                solid(
                    tm.creation.annulus(0.47, 0.85, 0.14),
                    gold,
                    (x, -0.96 + j * 10.16, -1.05),
                )
            )
            a.append(coil(0.32, 3, gold, (x, -0.96 + j * 10.16, -4.05)))
    make("feather", *a)
    a = [item(B(1), "b3bdcb"), cube((4.4, 36.1, 4.81), "dca746", (0.2, -0.96, 8.28))]
    for y, c in [(-2, "cd3842"), (0, "222939")]:
        a += [
            wire((2, y, 8), (7, y, 8), 0.53, c),
            wire((7, y, 8), (12, y + 2, 7), 0.53, c),
        ]
    a.append(cube((4, 5, 3), "ededdf", (13, 1, 7)))
    make("battery", *a)
    make("sphere", ball(1, "ffffff", (0, 0, 0)))
    make("cube", cube((1, 1, 1), "ffffff", (0, 0, 0)))
    make("rod", coil(1, 1, "ffffff", (0, 0, 0)))


load()
