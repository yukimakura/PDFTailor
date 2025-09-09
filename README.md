# PDF Tailor ✂️

![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)

**PDF Tailor** は、PDFページを直感的に編集するための使いやすいデスクトップアプリケーションです。グラフィカルユーザーインターフェースにより、PDFドキュメントのページを視覚的に並べ替えたり、回転させたり、削除したりして、ニーズに合わせて調整できます。

---

<!-- ここにアプリケーションのスクリーンショットやGIFを追加すると良いでしょう！ -->
<!-- 例: ![アプリのスクリーンショット](path/to/screenshot.png) -->

## ✨ 主な機能

-   **PDFを開く**: ローカルマシンから任意のPDFファイルを読み込みます。
-   **サムネイル表示**: PDFの全ページをスクロール可能なリストでサムネイルとして表示します。
-   **ページプレビュー**: サムネイルを選択すると、ページの大きなプレビューが表示されます。
-   **ページの並べ替え**: ページを上下に簡単に移動して、順序を変更できます。
-   **ページの回転**: ページを時計回りまたは反時計回りに90度回転させます。
-   **ページの削除**: 不要なページをワンクリックで削除します。
-   **名前を付けて保存**: 編集したPDFを新しいファイルとして保存し、元のファイルはそのまま残します。
-   **キーボードショートカット**: `Delete` または `Backspace` キーを使用して、選択したページを素早く削除できます。

## 🚀 はじめに

### 前提条件

-   Python 3.x

### インストールと実行

1.  **リポジトリをクローンします:**
    ```bash
    git clone https://github.com/your-username/pdf-tailor-py.git
    cd pdf-tailor-py
    ```

2.  **依存関係をインストールします:**
    仮想環境を使用することをお勧めします。
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windowsの場合: `venv\Scripts\activate`
    pip install -r requirements.txt
    ```

3.  **アプリケーションを実行します:**
    ```bash
    python pdf_editor.py
    ```

## 🛠️ 使用ライブラリ

-   [Tkinter](https://docs.python.org/3/library/tkinter.html) - Tcl/Tk GUIツールキットへの標準Pythonインターフェース。
-   [Pikepdf](https://github.com/pikepdf/pikepdf) - コアPDF操作（並べ替え、回転、保存）用。
-   [PyMuPDF (fitz)](https://github.com/pymupdf/PyMuPDF) - サムネイルとプレビュー用のPDFページを画像としてレンダリングするため。
-   [Pillow](https://python-pillow.org/) - 親しみやすいPILフォーク、画像操作に使用。

## 📄 ライセンス

このプロジェクトはMITライセンスの下でライセンスされています。詳細については[LICENSE](LICENSE)ファイルを参照してください。

