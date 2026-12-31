# coding: utf-8
"""
同じオブジェクトに同じ操作を Python 版と Dart 版で実行し、結果が同じことを確かめる。

    python cross/compare.py [最初の種] [件数]

Dart 版は Flutter に依存するため、dart/test/cross_driver.dart を flutter test で動かす。
違いが見つかると、種と、最初に違った場所を表示して終わる。
"""
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "python", "src"))

from simple_3d import (EnumSp3dDrawMode, Sp3dColor, Sp3dFace, Sp3dFragment, Sp3dMaterial, Sp3dObj, Sp3dPhysics,
                       Sp3dV3D)

# 0.1、0.3、0.5 は、255倍すると端数が .5 になる
COLORS = [0.0, 0.1, 0.25, 0.3, 0.5, 1.0]


def vec(r):
    """ベクトルを1つ作る。ゼロや、軸に沿うものも含める。"""
    if r.random() < 0.3:
        return [float(r.randrange(-1, 2)) for _ in range(3)]
    return [r.uniform(-100, 100) for _ in range(3)]


def axis(r):
    """正規化された回転軸を作る。"""
    v = Sp3dV3D(r.uniform(0.1, 1), r.uniform(-1, 1), r.uniform(-1, 1)).nor()
    return out(v)


def physics(r):
    """物理パラメータを作る。無い場合もある。"""
    if r.random() < 0.5:
        return None
    v = [Sp3dV3D(*vec(r)) if r.random() < 0.5 else None for _ in range(5)]
    n = [r.uniform(0, 10) if r.random() < 0.5 else None for _ in range(4)]
    return Sp3dPhysics(r.random() < 0.5, n[0], n[1], v[0], v[1], v[2], n[2], n[3], "p", v[3], v[4], {"k": 1})


def make_obj(r):
    """頂点やマテリアルの共有、未使用の要素、面の中の重複した頂点番号を含むオブジェクトを作る。"""
    images = [bytes([i, r.randrange(256)]) for i in range(r.randrange(4))]
    color = lambda: Sp3dColor(*(r.choice(COLORS) for _ in range(4)))
    materials = [Sp3dMaterial(color(), r.random() < 0.5, r.uniform(0, 3), color(),
                              image_index=r.randrange(len(images)) if images and r.random() < 0.7 else None,
                              texture_coordinates=[(0.0, 0.5), (1.0, 2.0), (3.0, 4.5)] if r.random() < 0.3 else None,
                              name=r.choice([None, "m"]),
                              option=r.choice([None, {"a": 1}, {"a": [1, {"x": 2}]}]))
                 for _ in range(r.randrange(1, 5))]
    vertices = [Sp3dV3D(*vec(r)) for _ in range(r.randrange(4, 10))]
    faces = lambda least: [Sp3dFace([r.randrange(len(vertices)) for _ in range(r.randrange(1, 6))],
                                    r.choice([None, *range(len(materials))])) for _ in range(r.randrange(least, 5))]
    fragments = [Sp3dFragment(faces(1 if i == 0 else 0), r.random() < 0.5, r.uniform(0, 5), physics(r),
                              r.random() < 0.5, r.choice([None, "f"]), r.choice([None, {"b": "x"}]))
                 for i in range(r.randrange(1, 4))]
    return Sp3dObj(vertices, fragments, materials, images, id="id", name=r.choice([None, "名前"]), author=None,
                   physics=physics(r), option=r.choice([None, {"c": [1, 2]}]), layer_num=r.randrange(3),
                   draw_mode=r.choice(list(EnumSp3dDrawMode)))


def source(r):
    """オブジェクトを、現在の形式、バージョン15の形式、バージョン14以前の形式のいずれかの辞書にする。"""
    obj, kind = make_obj(r), r.randrange(4)
    if kind == 0:
        return obj.to_dict_v14()
    d = obj.to_dict()
    if kind == 1:
        d["version"] = "21"
        d["materials"]["version"] = "1"
        d["materials"]["material"] = [m.to_dict(version=1) for m in obj.materials]
    return d


def make_op(r):
    """操作を1つ作る。f は部品、k は面、i は頂点の番号で、実行する時に要素数で割った余りを使う。"""
    f, k, i, angle = r.randrange(9), r.randrange(9), r.randrange(99), r.uniform(-7, 7)
    return r.choice([
        lambda: ["move", vec(r)],
        lambda: ["moveSelf", i],
        lambda: ["rotate", axis(r), angle],
        lambda: ["rotateInPlace", axis(r), angle],
        lambda: ["rotateBy", vec(r), axis(r), angle],
        lambda: ["resize", r.choice([0.5, 2.0])],
        lambda: ["getCenter"],
        lambda: ["reverse"],
        lambda: ["cleaning"],
        lambda: ["merge", source(r)],
        lambda: ["clonePart", [f, k]],
        lambda: ["addSelf"],
        lambda: ["copyMaterial", i],
        lambda: ["fragmentMove", f, vec(r)],
        lambda: ["fragmentMoveSelf", f, i],
        lambda: ["fragmentRotate", f, axis(r), angle],
        lambda: ["fragmentRotateInPlace", f, axis(r), angle],
        lambda: ["fragmentRotateBy", f, vec(r), axis(r), angle],
        lambda: ["fragmentScale", f, vec(r), 0.5],
        lambda: ["fragmentGetCenter", f],
        lambda: ["faceMove", f, k, vec(r)],
        lambda: ["faceMoveSelf", f, k, i],
        lambda: ["faceRotate", f, k, axis(r), angle],
        lambda: ["faceRotateInPlace", f, k, axis(r), angle],
        lambda: ["faceRotateBy", f, k, vec(r), axis(r), angle],
        lambda: ["faceGetCenter", f, k],
        lambda: ["faceReverseFt", f, k],
    ])()


def make_case(seed):
    """種から、オブジェクトと操作とベクトルの組を作る。"""
    r = random.Random(seed)
    a, b, n = vec(r), vec(r), vec(r)
    if r.random() < 0.3:
        b = [x * r.choice([-1, 1, 3]) for x in a]
    return {"obj": source(r), "ops": [make_op(r) for _ in range(r.randrange(1, 9))], "vectors": [a, b, n],
            "axis": axis(r), "radian": r.uniform(-7, 7)}


def out(v):
    """ベクトルをリストにする。"""
    return [v.x, v.y, v.z]


def run_op(o, op):
    """操作を1つ実行し、戻り値のある操作はその値を返す。dart/test/cross_driver.dart の _runOp と対になる。"""
    name, a = op[0], op[1:]
    if name.startswith("fragment") or name.startswith("face"):
        t = o.fragments[a[0] % len(o.fragments)]
        a = a[1:]
        if name.startswith("face"):
            if not t.faces:
                return None
            t = t.faces[a[0] % len(t.faces)]
            a = a[1:]
        name = name.removeprefix("fragment").removeprefix("face")
        if name == "Move":
            t.move(o, Sp3dV3D(*a[0]))
        elif name == "MoveSelf":
            t.move(o, o.vertices[a[0] % len(o.vertices)])
        elif name == "Rotate":
            t.rotate(o, Sp3dV3D(*a[0]), a[1])
        elif name == "RotateInPlace":
            t.rotate_in_place(o, Sp3dV3D(*a[0]), a[1])
        elif name == "RotateBy":
            t.rotate_by(Sp3dV3D(*a[0]), o, Sp3dV3D(*a[1]), a[2])
        elif name == "Scale":
            t.scale(Sp3dV3D(*a[0]), o, a[1])
        elif name == "GetCenter":
            return out(t.get_center(o))
        elif name == "ReverseFt":
            t.reverse_ft()
        else:
            raise ValueError(op[0])
    elif name == "move":
        o.move(Sp3dV3D(*a[0]))
    elif name == "moveSelf":
        o.move(o.vertices[a[0] % len(o.vertices)])
    elif name == "rotate":
        o.rotate(Sp3dV3D(*a[0]), a[1])
    elif name == "rotateInPlace":
        o.rotate_in_place(Sp3dV3D(*a[0]), a[1])
    elif name == "rotateBy":
        o.rotate_by(Sp3dV3D(*a[0]), Sp3dV3D(*a[1]), a[2])
    elif name == "resize":
        o.resize(a[0])
    elif name == "getCenter":
        return out(o.get_center())
    elif name == "reverse":
        o.reverse()
    elif name == "cleaning":
        o.cleaning()
    elif name == "merge":
        o.merge(Sp3dObj.from_dict(a[0]))
    elif name == "clonePart":
        return o.clone_part([o.fragments[i % len(o.fragments)] for i in a[0]]).to_dict()
    elif name == "addSelf":
        return [o.add_vertices(o.vertices), o.add_materials(o.materials), o.add_images(o.images)]
    elif name == "copyMaterial":
        if not o.materials:
            return None
        m = o.materials[a[0] % len(o.materials)]
        return [o.add_material_if_needed(m.deep_copy()), o.add_material_if_needed(m.copy_with(name="copied"))]
    else:
        raise ValueError(name)
    return None


def run_vectors(case):
    """ベクトルの計算の結果を返す。dart/test/cross_driver.dart の _runVectors と対になる。"""
    a, b, n = (Sp3dV3D(*v) for v in case["vectors"])
    ax, radian = Sp3dV3D(*case["axis"]), case["radian"]
    return [
        a.len(), out(a.nor()), out(a.nor_safe()), Sp3dV3D.dot(a, b), out(Sp3dV3D.cross(a, b)), Sp3dV3D.dist(a, b),
        Sp3dV3D.angle(a, b), Sp3dV3D.signed_angle(a, b, n), Sp3dV3D.signed_angle_on_plane(a, b, n),
        Sp3dV3D.angle_on_plane(a, b, n), out(a.project_on_plane(n)), out(a.direction_on_plane(n)),
        out(Sp3dV3D.proj(a, ax)), out(a.rotated(ax, radian)), out(a.rotated_by(b, ax, radian)),
        out(Sp3dV3D.surface_normal([a, b, n])), out(Sp3dV3D.surface_normal([a, b, n, ax])),
        out(Sp3dV3D.ave([a, b, n])), out(Sp3dV3D.ave([])),
    ]


def run_case(case):
    """1件分の結果をまとめて返す。"""
    o = Sp3dObj.from_dict(case["obj"])
    ops = [run_op(o, op) for op in case["ops"]]
    v14 = o.to_dict_v14()
    return {"ops": ops, "dict": o.to_dict(), "v14": v14, "restored": Sp3dObj.from_dict(v14).to_dict(),
            "vectors": run_vectors(case)}


def difference(a, b, path=""):
    """最初に違った場所の説明を返す。同じなら None を返す。小数は計算誤差を許す。"""
    number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
    if number(a) and number(b):
        same = math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-7)
    elif isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return next((d for k in a if (d := difference(a[k], b[k], f"{path}.{k}"))), None)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return next((d for i in range(len(a)) if (d := difference(a[i], b[i], f"{path}[{i}]"))), None)
    else:
        same = type(a) is type(b) and a == b
    return None if same else f"{path}\n  python: {str(a)[:500]}\n  dart:   {str(b)[:500]}"


def run_dart(cases):
    """Dart 版で全件を実行し、結果を返す。"""
    flutter = shutil.which("flutter")
    if flutter is None:
        sys.exit("The flutter command was not found.")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src, dst = os.path.join(tmp, "input.json"), os.path.join(tmp, "output.json")
        with open(src, "w", encoding="utf-8") as f:
            json.dump(cases, f)
        p = subprocess.run([flutter, "test", f"--dart-define=CROSS_INPUT={src}", f"--dart-define=CROSS_OUTPUT={dst}",
                            "test/cross_driver.dart"], cwd=os.path.join(ROOT, "dart"))
        if p.returncode != 0 or not os.path.exists(dst):
            sys.exit("The Dart version failed.")
        with open(dst, encoding="utf-8") as f:
            return json.load(f)


def main(seed, count):
    """種を1つずつ増やしながら比べ、終了コードを返す。"""
    cases = [make_case(seed + i) for i in range(count)]
    expected = [json.loads(json.dumps(run_case(json.loads(json.dumps(c))))) for c in cases]
    for i, (a, b) in enumerate(zip(expected, run_dart(cases), strict=True)):
        if d := difference(a, b):
            print(f"seed {seed + i}: the results differ at {d}\n  ops: {[op[0] for op in cases[i]['ops']]}")
            return 1
    print(f"{count} cases, seeds {seed} to {seed + count - 1}: OK")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else int(time.time()),
                  int(sys.argv[2]) if len(sys.argv) > 2 else 500))
