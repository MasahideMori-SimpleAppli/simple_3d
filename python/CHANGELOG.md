# Changelog

## [18.0.0] - 2026-12-31

### Fixed
- `Sp3dObj`: `cleaning` could shift `image_index` multiple times when a material was shared by multiple faces.
- `Sp3dObj`: `add_vertices`, `add_materials`, and `add_images` never finished when this object's own
  non-empty list was passed.
- `Sp3dFragment`: `move`, `rotate`, `rotate_in_place`, `rotate_by`, and `scale` transformed vertices shared by
  multiple faces more than once.
  - `get_center` and the rotation center of `rotate_in_place` are now the average of the unique vertices,
    so the result changes for fragments with shared vertices.
- `Sp3dFace`: `move`, `rotate`, `rotate_in_place`, and `rotate_by` transformed a vertex more than once when its
  index was duplicated in the face.
- `Sp3dObj`, `Sp3dFragment`, `Sp3dFace`: the movement amount of `move` changed partway through when one of the
  target vertices was passed as the argument.
- `Sp3dV3D`: `angle`, `angle_to`, and `angle_on_plane` could raise `ValueError` due to rounding errors.
- `Sp3dColor`: `to_argb_int` rounded halves to the nearest even number, unlike the Dart version.
- `Sp3dFragment`: `get_unique_vertices_indexes` and `get_unique_material_indexes` did not keep the order of
  appearance, so the order of the vertices and materials of `Sp3dObj.clone_part` could differ from the Dart version.
- `Sp3dObj`, `Sp3dFragment`, `Sp3dMaterial`, `Sp3dPhysics`: `deep_copy` and `Sp3dMaterial.copy_with` shared the
  containers nested in `option` and `others` with the original.
- `Sp3dMaterial`: `hash` raised `TypeError` if `option` contained a nested container.
- `Sp3dMaterial`: `from_dict` and `from_dict_v14` did not convert `texture_coordinates` to `float`, and raised
  `IndexError` for an odd number of values.
- `Sp3dObj`: `from_dict` raised an error if `version` was `None` or a string such as `"9.0"`.
- `Sp3dPhysics`, `Sp3dFace`: `from_dict` (and `Sp3dFace.from_dict_v14`) raised `KeyError` if an optional key was missing.

### Added
- `Sp3dObj`: `from_dict_v14` is now public.
- An Agent Skill for AI coding assistants (`simple-3d-python`), included in the package.

### Changed
- `Sp3dFace`: `get_center` and the rotation center of `rotate_in_place` are now the average of the unique vertices,
  so the result changes for faces with duplicated indexes.
- `Sp3dPhysics`: the constructor now converts `mass`, `speed`, `angular_velocity`, and `angle` to `float`.
- `Sp3dV3D`: `angle` and `angle_to` now return `0` if either vector has zero length, and `ave` returns a zero
  vector for an empty list, instead of raising `ZeroDivisionError`.
- The source code has moved to the `python` directory of the
  [simple_3d](https://github.com/MasahideMori-SimpleAppli/simple_3d) repository.

## [17.3.1] - 2026-04-30

### Fixed
- `Sp3dPhysics`: `from_dict` and `from_dict_v14` now safely convert `mass`, `speed`,
  `angular_velocity`, and `angle` to `float` to handle JSON-decoded integer values correctly.

## [17.3.0] - 2026-04-12

### Added
- `Sp3dPhysics`: added `force` (`Sp3dV3D | None`) and `torque` (`Sp3dV3D | None`) fields (version `"6"`).
  - Per-step scratch buffers: zero → accumulate forces/torques → integrate → zero each tick.
  - Included in `to_dict()` / `from_dict()` and `deep_copy()`.
  - Unit system is application-defined; must be consistent with `mass`, `velocity`, inertia tensor, and the simulation time step.

## [17.2.0] - 2026-04-01

### Added
- Initial Python port of `simple_3d` (Dart version 17.2.0).
- `Sp3dV3D`, `Sp3dObj`, `Sp3dFragment`, `Sp3dFace`, `Sp3dMaterial`, `Sp3dColor`, `Sp3dPhysics`, `EnumSp3dDrawMode`.
- Full JSON serialization (`to_dict` / `from_dict`) compatible with Dart version 21+.
- Backward-compatible serialization (`to_dict_v14` / `from_dict_v14`) for Dart versions ≤ 20.
