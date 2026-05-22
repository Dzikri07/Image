import io
import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk
from rembg import remove
from tkinterdnd2 import DND_FILES, TkinterDnD

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


class BgRemoverApp:
    def __init__(self) -> None:
        self.root = TkinterDnD.Tk()
        self.root.title("Background Remover")
        self.root.geometry("900x650")
        self.root.minsize(760, 540)

        self.source_path: Path | None = None
        self.output_bytes: bytes | None = None
        self.output_name: str | None = None
        self.original_preview: ImageTk.PhotoImage | None = None
        self.result_preview: ImageTk.PhotoImage | None = None

        self.status_var = tk.StringVar(
            value="Drag & drop gambar ke area bawah, atau klik Pilih File."
        )

        self._build_ui()

    def _build_ui(self) -> None:
        top = tk.Frame(self.root, padx=16, pady=16)
        top.pack(fill="x")

        tk.Label(
            top,
            text="Hapus Latar Belakang Foto",
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            top,
            text="Output otomatis PNG transparan, siap diunduh.",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(4, 0))

        control = tk.Frame(self.root, padx=16)
        control.pack(fill="x")

        self.pick_btn = tk.Button(control, text="Pilih File", command=self.pick_file)
        self.pick_btn.pack(side="left")

        self.process_btn = tk.Button(
            control,
            text="Hapus Background",
            command=self.process_current_file,
            state="disabled",
        )
        self.process_btn.pack(side="left", padx=8)

        self.save_btn = tk.Button(
            control,
            text="Simpan Hasil",
            command=self.save_result,
            state="disabled",
        )
        self.save_btn.pack(side="left")

        self.drop_area = tk.Label(
            self.root,
            text="Drop file gambar di sini",
            relief="groove",
            borderwidth=2,
            padx=10,
            pady=35,
            font=("Segoe UI", 11),
        )
        self.drop_area.pack(fill="x", padx=16, pady=(10, 14))
        self.drop_area.drop_target_register(DND_FILES)
        self.drop_area.dnd_bind("<<Drop>>", self.on_drop)

        preview_wrap = tk.Frame(self.root, padx=16, pady=6)
        preview_wrap.pack(fill="both", expand=True)
        preview_wrap.grid_columnconfigure((0, 1), weight=1)
        preview_wrap.grid_rowconfigure(1, weight=1)

        tk.Label(preview_wrap, text="Asli", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        tk.Label(
            preview_wrap, text="Tanpa background", font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w", padx=(12, 0))

        self.original_label = tk.Label(
            preview_wrap,
            text="Belum ada gambar",
            relief="sunken",
            bg="#fafafa",
            anchor="center",
        )
        self.original_label.grid(row=1, column=0, sticky="nsew", pady=(8, 0), padx=(0, 6))

        self.result_label = tk.Label(
            preview_wrap,
            text="Belum diproses",
            relief="sunken",
            bg="#fafafa",
            anchor="center",
        )
        self.result_label.grid(row=1, column=1, sticky="nsew", pady=(8, 0), padx=(6, 0))

        status = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="w",
            relief="sunken",
            padx=10,
            pady=8,
        )
        status.pack(fill="x", side="bottom")

    def pick_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Pilih gambar",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.webp"),
                ("All files", "*.*"),
            ],
        )
        if selected:
            self.load_source(Path(selected))

    def on_drop(self, event: tk.Event) -> None:
        path = self.root.tk.splitlist(event.data)[0]
        self.load_source(Path(path))

    def load_source(self, path: Path) -> None:
        if not path.exists():
            messagebox.showerror("Error", "File tidak ditemukan.")
            return
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            messagebox.showerror("Error", "Format tidak didukung. Gunakan PNG/JPG/JPEG/WEBP.")
            return

        try:
            image = Image.open(path).convert("RGBA")
        except Exception:
            messagebox.showerror("Error", "Gagal membaca file gambar.")
            return

        self.source_path = path
        self.output_bytes = None
        self.output_name = f"{path.stem}_no_bg.png"
        self._set_preview(self.original_label, image, "original")
        self.result_label.configure(image="", text="Belum diproses")
        self.result_preview = None
        self.process_btn.configure(state="normal")
        self.save_btn.configure(state="disabled")
        self.status_var.set(f"File terpilih: {path.name}")

    def process_current_file(self) -> None:
        if self.source_path is None:
            return

        self.process_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        self.status_var.set("Sedang memproses background...")

        thread = threading.Thread(target=self._process_worker, daemon=True)
        thread.start()

    def _process_worker(self) -> None:
        try:
            input_bytes = self.source_path.read_bytes()
            output_bytes = remove(input_bytes)
            image = Image.open(io.BytesIO(output_bytes)).convert("RGBA")
        except Exception as exc:
            self.root.after(0, lambda: self._on_process_failed(str(exc)))
            return

        self.root.after(0, lambda: self._on_process_success(output_bytes, image))

    def _on_process_success(self, output_bytes: bytes, image: Image.Image) -> None:
        self.output_bytes = output_bytes
        self._set_preview(self.result_label, image, "result")
        self.save_btn.configure(state="normal")
        self.process_btn.configure(state="normal")
        self.status_var.set("Selesai. Klik Simpan Hasil untuk mengunduh PNG.")

    def _on_process_failed(self, message: str) -> None:
        self.process_btn.configure(state="normal")
        self.status_var.set("Gagal memproses gambar.")
        messagebox.showerror("Proses gagal", message)

    def save_result(self) -> None:
        if not self.output_bytes:
            return

        suggested_name = self.output_name or "hasil_no_bg.png"
        target = filedialog.asksaveasfilename(
            title="Simpan hasil",
            defaultextension=".png",
            initialfile=suggested_name,
            filetypes=[("PNG file", "*.png")],
        )
        if not target:
            return

        Path(target).write_bytes(self.output_bytes)
        self.status_var.set(f"Hasil tersimpan: {os.path.basename(target)}")

    def _set_preview(self, target_label: tk.Label, image: Image.Image, kind: str) -> None:
        preview = image.copy()
        preview.thumbnail((420, 360), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(preview)

        target_label.configure(image=photo, text="")
        if kind == "original":
            self.original_preview = photo
        else:
            self.result_preview = photo

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    BgRemoverApp().run()
