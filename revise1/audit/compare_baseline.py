"""Compare an unmodified submission ZIP, its compiled PDF, and the journal proof."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unicodedata
from zipfile import ZipFile

from pypdf import PdfReader


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def normalized_text(text):
    # Remove only the submission-system overlays and the build identification.
    text = text.replace("For Review Only\n", "")
    text = re.split(r"\nPage \d+ of \d+\n", text)[0]
    text = re.sub(r"\(LATEX:.*?\)", "", text)
    # PDF engines encode author-name accents differently. Preserve punctuation,
    # case, all digits, signs, and hyphens; ignore whitespace and accent encoding.
    text = unicodedata.normalize("NFKD", text)
    text = re.sub(r"[\u0300-\u036fˇ]", "", text)
    return re.sub(r"\s", "", text)


def image_records(reader, start):
    records = []
    for index in range(start, len(reader.pages)):
        for image in reader.pages[index].images:
            rgb = image.image.convert("RGB")
            records.append({
                "manuscript_page": index - start + 1,
                "size": list(rgb.size),
                "sha256_rgb_pixels": sha256(rgb.tobytes()),
            })
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", type=Path, required=True)
    parser.add_argument("--compiled", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    proof = PdfReader(args.proof)
    compiled = PdfReader(args.compiled)
    page_count_match = len(proof.pages) - 2 == len(compiled.pages)
    pages = []
    for i in range(min(len(proof.pages) - 2, len(compiled.pages))):
        left = normalized_text(proof.pages[i + 2].extract_text())
        right = normalized_text(compiled.pages[i].extract_text())
        pages.append({
            "proof_file_page": i + 3,
            "manuscript_page": i + 1,
            "normalized_text_equal": left == right,
            "proof_text_sha256": sha256(left.encode()),
            "compiled_text_sha256": sha256(right.encode()),
        })

    images = {"proof": image_records(proof, 2),
              "compiled": image_records(compiled, 0)}
    fingerprints = {
        label: Counter((item["manuscript_page"], tuple(item["size"]),
                        item["sha256_rgb_pixels"]) for item in records)
        for label, records in images.items()
    }
    image_match = fingerprints["proof"] == fingerprints["compiled"]
    members = []
    with ZipFile(args.zip) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            local = (args.source / item.filename).resolve()
            if not local.is_relative_to(args.source.resolve()):
                raise ValueError(f"Unsafe archive path: {item.filename}")
            expected = sha256(archive.read(item))
            actual = sha256(local.read_bytes()) if local.is_file() else None
            members.append({"path": item.filename, "zip_sha256": expected,
                            "local_sha256": actual, "equal": expected == actual})
    matched = (page_count_match and all(p["normalized_text_equal"] for p in pages)
               and image_match and all(m["equal"] for m in members))
    result = {
        "automated_checks_passed": matched,
        "proof_pages": len(proof.pages),
        "compiled_pages": len(compiled.pages),
        "cover_pages_excluded": 2,
        "page_count_match": page_count_match,
        "pages": pages,
        "raster_pixels_match_on_corresponding_pages": image_match,
        "raster_images": images,
        "zip_members": members,
        "inputs_sha256": {name: sha256(path.read_bytes()) for name, path in
                          [("proof", args.proof), ("compiled", args.compiled),
                           ("zip", args.zip)]},
        "limitations": "Vector figures and layout additionally require visual review. "
                       "This is manuscript-content equivalence, not PDF byte identity.",
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"passed": matched, "matching_text_pages":
                      sum(p["normalized_text_equal"] for p in pages),
                      "raster_images_per_pdf": {k: len(v) for k, v in images.items()},
                      "unchanged_zip_members": sum(m["equal"] for m in members)},
                     ensure_ascii=False))
    return 0 if matched else 1


if __name__ == "__main__":
    raise SystemExit(main())
