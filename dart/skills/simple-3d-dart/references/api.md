# simple_3d (Dart) API Reference

Import entrypoint: `import 'package:simple_3d/simple_3d.dart';`

## Sp3dObj (`extends CloneableFile`)

Top-level container for a single `.sp3d` object (format `version = '22'`).

```dart
Sp3dObj(
  List<Sp3dV3D> vertices,
  List<Sp3dFragment> fragments,
  List<Sp3dMaterial> materials,
  List<Uint8List> images, {
  String? id,
  String? name,
  String? author,
  Sp3dPhysics? physics,
  Map<String, dynamic>? option,
  int layerNum = 0,
  EnumSp3dDrawMode drawMode = EnumSp3dDrawMode.normal,
})
```

### Methods

- `Sp3dObj clone()` / `Sp3dObj deepCopy()`: full deep copy including nested `option` maps and `images`.
- `Map<String, dynamic> toDict()` / `factory Sp3dObj.fromDict(Map<String, dynamic> src)`: current camelCase JSON format (v21+; `fromDict` auto-dispatches `version <= 20` to `Sp3dObj.fromDictV14`).
- `Map<String, dynamic> toDictV14()` / `Sp3dObj.fromDictV14(Map<String, dynamic> src)`: legacy snake_case compatibility format (`version = '20'`). `force` and `torque` of `Sp3dPhysics` are not written.
- `Sp3dObj move(Sp3dV3D v)`: translates all vertices in place (safe even if `v` is one of `vertices`).
- `Sp3dObj rotate(Sp3dV3D norAxis, double radian)`: rotates all vertices around the origin.
- `Sp3dObj rotateInPlace(Sp3dV3D norAxis, double radian)`: rotates all vertices around `getCenter()`.
- `Sp3dObj rotateBy(Sp3dV3D center, Sp3dV3D norAxis, double radian)`: rotates all vertices around `center`.
- `Sp3dObj resize(double mag)`: scales all vertices relative to `getCenter()`; particle radii (`r`) do not change.
- `Sp3dV3D getCenter()`: mean of `vertices` (`Sp3dV3D.zero()` if empty).
- `Sp3dObj merge(Sp3dObj other)`: deep-copies `other`, offsets its indices, and appends its elements to `this` (preserves `this` metadata).
- `void reverse()` / `Sp3dObj reversed()`: reverses face winding across all fragments.
- `Sp3dObj setIsTouchableFlags(bool isTouchable)`: sets `isTouchable` on all fragments.
- `List<int> addVertices(List<Sp3dV3D> v)` / `List<int> addMaterials(List<Sp3dMaterial> m)` / `List<int> addImages(List<Uint8List> images)`: appends elements and returns their new indices.
- `int addMaterialIfNeeded(Sp3dMaterial m)`: returns existing index if an equal material exists (deep equality), otherwise appends and returns the new index.
- `Sp3dObj cleaning()`: removes unused images, materials, and vertices and remaps all internal indices in place.
- `Sp3dObj clonePart(List<Sp3dFragment> targets)`: returns a new `Sp3dObj` containing deep copies of `targets` and only their referenced vertices, materials, and images, with remapped indices.

## Sp3dFragment

```dart
Sp3dFragment(
  List<Sp3dFace> faces, {
  bool isParticle = false,
  double r = 0,
  Sp3dPhysics? physics,
  bool isTouchable = true,
  String? name,
  Map<String, dynamic>? option,
})
```

### Methods

- `Sp3dFragment deepCopy()`
- `Map<String, dynamic> toDict()` / `static Sp3dFragment fromDict(Map<String, dynamic> src)`
- `Map<String, dynamic> toDictV14()` / `static Sp3dFragment fromDictV14(Map<String, dynamic> src)`
- `Sp3dFragment move(Sp3dObj parent, Sp3dV3D v)`
- `Sp3dFragment rotate(Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dFragment rotateInPlace(Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dFragment rotateBy(Sp3dV3D center, Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dFragment scale(Sp3dV3D bp, Sp3dObj parent, double mag)`: scales vertices relative to `bp`; `r` does not change.
- `Sp3dV3D getCenter(Sp3dObj parent)`: mean of unique vertices referenced by this fragment.
- `void reverse()` / `Sp3dFragment reversed()`
- `List<int> getUniqueVerticesIndexes()` / `List<int> getUniqueMaterialIndexes()`: deduplicated in first-appearance order.
- `void updateVerticesIndexes(Map<int, int> updateMap)` / `void updateMaterialIndexes(Map<int, int> updateMap)`

All transform methods operate once per unique vertex index so shared vertices are never transformed multiple times.

## Sp3dFace

```dart
Sp3dFace(List<int> vertexIndexList, int? materialIndex)
```

### Methods

- `Sp3dFace deepCopy()`
- `Map<String, dynamic> toDict()` / `static Sp3dFace fromDict(Map<String, dynamic> src)`
- `Map<String, dynamic> toDictV14()` / `static Sp3dFace fromDictV14(Map<String, dynamic> src)`
- `List<Sp3dV3D> getVertices(Sp3dObj obj)`
- `void reverse()` / `Sp3dFace reversed()`: reverses `vertexIndexList` when length > 2.
- `void reverseFt()` / `Sp3dFace reversedFt()`: reverses `vertexIndexList` after index 0 when length > 2.
- `Sp3dFace move(Sp3dObj parent, Sp3dV3D v)`
- `Sp3dFace rotate(Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dFace rotateInPlace(Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dFace rotateBy(Sp3dV3D center, Sp3dObj parent, Sp3dV3D norAxis, double radian)`
- `Sp3dV3D getCenter(Sp3dObj parent)`: mean of unique vertices in `vertexIndexList`.
- `void updateVerticesIndexes(Map<int, int> updateMap)` / `void updateMaterialIndexes(Map<int, int> updateMap)`

## Sp3dMaterial

```dart
Sp3dMaterial(
  Color bg,
  bool isFill,
  double strokeWidth,
  Color strokeColor, {
  int? imageIndex,
  List<Offset>? textureCoordinates,
  String? name,
  Map<String, dynamic>? option,
})
```

- `textureCoordinates`: 3 points for a triangle or 6 points (two triangles) for a quad, counterclockwise.
- `Sp3dMaterial deepCopy()` / `Sp3dMaterial copyWith(...)`: copies `bg`, `strokeColor`, `textureCoordinates`, and deep-copies `option` when omitted.
- `Map<String, dynamic> toDict({required int version})` / `static Sp3dMaterial fromDict(Map<String, dynamic> src, int version)`: `version == 1` uses `[0..255]` int ARGB, `version >= 2` uses `[0.0..1.0]` float ARGB.
- `Map<String, dynamic> toDictV14()` / `static Sp3dMaterial fromDictV14(Map<String, dynamic> src)`
- `void updateImageIndexes(Map<int, int> updateMap)`
- Implements deep `operator ==` and consistent `hashCode` (including nested `option` maps/lists).

## Sp3dV3D

```dart
Sp3dV3D(double x, double y, double z)
factory Sp3dV3D.zero() // (0, 0, 0)
```

### Operators & Mutators

- Non-mutating operators: `+`, `-`, `* (num)`, `/ (num)`, `==`, `hashCode`, `toString()` (`'[$x,$y,$z]'`).
- Mutating methods (return `this`): `set(v)`, `add(v)`, `sub(v)`, `mul(scalar)`, `div(scalar)`, `rotate(norAxis, radian)`, `rotateBy(center, norAxis, radian)`.
- Copying: `deepCopy()`, `copyWith({double? x, double? y, double? z})`.

### Vector & Geometry Functions

- `double len()`
- `Sp3dV3D nor()` / `Sp3dV3D norSafe({double eps = 1e-6})`
- `static double dot(a, b)` / `double dotTo(other)`
- `static Sp3dV3D cross(a, b)` / `Sp3dV3D crossTo(other)`
- `static double dist(a, b)` / `double distTo(other)`
- `static double angle(a, b)` / `double angleTo(other)`: unsigned `[0, pi]`, returns `0.0` if either vector is zero.
- `static double signedAngle(a, b, normal)`: signed `(-pi, pi]` around `normal` (right-hand rule), returns `0.0` if any input is zero.
- `static double signedAngleOnPlane(a, b, normal)`: signed `(-pi, pi]` after projecting onto the plane of `normal`.
- `static double angleOnPlane(a, b, normal)`: unsigned `[0, pi]` after projecting onto the plane of `normal`.
- `Sp3dV3D projectOnPlane(normal)`: returns a copy of `this` if `normal` is zero.
- `Sp3dV3D directionOnPlane(normal)`: unit projected direction or `Sp3dV3D.zero()`.
- `static Sp3dV3D proj(v, norV)`: projection onto normalized `norV` (asserts unit length in debug mode).
- `Sp3dV3D rotated(norAxis, radian)` / `Sp3dV3D rotatedBy(center, norAxis, radian)`
- `static Sp3dV3D surfaceNormal(List<Sp3dV3D> face)`: unnormalized surface normal (inverted Newell convention).
- `bool isZero()` / `Sp3dV3D ortho()` / `static Sp3dV3D ave(List<Sp3dV3D> v)` (`Sp3dV3D.zero()` for empty list) / `bool equals(Sp3dV3D other, double eRange)`.

## Sp3dPhysics

```dart
Sp3dPhysics({
  bool isLocked = false,
  double? mass,
  double? speed,
  Sp3dV3D? direction,
  Sp3dV3D? velocity,
  Sp3dV3D? rotateAxis,
  double? angularVelocity,
  double? angle,
  String? name,
  Sp3dV3D? force,
  Sp3dV3D? torque,
  Map<String, dynamic>? others,
})
```

Supports `deepCopy()`, `toDict()` / `fromDict(src)` (version `'6'`), and `toDictV14()` / `fromDictV14(src)`.

## EnumSp3dDrawMode

- `EnumSp3dDrawMode.normal`: standard 3D polygon rendering.
- `EnumSp3dDrawMode.rect`: fast 2D rectangle mode (e.g., scatter plots).

## `.sp3d` JSON Format (v22)

```json
{
  "className": "Sp3dObj",
  "version": "22",
  "vertices": { "className": "Sp3dV3DList", "version": "1", "v": [{ "x": 0.0, "y": 0.0, "z": 0.0 }] },
  "fragments": {
    "className": "Sp3dFragmentList",
    "version": "1",
    "fragment": [
      {
        "faces": { "className": "Sp3dFaceList", "version": "1", "face": [{ "vertexIndexList": [0], "materialIndex": 0 }] },
        "isParticle": true,
        "r": 1.0,
        "physics": null,
        "isTouchable": true,
        "name": null,
        "option": null
      }
    ]
  },
  "materials": {
    "className": "Sp3dMaterialList",
    "version": "2",
    "material": [
      {
        "bg": [1.0, 0.0, 1.0, 0.0],
        "isFill": true,
        "strokeWidth": 1.0,
        "strokeColor": [1.0, 0.0, 1.0, 0.0],
        "imageIndex": null,
        "textureCoordinates": null,
        "name": null,
        "option": null
      }
    ]
  },
  "images": [],
  "id": null,
  "name": null,
  "author": null,
  "physics": null,
  "option": null,
  "layerNum": 0,
  "drawMode": "normal"
}
```
