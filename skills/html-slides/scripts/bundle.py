#!/usr/bin/env python3
"""把簡報打包成「單一 HTML 檔」，沒有網路也能開。

    python bundle.py <簡報資料夾>/index.html [-o 輸出檔.html]

做四件事：
1. <link rel="stylesheet"> 與 <script src> 指到的 CSS／JS（CDN 或本機）改成內嵌
2. 本機圖片（<img src>、data-background-image、CSS url()）改成 base64 data URI
3. 檢查還有沒有殘留的外部連結，有就列出來
4. 檢查 JS 的 import、importmap 與 3D 模型檔：這些不會內嵌，離線會失效

預設輸出到同一個資料夾的 <資料夾名>-standalone.html，原本的 index.html 不動。
只用 Python 標準函式庫。影片檔不內嵌（太大），會列在警告裡。
"""
from __future__ import annotations

import argparse
import base64
import mimetypes
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

REMOTE = re.compile(r"^(?:https?:)?//", re.I)
VIDEO_EXT = {".mp4", ".webm", ".mov", ".m4v", ".ogv"}
warnings: list[str] = []


def fetch(url: str) -> bytes:
    if url.startswith("//"):
        url = "https:" + url
    req = urllib.request.Request(url, headers={"User-Agent": "html-slides-bundle"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def read_ref(ref: str, base_dir: Path, base_url: str | None = None) -> tuple[bytes, str] | None:
    """讀一個資源，回傳 (內容, 它自己的位置)；讀不到回傳 None 並記一筆警告。"""
    ref = ref.strip()
    try:
        if REMOTE.match(ref):
            return fetch(ref), ref
        if base_url:  # 遠端 CSS 裡的相對路徑
            url = urllib.parse.urljoin(base_url, ref)
            return fetch(url), url
        path = (base_dir / urllib.parse.unquote(ref.split("#")[0].split("?")[0])).resolve()
        return path.read_bytes(), str(path)
    except Exception as e:  # noqa: BLE001
        warnings.append(f"讀不到 {ref}（{e.__class__.__name__}: {e}）")
        return None


def data_uri(data: bytes, name: str) -> str:
    mime = mimetypes.guess_type(name.split("?")[0])[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def inline_css_urls(css: str, base_dir: Path, base_url: str | None) -> str:
    # 遠端 @import（多半是網路字型）直接拿掉：離線時載不到，版面有自己的字型設定
    css = re.sub(r"@import\s+(?:url\()?\s*['\"]?(?:https?:)?//[^;]+;", "", css)

    def repl(m: re.Match) -> str:
        ref = m.group(2)
        if ref.startswith(("data:", "#")):
            return m.group(0)
        if Path(ref.split("?")[0]).suffix.lower() in VIDEO_EXT:
            return m.group(0)
        got = read_ref(ref, base_dir, base_url)
        return f"url({data_uri(got[0], ref)})" if got else m.group(0)

    return re.sub(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", repl, css)


def check_offline(html: str) -> None:
    """找出打包抓不到、離線會失效的寫法：JS 的 import、importmap、另外載入的 3D 模型。"""
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    for attrs, js in re.findall(r"<script\b([^>]*)>(.*?)</script>", html, re.S | re.I):
        if re.search(r"type\s*=\s*['\"]?importmap", attrs, re.I):
            warnings.append("importmap 不會內嵌：改用 <script src> 的傳統版本，或先合併成一個 JS 檔")
            continue
        for ref in re.findall(r"""\bimport\b\s*(?:\(\s*|[\w*{][^'";()]*?\bfrom\s*)?['"]([^'"]+)['"]""", js):
            warnings.append(f"JS 的 import 不會內嵌：{ref}（改用 <script src> 的傳統版本，或先合併成一個 JS 檔）")
        for ref in re.findall(r"""['"](?!data:)([^'"\s]+\.(?:glb|gltf|hdr|stl|obj))['"]""", js, re.I):
            warnings.append(f"3D 檔不會內嵌：{ref}（轉成 data URI，或和 HTML 放在一起並用伺服器開）")


def bundle(src: Path) -> str:
    base = src.parent
    html = src.read_text(encoding="utf-8")
    check_offline(html)

    def link(m: re.Match) -> str:
        tag = m.group(0)
        if not re.search(r"rel\s*=\s*['\"]?stylesheet", tag, re.I):
            return tag
        href = re.search(r"href\s*=\s*['\"]([^'\"]+)['\"]", tag)
        got = href and read_ref(href.group(1), base)
        if not got:
            return tag
        ref = href.group(1)
        css = got[0].decode("utf-8", "replace")
        css = inline_css_urls(css, Path(got[1]).parent if not REMOTE.match(ref) else base,
                              got[1] if REMOTE.match(ref) else None)
        return f"<style>/* {ref} */\n{css}\n</style>"

    def script(m: re.Match) -> str:
        attrs, ref = m.group(1) + m.group(3), m.group(2)
        got = read_ref(ref, base)
        if not got:
            return m.group(0)
        js = got[0].decode("utf-8", "replace").replace("</script", "<\\/script")
        attrs = re.sub(r"\s(?:defer|async|crossorigin(?:=['\"][^'\"]*['\"])?|integrity=['\"][^'\"]*['\"])", "", attrs)
        return f"<script{attrs}>/* {ref} */\n{js}\n</script>"

    def asset(m: re.Match) -> str:
        ref = m.group(3)
        if ref.startswith("data:") or REMOTE.match(ref):
            return m.group(0)
        if Path(ref.split("?")[0]).suffix.lower() in VIDEO_EXT:
            warnings.append(f"影片不內嵌：{ref}（請和 HTML 放在一起）")
            return m.group(0)
        got = read_ref(ref, base)
        return f"{m.group(1)}{m.group(2)}{data_uri(got[0], ref)}{m.group(2)}" if got else m.group(0)

    # 先處理 HTML 自己的圖片與行內 CSS，再內嵌外部 CSS／JS（避免去改函式庫程式碼裡的字串）
    html = re.sub(r"(<(?:img|source|video)\b[^>]*?\ssrc\s*=\s*)(['\"])([^'\"]+)\2", asset, html, flags=re.I)
    html = re.sub(r"(<video\b[^>]*?\sposter\s*=\s*)(['\"])([^'\"]+)\2", asset, html, flags=re.I)
    html = re.sub(r"(\sdata-background-image\s*=\s*)(['\"])([^'\"]+)\2", asset, html, flags=re.I)
    html = inline_css_urls(html, base, None)
    html = re.sub(r"<link\b[^>]*>", link, html, flags=re.I)
    html = re.sub(r"<script\b([^>]*?)\ssrc\s*=\s*['\"]([^'\"]+)['\"]([^>]*)>\s*</script>", script, html, flags=re.I)
    return html


def main() -> int:
    ap = argparse.ArgumentParser(description="把 Reveal.js 簡報打包成單一離線 HTML 檔")
    ap.add_argument("index", type=Path, help="簡報的 index.html")
    ap.add_argument("-o", "--output", type=Path, help="輸出檔（預設：<資料夾名>-standalone.html）")
    args = ap.parse_args()

    src = args.index.resolve()
    if not src.is_file():
        print(f"找不到 {src}", file=sys.stderr)
        return 2
    out = (args.output or src.parent / f"{src.parent.name}-standalone.html").resolve()
    html = bundle(src)
    out.write_text(html, encoding="utf-8", newline="\n")

    left = sorted(set(re.findall(r"""<(?:link|script|img|source|iframe)\b[^>]*?\s(?:src|href)\s*=\s*['"]((?:https?:)?//[^'"]+)""", html, re.I)))
    for w in warnings:
        print("⚠️ ", w)
    for u in left:
        print("⚠️  仍需網路：", u)
    print(f"✅ {out}（{out.stat().st_size / 1024 / 1024:.1f} MB）")
    return 1 if (warnings or left) else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
