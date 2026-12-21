#!/usr/bin/env python3

from datetime import datetime
import html
import os
import urllib.parse

BASE_URL = "https://anirban001.github.io"

# Files or directories to ignore
IGNORE_DIRS = {".git", ".github"}
IGNORE_FILES = {"generate_index.py", ".DS_Store"}


def _get_files():
    file_list = []
    for root, dirs, files in os.walk("."):
        # Skip hidden directories and ignored directories
        dirs[:] = sorted(
            [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".")]
        )

        for f in sorted(files):
            if f in IGNORE_FILES or f.startswith("."):
                continue

            # Get clean relative path without leading './'
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, ".")

            # Get file size and local modification time
            stat = os.stat(full_path)
            size_bytes = stat.st_size
            mtime = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")

            file_list.append((rel_path, size_bytes, mtime))

    # Sort alphabetically like standard `find . -type f | sort`
    file_list.sort(key=lambda x: x[0])
    return file_list


def _format_size(size):
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def _generate_html(files):
    rows = []
    for rel_path, size, mtime in files:
        # URL-encode each path segment safely while keeping forward slashes
        encoded_path = "/".join(
            urllib.parse.quote(part) for part in rel_path.split(os.sep)
        )
        full_url = f"{BASE_URL.rstrip('/')}/{encoded_path}"
        display_path = html.escape(rel_path)

        rows.append(
            f"""
        <tr>
            <td><a href="{full_url}">{display_path}</a></td>
            <td>{mtime}</td>
            <td>{_format_size(size)}</td>
        </tr>"""
        )

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Index of {html.escape(BASE_URL)}</title>
    <style>
        body {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; max-width: 900px; margin: 2rem auto; padding: 0 1rem; line-height: 1.5; }}
        h2 {{ border-bottom: 1px solid #ccc; padding-bottom: 0.5rem; }}
        table {{ width: 100%; border-collapse: collapse; text-align: left; }}
        th, td {{ padding: 6px 10px; border-bottom: 1px solid #eee; }}
        th {{ color: #555; }}
        a {{ text-decoration: none; color: #0969da; }}
        a:hover {{ text-decoration: underline; }}
    </style>
</head>
<body>
    <h2>Index of {html.escape(BASE_URL)}</h2>
    <table>
        <thead>
            <tr>
                <th>Path</th>
                <th>Modified</th>
                <th>Size</th>
            </tr>
        </thead>
        <tbody>{"".join(rows)}
        </tbody>
    </table>
</body>
</html>
"""
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Generated index.html with {len(files)} files.")


if __name__ == "__main__":
    files = _get_files()
    _generate_html(files)
