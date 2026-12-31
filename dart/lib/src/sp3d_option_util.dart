/// (en) Internal utility functions for deep-copying and deep-comparing
/// option/others maps.
///
/// (ja) option / others マップのディープコピーおよび深い等価比較を行う
/// 内部ユーティリティ関数です。
Map<String, dynamic> deepCopyOptionMap(Map<String, dynamic> src) {
  return <String, dynamic>{
    for (final MapEntry<String, dynamic> entry in src.entries)
      entry.key: _deepCopyOptionValue(entry.value),
  };
}

dynamic _deepCopyOptionValue(dynamic value) {
  if (value is Map<String, dynamic>) {
    return deepCopyOptionMap(value);
  }
  if (value is Map) {
    return <dynamic, dynamic>{
      for (final MapEntry<dynamic, dynamic> entry in value.entries)
        entry.key: _deepCopyOptionValue(entry.value),
    };
  }
  if (value is List) {
    return <dynamic>[
      for (final dynamic item in value) _deepCopyOptionValue(item),
    ];
  }
  if (value is Set) {
    return <dynamic>{
      for (final dynamic item in value) _deepCopyOptionValue(item),
    };
  }
  return value;
}

bool deepEqualsOptionMap(Map<String, dynamic>? a, Map<String, dynamic>? b) {
  return _deepEqualsOptionValue(a, b);
}

bool _deepEqualsOptionValue(dynamic a, dynamic b) {
  if (identical(a, b)) return true;
  if (a is Map && b is Map) {
    if (a.length != b.length) return false;
    for (final dynamic key in a.keys) {
      if (!b.containsKey(key) || !_deepEqualsOptionValue(a[key], b[key])) {
        return false;
      }
    }
    return true;
  }
  if (a is List && b is List) {
    if (a.length != b.length) return false;
    for (int i = 0; i < a.length; i++) {
      if (!_deepEqualsOptionValue(a[i], b[i])) return false;
    }
    return true;
  }
  if (a is Set && b is Set) {
    if (a.length != b.length) return false;
    for (final dynamic item in a) {
      if (!b.any((dynamic other) => _deepEqualsOptionValue(item, other))) {
        return false;
      }
    }
    return true;
  }
  return a == b;
}
