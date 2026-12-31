import json
import math

import pytest

from simple_3d import (
    EnumSp3dDrawMode,
    Sp3dColor,
    Sp3dFace,
    Sp3dFragment,
    Sp3dMaterial,
    Sp3dObj,
    Sp3dPhysics,
    Sp3dV3D,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_simple_obj() -> Sp3dObj:
    return Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [Sp3dFragment([Sp3dFace([0], 0)])],
        [Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 255, 0), True, 1.0, Sp3dColor.from_argb_int(255, 0, 255, 0))],
        [],
    )


def _make_full_obj() -> Sp3dObj:
    return Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [
            Sp3dFragment(
                [Sp3dFace([0], 0)],
                is_particle=True,
                r=1.0,
                physics=Sp3dPhysics(
                    mass=1.0,
                    speed=20.0,
                    direction=Sp3dV3D(1, 0, 0),
                    velocity=Sp3dV3D(1, 1, 0),
                    rotate_axis=Sp3dV3D(1, 0, 0),
                    angular_velocity=2.0,
                    angle=0.45,
                    others={"test": "test"},
                ),
                option={"test": "test"},
            )
        ],
        [
            Sp3dMaterial(
                Sp3dColor.from_argb_int(255, 0, 255, 0),
                True,
                1.0,
                Sp3dColor.from_argb_int(255, 0, 255, 0),
                image_index=None,
                texture_coordinates=[(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)],
            )
        ],
        [bytes([1, 2, 3, 4, 5, 6, 7, 8])],
        id="1",
        name="test",
        author="Masahide Mori",
        physics=Sp3dPhysics(
            is_locked=True,
            mass=1.0,
            speed=20.0,
            direction=Sp3dV3D(1, 0, 0),
            velocity=Sp3dV3D(1, 1, 0),
            rotate_axis=Sp3dV3D(1, 0, 0),
            angular_velocity=2.0,
            angle=0.45,
            others={"test": "test"},
        ),
        option={"test": "test"},
        layer_num=1,
        draw_mode=EnumSp3dDrawMode.rect,
    )


# ---------------------------------------------------------------------------
# Serialization round-trips
# ---------------------------------------------------------------------------

def test_simple_obj_roundtrip():
    obj = _make_simple_obj()
    d = obj.to_dict()
    restored = Sp3dObj.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_full_obj_roundtrip():
    obj = _make_full_obj()
    d = obj.to_dict()
    restored = Sp3dObj.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_null_physics_roundtrip():
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [Sp3dFragment([Sp3dFace([0], 0)], physics=Sp3dPhysics())],
        [Sp3dMaterial(
            Sp3dColor.from_argb_int(255, 0, 255, 0),
            True, 1.0,
            Sp3dColor.from_argb_int(255, 0, 255, 0),
            texture_coordinates=[(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)],
        )],
        [],
        physics=Sp3dPhysics(),
    )
    d = obj.to_dict()
    restored = Sp3dObj.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_minimal_obj_roundtrip():
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [Sp3dFragment([Sp3dFace([0], 0)])],
        [Sp3dMaterial(
            Sp3dColor.from_argb_int(255, 0, 255, 0),
            True, 1.0,
            Sp3dColor.from_argb_int(255, 0, 255, 0),
        )],
        [],
    )
    d = obj.to_dict()
    restored = Sp3dObj.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_json_serializable():
    obj = _make_full_obj()
    json.dumps(obj.to_dict())  # must not raise


# ---------------------------------------------------------------------------
# deep_copy
# ---------------------------------------------------------------------------

def test_deep_copy_independence():
    obj = _make_simple_obj()
    c = obj.deep_copy()
    c.vertices[0].x = 99.0
    assert obj.vertices[0].x == 0.0


# ---------------------------------------------------------------------------
# move / rotate
# ---------------------------------------------------------------------------

def test_move():
    obj = _make_simple_obj()
    obj.move(Sp3dV3D(1, 0, 0))
    assert obj.vertices[0] == Sp3dV3D(1, 0, 0)


def test_move_return_value():
    obj = _make_simple_obj()
    obj.move(Sp3dV3D(1, 0, 0))
    assert obj.vertices[0] == Sp3dV3D(1, 0, 0)


def test_rotate():
    obj = Sp3dObj([Sp3dV3D(1, 0, 0)], [], [], [])
    obj.rotate(Sp3dV3D(0, 0, 1), math.pi / 2)
    assert obj.vertices[0].x == pytest.approx(0.0, abs=1e-9)
    assert obj.vertices[0].y == pytest.approx(1.0, abs=1e-9)


def test_rotate_in_place():
    obj = Sp3dObj([Sp3dV3D(1, 0, 0), Sp3dV3D(-1, 0, 0)], [], [], [])
    center_before = obj.get_center()
    obj.rotate_in_place(Sp3dV3D(0, 0, 1), math.pi / 2)
    center_after = obj.get_center()
    assert center_before.x == pytest.approx(center_after.x, abs=1e-9)
    assert center_before.y == pytest.approx(center_after.y, abs=1e-9)


# ---------------------------------------------------------------------------
# merge
# ---------------------------------------------------------------------------

def test_merge():
    a = Sp3dObj([Sp3dV3D(0, 0, 0)], [], [], [])
    b = Sp3dObj([Sp3dV3D(1, 0, 0)], [], [], [])
    a.merge(b)
    assert len(a.vertices) == 2
    assert a.vertices[1] == Sp3dV3D(1, 0, 0)


# ---------------------------------------------------------------------------
# add_vertices / add_materials / add_material_if_needed
# ---------------------------------------------------------------------------

def test_add_vertices():
    obj = Sp3dObj([], [], [], [])
    indices = obj.add_vertices([Sp3dV3D(1, 2, 3), Sp3dV3D(4, 5, 6)])
    assert indices == [0, 1]
    assert len(obj.vertices) == 2


def test_add_material_if_needed_dedup():
    mat = Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 0, 0), False, 1.0, Sp3dColor.from_argb_int(255, 0, 0, 0))
    obj = Sp3dObj([], [], [mat], [])
    idx = obj.add_material_if_needed(mat)
    assert idx == 0
    assert len(obj.materials) == 1


def test_add_material_if_needed_new():
    mat1 = Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 0, 0), False, 1.0, Sp3dColor.from_argb_int(255, 0, 0, 0))
    mat2 = Sp3dMaterial(Sp3dColor.from_argb_int(255, 255, 0, 0), False, 1.0, Sp3dColor.from_argb_int(255, 0, 0, 0))
    obj = Sp3dObj([], [], [mat1], [])
    idx = obj.add_material_if_needed(mat2)
    assert idx == 1
    assert len(obj.materials) == 2


# ---------------------------------------------------------------------------
# resize
# ---------------------------------------------------------------------------

def test_resize():
    obj = Sp3dObj([Sp3dV3D(1, 0, 0), Sp3dV3D(-1, 0, 0)], [], [], [])
    obj.resize(2.0)
    assert obj.vertices[0].x == pytest.approx(2.0, abs=1e-9)
    assert obj.vertices[1].x == pytest.approx(-2.0, abs=1e-9)


# ---------------------------------------------------------------------------
# reverse / reversed
# ---------------------------------------------------------------------------

def test_reverse():
    face = Sp3dFace([0, 1, 2], None)
    frg = Sp3dFragment([face])
    obj = Sp3dObj([Sp3dV3D(0, 0, 0), Sp3dV3D(1, 0, 0), Sp3dV3D(0, 1, 0)], [frg], [], [])
    obj.reverse()
    assert obj.fragments[0].faces[0].vertex_index_list == [2, 1, 0]


# ---------------------------------------------------------------------------
# get_center
# ---------------------------------------------------------------------------

def test_get_center():
    obj = Sp3dObj([Sp3dV3D(0, 0, 0), Sp3dV3D(2, 0, 0)], [], [], [])
    assert obj.get_center() == Sp3dV3D(1, 0, 0)


# ---------------------------------------------------------------------------
# Sp3dFace helpers
# ---------------------------------------------------------------------------

def test_face_get_vertices():
    obj = Sp3dObj([Sp3dV3D(1, 0, 0), Sp3dV3D(0, 1, 0)], [], [], [])
    face = Sp3dFace([0, 1], None)
    verts = face.get_vertices(obj)
    assert verts[0] == Sp3dV3D(1, 0, 0)
    assert verts[1] == Sp3dV3D(0, 1, 0)


def test_face_reverse():
    face = Sp3dFace([0, 1, 2], None)
    face.reverse()
    assert face.vertex_index_list == [2, 1, 0]


def test_face_reverse_ft():
    face = Sp3dFace([0, 1, 2, 3], None)
    face.reverse_ft()
    assert face.vertex_index_list == [0, 3, 2, 1]


def test_face_roundtrip():
    face = Sp3dFace([0, 1, 2], 1)
    restored = Sp3dFace.from_dict(face.to_dict())
    assert restored.vertex_index_list == face.vertex_index_list
    assert restored.material_index == face.material_index


def test_face_roundtrip_v14():
    face = Sp3dFace([0, 1, 2], 1)
    restored = Sp3dFace.from_dict_v14(face.to_dict_v14())
    assert restored.vertex_index_list == face.vertex_index_list
    assert restored.material_index == face.material_index


# ---------------------------------------------------------------------------
# Sp3dMaterial equality and serialization
# ---------------------------------------------------------------------------

def test_material_equality():
    m1 = Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 255, 0), True, 1.0, Sp3dColor.from_argb_int(255, 0, 255, 0))
    m2 = Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 255, 0), True, 1.0, Sp3dColor.from_argb_int(255, 0, 255, 0))
    assert m1 == m2


def test_material_roundtrip_v2():
    m = Sp3dMaterial(
        Sp3dColor(1.0, 0.0, 1.0, 0.0),
        True, 1.5,
        Sp3dColor(1.0, 0.0, 0.0, 1.0),
        texture_coordinates=[(0.0, 0.0), (1.0, 1.0)],
        name="test",
    )
    d = m.to_dict(version=2)
    restored = Sp3dMaterial.from_dict(d, version=2)
    assert restored == m


def test_material_roundtrip_v1():
    m = Sp3dMaterial(
        Sp3dColor.from_argb_int(255, 0, 255, 0),
        True, 1.0,
        Sp3dColor.from_argb_int(255, 0, 255, 0),
    )
    d = m.to_dict(version=1)
    restored = Sp3dMaterial.from_dict(d, version=1)
    # Check ARGB ints match (float conversion may not be exact)
    assert restored.bg.to_argb_int() == m.bg.to_argb_int()
    assert restored.stroke_color.to_argb_int() == m.stroke_color.to_argb_int()


# ---------------------------------------------------------------------------
# Sp3dPhysics serialization
# ---------------------------------------------------------------------------

def test_physics_roundtrip():
    p = Sp3dPhysics(
        is_locked=True,
        mass=1.0,
        speed=20.0,
        direction=Sp3dV3D(1, 0, 0),
        velocity=Sp3dV3D(0, 1, 0),
        rotate_axis=Sp3dV3D(0, 0, 1),
        angular_velocity=2.0,
        angle=0.5,
        name="test",
        others={"k": "v"},
    )
    d = p.to_dict()
    restored = Sp3dPhysics.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_physics_roundtrip_v14():
    p = Sp3dPhysics(
        is_locked=False,
        mass=2.0,
        speed=5.0,
        direction=Sp3dV3D(0, 1, 0),
    )
    d = p.to_dict_v14()
    restored = Sp3dPhysics.from_dict_v14(d)
    assert restored.is_locked == p.is_locked
    assert restored.mass == p.mass
    assert restored.direction == p.direction


# ---------------------------------------------------------------------------
# Sp3dFragment serialization
# ---------------------------------------------------------------------------

def test_fragment_roundtrip():
    frg = Sp3dFragment(
        [Sp3dFace([0, 1, 2], 0)],
        is_particle=False,
        r=0.0,
        is_touchable=True,
        name="f1",
    )
    d = frg.to_dict()
    restored = Sp3dFragment.from_dict(d)
    assert json.dumps(d, sort_keys=True) == json.dumps(restored.to_dict(), sort_keys=True)


def test_fragment_roundtrip_v14():
    frg = Sp3dFragment(
        [Sp3dFace([0, 1, 2], 0)],
        is_particle=True,
        r=1.0,
    )
    d = frg.to_dict_v14()
    restored = Sp3dFragment.from_dict_v14(d)
    assert restored.is_particle == frg.is_particle
    assert restored.r == frg.r


# ---------------------------------------------------------------------------
# EnumSp3dDrawMode
# ---------------------------------------------------------------------------

def test_draw_mode_roundtrip():
    for mode in EnumSp3dDrawMode:
        assert EnumSp3dDrawMode(mode.value) == mode


def test_draw_mode_in_obj():
    obj = _make_simple_obj()
    obj.draw_mode = EnumSp3dDrawMode.rect
    restored = Sp3dObj.from_dict(obj.to_dict())
    assert restored.draw_mode == EnumSp3dDrawMode.rect


# ---------------------------------------------------------------------------
# clone_part
# ---------------------------------------------------------------------------

def test_clone_part():
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0), Sp3dV3D(1, 0, 0), Sp3dV3D(0, 1, 0)],
        [
            Sp3dFragment([Sp3dFace([0, 1], 0)]),
            Sp3dFragment([Sp3dFace([1, 2], 0)]),
        ],
        [Sp3dMaterial(Sp3dColor.from_argb_int(255, 0, 0, 0), False, 1.0, Sp3dColor.from_argb_int(255, 0, 0, 0))],
        [],
    )
    part = obj.clone_part([obj.fragments[0]])
    assert len(part.fragments) == 1
    assert len(part.vertices) == 2


# ---------------------------------------------------------------------------
# Sp3dColor
# ---------------------------------------------------------------------------

def test_color_from_argb_int():
    c = Sp3dColor.from_argb_int(255, 0, 255, 0)
    assert c.to_argb_int() == (255, 0, 255, 0)


def test_color_equality():
    assert Sp3dColor(1.0, 0.0, 1.0, 0.0) == Sp3dColor(1.0, 0.0, 1.0, 0.0)
    assert Sp3dColor(1.0, 0.0, 1.0, 0.0) != Sp3dColor(0.0, 0.0, 1.0, 0.0)


# ---------------------------------------------------------------------------
# Regression tests
# ---------------------------------------------------------------------------

def test_material_hash_with_nested_option():
    m1 = Sp3dMaterial(
        Sp3dColor(1.0, 0.0, 0.0, 0.0),
        True,
        1.0,
        Sp3dColor(1.0, 0.0, 0.0, 0.0),
        option={"tags": ["a", "b"], "meta": {"z": 1, "a": [2, 3]}},
    )
    m2 = Sp3dMaterial(
        Sp3dColor(1.0, 0.0, 0.0, 0.0),
        True,
        1.0,
        Sp3dColor(1.0, 0.0, 0.0, 0.0),
        option={"meta": {"a": [2, 3], "z": 1}, "tags": ["a", "b"]},
    )
    assert m1 == m2
    assert hash(m1) == hash(m2)
    assert len({m1, m2}) == 1


def test_physics_from_dict_missing_optional_keys_and_float_init():
    p = Sp3dPhysics(mass=1, speed=20, angular_velocity=2, angle=0, name="test")
    assert isinstance(p.mass, float)
    assert isinstance(p.speed, float)
    assert isinstance(p.angular_velocity, float)
    assert isinstance(p.angle, float)

    d = p.to_dict()
    for key in ("name", "mass", "speed", "angularVelocity", "angle", "others"):
        del d[key]
    restored = Sp3dPhysics.from_dict(d)
    assert restored.name is None
    assert restored.mass is None
    assert restored.speed is None
    assert restored.angular_velocity is None
    assert restored.angle is None
    assert restored.others is None


def test_obj_from_dict_float_version_and_public_from_dict_v14():
    obj = _make_simple_obj()
    v14 = obj.to_dict_v14()
    restored_direct = Sp3dObj.from_dict_v14(v14)
    assert len(restored_direct.vertices) == 1

    v14_float_ver = dict(v14)
    v14_float_ver["version"] = "9.0"
    restored_float = Sp3dObj.from_dict(v14_float_ver)
    assert len(restored_float.vertices) == 1

    v14_none_ver = dict(v14)
    v14_none_ver["version"] = None
    restored_none = Sp3dObj.from_dict(v14_none_ver)
    assert len(restored_none.vertices) == 1


def test_material_from_dict_texture_coords_int_and_odd():
    m = Sp3dMaterial(Sp3dColor(1.0, 0.0, 0.0, 0.0), True, 1.0, Sp3dColor(1.0, 0.0, 0.0, 0.0))
    d = m.to_dict(version=2)
    d["textureCoordinates"] = [0, 1, 2, 3, 99]
    restored = Sp3dMaterial.from_dict(d, version=2)
    assert restored.texture_coordinates == [(0.0, 1.0), (2.0, 3.0)]
    assert all(isinstance(x, float) and isinstance(y, float) for x, y in restored.texture_coordinates)

    d14 = m.to_dict_v14()
    d14["texture_coordinates"] = [0, 1, 99]
    restored14 = Sp3dMaterial.from_dict_v14(d14)
    assert restored14.texture_coordinates == [(0.0, 1.0)]
    assert isinstance(restored14.texture_coordinates[0][0], float)


def test_face_from_dict_missing_material_index_and_dedup_center():
    f1 = Sp3dFace.from_dict({"vertexIndexList": [0, 1]})
    assert f1.material_index is None
    f2 = Sp3dFace.from_dict_v14({"vertex_index_list": [0, 1]})
    assert f2.material_index is None

    obj = Sp3dObj([Sp3dV3D(0, 0, 0), Sp3dV3D(2, 0, 0)], [], [], [])
    face = Sp3dFace([0, 0, 1], None)
    assert face.get_center(obj) == Sp3dV3D(1, 0, 0)


def test_deep_copy_nested_option_and_others():
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [Sp3dFragment([Sp3dFace([0], 0)], option={"nested": [1, 2]})],
        [
            Sp3dMaterial(
                Sp3dColor(1.0, 0.0, 0.0, 0.0),
                True,
                1.0,
                Sp3dColor(1.0, 0.0, 0.0, 0.0),
                option={"nested": {"a": [1]}},
            )
        ],
        [],
        physics=Sp3dPhysics(others={"nested": [10]}),
        option={"nested": {"k": [100]}},
    )
    copied = obj.deep_copy()
    copied.option["nested"]["k"].append(200)
    copied.physics.others["nested"].append(20)
    copied.fragments[0].option["nested"].append(3)
    copied.materials[0].option["nested"]["a"].append(2)

    assert obj.option == {"nested": {"k": [100]}}
    assert obj.physics.others == {"nested": [10]}
    assert obj.fragments[0].option == {"nested": [1, 2]}
    assert obj.materials[0].option == {"nested": {"a": [1]}}

    mat_copy = obj.materials[0].copy_with(name="changed")
    mat_copy.option["nested"]["a"].append(99)
    assert obj.materials[0].option == {"nested": {"a": [1]}}


def test_add_images_and_self_aliasing():
    obj = Sp3dObj([], [], [], [bytes([1, 2, 3])])
    idxs = obj.add_images([bytes([4, 5]), bytes([6, 7, 8])])
    assert idxs == [1, 2]
    assert len(obj.images) == 3

    self_idxs = obj.add_images(obj.images)
    assert self_idxs == [3, 4, 5]
    assert len(obj.images) == 6


def test_cleaning_shared_material_and_unused_leading_image():
    img0 = bytes([0])
    img1 = bytes([1, 1])
    img2 = bytes([2, 2, 2])
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0), Sp3dV3D(1, 0, 0), Sp3dV3D(1, 1, 0), Sp3dV3D(0, 1, 0)],
        [
            Sp3dFragment([
                Sp3dFace([0, 1, 2], 0),
                Sp3dFace([0, 2, 3], 1),
                Sp3dFace([1, 2, 3], 1),
            ])
        ],
        [
            Sp3dMaterial(Sp3dColor(1, 1, 0, 0), True, 1.0, Sp3dColor(1, 0, 0, 0), image_index=1),
            Sp3dMaterial(Sp3dColor(1, 0, 0, 1), True, 1.0, Sp3dColor(1, 0, 0, 0), image_index=2),
        ],
        [img0, img1, img2],
    )
    obj.cleaning()
    assert obj.images == [img1, img2]
    assert obj.materials[0].image_index == 0
    assert obj.materials[1].image_index == 1


def test_from_dict_v15_material_list_v1_colors():
    expected_bg = Sp3dColor.from_argb_int(255, 64, 128, 192)
    expected_stroke = Sp3dColor.from_argb_int(255, 10, 20, 30)
    obj = Sp3dObj(
        [Sp3dV3D(0, 0, 0)],
        [Sp3dFragment([Sp3dFace([0], 0)])],
        [Sp3dMaterial(expected_bg, True, 1.0, expected_stroke)],
        [],
    )
    d = obj.to_dict()
    d["version"] = "21"
    d["materials"] = {
        "className": "Sp3dMaterialList",
        "version": "1",
        "material": [obj.materials[0].to_dict(version=1)],
    }
    restored = Sp3dObj.from_dict(d)
    assert restored.materials[0].bg == expected_bg
    assert restored.materials[0].stroke_color == expected_stroke


def test_fragment_shared_vertices_transforms_and_self_move():
    def build_obj() -> Sp3dObj:
        return Sp3dObj(
            [Sp3dV3D(0, 0, 0), Sp3dV3D(1, 0, 0), Sp3dV3D(1, 1, 0), Sp3dV3D(0, 1, 0)],
            [Sp3dFragment([Sp3dFace([0, 1, 2], 0), Sp3dFace([0, 2, 3], 0)])],
            [Sp3dMaterial(Sp3dColor(1, 0, 1, 0), True, 1.0, Sp3dColor(1, 0, 0, 0))],
            [],
        )

    o_move = build_obj()
    o_move.fragments[0].move(o_move, o_move.vertices[1])
    assert o_move.vertices[0].equals(Sp3dV3D(1, 0, 0), 1e-6)
    assert o_move.vertices[1].equals(Sp3dV3D(2, 0, 0), 1e-6)
    assert o_move.vertices[2].equals(Sp3dV3D(2, 1, 0), 1e-6)
    assert o_move.vertices[3].equals(Sp3dV3D(1, 1, 0), 1e-6)

    o_rot = build_obj()
    o_rot.fragments[0].rotate_in_place(o_rot, Sp3dV3D(0, 0, 1), math.pi / 2)
    assert o_rot.vertices[0].equals(Sp3dV3D(1, 0, 0), 1e-6)
    assert o_rot.vertices[1].equals(Sp3dV3D(1, 1, 0), 1e-6)
    assert o_rot.vertices[2].equals(Sp3dV3D(0, 1, 0), 1e-6)
    assert o_rot.vertices[3].equals(Sp3dV3D(0, 0, 0), 1e-6)

    o_scale = build_obj()
    o_scale.fragments[0].scale(Sp3dV3D(0, 0, 0), o_scale, 2.0)
    assert o_scale.vertices[0].equals(Sp3dV3D(0, 0, 0), 1e-6)
    assert o_scale.vertices[2].equals(Sp3dV3D(2, 2, 0), 1e-6)

