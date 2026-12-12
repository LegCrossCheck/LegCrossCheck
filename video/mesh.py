from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location
import numpy as np, glob


def explore(s, k):
    e = TopExp_Explorer(s, k)
    while e.More():
        yield e.Current()
        e.Next()


def mesh(s):
    BRepMesh_IncrementalMesh(s, 0.04, False, 0.16, True)
    parts = []
    for face in explore(s, TopAbs_FACE):
        loc = TopLoc_Location()
        f = BRep_Tool.Triangulation_s(TopoDS.Face(face), loc)
        if not f:
            continue
        m = loc.Transformation()
        v = np.array([f.Node(i + 1).Transformed(m).Coord() for i in range(f.NbNodes())])
        idx = np.array([f.Triangle(i + 1).Get() for i in range(f.NbTriangles())]) - 1
        if len(idx):
            parts.append(
                v[idx[:, ::-1] if face.Orientation() == TopAbs_REVERSED else idx]
            )
    return np.concatenate(parts).astype("f")


out = {}
for name, pat in zip(
    "ABFPIRL",
    [
        "enclosure/CaseA",
        "enclosure/Case B",
        "cad_parts/5323",
        "cad_parts/2884",
        "cad_parts/4517",
        "cad_parts/5939",
        "cad_parts/1578",
    ],
):
    r = STEPControl_Reader()
    r.ReadFile(glob.glob("hardware/" + pat + "*.step")[0])
    r.TransferRoots()
    for i, s in enumerate(explore(r.OneShape(), TopAbs_SOLID)):
        a = mesh(s)
        out[name + str(i)] = a
        lo = a.min((0, 1))
        hi = a.max((0, 1))
        print(
            name + str(i),
            len(a),
            ((hi + lo) / 2).round(2),
            (hi - lo).round(2),
            flush=True,
        )
np.savez_compressed("video/parts.npz", **out)
