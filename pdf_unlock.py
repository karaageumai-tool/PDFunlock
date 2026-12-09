#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF ロック解除ツール
--------------------------------
できること：
  ・「印刷禁止 / コピー禁止 / 編集禁止」などの制限（権限パスワード）を
    パスワードを知らなくても解除します。
  ・開くときにパスワードが要るPDFは、あなたが知っている／思い出した
    パスワードを入力すれば、以後パスワード無しで開ける形に変換します。

できないこと：
  ・開くためのパスワードを「総当たりで破る」ことはしません（他人のPDFを
    勝手に開くための機能は入っていません）。自分のファイルにお使いください。

使い方：
  1) このファイルをダブルクリック（またはターミナルで  python3 pdf_unlock.py ）
  2) 「PDFを選ぶ」ボタンでファイルを選択（複数可）
  3) 「ロック解除」を押す
  → 同じフォルダに「元のファイル名_unlocked.pdf」ができます

必要なもの： Python 3 と pikepdf
   インストール： pip install pikepdf
"""

import os
import sys

try:
    import pikepdf
except ImportError:
    msg = (
        "pikepdf が入っていません。\n\n"
        "ターミナル（コマンドプロンプト）で次を実行してください：\n"
        "    pip install pikepdf\n"
    )
    try:
        import tkinter as tk
        from tkinter import messagebox
        r = tk.Tk(); r.withdraw()
        messagebox.showerror("準備が必要です", msg)
    except Exception:
        print(msg)
    sys.exit(1)


def unlock_pdf(in_path: str, out_path: str, password: str = "") -> str:
    """1ファイルを解除。戻り値は結果メッセージ。例外は呼び出し側で処理。"""
    # まず制限のみ（開くパスワード無し）のPDFとして開けるか試す
    try:
        pdf = pikepdf.Pdf.open(in_path)
    except pikepdf.PasswordError:
        # 開くパスワードが必要 → 入力されたものを使う
        if not password:
            raise pikepdf.PasswordError("open-password-required")
        pdf = pikepdf.Pdf.open(in_path, password=password)

    # encryption を指定せずに保存すると、暗号化と全制限が外れる
    pdf.save(out_path)
    pdf.close()
    return out_path


def make_out_path(in_path: str) -> str:
    base, ext = os.path.splitext(in_path)
    out = f"{base}_unlocked{ext or '.pdf'}"
    n = 1
    while os.path.exists(out):
        out = f"{base}_unlocked({n}){ext or '.pdf'}"
        n += 1
    return out


# ---------- CLI モード ----------
def run_cli(paths):
    for p in paths:
        try:
            out = make_out_path(p)
            unlock_pdf(p, out)
            print(f"[OK] {os.path.basename(p)} → {os.path.basename(out)}")
        except pikepdf.PasswordError:
            pw = input(f"'{os.path.basename(p)}' は開くのにパスワードが必要です。パスワードを入力（分からなければ空Enterでスキップ）: ")
            if not pw:
                print(f"[スキップ] {os.path.basename(p)}")
                continue
            try:
                out = make_out_path(p)
                unlock_pdf(p, out, password=pw)
                print(f"[OK] {os.path.basename(p)} → {os.path.basename(out)}")
            except Exception as e:
                print(f"[失敗] {os.path.basename(p)}: {e}")
        except Exception as e:
            print(f"[失敗] {os.path.basename(p)}: {e}")


# ---------- GUI モード ----------
def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog, scrolledtext

    root = tk.Tk()
    root.title("PDF ロック解除ツール")
    root.geometry("560x420")

    selected = []

    frm = tk.Frame(root, padx=16, pady=12)
    frm.pack(fill="both", expand=True)

    tk.Label(frm, text="PDFの制限（印刷・コピー・編集禁止）を解除します",
             font=("", 12, "bold")).pack(anchor="w")
    tk.Label(frm, text="自分のファイルにお使いください。開くためのパスワードは総当たりしません。",
             fg="#666").pack(anchor="w", pady=(0, 8))

    log = scrolledtext.ScrolledText(frm, height=12, font=("", 10))
    log.pack(fill="both", expand=True, pady=8)

    def say(t):
        log.insert("end", t + "\n")
        log.see("end")
        root.update()

    def choose():
        nonlocal selected
        files = filedialog.askopenfilenames(
            title="PDFを選ぶ", filetypes=[("PDF", "*.pdf"), ("すべて", "*.*")])
        if files:
            selected = list(files)
            say(f"{len(selected)} 件を選びました。")

    def process():
        if not selected:
            messagebox.showinfo("お知らせ", "先に「PDFを選ぶ」でファイルを選んでください。")
            return
        ok = 0
        for p in selected:
            name = os.path.basename(p)
            try:
                out = make_out_path(p)
                unlock_pdf(p, out)
                say(f"✓ {name} → {os.path.basename(out)}")
                ok += 1
            except pikepdf.PasswordError:
                pw = simpledialog.askstring(
                    "開くパスワードが必要です",
                    f"「{name}」は開くのにパスワードが必要です。\n"
                    "ご自身が知っている／思い出したパスワードを入力してください\n"
                    "（分からなければ空のままOK＝スキップ）：",
                    show="*", parent=root)
                if not pw:
                    say(f"— スキップ: {name}")
                    continue
                try:
                    out = make_out_path(p)
                    unlock_pdf(p, out, password=pw)
                    say(f"✓ {name} → {os.path.basename(out)}")
                    ok += 1
                except Exception as e:
                    say(f"✗ 失敗: {name}（パスワード違い等）")
            except Exception as e:
                say(f"✗ 失敗: {name}: {e}")
        say(f"完了：{ok}/{len(selected)} 件を解除しました。")
        if ok:
            messagebox.showinfo("完了", f"{ok} 件を解除しました。\n元ファイルと同じフォルダに保存しています。")

    btns = tk.Frame(frm)
    btns.pack(fill="x")
    tk.Button(btns, text="① PDFを選ぶ", command=choose, width=16).pack(side="left")
    tk.Button(btns, text="② ロック解除", command=process, width=16,
              bg="#2d7", activebackground="#2d7").pack(side="left", padx=8)

    say("使い方： ①PDFを選ぶ → ②ロック解除 を押す")
    root.mainloop()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a.lower().endswith(".pdf")]
    if args:
        run_cli(args)
    else:
        run_gui()
