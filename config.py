"""
# v1.1.0 10/02/2026
# Author: AppInHand-Dev
"""

# output_format: 'mp3'|'wav'|'flac'|'aac'
CODEC = "wav"
QUALITY = "0"

# Indices to skip (optional)
SKIP_INDICES = {3, 6, 10}  # or set() if you don't use index-based skipping. NOT USED.

# Output directory (relative or absolute)
OUTPUT_DIR = "downloads"

# Path to the folder that contains ffmpeg.exe and ffprobe.exe
FFMPEG_LOCATION = r"C:\Program Files\ffmpeg\bin"

# Maximum number of items in a playlist before requiring explicit confirmation (--allow-bulk)
BULK_THRESHOLD  = 20