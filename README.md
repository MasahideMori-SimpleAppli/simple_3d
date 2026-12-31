# simple_3d

(ja) 日本語の説明は、下の[日本語](#日本語)にあります。

Simple 3D Format is a file format that makes it easy for non-experts to handle 3D objects.
There are a Dart (Flutter) version and a Python version, and files can be exchanged between them.

- `dart/`: the Dart package ([pub.dev](https://pub.dev/packages/simple_3d)). See [dart/README.md](dart/README.md).
- `python/`: the Python package (`simple-3d`). See [python/README.md](python/README.md).
- `check.py`: runs the tests of both packages and compares their results.
- `cross/`: the program that compares the results of both packages.

From version 17.3.2, both packages are updated together, and the same version number means the same behavior.

## 日本語

Simple 3D Format は、3次元オブジェクトを専門家以外でも手軽に扱えるようにするためのファイル・フォーマットです。
Dart（Flutter）版と Python版があり、相互にファイルをやり取りできます。

- `dart/`: Dart のパッケージ（[pub.dev](https://pub.dev/packages/simple_3d)）。使い方は [dart/README_JA.md](dart/README_JA.md)
- `python/`: Python のパッケージ（`simple-3d`）。使い方は [python/README_JA.md](python/README_JA.md)
- `check.py`: 両方の試験と、両言語の結果の比較をまとめて行うもの
- `cross/`: 両言語の結果を比べるプログラム

バージョン 17.3.2 以降は両方を同時に更新し、同じバージョン番号であれば同じ動作になるようにします。

## License

This software is released under the MIT License, see LICENSE file.
