"""Render crop inputs from the original scans while omitting the separate NCCU logo."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

import fitz
from PIL import Image, ImageChops
import pikepdf

ROOT = Path(__file__).resolve().parents[4]
FS = ROOT / "solutions_full"
WORK = Path(__file__).resolve().parent
PIDS = ("nccu-113-dm_la", "nccu-107-ds_algo")
papers = {p["paper_id"]: p for p in json.loads((ROOT / "data/papers.json").read_text())}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_crop_inputs(pid):
    src = ROOT / papers[pid]["local_path"]
    source_hash = sha256(src)
    work = WORK / pid
    clean_pdf = work / "scan-for-crops.pdf"
    out = FS / "build" / pid

    with pikepdf.Pdf.open(src) as pdf:
        for page in pdf.pages:
            logo = page.Resources.XObject["/Fm0"]
            assert str(logo.Subtype) == "/Form"
            assert list(logo.Resources.XObject.keys()) == ["/Im0"]
            logo_image = logo.Resources.XObject["/Im0"]
            assert (int(logo_image.Width), int(logo_image.Height)) == (321, 314)
            form_draws = [
                list(op.operands)
                for op in pikepdf.parse_content_stream(logo)
                if str(op.operator) == "Do"
            ]
            assert form_draws == [[pikepdf.Name("/Im0")]]
            instructions = pikepdf.parse_content_stream(page)
            filtered = [
                op for op in instructions
                if not (str(op.operator) == "Do" and list(op.operands) == [pikepdf.Name("/Fm0")])
            ]
            assert len(instructions) - len(filtered) == 1
            page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(filtered))
        pdf.save(clean_pdf)

    subprocess.run(["pdftoppm", "-r", "150", "-png", str(clean_pdf), str(work / "scan")], check=True)
    lines_path = out / "layout/lines.json"
    lines = json.loads(lines_path.read_text())
    with fitz.open(src) as original:
        scale = 150 / 72
        for i, page in enumerate(original, 1):
            old_path = out / f"p-{i}.png"
            cleaned = work / f"scan-{i}.png"
            with Image.open(old_path) as before, Image.open(cleaned) as after:
                assert before.size == after.size
                x0, y0, x1, y1 = ImageChops.difference(before.convert("RGB"), after.convert("RGB")).getbbox()
            (logo_info,) = [im for im in page.get_image_info() if (im["width"], im["height"]) == (321, 314)]
            left, top, right, bottom = logo_info["bbox"]
            assert math.floor(scale * left) - 1 <= x0 < x1 <= math.ceil(scale * right) + 1
            assert math.floor(scale * top) - 1 <= y0 < y1 <= math.ceil(scale * bottom) + 1
            destination = out / f"clean-p-{i}.png"
            shutil.copyfile(cleaned, destination)
            lines[i-1]["file"] = destination.name
            lines[i-1]["sha256"] = sha256(destination)
            print(f"{pid} page {i}: changed pixels confined to logo bounds {(x0, y0, x1, y1)}")
    assert sha256(src) == source_hash
    lines_path.write_text(json.dumps(lines, ensure_ascii=False, indent=1))
    layout = FS / "src" / f"{pid}.layout.json"
    layout.write_text(re.sub(r'("lines_sha256": ")[0-9a-f]{64}(")',
                             lambda m: m[1] + sha256(lines_path) + m[2],
                             layout.read_text(), count=1))


for pid in PIDS:
    render_crop_inputs(pid)
