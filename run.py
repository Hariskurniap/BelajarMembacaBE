"""Menjalankan backend.

    py run.py                          siapkan paket, migrasi database, lalu jalankan server
    py run.py migrasi "tambah umur"    buat file migrasi setelah mengubah app/models.py
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
PORT = 8010


def prepare() -> None:
    """Buat .venv dan pasang paket bila belum ada atau requirements.txt berubah."""
    if not PYTHON.exists():
        print("Membuat .venv ...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    wanted = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    installed = VENV / "requirements.terpasang.txt"
    if not installed.exists() or installed.read_text(encoding="utf-8") != wanted:
        print("Memasang paket ...", flush=True)
        subprocess.run(
            [str(PYTHON), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", "requirements.txt"],
            cwd=ROOT,
            check=True,
        )
        installed.write_text(wanted, encoding="utf-8")


def main() -> None:
    os.chdir(ROOT)
    args = sys.argv[1:]
    if args and (args[0] != "migrasi" or len(args) != 2):
        sys.exit(__doc__)

    if args:
        from app.migrate import make_migration

        make_migration(args[1])
        print("File migrasi dibuat di migrations/versions. Periksa isinya, lalu jalankan: py run.py")
        return

    import uvicorn

    print(f"Backend: http://localhost:{PORT}  (dokumentasi API: /docs)", flush=True)
    uvicorn.run("app.main:app", port=PORT, reload=True, reload_dirs=["app", "migrations"])


if __name__ == "__main__":
    if Path(sys.prefix).resolve() == VENV.resolve():
        main()
    else:
        try:
            prepare()
        except subprocess.CalledProcessError:
            sys.exit("Gagal menyiapkan paket Python. Lihat pesan di atas.")
        process = subprocess.Popen([str(PYTHON), str(ROOT / "run.py"), *sys.argv[1:]])
        while True:
            try:
                sys.exit(process.wait())
            except KeyboardInterrupt:
                pass  # Ctrl+C juga diterima server; tunggu sampai ia selesai berhenti
