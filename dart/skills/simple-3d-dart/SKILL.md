---
name: simple-3d-dart
description: "Create, transform, clean, and serialize 3D objects in Simple 3D Format (.sp3d) using the simple_3d Dart/Flutter package. Use when working with Sp3dObj, Sp3dFragment, Sp3dFace, Sp3dMaterial, Sp3dV3D, Sp3dPhysics, EnumSp3dDrawMode, or exchanging .sp3d JSON files with Python."
license: MIT
metadata:
  version: "18.0.0"
---

# simple-3d-dart

Use `package:simple_3d/simple_3d.dart` to construct, manipulate, and JSON-serialize 3D objects in Simple 3D Format (`.sp3d`) in Dart and Flutter applications. Starting from v18.0.0, the Dart and Python (`simple-3d`) packages share identical behavior and interoperable `.sp3d` JSON output.

## Data Model

`Sp3dObj` holds all data for a single 3D object in flat index-referenced lists:

- `vertices` (`List<Sp3dV3D>`): shared 3D vertex pool.
- `fragments` (`List<Sp3dFragment>`): logical parts grouping faces, particle flags (`isParticle`, `r`), touch flags (`isTouchable`), and per-part `physics`.
  - `faces` (`List<Sp3dFace>`): each face stores `vertexIndexList` (indices into `Sp3dObj.vertices`) and optional `materialIndex` (index into `Sp3dObj.materials`).
- `materials` (`List<Sp3dMaterial>`): fill/stroke `Color`, `strokeWidth`, optional `imageIndex` (index into `Sp3dObj.images`), and `textureCoordinates` (`List<Offset>?`).
- `images` (`List<Uint8List>`): PNG image byte buffers referenced by `Sp3dMaterial.imageIndex`.
- Metadata & rendering: `id`, `name`, `author`, `physics` (`Sp3dPhysics?`), `option` (`Map<String, dynamic>?`), `layerNum` (`int`, ascending draw order), `drawMode` (`EnumSp3dDrawMode.normal` or `EnumSp3dDrawMode.rect`).

## Guidelines

- **Import the public entrypoint only**: always import `package:simple_3d/simple_3d.dart` (do not import internal `src/*_list.dart` or `src/sp3d_option_util.dart` files).
- **Normalize rotation axes**: pass a unit vector (e.g., `axis.nor()`) to `rotate`, `rotated`, `rotateInPlace`, `rotateBy`, `rotatedBy`, and `Sp3dV3D.proj`. `Sp3dV3D.proj` asserts unit length in debug mode. Angles are always in **radians** (`degree * pi / 180`).
- **Distinguish mutating vs. non-mutating `Sp3dV3D` methods**:
  - Mutating (modify `this` in place and return `this`): `set`, `add`, `sub`, `mul`, `div`, `rotate`, `rotateBy`.
  - Non-mutating (return a new `Sp3dV3D`): `+`, `-`, `*`, `/`, `nor`, `norSafe`, `rotated`, `rotatedBy`, `projectOnPlane`, `directionOnPlane`, `ortho`, `deepCopy`, `copyWith`.
- **Use `norSafe()` for rendering/UI**: `nor()` returns a zero copy for exact zero vectors, while `norSafe(eps: 1e-6)` also guards against degenerate, sub-epsilon, and non-finite (`NaN`/`Infinity`) vectors by returning `Sp3dV3D(0, 0, 0)`.
- **Follow face winding order**: specify `Sp3dFace.vertexIndexList` counterclockwise from the upper-left. Use `reverse()` / `reversed()` or `reverseFt()` / `reversedFt()` (keeps the first vertex fixed) to flip winding. Note that `Sp3dV3D.surfaceNormal` returns the inverted Newell normal expected by `simple_3d_renderer`.
- **Keep `option` and `Sp3dPhysics.others` JSON-serializable**: only store JSON-compatible primitives, `List`, and `Map<String, dynamic>`. `deepCopy()` / `clone()` performs a recursive deep copy of `option` and `others`, and `Sp3dMaterial ==` compares `option` deeply.
- **Deduplicate materials when building meshes**: use `obj.addMaterialIfNeeded(material)` instead of `addMaterials` to reuse identical materials by content equality.
- **Clean up after deletions**: call `obj.cleaning()` after removing fragments or faces to drop unused vertices, materials, and images and compact all internal indices in place.
- **Extract sub-objects cleanly**: use `obj.clonePart(targetFragments)` to create a self-contained `Sp3dObj` with remapped vertex, material, and image indices.
- **Use particles for large atom/point simulations**: set `Sp3dFragment([Sp3dFace([vertexIdx], matIdx)], isParticle: true, r: radius)` so each particle needs only one vertex in memory and on disk. `resize` and `scale` move vertices only, so scale each particle's `r` separately.
- **Treat `Sp3dPhysics` units as application-defined**: keep `mass`, `velocity`, `angularVelocity`, `force`, `torque`, and time step mutually consistent. `force` and `torque` are per-timestep scratch buffers (zero, accumulate, integrate, zero).
- **Use `CloneableFile` for undo/redo**: `Sp3dObj` extends `CloneableFile` (`package:file_state_manager`); call `obj.clone()` or `obj.deepCopy()` whenever an independent snapshot is required.
- **Use companion packages when appropriate**: `simple_3d_renderer` for rendering, `util_simple_3d` for primitive mesh generation, `file_state_manager` for undo/redo stacks, and `convert_simple_3d` for format conversion.

## Common Patterns

### Create and Transform an Object

```dart
import 'dart:math';
import 'dart:ui';
import 'package:simple_3d/simple_3d.dart';

final obj = Sp3dObj(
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
      name: 'quad',
    ),
  ],
  [
    Sp3dMaterial(
      const Color.fromARGB(255, 0, 200, 100),
      true,
      1.0,
      const Color.fromARGB(255, 0, 100, 50),
    ),
  ],
  [],
  name: 'sample',
);

// Translate, rotate around centroid, and scale around centroid.
obj
  ..move(Sp3dV3D(2, 0, 0))
  ..rotateInPlace(Sp3dV3D(0, 1, 0).nor(), 45 * pi / 180)
  ..resize(2.0);
```

### Serialize and Restore `.sp3d` JSON (Dart / Python Interop)

```dart
import 'dart:convert';
import 'package:simple_3d/simple_3d.dart';

// Save (v22 camelCase format, compatible with Python simple-3d >= 17.2.0)
final String jsonStr = jsonEncode(obj.toDict());

// Restore (auto-detects v21/v22 camelCase, v15 int colors, and legacy <= v20 snake_case)
final Sp3dObj restored = Sp3dObj.fromDict(
  jsonDecode(jsonStr) as Map<String, dynamic>,
);
```

### Vector and Plane Angle Calculations

```dart
final a = Sp3dV3D(1, 0, 10);
final b = Sp3dV3D(0, 1, 20);
final planeNormal = Sp3dV3D(0, 0, 1);

// Signed angle in (-pi, pi] after projecting onto the plane defined by planeNormal
final double signedRad = Sp3dV3D.signedAngleOnPlane(a, b, planeNormal);

// Unsigned angle in [0, pi]
final double unsignedRad = Sp3dV3D.angleOnPlane(a, b, planeNormal);

// Projected vector and unit direction in the plane
final Sp3dV3D projected = a.projectOnPlane(planeNormal);
final Sp3dV3D unitDir = a.directionOnPlane(planeNormal);
```

## Detailed Reference

For complete class constructors, method signatures, and `.sp3d` JSON schema details, read [references/api.md](references/api.md).
