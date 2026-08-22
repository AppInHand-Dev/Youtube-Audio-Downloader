"""
# v2.3.0 21/08/2026
# Author: AppInHand-Dev
"""

import config
import functions

import sys
import os
import argparse


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Download audio from a single URL or from a file with URLs.')
    parser.add_argument('url', nargs='?', help='YouTube video or playlist URL (optional if --file is provided)')
    parser.add_argument('--file', '-f', dest='file_path', help='Path to a file with URLs (one per line)')
    parser.add_argument(
        '--codec', '-c',
        dest='codec',
        choices=['mp3', 'wav', 'flac', 'aac'],
        help="Output format: 'mp3'|'wav'|'flac'|'aac' (overrides CODEC in config.py)",
        default=None
    )
    parser.add_argument('--js-runtimes', help='JS runtime for yt-dlp (e.g. node, deno, quickjs or runtime:path)')
    parser.add_argument('--allow-unplayable', action='store_true', help='Enable downloading unplayable formats (debug only)')
    parser.add_argument('--allow-bulk', action='store_true', help='Allow downloading playlists larger than threshold')
    parser.add_argument('--i-have-rights', action='store_true', help='Confirm you have rights to download these items')
    args = parser.parse_args()

    js_runtimes_dict = functions.parse_js_runtimes_arg(args.js_runtimes) or (config.JS_RUNTIMES if hasattr(config, 'JS_RUNTIMES') else None)

    codec = args.codec or config.CODEC
    js_runtimes = args.js_runtimes or config.JS_RUNTIMES

    # Decide source: positional URL has priority, otherwise --file
    if not args.url and not args.file_path:
        print("Usage: python main.py <URL> OR python main.py --file urls.txt [--allow-bulk --i-have-rights]")
        sys.exit(1)

    os.makedirs(config.OUTPUT_DIR, exist_ok=True)

    # FILE MODE: probe each URL, enforce threshold, then call the single function
    if args.file_path:
        urls = functions.read_urls_from_file(args.file_path)
        if not urls:
            print(f"No valid URL in {args.file_path}")
            sys.exit(1)

        for u in urls:
            try:
                length, info, was_flat = functions.get_playlist_length(u, force_full=False)
            except Exception as e:
                print(f"Warning: could not probe {u}: {e}. Skipping this URL.")
                continue

            if length > config.BULK_THRESHOLD and not (args.allow_bulk and args.i_have_rights):
                print(f"!!! WARNING: Playlist contains {length} items. Provide --allow-bulk and --i-have-rights to proceed.")
                sys.exit(1)

            # If info is flat (lightweight), request full info now to allow per-entry processing
            if was_flat:
                # re-probe full info to get entries metadata (only done when allowed)
                _, info_full, _ = functions.get_playlist_length(u, force_full=True)
                info = info_full

            # call the single function, passing the probed info to avoid re-probing
            functions.download_audio_from_url(u, info=info, codec=codec, quality=config.QUALITY, js_runtimes=js_runtimes_dict)

        sys.exit(0)

    # SINGLE URL MODE
    url = args.url
    try:
        length, info, was_flat = functions.get_playlist_length(url, force_full=False)
    except Exception as e:
        print(f"Error while probing URL: {e}")
        sys.exit(1)

    if length > config.BULK_THRESHOLD and not (args.allow_bulk and args.i_have_rights):
        print(f"!!! WARNING: Playlist contains {length} items. Provide --allow-bulk and --i-have-rights to proceed.")
        sys.exit(1)

    # If info is flat (lightweight), request full info now to allow per-entry processing
    if was_flat:
        # re-probe full info to get entries metadata (only done when allowed)
        _, info_full, _ = functions.get_playlist_length(url, force_full=True)
        info = info_full

    functions.download_audio_from_url(url, info=info, codec=codec, quality=config.QUALITY, js_runtimes=js_runtimes_dict)
