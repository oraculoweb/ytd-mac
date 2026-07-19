import json
import queue
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import BooleanVar, StringVar, Tk, filedialog, messagebox
from tkinter import ttk

import certifi


APP_NAME = "ytd-mac"
APP_VERSION = "1.0.0"
REPOSITORY = "oraculoweb/ytd-mac"
UPDATE_API_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
IS_PACKAGED = bool(getattr(sys, "frozen", False))
DEFAULT_DOWNLOAD_DIR = Path.home() / "Downloads"
TEMP_DOWNLOAD_DIR = Path(tempfile.gettempdir()) / APP_NAME


def resource_path(name: str) -> Path:
    candidates = [
        Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / name,
        Path(sys.executable).resolve().parent.parent / "Resources" / name,
        Path(sys.executable).resolve().parent.parent / "Frameworks" / name,
        Path(__file__).resolve().parent / "vendor" / name / name,
        Path(__file__).resolve().parent / ".venv" / "bin" / name,
    ]
    return next((path for path in candidates if path.exists()), candidates[0])


FFMPEG_PATH = resource_path("ffmpeg")
DENO_PATH = resource_path("deno")


def ytdlp_prefix() -> list[str]:
    if IS_PACKAGED:
        return [sys.executable, "--yt-dlp-worker"]
    return [sys.executable, "-m", "yt_dlp"]


def version_tuple(value: str) -> tuple[int, ...]:
    normalized = value.strip().lower().removeprefix("v")
    parts = normalized.split(".")
    return tuple(int(part) for part in parts if part.isdigit())


class YoutubeDownloaderApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.root.title(f"{APP_NAME} {APP_VERSION}")
        self.root.geometry("760x520")
        self.root.minsize(680, 440)

        self.url_var = StringVar()
        self.output_dir_var = StringVar(value=str(DEFAULT_DOWNLOAD_DIR))
        self.mode_var = StringVar(value="video")
        self.status_var = StringVar(value="Listo")
        self.auto_open_var = BooleanVar(value=True)

        self.log_queue: queue.Queue[str] = queue.Queue()
        self.current_process: subprocess.Popen[str] | None = None
        self.download_thread: threading.Thread | None = None
        self.update_thread: threading.Thread | None = None

        self._build_ui()
        self._poll_log_queue()

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        main = ttk.Frame(self.root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(5, weight=1)

        heading = ttk.Frame(main)
        heading.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        heading.columnconfigure(0, weight=1)
        ttk.Label(heading, text="Descargador de videos", font=("Helvetica Neue", 16, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(heading, text=f"macOS · Apple Silicon · v{APP_VERSION}").grid(row=0, column=1, sticky="e")

        url_frame = ttk.Frame(main)
        url_frame.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        url_frame.columnconfigure(0, weight=1)
        ttk.Label(url_frame, text="URL del video").grid(row=0, column=0, sticky="w", pady=(0, 4))
        url_entry = ttk.Entry(url_frame, textvariable=self.url_var)
        url_entry.grid(row=1, column=0, sticky="ew")
        url_entry.focus()

        options = ttk.Frame(main)
        options.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        options.columnconfigure(2, weight=1)
        ttk.Radiobutton(
            options,
            text="Video con audio (MP4)",
            variable=self.mode_var,
            value="video",
        ).grid(row=0, column=0, sticky="w", padx=(0, 18))
        ttk.Radiobutton(
            options,
            text="Solo audio (MP3)",
            variable=self.mode_var,
            value="audio",
        ).grid(row=0, column=1, sticky="w", padx=(0, 18))
        ttk.Checkbutton(
            options,
            text="Abrir carpeta al terminar",
            variable=self.auto_open_var,
        ).grid(row=0, column=2, sticky="e")

        output_frame = ttk.Frame(main)
        output_frame.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        output_frame.columnconfigure(0, weight=1)
        ttk.Label(output_frame, text="Carpeta de descarga").grid(row=0, column=0, sticky="w", pady=(0, 4))
        ttk.Entry(output_frame, textvariable=self.output_dir_var).grid(
            row=1, column=0, sticky="ew", padx=(0, 8)
        )
        ttk.Button(output_frame, text="Elegir…", command=self._select_output_dir).grid(
            row=1, column=1, sticky="e"
        )

        buttons = ttk.Frame(main)
        buttons.grid(row=4, column=0, sticky="ew", pady=(0, 12))
        buttons.columnconfigure(3, weight=1)
        self.download_button = ttk.Button(buttons, text="Descargar", command=self._start_download)
        self.download_button.grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.cancel_button = ttk.Button(
            buttons,
            text="Cancelar",
            command=self._cancel_download,
            state="disabled",
        )
        self.cancel_button.grid(row=0, column=1, sticky="w", padx=(0, 8))
        self.update_button = ttk.Button(
            buttons,
            text="Buscar actualizaciones",
            command=self._start_update_check,
        )
        self.update_button.grid(row=0, column=2, sticky="w")
        ttk.Label(buttons, textvariable=self.status_var).grid(row=0, column=3, sticky="e")

        log_frame = ttk.Frame(main)
        log_frame.grid(row=5, column=0, sticky="nsew")
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        self.log_text = TextLog(log_frame)
        self.log_text.grid(row=0, column=0, sticky="nsew")

    def _select_output_dir(self) -> None:
        selected = filedialog.askdirectory(initialdir=self.output_dir_var.get() or str(DEFAULT_DOWNLOAD_DIR))
        if selected:
            self.output_dir_var.set(selected)

    def _start_download(self) -> None:
        if self._is_process_running():
            messagebox.showinfo("Proceso en curso", "Espera a que termine el proceso actual.")
            return

        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Falta la URL", "Pega la URL del video antes de descargar.")
            return

        output_dir = Path(self.output_dir_var.get()).expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)
        TEMP_DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self._set_running(True)
        self.log_text.clear()
        self._log("Preparando descarga…")

        command = self._build_command(url, output_dir)
        self.download_thread = threading.Thread(
            target=self._run_download,
            args=(command, output_dir),
            daemon=True,
        )
        self.download_thread.start()

    def _build_command(self, url: str, output_dir: Path) -> list[str]:
        output_template = str(output_dir / "%(title).200B.%(ext)s")
        base_command = [
            *ytdlp_prefix(),
            "--newline",
            "--no-playlist",
            "--force-overwrites",
            "--paths",
            f"temp:{TEMP_DOWNLOAD_DIR}",
            "--ffmpeg-location",
            str(FFMPEG_PATH),
            "--js-runtimes",
            f"deno:{DENO_PATH}",
            "-o",
            output_template,
        ]
        if self.mode_var.get() == "audio":
            return [
                *base_command,
                "-x",
                "--audio-format",
                "mp3",
                "--audio-quality",
                "0",
                url,
            ]
        return [
            *base_command,
            "-f",
            "bv*[ext=mp4][vcodec^=avc1]+ba[ext=m4a][acodec^=mp4a]/b[ext=mp4][vcodec^=avc1][acodec^=mp4a]",
            "--merge-output-format",
            "mp4",
            url,
        ]

    def _run_download(self, command: list[str], output_dir: Path) -> None:
        try:
            self.current_process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            assert self.current_process.stdout is not None
            for line in self.current_process.stdout:
                self._log(line.rstrip())
            exit_code = self.current_process.wait()
            if exit_code == 0:
                self._log("Descarga terminada.")
                self.root.after(0, self.status_var.set, "Completado")
                if self.auto_open_var.get():
                    self.root.after(0, lambda: self._open_output_dir(output_dir))
            else:
                self._log(f"El motor terminó con código {exit_code}.")
                self.root.after(0, self.status_var.set, "Error")
        except Exception as exc:
            self._log(f"Error: {exc}")
            self.root.after(0, self.status_var.set, "Error")
        finally:
            self.current_process = None
            self.root.after(0, self._set_busy, False, None, False)

    def _start_update_check(self) -> None:
        if self._is_process_running():
            messagebox.showinfo("Proceso en curso", "Espera a que termine el proceso actual.")
            return
        self._set_busy(True, "Consultando", can_cancel=False)
        self.update_thread = threading.Thread(target=self._run_update_check, daemon=True)
        self.update_thread.start()

    def _run_update_check(self) -> None:
        try:
            request = urllib.request.Request(
                UPDATE_API_URL,
                headers={"Accept": "application/vnd.github+json", "User-Agent": f"{APP_NAME}/{APP_VERSION}"},
            )
            context = ssl.create_default_context(cafile=certifi.where())
            with urllib.request.urlopen(request, timeout=15, context=context) as response:
                release = json.load(response)
            latest = str(release["tag_name"]).removeprefix("v")
            release_url = str(release["html_url"])
            self.root.after(0, self._finish_update_check, latest, release_url)
        except Exception as exc:
            self.root.after(0, self._update_check_failed, str(exc))

    def _finish_update_check(self, latest: str, release_url: str) -> None:
        self._set_busy(False, None, False)
        if version_tuple(latest) > version_tuple(APP_VERSION):
            self.status_var.set(f"Disponible v{latest}")
            should_open = messagebox.askyesno(
                "Actualización disponible",
                f"Está disponible ytd-mac {latest}.\n\n¿Quieres abrir la página de descarga?",
            )
            if should_open:
                webbrowser.open(release_url)
        else:
            self.status_var.set("Actualizado")
            messagebox.showinfo("Sin actualizaciones", f"Ya tienes la versión más reciente ({APP_VERSION}).")

    def _update_check_failed(self, error: str) -> None:
        self._set_busy(False, None, False)
        self.status_var.set("Sin conexión")
        messagebox.showerror("No se pudo comprobar", f"No fue posible consultar GitHub.\n\n{error}")

    def _cancel_download(self) -> None:
        if self.current_process and self.current_process.poll() is None:
            self.current_process.terminate()
            self._log("Cancelando descarga…")
            self.status_var.set("Cancelando")

    def _open_output_dir(self, output_dir: Path) -> None:
        subprocess.Popen(["open", str(output_dir)])

    def _set_running(self, running: bool) -> None:
        self._set_busy(running, "Descargando" if running else None, can_cancel=running)

    def _set_busy(self, busy: bool, status: str | None, can_cancel: bool) -> None:
        self.download_button.configure(state="disabled" if busy else "normal")
        self.update_button.configure(state="disabled" if busy else "normal")
        self.cancel_button.configure(state="normal" if can_cancel else "disabled")
        if status is not None:
            self.status_var.set(status)

    def _is_process_running(self) -> bool:
        return self.current_process is not None and self.current_process.poll() is None

    def _log(self, message: str) -> None:
        self.log_queue.put(message)

    def _poll_log_queue(self) -> None:
        while not self.log_queue.empty():
            self.log_text.append(self.log_queue.get_nowait())
        self.root.after(100, self._poll_log_queue)


class TextLog(ttk.Frame):
    def __init__(self, parent: ttk.Frame) -> None:
        super().__init__(parent)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        import tkinter as tk

        self.text = tk.Text(self, wrap="word", height=12, state="disabled")
        self.text.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.text.configure(yscrollcommand=scrollbar.set)

    def append(self, line: str) -> None:
        self.text.configure(state="normal")
        self.text.insert("end", line + "\n")
        self.text.see("end")
        self.text.configure(state="disabled")

    def clear(self) -> None:
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")


def run_ytdlp_worker(arguments: list[str]) -> None:
    from yt_dlp import main as ytdlp_main

    ytdlp_main(arguments)


def main() -> None:
    root = Tk()
    ttk.Style().theme_use("clam")
    YoutubeDownloaderApp(root)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--yt-dlp-worker":
        run_ytdlp_worker(sys.argv[2:])
    else:
        main()
