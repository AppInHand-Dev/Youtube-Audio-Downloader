"""
# v1.3.0 19/08/2026
# Author: AppInHand-Dev
"""

# output_format: 'mp3'|'wav'|'flac'|'aac'
CODEC = "wav"
QUALITY = "0"

# JS runtime to use for yt-dlp EJS evaluation, e.g. 'node' or None
JS_RUNTIMES = None # or {'node': {'path': r'C:\path\to\node.exe'}} or {'deno': {}}

# Whether to allow unplayable formats (developer/debug option)
# Set to True only for debugging; leave False for normal use.
ALLOW_UNPLAYABLE_FORMATS = False

# Indices to skip (optional)
SKIP_INDICES = {3, 6, 10}  # or set() if you don't use index-based skipping. NOT USED.

# Output directory (relative or absolute)
OUTPUT_DIR = "downloads"

# Path to the folder that contains ffmpeg.exe and ffprobe.exe
FFMPEG_LOCATION = r"C:\Program Files\ffmpeg\bin"

# Maximum number of items in a playlist before requiring explicit confirmation (--allow-bulk)
BULK_THRESHOLD  = 20