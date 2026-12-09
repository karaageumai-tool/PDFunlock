#!/usr/bin/env python3
"""
web/src/template.html と web/vendor/ の qpdf-wasm を1つにまとめ、
配布用の web/PDFロック解除ツール.html を作ります。

    python web/build.py

見た目（CSS）は web/style.css に分けてあります。配布するときは
PDFロック解除ツール.html と style.css を同じフォルダに置いてください
（ダブルクリックで開ける・オフラインOK・GitHub Pages等に置いてもOK）。
"""
import base64
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
VENDOR = HERE / "vendor"
OUT = HERE / "PDFロック解除ツール.html"

QPDF_NOTICE = """qpdf — Copyright (c) 2005-2024 Jay Berkenbilt and contributors
Licensed under the Apache License, Version 2.0
https://github.com/qpdf/qpdf  /  https://www.apache.org/licenses/LICENSE-2.0
"""


def main() -> None:
    template = (HERE / "src" / "template.html").read_text(encoding="utf-8")
    qpdf_js = (VENDOR / "qpdf.js").read_text(encoding="utf-8")
    wasm_b64 = base64.b64encode((VENDOR / "qpdf.wasm").read_bytes()).decode("ascii")
    license_text = QPDF_NOTICE + "\nqpdf-wasm:\n" + (VENDOR / "LICENSE-qpdf-wasm.txt").read_text(encoding="utf-8")

    if "</script" in qpdf_js.lower():
        raise SystemExit("qpdf.js に </script が含まれていて埋め込めません")

    html = (template
            .replace("__LICENSE_TEXT__", license_text.replace("&", "&amp;").replace("<", "&lt;"))
            .replace("__QPDF_WASM_B64__", wasm_b64)
            .replace("__QPDF_JS__", qpdf_js))
    OUT.write_text(html, encoding="utf-8", newline="\n")
    print(f"作成しました: {OUT}  ({OUT.stat().st_size / 1024 / 1024:.1f} MB)")


if __name__ == "__main__":
    main()
