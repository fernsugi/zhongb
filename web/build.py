"""Build the static GitHub Pages site for zhongb into _site/."""

import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

REPO_ROOT = os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WEB_DIR = os.path.realpath(os.path.dirname(os.path.abspath(__file__)))

WEB_FILES = [
    "index.html",
    "style.css",
    "app.js",
    "worker.js",
]

PYTHON_FILES = [
    "const.py",
    "lexicon.py",
    "morpher.py",
    "unmorpher.py",
    "character_readings.tsv",
    "word_readings.tsv",
    "lexicon.tsv",
]

JIEBA_DROP_PREFIXES = (
    "jieba/lac_small/",
    "jieba/analyse/",
)


def _should_drop_jieba_member(name):
    return name.startswith(JIEBA_DROP_PREFIXES) or name.endswith(".p")


def _record_hash(data):
    digest = hashlib.sha256(data).digest()
    return "sha256=" + base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def slim_jieba_wheel(src_path, dst_path):
    """Strip unused paddle/TF-IDF/Jython files from the jieba wheel."""
    records = []
    record_name = None
    with zipfile.ZipFile(src_path, "r") as zin, zipfile.ZipFile(
        dst_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
    ) as zout:
        for info in zin.infolist():
            if info.filename.endswith(".dist-info/RECORD"):
                record_name = info.filename
                continue
            if _should_drop_jieba_member(info.filename):
                continue
            data = zin.read(info.filename)
            zout.writestr(info, data)
            records.append(f"{info.filename},{_record_hash(data)},{len(data)}")
        if record_name:
            records.append(f"{record_name},,")
            zout.writestr(record_name, ("\n".join(records) + "\n").encode("utf-8"))


def build_wheels(wheels_dir):
    os.makedirs(wheels_dir, exist_ok=True)
    req_path = os.path.join(REPO_ROOT, "requirements.txt")
    wheel_names = []
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "wheel",
                "--no-deps",
                "-r",
                req_path,
                "-w",
                tmpdir,
            ],
            check=True,
        )
        for name in sorted(os.listdir(tmpdir)):
            if not name.endswith(".whl"):
                continue
            src = os.path.join(tmpdir, name)
            dst = os.path.join(wheels_dir, name)
            if name.startswith("jieba-"):
                slim_jieba_wheel(src, dst)
            else:
                shutil.copy2(src, dst)
            wheel_names.append(name)

    manifest_path = os.path.join(wheels_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"wheels": wheel_names}, f, indent=2)
    return wheel_names


def _remove_path(path):
    if os.path.islink(path) or os.path.isfile(path):
        os.unlink(path)
    elif os.path.isdir(path):
        shutil.rmtree(path)


def _build_hash():
    h = hashlib.sha256()
    for name in WEB_FILES:
        with open(os.path.join(WEB_DIR, name), "rb") as f:
            h.update(f.read())
    for name in PYTHON_FILES:
        with open(os.path.join(REPO_ROOT, name), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:10]


def build_site(output_dir):
    real_out = os.path.realpath(output_dir)
    if real_out == REPO_ROOT or os.path.commonpath([real_out, WEB_DIR]) in (
        real_out,
        WEB_DIR,
    ):
        raise ValueError(
            f"Refusing to build into {real_out!r}: overlaps with repository or web/ sources"
        )
    os.makedirs(real_out, exist_ok=True)
    version = _build_hash()

    for name in WEB_FILES:
        dst = os.path.join(real_out, name)
        _remove_path(dst)
        if name == "index.html":
            with open(os.path.join(WEB_DIR, name), encoding="utf-8") as f:
                html = f.read()
            html = html.replace('href="style.css"', f'href="style.css?v={version}"')
            html = html.replace('src="app.js"', f'src="app.js?v={version}"')
            with open(dst, "w", encoding="utf-8") as f:
                f.write(html)
        else:
            shutil.copy2(os.path.join(WEB_DIR, name), dst)

    py_dir = os.path.join(real_out, "zhongb")
    _remove_path(py_dir)
    os.makedirs(py_dir, exist_ok=True)
    for name in PYTHON_FILES:
        shutil.copy2(os.path.join(REPO_ROOT, name), os.path.join(py_dir, name))

    wheels_dir = os.path.join(real_out, "wheels")
    _remove_path(wheels_dir)
    wheels = build_wheels(wheels_dir)

    # Disable Jekyll on GitHub Pages
    nojekyll = os.path.join(real_out, ".nojekyll")
    _remove_path(nojekyll)
    with open(nojekyll, "w", encoding="utf-8"):
        pass

    print(f"Built site in {real_out} with wheels: {', '.join(wheels)}")


def main():
    parser = argparse.ArgumentParser(description="Build the zhongb static site.")
    parser.add_argument(
        "--output",
        "-o",
        default=os.path.join(REPO_ROOT, "_site"),
        help="Output directory (default: _site)",
    )
    args = parser.parse_args()
    build_site(args.output)


if __name__ == "__main__":
    main()
