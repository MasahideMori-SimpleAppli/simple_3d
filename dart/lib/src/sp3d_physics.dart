import 'package:simple_3d/src/sp3d_option_util.dart';
import 'package:simple_3d/src/sp3d_v3d.dart';

///
/// (en)A class for managing parameters for physics operations.
/// (ja)物理演算のためのパラメータを管理するためのクラスです。
///
/// Author Masahide Mori
///
/// First edition creation date 2021-11-27 17:17:38
///
class Sp3dPhysics {
  static const String className = 'Sp3dPhysics';
  static const String version = '6';
  bool isLocked;
  double? mass;
  double? speed;
  Sp3dV3D? direction;
  Sp3dV3D? velocity;
  Sp3dV3D? rotateAxis;
  double? angularVelocity;
  double? angle;
  String? name;

  /// Accumulated force vector for the current timestep.
  ///
  /// This is a per-step scratch buffer: it should be zeroed at the start of
  /// each integration step, accumulated by force interactions, and read by
  /// the integrator to update [velocity].  It is not meaningful as persistent
  /// state and will typically be null in serialised data.
  ///
  /// The unit system is application-defined and must be consistent with
  /// [mass], [velocity], and the time step used by the integrator.
  Sp3dV3D? force;

  /// Accumulated torque vector for the current timestep.
  ///
  /// Same lifecycle as [force]: zero → accumulate → integrate → zero.
  /// Used for rigid-body angular acceleration: α = I⁻¹ · torque.
  ///
  /// The unit system is application-defined and must be consistent with
  /// the inertia tensor and time step used by the integrator.
  Sp3dV3D? torque;

  Map<String, dynamic>? others;

  /// Constructor
  /// * [isLocked] : If true, Treat it as a fixed object.
  /// * [mass] : The mass of the object. The unit is application-defined
  ///   (e.g. kg, g/mol, or any consistent unit).
  /// * [speed] : The speed of the object. The unit is application-defined
  ///   (e.g. m/s). Retained primarily for calculations.
  /// * [direction] : The direction (unit vector) of the object.
  ///   Retained primarily for calculations.
  /// * [velocity] : The velocity of the object. The unit is application-defined
  ///   and must be consistent with [mass] and the time step. Used for moving objects.
  /// * [rotateAxis] : The rotate axis of the object.
  /// * [angularVelocity] : The angular velocity of the object.
  ///   The unit is application-defined (e.g. rad/s or rad/tick).
  /// * [angle] : The rotated angle of the object (application-defined unit).
  /// * [name] : Name of the action.
  /// * [force] : Accumulated force buffer for the current timestep. Typically
  ///   left null; managed by the physics integrator each tick.
  /// * [torque] : Accumulated torque buffer for the current timestep. Typically
  ///   left null; managed by the physics integrator each tick.
  /// * [others] : Optional attributes that may be added for each app.
  Sp3dPhysics({
    this.isLocked = false,
    this.mass,
    this.speed,
    this.direction,
    this.velocity,
    this.rotateAxis,
    this.angularVelocity,
    this.angle,
    this.name,
    this.force,
    this.torque,
    this.others,
  });

  /// Deep copy the object.
  Sp3dPhysics deepCopy() {
    return Sp3dPhysics(
      isLocked: isLocked,
      mass: mass,
      speed: speed,
      direction: direction?.deepCopy(),
      velocity: velocity?.deepCopy(),
      rotateAxis: rotateAxis?.deepCopy(),
      angularVelocity: angularVelocity,
      angle: angle,
      name: name,
      force: force?.deepCopy(),
      torque: torque?.deepCopy(),
      others: others != null ? deepCopyOptionMap(others!) : null,
    );
  }

  /// Convert the object to a dictionary.
  Map<String, dynamic> toDict() {
    Map<String, dynamic> d = {};
    d['className'] = className;
    d['version'] = version;
    d['isLocked'] = isLocked;
    d['mass'] = mass;
    d['speed'] = speed;
    d['direction'] = direction?.toDict();
    d['velocity'] = velocity?.toDict();
    d['rotateAxis'] = rotateAxis?.toDict();
    d['angularVelocity'] = angularVelocity;
    d['angle'] = angle;
    d['name'] = name;
    d['force'] = force?.toDict();
    d['torque'] = torque?.toDict();
    d['others'] = others;
    return d;
  }

  /// 変換用
  static double _d(dynamic value) => (value as num).toDouble();

  /// Restore this object from the dictionary.
  /// * [src] : A dictionary made with toDict of this class.
  static Sp3dPhysics fromDict(Map<String, dynamic> src) {
    return Sp3dPhysics(
      isLocked: src['isLocked'],
      mass: src['mass'] != null ? _d(src['mass']) : null,
      speed: src['speed'] != null ? _d(src['speed']) : null,
      direction:
          src['direction'] != null ? Sp3dV3D.fromDict(src['direction']) : null,
      velocity:
          src['velocity'] != null ? Sp3dV3D.fromDict(src['velocity']) : null,
      rotateAxis: src['rotateAxis'] != null
          ? Sp3dV3D.fromDict(src['rotateAxis'])
          : null,
      angularVelocity:
          src['angularVelocity'] != null ? _d(src['angularVelocity']) : null,
      angle: src['angle'] != null ? _d(src['angle']) : null,
      name: src['name'],
      force: src['force'] != null ? Sp3dV3D.fromDict(src['force']) : null,
      torque: src['torque'] != null ? Sp3dV3D.fromDict(src['torque']) : null,
      others: src['others'],
    );
  }

  /// Convert the object to a dictionary.
  /// This is a compatibility call for older versions.
  Map<String, dynamic> toDictV14() {
    Map<String, dynamic> d = {};
    d['class_name'] = className;
    d['version'] = "4";
    d['is_locked'] = isLocked;
    d['mass'] = mass;
    d['speed'] = speed;
    d['direction'] = direction?.toDictV14();
    d['velocity'] = velocity?.toDictV14();
    d['rotate_axis'] = rotateAxis?.toDictV14();
    d['angular_velocity'] = angularVelocity;
    d['angle'] = angle;
    d['name'] = name;
    d['others'] = others;
    return d;
  }

  /// Restore this object from the dictionary.
  /// This is a compatibility call for older versions.
  /// * [src] : A dictionary made with toDict of this class.
  static Sp3dPhysics fromDictV14(Map<String, dynamic> src) {
    // after version 4
    String? mName;
    if (src.containsKey('name')) {
      mName = src['name'];
    }
    return Sp3dPhysics(
        isLocked: src['is_locked'],
        mass: src['mass'] != null ? _d(src['mass']) : null,
        speed: src['speed'] != null ? _d(src['speed']) : null,
        direction: src['direction'] != null
            ? Sp3dV3D.fromDictV14(src['direction'])
            : null,
        velocity: src['velocity'] != null
            ? Sp3dV3D.fromDictV14(src['velocity'])
            : null,
        rotateAxis: src['rotate_axis'] != null
            ? Sp3dV3D.fromDictV14(src['rotate_axis'])
            : null,
        angularVelocity: src['angular_velocity'] != null
            ? _d(src['angular_velocity'])
            : null,
        angle: src['angle'] != null ? _d(src['angle']) : null,
        name: mName,
        others: src['others']);
  }
}
