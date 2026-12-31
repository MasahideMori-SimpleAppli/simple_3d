---
name: simple-3d-python
description: "Create, transform, clean, and serialize 3D objects in Simple 3D Format (.sp3d) using the simple-3d Python package. Use when working with Sp3dObj, Sp3dFragment, Sp3dFace, Sp3dMaterial, Sp3dColor, Sp3dV3D, Sp3dPhysics, EnumSp3dDrawMode, or exchanging .sp3d JSON files with Dart/Flutter."
license: MIT
metadata:
  version: "18.0.0"
---

# simple-3d-python

Use the `simple-3d` Python package (`from simple_3d import ...`, Python >= 3.12, zero runtime dependencies) to construct, manipulate, and JSON-serialize 3D objects in Simple 3D Format (`.sp3d`). Starting from v18.0.0, the Python and Dart (`simple_3d`) packages share identical behavior and interoperable `.sp3d` JSON output.

## Data Model

`Sp3dObj` holds all data for a single 3D object in flat index-referenced lists:

- `vertices` (`list[Sp3dV3D]`): shared 3D vertex pool.
- `fragments` (`list[Sp3dFragment]`): logical parts grouping faces, particle flags (`is_particle`, `r`), touch flags (`is_touchable`), and per-part `physics`.
  - `faces` (`list[Sp3dFace]`): each face stores `vertex_index_list` (indices into `Sp3dObj.vertices`) and optional `material_index` (index into `Sp3dObj.materials`).
- `materials` (`list[Sp3dMaterial]`): fill/stroke `Sp3dColor`, `stroke_width`, optional `image_index` (index into `Sp3dObj.images`), and `texture_coordinates` (`list[tuple[float, float]] | None`).
- `images` (`list[bytes]`): PNG image byte buffers referenced by `Sp3dMaterial.image_index` (base64-encoded in JSON).
- Metadata & rendering: `id`, `name`, `author`, `physics` (`Sp3dPhysics | None`), `option` (`dict[str, Any] | None`), `layer_num` (`int`, ascending draw order), `draw_mode` (`EnumSp3dDrawMode.normal` or `EnumSp3dDrawMode.rect`).

## Guidelines

- **Use `Sp3dColor` for colors**: `Sp3dColor(a, r, g, b)` stores float components in `[0.0, 1.0]` (matching Flutter's `Color`). Use `Sp3dColor.from_argb_int(a, r, g, b)` for `0..255` integer channels and `to_argb_int()` for Dart-compatible half-up rounding.
- **Import from the top-level package**: import classes directly from `simple_3d` (`from simple_3d import Sp3dObj, Sp3dV3D, ...`).
- **Normalize rotation axes**: pass a unit vector (e.g., `axis.nor()`) to `rotate`, `rotated`, `rotate_in_place`, `rotate_by`, `rotated_by`, and `Sp3dV3D.proj`. `Sp3dV3D.proj` asserts unit length unless Python runs with `-O`. Angles are always in **radians** (`degree * math.pi / 180`).
- **Distinguish mutating vs. non-mutating `Sp3dV3D` methods**:
  - Mutating (modify `self` in place and return `self`): `set`, `add`, `sub`, `mul`, `div`, `rotate`, `rotate_by`.
  - Non-mutating (return a new `Sp3dV3D`): `+`, `-`, `*`, `/`, `nor`, `nor_safe`, `rotated`, `rotated_by`, `project_on_plane`, `direction_on_plane`, `ortho`, `deep_copy`, `copy_with`.
- **Use `nor_safe()` for rendering/UI**: `nor()` returns a zero copy for exact zero vectors, while `nor_safe(eps=1e-6)` also converts degenerate, sub-epsilon, and non-finite (`nan`/`inf`) vectors to `Sp3dV3D(0.0, 0.0, 0.0)`.
- **Follow face winding order**: specify `Sp3dFace.vertex_index_list` counterclockwise from the upper-left. Use `reverse()` / `reversed()` or `reverse_ft()` / `reversed_ft()` (keeps the first vertex fixed) to flip winding. Note that `Sp3dV3D.surface_normal` returns the inverted Newell normal matching Dart `simple_3d` and `simple_3d_renderer`.
- **Keep `option` and `Sp3dPhysics.others` JSON-serializable**: only store JSON-compatible primitives, `list`, and `dict`. `deep_copy()` / `clone()` recursively deep-copies `option` and `others`, and `Sp3dMaterial.__eq__` / `__hash__` support nested `dict` and `list` values.
- **Deduplicate materials when building meshes**: use `obj.add_material_if_needed(material)` instead of `add_materials` to reuse identical materials by content equality.
- **Clean up after deletions**: call `obj.cleaning()` after removing fragments or faces to drop unused vertices, materials, and images and compact all internal indices in place.
- **Extract sub-objects cleanly**: use `obj.clone_part(target_fragments)` to create a self-contained `Sp3dObj` with remapped vertex, material, and image indices.
- **Use particles for large atom/point simulations**: set `Sp3dFragment([Sp3dFace([vertex_idx], mat_idx)], is_particle=True, r=radius)` so each particle needs only one vertex in memory and on disk. `resize` and `scale` move vertices only, so scale each particle's `r` separately.
- **Treat `Sp3dPhysics` units as application-defined**: keep `mass`, `velocity`, `angular_velocity`, `force`, `torque`, and time step mutually consistent. `force` and `torque` are per-timestep scratch buffers (zero, accumulate, integrate, zero).
- **Use `to_dict()` / `from_dict()` for `.sp3d` exchange with Dart**: Python methods are snake_case, while `to_dict()` emits camelCase JSON identical to Dart `simple_3d` v22. `from_dict()` automatically detects v21/v22 (camelCase), v15 int colors, and legacy `<= v20` (snake_case) payloads.

## Common Patterns

### Create and Transform an Object

```python
import math
from simple_3d import (
    Sp3dColor,
    Sp3dFace,
    Sp3dFragment,
    Sp3dMaterial,
    Sp3dObj,
    Sp3dV3D,
)

obj = Sp3dObj(
    [
        Sp3dV3D(0, 0, 0),
        Sp3dV3D(1, 0, 0),
        Sp3dV3D(1, 1, 0),
        Sp3dV3D(0, 1, 0),
    ],
    [
        Sp3dFragment(
            [
                Sp3dFace([0, 1, 2], 0),
                Sp3dFace([0, 2, 3], 0),
            ],
            name="quad",
        )
    ],
    [
        Sp3dMaterial(
            Sp3dColor.from_argb_int(255, 0, 200, 100),
            True,
            1.0,
            Sp3dColor.from_argb_int(255, 0, 100, 50),
        )
    ],
    [],
    name="sample",
)

# Translate, rotate around centroid, and scale around centroid.
obj.move(Sp3dV3D(2, 0, 0))
obj.rotate_in_place(Sp3dV3D(0, 1, 0).nor(), 45 * math.pi / 180)
obj.resize(2.0)
```

### Serialize and Restore `.sp3d` JSON (Python / Dart Interop)

```python
import json
from simple_3d import Sp3dObj

# Save (v22 camelCase format, directly readable by Dart simple_3d)
with open("model.sp3d", "w", encoding="utf-8") as f:
    json.dump(obj.to_dict(), f)

# Restore (auto-detects v21/v22 camelCase, v15 int colors, and legacy <= v20 snake_case)
with open("model.sp3d", encoding="utf-8") as f:
    restored = Sp3dObj.from_dict(json.load(f))
```

### Vector and Plane Angle Calculations

```python
from simple_3d import Sp3dV3D

a = Sp3dV3D(1, 0, 10)
b = Sp3dV3D(0, 1, 20)
plane_normal = Sp3dV3D(0, 0, 1)

# Signed angle in (-pi, pi] after projecting onto the plane defined by plane_normal
signed_rad = Sp3dV3D.signed_angle_on_plane(a, b, plane_normal)

# Unsigned angle in [0, pi]
unsigned_rad = Sp3dV3D.angle_on_plane(a, b, plane_normal)

# Projected vector and unit direction in the plane
projected = a.project_on_plane(plane_normal)
unit_dir = a.direction_on_plane(plane_normal)
```

## Detailed Reference

For complete class constructors, method signatures, and `.sp3d` JSON schema details, read [references/api.md](references/api.md).
