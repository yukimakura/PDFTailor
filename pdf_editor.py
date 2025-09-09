import tkinter as tk
from tkinter import filedialog, messagebox
import pikepdf
import fitz  # PyMuPDF
from PIL import Image, ImageTk
from io import BytesIO

# --- 定数 ---
THUMBNAIL_WIDTH = 120
THUMBNAIL_HEIGHT = 170
PREVIEW_WIDTH = 420
PREVIEW_HEIGHT = 594
BG_COLOR = "#F0F0F0"
SELECTED_COLOR = "#0078D7"

class PdfEditorApp:
    """PDFページ編集GUIアプリケーション"""

    def __init__(self, root):
        self.root = root
        self.root.title("PDFページエディタ")
        self.root.geometry("800x650")
        self.root.configure(bg=BG_COLOR)

        # PDFデータ関連の変数を初期化
        self.pdf_path = None
        self.pdf_doc_pike = None
        self.pdf_doc_fitz = None
        self.page_thumbnails = []  # PhotoImageオブジェクトのリスト
        self.raw_thumbnails = []   # PillowのImageオブジェクトのリスト
        self.selected_page_index = -1

        # --- GUIウィジェットの作成と配置 ---
        self._create_widgets()
        # --- キーボードショートカットの設定 ---
        self._bind_keys()

    def _create_widgets(self):
        """GUIのウィジェットを作成し、配置する"""
        
        # --- トップフレーム（ボタン類） ---
        top_frame = tk.Frame(self.root, bg=BG_COLOR)
        top_frame.pack(pady=10, padx=10, fill=tk.X)

        self.btn_open = tk.Button(top_frame, text="PDFを開く", command=self.open_pdf)
        self.btn_open.pack(side=tk.LEFT, padx=5)

        self.btn_save = tk.Button(top_frame, text="名前を付けて保存", command=self.save_pdf, state=tk.DISABLED)
        self.btn_save.pack(side=tk.LEFT, padx=5)

        self.info_label = tk.Label(top_frame, text="PDFファイルを開いてください", bg=BG_COLOR, fg="gray")
        self.info_label.pack(side=tk.LEFT, padx=10)

        # --- メインフレーム（サムネイルとプレビュー） ---
        main_frame = tk.Frame(self.root, bg=BG_COLOR)
        main_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=5)

        # --- 左側：サムネイル一覧 ---
        left_frame = tk.Frame(main_frame, bg=BG_COLOR)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)

        canvas_frame = tk.Frame(left_frame)
        canvas_frame.pack(expand=True, fill=tk.BOTH)

        self.thumbnail_canvas = tk.Canvas(canvas_frame, bg="white", width=THUMBNAIL_WIDTH + 20)
        
        v_scrollbar = tk.Scrollbar(canvas_frame, orient="vertical", command=self.thumbnail_canvas.yview)
        self.thumbnail_canvas.configure(yscrollcommand=v_scrollbar.set)

        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.thumbnail_canvas.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
        
        self.thumbnail_canvas.bind("<Configure>", self._on_canvas_configure)

        self.thumbnail_frame = tk.Frame(self.thumbnail_canvas, bg="white")
        self.thumbnail_canvas.create_window((0, 0), window=self.thumbnail_frame, anchor="nw")

        # --- 右側：プレビューと操作ボタン ---
        right_frame = tk.Frame(main_frame, bg=BG_COLOR)
        right_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=5)
        
        control_frame = tk.Frame(right_frame, bg=BG_COLOR)
        control_frame.pack(pady=5)
        
        self.btn_up = tk.Button(control_frame, text="↑ 上へ", command=lambda: self.move_page("up"), state=tk.DISABLED)
        self.btn_up.pack(side=tk.LEFT, padx=5)
        
        self.btn_down = tk.Button(control_frame, text="↓ 下へ", command=lambda: self.move_page("down"), state=tk.DISABLED)
        self.btn_down.pack(side=tk.LEFT, padx=5)
        
        self.btn_rot_left = tk.Button(control_frame, text="左に90°回転", command=lambda: self.rotate_page(-90), state=tk.DISABLED)
        self.btn_rot_left.pack(side=tk.LEFT, padx=15)
        
        self.btn_rot_right = tk.Button(control_frame, text="右に90°回転", command=lambda: self.rotate_page(90), state=tk.DISABLED)
        self.btn_rot_right.pack(side=tk.LEFT, padx=5)

        self.btn_delete = tk.Button(control_frame, text="ページ削除", command=self.delete_selected_page, state=tk.DISABLED, bg="#FFDDDD")
        self.btn_delete.pack(side=tk.LEFT, padx=15)
        
        self.preview_canvas = tk.Canvas(right_frame, width=PREVIEW_WIDTH, height=PREVIEW_HEIGHT, bg="white", relief="sunken")
        self.preview_canvas.pack(pady=10)
        self.preview_label = tk.Label(right_frame, text="ページを選択してください", bg=BG_COLOR)
        self.preview_label.pack()

    def _bind_keys(self):
        """キーボードショートカットをバインドする"""
        self.root.bind("<Delete>", self.delete_selected_page)
        # macOSのDeleteキーはBackSpaceとして認識されることがあるため両方バインド
        self.root.bind("<BackSpace>", self.delete_selected_page)
        # マウスホイールでのスクロール
        self.root.bind_all("<MouseWheel>", self._on_mousewheel) # Windows/Mac
        self.root.bind_all("<Button-4>", self._on_mousewheel)   # Linux (上)
        self.root.bind_all("<Button-5>", self._on_mousewheel)   # Linux (下)

    def _on_canvas_configure(self, event=None):
        self.thumbnail_canvas.configure(scrollregion=self.thumbnail_canvas.bbox("all"))

    def _on_mousewheel(self, event):
        if event.num == 4 or event.delta > 0:
            self.thumbnail_canvas.yview_scroll(-1, "units")
        elif event.num == 5 or event.delta < 0:
            self.thumbnail_canvas.yview_scroll(1, "units")

    def _update_fitz_doc(self):
        """pikepdfの変更をfitzオブジェクトに反映させる"""
        if not self.pdf_doc_pike:
            return
        temp_pdf_stream = BytesIO()
        self.pdf_doc_pike.save(temp_pdf_stream)
        temp_pdf_stream.seek(0)
        self.pdf_doc_fitz = fitz.open("pdf", temp_pdf_stream.read())

    # --- コア機能メソッド ---
    def open_pdf(self):
        path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if not path:
            return
        try:
            self.reset_state()
            self.pdf_path = path
            self.pdf_doc_pike = pikepdf.Pdf.open(self.pdf_path)
            self.pdf_doc_fitz = fitz.open(self.pdf_path)
            
            self.create_all_thumbnails()
            self.display_thumbnails()
            if len(self.pdf_doc_pike.pages) > 0:
                self.select_page(0)
            self.update_ui_states()
        except Exception as e:
            messagebox.showerror("エラー", f"PDFファイルを開けませんでした。\n{e}")
            self.reset_state()
            
    def create_all_thumbnails(self):
        self.raw_thumbnails = []
        for i, page_pike in enumerate(self.pdf_doc_pike.pages):
            page_fitz = self.pdf_doc_fitz.load_page(i)
            rotation = page_pike.get("/Rotate", 0)
            pix = page_fitz.get_pixmap(matrix=fitz.Matrix(0.2, 0.2).prerotate(rotation))
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            img.thumbnail((THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT))
            self.raw_thumbnails.append(img)
            
    def display_thumbnails(self):
        for widget in self.thumbnail_frame.winfo_children():
            widget.destroy()
        self.page_thumbnails.clear()

        for i, raw_img in enumerate(self.raw_thumbnails):
            if i == self.selected_page_index:
                img_with_border = Image.new('RGB', (raw_img.width + 4, raw_img.height + 4), SELECTED_COLOR)
                img_with_border.paste(raw_img, (2, 2))
                photo_img = ImageTk.PhotoImage(img_with_border)
            else:
                photo_img = ImageTk.PhotoImage(raw_img)

            self.page_thumbnails.append(photo_img)
            page_frame = tk.Frame(self.thumbnail_frame, bg="white")
            label = tk.Label(page_frame, image=photo_img, bg="white")
            label.pack()
            label.bind("<Button-1>", lambda e, index=i: self.select_page(index))
            page_num_label = tk.Label(page_frame, text=f"ページ {i + 1}", bg="white")
            page_num_label.pack()
            page_num_label.bind("<Button-1>", lambda e, index=i: self.select_page(index))
            page_frame.pack(pady=5, padx=10)
        
        self.root.update_idletasks()
        self._on_canvas_configure()

    def select_page(self, index):
        if not (0 <= index < len(self.pdf_doc_pike.pages)):
            return
        self.selected_page_index = index
        self.update_ui_states()
        self.display_thumbnails()
        self.display_preview()

    def display_preview(self):
        if self.selected_page_index == -1:
            return
        page_pike = self.pdf_doc_pike.pages[self.selected_page_index]
        page_fitz = self.pdf_doc_fitz.load_page(self.selected_page_index)
        rotation = page_pike.get("/Rotate", 0)
        
        zoom_matrix = fitz.Matrix(2.0, 2.0).prerotate(rotation)
        pix = page_fitz.get_pixmap(matrix=zoom_matrix)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.thumbnail((PREVIEW_WIDTH, PREVIEW_HEIGHT))
        
        self.preview_photo = ImageTk.PhotoImage(img)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(PREVIEW_WIDTH/2, PREVIEW_HEIGHT/2, anchor="center", image=self.preview_photo)
        self.preview_label.config(text=f"{self.selected_page_index + 1} / {len(self.pdf_doc_pike.pages)} ページ")
        
    def move_page(self, direction):
        if self.selected_page_index == -1: return
        current_index = self.selected_page_index
        if direction == "up" and current_index > 0:
            new_index = current_index - 1
        elif direction == "down" and current_index < len(self.pdf_doc_pike.pages) - 1:
            new_index = current_index + 1
        else:
            return
        
        # ### バグ修正箇所 ###
        # pikepdfのページリストはpop()をサポートしないため、delとinsertで操作
        page_to_move = self.pdf_doc_pike.pages[current_index]
        del self.pdf_doc_pike.pages[current_index]
        self.pdf_doc_pike.pages.insert(new_index, page_to_move)

        self._update_fitz_doc()
        raw_thumb_to_move = self.raw_thumbnails.pop(current_index)
        self.raw_thumbnails.insert(new_index, raw_thumb_to_move)
        self.select_page(new_index)
        
    def rotate_page(self, angle):
        if self.selected_page_index == -1: return
        page = self.pdf_doc_pike.pages[self.selected_page_index]
        current_rotation = page.get("/Rotate", 0)
        page["/Rotate"] = (current_rotation + angle) % 360
        self.update_single_thumbnail(self.selected_page_index)
        self.display_thumbnails()
        self.display_preview()

    def delete_selected_page(self, event=None):
        """【新規】選択されたページを削除する"""
        if self.selected_page_index == -1 or not self.pdf_doc_pike:
            return
        index_to_delete = self.selected_page_index
        page_num = index_to_delete + 1
        
        if not messagebox.askyesno("確認", f"{page_num}ページ目を削除しますか？\nこの操作は元に戻せません。", icon='warning'):
            return

        del self.pdf_doc_pike.pages[index_to_delete]
        self.raw_thumbnails.pop(index_to_delete)
        self._update_fitz_doc()

        num_pages = len(self.pdf_doc_pike.pages)
        if num_pages == 0:
            self.reset_state(clear_path=False)
        else:
            new_index = min(index_to_delete, num_pages - 1)
            self.select_page(new_index)
        self.display_thumbnails()

    def update_single_thumbnail(self, index):
        page_pike = self.pdf_doc_pike.pages[index]
        page_fitz = self.pdf_doc_fitz.load_page(index)
        rotation = page_pike.get("/Rotate", 0)
        pix = page_fitz.get_pixmap(matrix=fitz.Matrix(0.2, 0.2).prerotate(rotation))
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.thumbnail((THUMBNAIL_WIDTH, THUMBNAIL_HEIGHT))
        self.raw_thumbnails[index] = img

    def save_pdf(self):
        if not self.pdf_doc_pike: return
        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if not save_path: return
        try:
            self.pdf_doc_pike.save(save_path)
            messagebox.showinfo("成功", f"PDFが正常に保存されました。\n{save_path}")
        except Exception as e:
            messagebox.showerror("エラー", f"保存中にエラーが発生しました。\n{e}")

    def update_ui_states(self):
        num_pages = len(self.pdf_doc_pike.pages) if self.pdf_doc_pike else 0
        is_page_selected = (self.selected_page_index != -1)
        
        self.btn_save.config(state=tk.NORMAL if self.pdf_doc_pike else tk.DISABLED)
        self.btn_up.config(state=tk.NORMAL if is_page_selected and self.selected_page_index > 0 else tk.DISABLED)
        self.btn_down.config(state=tk.NORMAL if is_page_selected and self.selected_page_index < num_pages - 1 else tk.DISABLED)
        self.btn_rot_left.config(state=tk.NORMAL if is_page_selected else tk.DISABLED)
        self.btn_rot_right.config(state=tk.NORMAL if is_page_selected else tk.DISABLED)
        self.btn_delete.config(state=tk.NORMAL if is_page_selected else tk.DISABLED)
        
        filename = self.pdf_path.split('/')[-1] if self.pdf_path else ""
        self.info_label.config(text=f"ファイル名: {filename} ({num_pages}ページ)" if self.pdf_path else "PDFファイルを開いてください")

    def reset_state(self, clear_path=True):
        if clear_path: self.pdf_path = None
        self.pdf_doc_pike = None
        self.pdf_doc_fitz = None
        self.page_thumbnails.clear()
        self.raw_thumbnails.clear()
        self.selected_page_index = -1
        
        for widget in self.thumbnail_frame.winfo_children():
            widget.destroy()
        self.preview_canvas.delete("all")
        self.preview_label.config(text="ページを選択してください")
        self.update_ui_states()

if __name__ == "__main__":
    root = tk.Tk()
    app = PdfEditorApp(root)
    root.mainloop()