// cross/compare.py から Dart 版を動かすためのもの。
// 名前が _test.dart で終わらないため、通常の flutter test では実行されない。
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:simple_3d/simple_3d.dart';

void main() {
  test('cross driver', () {
    const input = String.fromEnvironment('CROSS_INPUT');
    const output = String.fromEnvironment('CROSS_OUTPUT');
    final List<dynamic> cases = jsonDecode(File(input).readAsStringSync());
    File(output)
        .writeAsStringSync(jsonEncode([for (final c in cases) _runCase(c)]));
  }, timeout: Timeout.none);
}

/// リストをベクトルにする。
Sp3dV3D _v(dynamic src) => Sp3dV3D(_d(src[0]), _d(src[1]), _d(src[2]));

/// 数値を double にする。
double _d(dynamic value) => (value as num).toDouble();

/// ベクトルをリストにする。
List<double> _out(Sp3dV3D v) => [v.x, v.y, v.z];

/// 1件分の結果をまとめて返す。
Map<String, dynamic> _runCase(Map<String, dynamic> c) {
  final Sp3dObj o = Sp3dObj.fromDict(c['obj']);
  final List<dynamic> ops = [for (final op in c['ops']) _runOp(o, op)];
  final Map<String, dynamic> v14 = o.toDictV14();
  return {
    'ops': ops,
    'dict': o.toDict(),
    'v14': v14,
    // 実際の読み込みと同じ型になるように、JSON を経由する。
    'restored': Sp3dObj.fromDict(jsonDecode(jsonEncode(v14))).toDict(),
    'vectors': _runVectors(c),
  };
}

/// ベクトルの計算の結果を返す。compare.py の run_vectors と対になる。
List<dynamic> _runVectors(Map<String, dynamic> c) {
  final Sp3dV3D a = _v(c['vectors'][0]);
  final Sp3dV3D b = _v(c['vectors'][1]);
  final Sp3dV3D n = _v(c['vectors'][2]);
  final Sp3dV3D axis = _v(c['axis']);
  final double radian = _d(c['radian']);
  return [
    a.len(),
    _out(a.nor()),
    _out(a.norSafe()),
    Sp3dV3D.dot(a, b),
    _out(Sp3dV3D.cross(a, b)),
    Sp3dV3D.dist(a, b),
    Sp3dV3D.angle(a, b),
    Sp3dV3D.signedAngle(a, b, n),
    Sp3dV3D.signedAngleOnPlane(a, b, n),
    Sp3dV3D.angleOnPlane(a, b, n),
    _out(a.projectOnPlane(n)),
    _out(a.directionOnPlane(n)),
    _out(Sp3dV3D.proj(a, axis)),
    _out(a.rotated(axis, radian)),
    _out(a.rotatedBy(b, axis, radian)),
    _out(Sp3dV3D.surfaceNormal([a, b, n])),
    _out(Sp3dV3D.surfaceNormal([a, b, n, axis])),
    _out(Sp3dV3D.ave([a, b, n])),
    _out(Sp3dV3D.ave([])),
  ];
}

/// 操作を1つ実行し、戻り値のある操作はその値を返す。compare.py の run_op と対になる。
dynamic _runOp(Sp3dObj o, List<dynamic> op) {
  final String name = op[0];
  if (name.startsWith('fragment')) {
    return _runFragmentOp(o, _fragment(o, op[1]), op);
  }
  if (name.startsWith('face')) {
    final List<Sp3dFace> faces = _fragment(o, op[1]).faces;
    if (faces.isEmpty) return null;
    return _runFaceOp(o, faces[(op[2] as int) % faces.length], op);
  }
  switch (name) {
    case 'move':
      o.move(_v(op[1]));
      return null;
    case 'moveSelf':
      o.move(_vertex(o, op[1]));
      return null;
    case 'rotate':
      o.rotate(_v(op[1]), _d(op[2]));
      return null;
    case 'rotateInPlace':
      o.rotateInPlace(_v(op[1]), _d(op[2]));
      return null;
    case 'rotateBy':
      o.rotateBy(_v(op[1]), _v(op[2]), _d(op[3]));
      return null;
    case 'resize':
      o.resize(_d(op[1]));
      return null;
    case 'getCenter':
      return _out(o.getCenter());
    case 'reverse':
      o.reverse();
      return null;
    case 'cleaning':
      o.cleaning();
      return null;
    case 'merge':
      o.merge(Sp3dObj.fromDict(op[1]));
      return null;
    case 'clonePart':
      return o.clonePart([for (final i in op[1]) _fragment(o, i)]).toDict();
    case 'addSelf':
      return [
        o.addVertices(o.vertices),
        o.addMaterials(o.materials),
        o.addImages(o.images),
      ];
    case 'copyMaterial':
      if (o.materials.isEmpty) return null;
      final Sp3dMaterial m = o.materials[(op[1] as int) % o.materials.length];
      return [
        o.addMaterialIfNeeded(m.deepCopy()),
        o.addMaterialIfNeeded(m.copyWith(name: 'copied')),
      ];
    default:
      throw ArgumentError(name);
  }
}

/// 部品への操作を実行する。
dynamic _runFragmentOp(Sp3dObj o, Sp3dFragment t, List<dynamic> op) {
  switch (op[0]) {
    case 'fragmentMove':
      t.move(o, _v(op[2]));
      return null;
    case 'fragmentMoveSelf':
      t.move(o, _vertex(o, op[2]));
      return null;
    case 'fragmentRotate':
      t.rotate(o, _v(op[2]), _d(op[3]));
      return null;
    case 'fragmentRotateInPlace':
      t.rotateInPlace(o, _v(op[2]), _d(op[3]));
      return null;
    case 'fragmentRotateBy':
      t.rotateBy(_v(op[2]), o, _v(op[3]), _d(op[4]));
      return null;
    case 'fragmentScale':
      t.scale(_v(op[2]), o, _d(op[3]));
      return null;
    case 'fragmentGetCenter':
      return _out(t.getCenter(o));
    default:
      throw ArgumentError(op[0]);
  }
}

/// 面への操作を実行する。
dynamic _runFaceOp(Sp3dObj o, Sp3dFace t, List<dynamic> op) {
  switch (op[0]) {
    case 'faceMove':
      t.move(o, _v(op[3]));
      return null;
    case 'faceMoveSelf':
      t.move(o, _vertex(o, op[3]));
      return null;
    case 'faceRotate':
      t.rotate(o, _v(op[3]), _d(op[4]));
      return null;
    case 'faceRotateInPlace':
      t.rotateInPlace(o, _v(op[3]), _d(op[4]));
      return null;
    case 'faceRotateBy':
      t.rotateBy(_v(op[3]), o, _v(op[4]), _d(op[5]));
      return null;
    case 'faceGetCenter':
      return _out(t.getCenter(o));
    case 'faceReverseFt':
      t.reverseFt();
      return null;
    default:
      throw ArgumentError(op[0]);
  }
}

/// 番号を要素数で割った余りの部品を返す。
Sp3dFragment _fragment(Sp3dObj o, int i) => o.fragments[i % o.fragments.length];

/// 番号を要素数で割った余りの頂点を返す。
Sp3dV3D _vertex(Sp3dObj o, int i) => o.vertices[i % o.vertices.length];
