# simple-3d (Python) API Reference

Package: `pip install simple-3d` (requires Python >= 3.12)
Import entrypoint: `from simple_3d import EnumSp3dDrawMode, Sp3dColor, Sp3dFace, Sp3dFragment, Sp3dMaterial, Sp3dObj, Sp3dPhysics, Sp3dV3D`

## Sp3dObj

Top-level container for a single `.sp3d` object (`VERSION = "22"`).

```python
Sp3dObj(
    vertices: list[Sp3dV3D],
    fragments: list[Sp3dFragment],
    materials: list[Sp3dMaterial],
    images: list[bytes],
    id: str | None = None,
    name: str | None = None,
    author: str | None = None,
    physics: Sp3dPhysics | None = None,
    option: dict[str, Any] | None = None,
    layer_num: int = 0,
    draw_mode: EnumSp3dDrawMode = EnumSp3dDrawMode.normal,
)
```

### Methods

- `deep_copy() -> Sp3dObj` / `clone() -> Sp3dObj`: full deep copy including nested `option` dicts and `images`.
- `to_dict() -> dict[str, Any]` / `Sp3dObj.from_dict(src) -> Sp3dObj`: current camelCase JSON format (v21+; `from_dict` auto-dispatches `version <= 20` or non-integer versions to `Sp3dObj.from_dict_v14`).
- `to_dict_v14() -> dict[str, Any]` / `Sp3dObj.from_dict_v14(src) -> Sp3dObj`: legacy snake_case compatibility format (`version = "20"`). `force` and `torque` of `Sp3dPhysics` are not written.
- `move(v: Sp3dV3D) -> Sp3dObj`: translates all vertices in place (safe even if `v` is one of `vertices`).
- `rotate(nor_axis: Sp3dV3D, radian: float) -> Sp3dObj`: rotates all vertices around the origin.
- `rotate_in_place(nor_axis: Sp3dV3D, radian: float) -> Sp3dObj`: rotates all vertices around `get_center()`.
- `rotate_by(center: Sp3dV3D, nor_axis: Sp3dV3D, radian: float) -> Sp3dObj`: rotates all vertices around `center`.
- `resize(mag: float) -> Sp3dObj`: scales all vertices relative to `get_center()`; particle radii (`r`) do not change.
- `get_center() -> Sp3dV3D`: mean of `vertices` (`Sp3dV3D.zero()` if empty).
- `merge(other: Sp3dObj) -> Sp3dObj`: deep-copies `other`, offsets its indices, and appends its elements to `self` (preserves `self` metadata).
- `reverse() -> None` / `reversed() -> Sp3dObj`: reverses face winding across all fragments.
- `set_is_touchable_flags(is_touchable: bool) -> Sp3dObj`: sets `is_touchable` on all fragments.
- `add_vertices(v: list[Sp3dV3D]) -> list[int]` / `add_materials(m: list[Sp3dMaterial]) -> list[int]` / `add_images(images: list[bytes]) -> list[int]`: appends elements and returns their new indices.
- `add_material_if_needed(m: Sp3dMaterial) -> int`: returns existing index if an equal material exists (deep equality), otherwise appends and returns the new index.
- `cleaning() -> Sp3dObj`: removes unused images, materials, and vertices and remaps all internal indices in place.
- `clone_part(targets: list[Sp3dFragment]) -> Sp3dObj`: returns a new `Sp3dObj` containing deep copies of `targets` and only their referenced vertices, materials, and images, with remapped indices.

## Sp3dFragment

```python
Sp3dFragment(
    faces: list[Sp3dFace],
    is_particle: bool = False,
    r: float = 0.0,
    physics: Sp3dPhysics | None = None,
    is_touchable: bool = True,
    name: str | None = None,
    option: dict[str, Any] | None = None,
)
```

### Methods

- `deep_copy() -> Sp3dFragment`
- `to_dict() -> dict[str, Any]` / `Sp3dFragment.from_dict(src) -> Sp3dFragment`
- `to_dict_v14() -> dict[str, Any]` / `Sp3dFragment.from_dict_v14(src) -> Sp3dFragment`
- `move(parent: Sp3dObj, v: Sp3dV3D) -> Sp3dFragment`
- `rotate(parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFragment`
- `rotate_in_place(parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFragment`
- `rotate_by(center: Sp3dV3D, parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFragment`
- `scale(bp: Sp3dV3D, parent: Sp3dObj, mag: float) -> Sp3dFragment`: scales vertices relative to `bp`; `r` does not change.
- `get_center(parent: Sp3dObj) -> Sp3dV3D`: mean of unique vertices referenced by this fragment.
- `reverse() -> None` / `reversed() -> Sp3dFragment`
- `get_unique_vertices_indexes() -> list[int]` / `get_unique_material_indexes() -> list[int]`: deduplicated in first-appearance order.
- `update_vertices_indexes(update_map: dict[int, int]) -> None` / `update_material_indexes(update_map: dict[int, int]) -> None`

All transform methods operate once per unique vertex index so shared vertices are never transformed multiple times.

## Sp3dFace

```python
Sp3dFace(vertex_index_list: list[int], material_index: int | None)
```

### Methods

- `deep_copy() -> Sp3dFace`
- `to_dict() -> dict[str, Any]` / `Sp3dFace.from_dict(src) -> Sp3dFace`
- `to_dict_v14() -> dict[str, Any]` / `Sp3dFace.from_dict_v14(src) -> Sp3dFace`
- `get_vertices(obj: Sp3dObj) -> list[Sp3dV3D]`
- `reverse() -> None` / `reversed() -> Sp3dFace`: reverses `vertex_index_list` when length > 2.
- `reverse_ft() -> None` / `reversed_ft() -> Sp3dFace`: reverses `vertex_index_list` after index 0 when length > 2.
- `move(parent: Sp3dObj, v: Sp3dV3D) -> Sp3dFace`
- `rotate(parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFace`
- `rotate_in_place(parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFace`
- `rotate_by(center: Sp3dV3D, parent: Sp3dObj, nor_axis: Sp3dV3D, radian: float) -> Sp3dFace`
- `get_center(parent: Sp3dObj) -> Sp3dV3D`: mean of unique vertices in `vertex_index_list`.
- `update_vertices_indexes(update_map: dict[int, int]) -> None` / `update_material_indexes(update_map: dict[int, int]) -> None`

## Sp3dMaterial

```python
Sp3dMaterial(
    bg: Sp3dColor,
    is_fill: bool,
    stroke_width: float,
    stroke_color: Sp3dColor,
    image_index: int | None = None,
    texture_coordinates: list[tuple[float, float]] | None = None,
    name: str | None = None,
    option: dict[str, Any] | None = None,
)
```

- `texture_coordinates`: 3 `(dx, dy)` tuples for a triangle or 6 tuples (two triangles) for a quad, counterclockwise.
- `deep_copy() -> Sp3dMaterial` / `copy_with(...) -> Sp3dMaterial`: copies `bg`, `stroke_color`, `texture_coordinates`, and deep-copies `option` when omitted.
- `to_dict(version: int = 2) -> dict[str, Any]` / `Sp3dMaterial.from_dict(src, version: int = 2) -> Sp3dMaterial`: `version == 1` uses `[0..255]` int ARGB, `version >= 2` uses `[0.0..1.0]` float ARGB.
- `to_dict_v14() -> dict[str, Any]` / `Sp3dMaterial.from_dict_v14(src) -> Sp3dMaterial`
- `update_image_indexes(update_map: dict[int, int]) -> None`
- Implements deep `__eq__` and consistent `__hash__` (supports nested `dict` and `list` inside `option`).

## Sp3dColor

```python
Sp3dColor(a: float, r: float, g: float, b: float)  # components in [0.0, 1.0]
Sp3dColor.from_argb_int(a: int, r: int, g: int, b: int) -> Sp3dColor  # 0..255
```

- `to_argb_int() -> tuple[int, int, int, int]`: rounds halves up (`floor(c * 255 + 0.5)`) to match Dart's `(c * 255).round()`.
- `deep_copy() -> Sp3dColor`, `__eq__`, `__hash__`, `__repr__`.

## Sp3dV3D

```python
Sp3dV3D(x: float, y: float, z: float)
Sp3dV3D.zero() -> Sp3dV3D  # (0.0, 0.0, 0.0)
```

### Operators & Mutators

- Non-mutating operators: `+`, `-`, `* (float)`, `/ (float)`, `==`, `__hash__`, `__repr__` (`"[x,y,z]"`).
- Mutating methods (return `self`): `set(v)`, `add(v)`, `sub(v)`, `mul(scalar)`, `div(scalar)`, `rotate(nor_axis, radian)`, `rotate_by(center, nor_axis, radian)`.
- Copying: `deep_copy()`, `copy_with(x=None, y=None, z=None)`.

### Vector & Geometry Functions

- `len() -> float`
- `nor() -> Sp3dV3D` / `nor_safe(eps: float = 1e-6) -> Sp3dV3D`
- `Sp3dV3D.dot(a, b) -> float` / `dot_to(other) -> float`
- `Sp3dV3D.cross(a, b) -> Sp3dV3D` / `cross_to(other) -> Sp3dV3D`
- `Sp3dV3D.dist(a, b) -> float` / `dist_to(other) -> float`
- `Sp3dV3D.angle(a, b) -> float` / `angle_to(other) -> float`: unsigned `[0, pi]`, returns `0.0` if either vector is zero.
- `Sp3dV3D.signed_angle(a, b, normal) -> float`: signed `(-pi, pi]` around `normal` (right-hand rule), returns `0.0` if any input is zero.
- `Sp3dV3D.signed_angle_on_plane(a, b, normal) -> float`: signed `(-pi, pi]` after projecting onto the plane of `normal`.
- `Sp3dV3D.angle_on_plane(a, b, normal) -> float`: unsigned `[0, pi]` after projecting onto the plane of `normal`.
- `project_on_plane(normal) -> Sp3dV3D`: returns a copy of `self` if `normal` is zero.
- `direction_on_plane(normal) -> Sp3dV3D`: unit projected direction or `Sp3dV3D.zero()`.
- `Sp3dV3D.proj(v, nor_v) -> Sp3dV3D`: projection onto normalized `nor_v` (asserts unit length when not `-O`).
- `rotated(nor_axis, radian) -> Sp3dV3D` / `rotated_by(center, nor_axis, radian) -> Sp3dV3D`
- `Sp3dV3D.surface_normal(face: list[Sp3dV3D]) -> Sp3dV3D`: unnormalized surface normal (inverted Newell convention).
- `is_zero() -> bool` / `ortho() -> Sp3dV3D` / `Sp3dV3D.ave(v: list[Sp3dV3D]) -> Sp3dV3D` (`Sp3dV3D.zero()` for empty list) / `equals(other, e_range) -> bool`.

## Sp3dPhysics

```python
Sp3dPhysics(
    is_locked: bool = False,
    mass: float | None = None,
    speed: float | None = None,
    direction: Sp3dV3D | None = None,
    velocity: Sp3dV3D | None = None,
    rotate_axis: Sp3dV3D | None = None,
    angular_velocity: float | None = None,
    angle: float | None = None,
    name: str | None = None,
    force: Sp3dV3D | None = None,
    torque: Sp3dV3D | None = None,
    others: dict[str, Any] | None = None,
)
```

Supports `deep_copy()`, `to_dict()` / `from_dict(src)` (`VERSION = "6"`), and `to_dict_v14()` / `from_dict_v14(src)`.

## EnumSp3dDrawMode

- `EnumSp3dDrawMode.normal` (`"normal"`): standard 3D polygon rendering.
- `EnumSp3dDrawMode.rect` (`"rect"`): fast 2D rectangle mode (e.g., scatter plots).

## `.sp3d` JSON Format (v22)

The JSON schema produced by `Sp3dObj.to_dict()` uses camelCase keys identical to the Dart version:

- Top-level keys: `className`, `version` (`"22"`), `vertices` (`Sp3dV3DList` v1 with `"v"`), `fragments` (`Sp3dFragmentList` v1 with `"fragment"`), `materials` (`Sp3dMaterialList` v2 with `"material"`), `images` (base64 strings), `id`, `name`, `author`, `physics`, `option`, `layerNum`, `drawMode`.
- `Sp3dMaterial` colors are `[a, r, g, b]` floats in `[0.0, 1.0]` for `Sp3dMaterialList` v2, and `[a, r, g, b]` ints in `[0, 255]` for v1 (`to_dict(version=1)`) and v14 (`to_dict_v14()`).
