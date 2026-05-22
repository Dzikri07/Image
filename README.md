# Background Remover Desktop App

App ini menghapus latar belakang foto menggunakan `rembg` + `Pillow` dengan UI desktop native (Tkinter), support drag-and-drop file.

## Install

```bash
python -m pip install -r requirements.txt
```

## Run (Desktop)

```bash
python app.py
```

Flow pemakaian:

1. Drag & drop foto ke area aplikasi (atau klik **Pilih File**).
2. Klik **Hapus Background**.
3. Klik **Simpan Hasil** untuk menyimpan PNG transparan.

## Build jadi `.exe` (opsional)

Install PyInstaller:

```bash
python -m pip install pyinstaller
```

Build:

```bash
pyinstaller --noconfirm --onefile --windowed --name "BGRemover" app.py
```

Hasil executable ada di folder `dist/BGRemover.exe`.
