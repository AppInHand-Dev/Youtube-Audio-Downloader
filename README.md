# YouTube Audio Downloader - Lightweight CLI to extract audio from YouTube videos and playlists (yt-dlp + ffmpeg)

A small, focused command line tool to download audio from YouTube videos and playlists. The project is lightweight, configurable via `config.py`, and designed to be easy to read, extend, and reuse for personal or educational purposes.

---

### ⚠️ Legal Notice and Responsible Use

**This tool is provided for educational and personal use only.** Do not use it to download, distribute, or exploit copyrighted material without permission. Users are responsible for complying with copyright laws and the source platform Terms of Service.

**Safeguards included**: explicit confirmation flags for bulk downloads, per-run limits, and rate-limiting recommendations. Bulk downloading large amounts of content may violate platform policies and local law. Use the tool responsibly.

---

### ✨ Key features

* **Single-file CLI** with simple configuration in `config.py`.
* **Per-item processing** to avoid a single failure stopping the whole run.
* **Bulk safeguards** requiring explicit confirmation for large playlists.
* **Fast probe mode** to check playlist size without expanding every entry.
* **FFmpeg integration** for audio extraction and format conversion.
* **Output format control**: selectable output formats via `--codec` (mp3|wav|flac|aac).
* **Minimal, easy-to-read codebase** suitable for learning and automation.

---

### 🎯 Who this is for

* Developers and hobbyists who need a simple script to extract audio from YouTube for personal use.
* People learning how to use `yt-dlp` and `ffmpeg` together.
* Anyone who wants a small, auditable tool rather than a heavy GUI application.

---

## 🚀 Quick start

1. Clone the repository.
2. Edit `config.py` to set `OUTPUT_DIR`, `FFMPEG_LOCATION`, `CODEC`, and `QUALITY`.
3. Install Python 3.8 or newer and `yt-dlp`.
   ```bash
   python -m pip install -U yt-dlp
   ```
4. Run the script.

**Example command**
```bash
python main.py "<URL>"
python main.py "<URL>" --codec mp3
python main.py --file urls.txt --allow-bulk --i-have-rights --codec wav
python main.py --codec mp3 --js-runtimes deno "<URL>"
```

---

## FFmpeg manual install

**Windows manual install steps**

1. Go to the FFmpeg download page.
   **Recommended pages**
   * [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
   * [https://www.gyan.dev/ffmpeg/builds/](https://www.gyan.dev/ffmpeg/builds/)

2. Download the **Static** build for Windows.
3. Extract the archive and copy the `ffmpeg\bin` folder to a location such as `C:\ffmpeg\bin`.
4. Add `C:\ffmpeg\bin` to your system `PATH`.
   * Open Start and search for Environment Variables.
   * Edit the `Path` variable and add `C:\ffmpeg\bin`.
5. Verify installation in a new terminal
```bash
ffmpeg -version
ffprobe -version
where ffmpeg
where ffprobe
```

---

## Flags explained

* **`--codec`**
  Select the audio output format. Allowed values: `mp3`, `wav`, `flac`, `aac`.
  If omitted, the default is taken from `config.py` (`CODEC`). Example: `--codec mp3`.

* **`--allow-unplayable`**
  Enable downloading/listing of unplayable formats (developer/debug option). Allowed values: flag present = enabled; omitted = disabled.
  This is intended for debugging only and may produce files that are not playable or incomplete. Default behavior is controlled by `config.ALLOW_UNPLAYABLE_FORMATS` (recommended: `False`). Example: `--allow-unplayable`.

* **`--allow-bulk`**
  Confirm that you permit downloading playlists larger than the configured `BULK_THRESHOLD`. This flag alone does not bypass legal or rights checks.

* **`--i-have-rights`**
  Confirm that you have the legal right to download the content in the playlist. Both `--allow-bulk` and `--i-have-rights` must be provided together to proceed with large playlists.

**Behavior**
The script first performs a fast probe to determine playlist size. If the playlist exceeds `BULK_THRESHOLD` and both flags are not present, the run stops immediately. If both flags are present, the script proceeds and performs a full probe and per-item downloads.

---

### Notes on `--js-runtimes`
* **Purpose**: pass a JavaScript runtime to `yt-dlp` so EJS (YouTube JS extraction) can run when required.
* **Format**:
  * `deno` — use `deno` found in PATH; or
  * `node` — use `node` found in PATH; or
  * `runtime:path` — specify runtime and full path to executable, e.g. `node:C:\path\to\node.exe` or `deno:C:\Users\User\.deno\bin\deno.exe`.
* **How the script uses it**:
  * `functions.parse_js_runtimes_arg` converts the string into a dict used by the `yt-dlp` options (e.g. `{'deno': {}}` or `{'node': {'path': 'C:\\...\\node.exe'}}`).
  * If `--js-runtimes` is not provided, the script falls back to `config.JS_RUNTIMES` if present.

**Example usage**
```bash
python main.py --codec mp3 --js-runtimes deno "<URL>"
```

---

## ⚙️ Installing Deno (Windows quick command)

If you want to use `deno` as the JS runtime, install it on Windows with PowerShell:

```powershell
iwr https://deno.land/x/install/install.ps1 -useb | iex
```

After installation, ensure the Deno binary is available in your shell (restart the terminal if necessary).
Add the Deno bin folder to your PATH:
— on Windows add %USERPROFILE%\.deno\bin to your user PATH (or on macOS/Linux add ~/.deno/bin to your shell profile)

then restart the terminal and run:

```powershell
deno --version
```

If you prefer to pass the explicit path to the runtime, use the `runtime:path` form:
```bash
python main.py --js-runtimes "deno:C:\Users\User\.deno\bin\deno.exe" "<URL>"
```

---

## Usage

```text
python main.py "<URL>" [--codec mp3|wav|flac|aac] [--js-runtimes deno|node|runtime:path]
python main.py --file urls.txt [--allow-bulk --i-have-rights] [--codec mp3|wav|flac|aac] [--js-runtimes deno|node|runtime:path]
```

* **Single URL** mode accepts a video or playlist URL. The script probes the URL and enforces the bulk threshold.
* **File mode** reads one URL per line from `urls.txt` and applies the same threshold checks per URL.

**Example**
```bash
python main.py --codec mp3 --js-runtimes deno "<URL>"
```

---

## Troubleshooting (concise, relevant)

* **Keep `yt-dlp` up to date** — many extraction fixes land in newer releases:
  ```bash
  python -m pip install -U yt-dlp
  ```
* **EJS / JS runtime warnings** — if `yt-dlp` warns about “No supported JavaScript runtime could be found” or about EJS extraction being deprecated, install a supported runtime (e.g. `deno` or `node`) and pass it with `--js-runtimes` as shown above.
* **HTTP 403 when downloading** — if `yt-dlp` extracts formats but the final download returns `403 Forbidden`, common remedies are:
  * ensure `yt-dlp` is updated;
  * provide a supported JS runtime via `--js-runtimes` so signature/token extraction can succeed;
  * retry (sometimes transient CDN or token expiry issues occur).
* **If problems persist**: run `yt-dlp` directly (outside the script) to gather diagnostic output and formats:
  ```bash
  yt-dlp -F "<URL>"
  yt-dlp -v "<URL>"
  ```
  Use the `-F` output to inspect available audio itags and the `-v` output for verbose diagnostics.

> Note: This troubleshooting section is intentionally concise and limited to behaviors relevant to the script and the CLI options it exposes. The script does not accept additional CLI flags beyond those documented above.

---

## ⚠️ Responsible content guidance

* **Do not include playlists that contain material you are not authorized to download.**
* Use the confirmation flags only when you are sure you have the rights to the content.
* Avoid large-scale automated downloads that may overload the source platform or violate terms of service.

---

## Reproducibility and provenance

This project is a small orchestration of existing open tools and libraries. It is **easily reproducible** with publicly available components such as `yt-dlp` and `ffmpeg`. The implementation does not claim novel algorithms or proprietary techniques. Equivalent functionality can be reproduced using the same upstream tools and documentation.

---

## 📜 License

This project is released under the **MIT License**. The code is open source and free to use, modify, and redistribute under the terms of that license - see the [LICENSE](LICENSE) file for details.

---

## Final notes

* Keep `yt-dlp` and `ffmpeg` up to date to reduce extraction issues. Update yt-dlp with:
```bash
python -m pip install -U yt-dlp
```
* If you plan to use this in automated environments, add rate limiting and logging to avoid accidental abuse.
* Note: the `--codec` flag overrides the `CODEC` value in `config.py` for that run only.
* Contributions and improvements are welcome. If you add features that change the legal or ethical surface of the tool, update the README and safeguards accordingly.