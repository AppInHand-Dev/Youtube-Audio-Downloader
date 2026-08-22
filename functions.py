"""
# v1.2.0 21/08/2026
# Author: AppInHand-Dev
"""

import os
import copy
import config

from yt_dlp import YoutubeDL


def read_urls_from_file(file_path):
    urls = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            urls.append(line)
    return urls

def parse_js_runtimes_arg(js_arg: str):
    """
    Convert CLI string to yt-dlp expected dict format.
    Accepts: 'node', 'deno', 'quickjs', or 'node:C:\\path\\to\\node.exe'
    """
    if not js_arg:
        return None
    # split only on first colon to allow windows paths with colons (C:\)
    parts = js_arg.split(':', 1)
    runtime = parts[0].strip()
    if len(parts) == 1 or parts[1] == '':
        return {runtime: {}}
    # parts[1] is the path; normalize backslashes on Windows if needed
    path = parts[1].strip()
    return {runtime: {'path': path}}

def make_ydl_opts(
    codec=None,
    quality=None,
    js_runtimes=None,
    allow_unplayable=None,
    outtmpl=None
):
    """
    Return a fresh yt-dlp options dict.
    Provide codec/quality/outtmpl to override defaults from config.
    """
    codec = codec or config.CODEC
    quality = quality or config.QUALITY
    allow_unplayable = allow_unplayable or config.ALLOW_UNPLAYABLE_FORMATS
    outtmpl = outtmpl or os.path.join(config.OUTPUT_DIR, '%(playlist_index)02d - %(title)s.%(ext)s')

    base = {
        'format': 'bestaudio/best',
        'outtmpl': outtmpl,
        'ffmpeg_location': config.FFMPEG_LOCATION,
        'ignoreerrors': True,                             # do not stop the entire process on a single error
        'allow_unplayable_formats': allow_unplayable,     # attempt formats that may not be fully supported
        'continuedl': True,                               # allow partial resume if a previous download exists
        # 'cookiefile': 'cookies.txt',                    # uncomment if you use cookies for age/geo-restricted content
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': codec,
            'preferredquality': quality,
        }],
    }

    # set js runtimes if provided
    if js_runtimes:
        base['js_runtimes'] = js_runtimes

    # return a copy to avoid accidental shared-state mutation
    return copy.deepcopy(base)

def get_playlist_length(url, force_full=False):
    """
    Fast probe to get playlist length without expanding every entry.
    Returns (length, info, was_flat).
    - If force_full is False: first tries a flat extract (cheap).
      If length <= BULK_THRESHOLD or force_full True, it will fetch full info.
    - was_flat: True if returned info is from extract_flat (lightweight).
    """
    # 1) Fast flat probe (cheap, does not fetch per-video metadata)
    flat_opts = {'extract_flat': True}
    try:
        with YoutubeDL(flat_opts) as ydl:
            flat_info = ydl.extract_info(url, download=False)
    except Exception:
        # If flat probe fails, fall back to full probe
        flat_info = None

    if flat_info:
        # Try to get n_entries cheaply
        n = flat_info.get('n_entries')
        if isinstance(n, int):
            length = n
        else:
            entries = flat_info.get('entries')
            try:
                length = len(entries) if entries is not None else 1
            except TypeError:
                # entries might be generator; materialize minimally
                length = sum(1 for _ in entries) if entries is not None else 1

        # If caller wants full info or length is small enough, fetch full info
        if force_full or length <= config.BULK_THRESHOLD:
            try:
                with YoutubeDL({}) as ydl:
                    full_info = ydl.extract_info(url, download=False)
                # ensure entries materialized
                entries_full = full_info.get('entries')
                if entries_full and not isinstance(entries_full, list):
                    full_info['entries'] = list(entries_full)
                return length, full_info, False  # returned full_info, was_flat False
            except Exception:
                # if full probe fails, return flat result (still useful for length)
                return length, flat_info, True
        else:
            # return flat_info (cheap) and indicate it's flat
            return length, flat_info, True

    # If flat probe failed, fallback to full probe (may be slow)
    try:
        with YoutubeDL({}) as ydl:
            info = ydl.extract_info(url, download=False)
        entries = info.get('entries')
        if entries and not isinstance(entries, list):
            info['entries'] = list(entries)
        length = info.get('n_entries') if isinstance(info.get('n_entries'), int) else (len(info.get('entries')) if info.get('entries') else 1)
        return length, info, False
    except Exception as e:
        # give up: treat as single item
        return 1, {}, False

def download_audio_from_url(
    url,
    info=None,
    codec=config.CODEC,
    allow_unplayable=config.ALLOW_UNPLAYABLE_FORMATS,
    quality=config.QUALITY,
    js_runtimes=None
):
    """
    Download a single URL or a playlist represented by `info`.
    If `info` is None, the function will probe the URL itself.
    """
    # If no info provided, probe once (download=False)
    if info is None:
        try:
            with YoutubeDL({}) as probe_ydl:
                info = probe_ydl.extract_info(url, download=False)
        except Exception as e:
            print(f"Error probing {url}: {e}")
            return

    # Ensure entries are materialized if it's a playlist
    entries = info.get('entries')
    if entries and not isinstance(entries, list):
        try:
            entries = list(entries)
            info['entries'] = entries
        except Exception:
            pass

    # Prepare options
    ydl_opts = make_ydl_opts(
        codec=codec,
        quality=quality,
        js_runtimes=js_runtimes,
        allow_unplayable=allow_unplayable,
        outtmpl=os.path.join(config.OUTPUT_DIR, '%(playlist_index)02d - %(title)s.%(ext)s')
    )

    # If we have entries, process them one-by-one (do NOT call ydl.download([url]) on the playlist)
    if entries:
        ydl_opts['ignoreerrors'] = False  # handle exceptions manually per entry
        with YoutubeDL(ydl_opts) as ydl:
            for entry in entries:
                try:
                    title = entry.get('title') or entry.get('id') or 'unknown'
                    idx = entry.get('playlist_index') or '?'
                    print(f"Downloading [{idx}] {title}")
                    # if entry is a dict with enough metadata, process_info avoids re-extracting
                    ydl.process_info(entry)
                except Exception as e:
                    print(f"Skipped {entry.get('title') or entry.get('id')}: {e}")
        return

    # If info indicates playlist but entries missing, try to re-probe to get entries
    if info.get('is_playlist'):
        try:
            with YoutubeDL({}) as probe_ydl:
                info2 = probe_ydl.extract_info(url, download=False)
            entries2 = info2.get('entries')
            if entries2:
                # materialize and recurse to process entries
                info2['entries'] = list(entries2) if not isinstance(entries2, list) else entries2
                return download_audio_from_url(
                    url,
                    info=info2,
                    codec=codec,
                    quality=quality,
                    js_runtimes=js_runtimes
                )
        except Exception as e:
            print(f"Could not obtain playlist entries for {url}: {e}")
            # fallthrough to single-video attempt

    # Single video fallback: download the single URL
    ydl_opts_single = make_ydl_opts(codec=codec, quality=quality,
                                    js_runtimes=js_runtimes,
                                    allow_unplayable=allow_unplayable,
                                    outtmpl=os.path.join(config.OUTPUT_DIR, '%(title)s.%(ext)s'))
    with YoutubeDL(ydl_opts_single) as ydl:
        try:
            ydl.download([url])
            print(f"Downloaded: {url}")
        except Exception as e:
            print(f"Error downloading {url}: {e}")
