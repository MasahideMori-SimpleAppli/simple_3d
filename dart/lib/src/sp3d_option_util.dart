/// (en) Returns a deep copy of an option / others map.
/// The types of nested lists and sets, such as `List<int>` and `Uint8List`,
/// are kept. Nested maps become `Map<String, dynamic>` or
/// `Map<dynamic, dynamic>`, and lists and sets that cannot hold such a map
/// become `List<dynamic>` and `Set<dynamic>`.
/// Values other than maps, lists, and sets are not copied.
///
/// (ja) option / others マップのディープコピーを返します。
/// 入れ子のリストとセットの型（`List<int>` や `Uint8List` など）は維持されます。
/// 入れ子のマップは `Map<String, dynamic>` または `Map<dynamic, dynamic>` になり、
/// そのマップを格納できない型のリストとセットは、`List<dynamic>` と
/// `Set<dynamic>` になります。
/// マップ、リスト、セット以外の値は複製されません。
///
/// * [src] : The map to copy.
Map<String, dynamic> deepCopyOptionMap(Map<String, dynamic> src) {
  return <String, dynamic>{
    for (final MapEntry<String, dynamic> entry in src.entries)
      entry.key: _deepCopyOptionValue(entry.value),
  };
}

/// Returns a deep copy of a value in an option / others map.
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
    final List<dynamic> items = <dynamic>[
      for (final dynamic item in value) _deepCopyOptionValue(item),
    ];
    // sublist は元のリストの型を維持する。
    final List<dynamic> typed = value.sublist(0);
    try {
      for (int i = 0; i < items.length; i++) {
        typed[i] = items[i];
      }
      return typed;
    } on TypeError {
      return items;
    }
  }
  if (value is Set) {
    final Set<dynamic> items = <dynamic>{
      for (final dynamic item in value) _deepCopyOptionValue(item),
    };
    // toSet は元のセットの型を維持する。
    final Set<dynamic> typed = value.toSet()..clear();
    try {
      items.forEach(typed.add);
      return typed;
    } on TypeError {
      return items;
    }
  }
  return value;
}

/// (en) Returns true if two option / others maps are equal, including the
/// contents of nested maps, lists, and sets.
///
/// (ja) 2つの option / others マップが、入れ子のマップ、リスト、セットの
/// 中身も含めて等しい場合に true を返します。
///
/// * [a] : The first map.
/// * [b] : The second map.
bool deepEqualsOptionMap(Map<String, dynamic>? a, Map<String, dynamic>? b) {
  return _deepEqualsOptionValue(a, b);
}

/// Returns true if two values in option / others maps are equal.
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
