"""A7 tests: photo preparation (EXIF removal, size, duplicates, naming) and coverage report."""
import csv

import pytest
from a7_prepare_queries import (
    coverage,
    parse_query_name,
    prepare,
    render_table,
    update_doc,
)
from PIL import Image


def make_photo(path, size=(1200, 800), color=(120, 30, 30), exif=False):
    img = Image.new("RGB", size, color)
    if exif:
        data = img.getexif()
        data[0x0112] = 6        # orientation: rotate 90
        data[0x010F] = "PhoneMaker"
        data[0x0132] = "2026:12:20 10:11:12"
        img.save(path, "JPEG", exif=data)
    else:
        img.save(path, "JPEG")


def test_prepare_resizes_strips_exif_and_writes_manifest(tmp_path):
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    make_photo(raw / "sofa-1-phone.jpg", exif=True)
    make_photo(raw / "table-1-camera.jpg", size=(300, 200), color=(10, 90, 10))
    rows = prepare(raw, out)
    assert [r["id"] for r in rows] == ["qA01", "qA02"]
    first = Image.open(out / "qA01.jpg")
    assert max(first.size) == 512
    assert first.size[1] > first.size[0]          # orientation tag 6 was applied (landscape -> portrait)
    assert len(first.getexif()) == 0              # no EXIF left (no GPS, no device)
    assert Image.open(out / "qA02.jpg").size == (300, 200)  # never upscaled
    assert rows[0]["taken_on"] == "2026-12-20" and rows[1]["taken_on"] == ""
    with open(out / "manifest.csv", newline="") as fh:
        assert [r["category"] for r in csv.DictReader(fh)] == ["sofa", "table"]


def test_prepare_rejects_bad_name_web_source_and_duplicates(tmp_path):
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    make_photo(raw / "IMG_2031.jpg")
    with pytest.raises(ValueError):
        prepare(raw, out)                          # name does not follow the rule
    (raw / "IMG_2031.jpg").unlink()
    make_photo(raw / "sofa-1-web.jpg")
    with pytest.raises(ValueError, match="phone or camera"):
        prepare(raw, out)
    (raw / "sofa-1-web.jpg").unlink()
    make_photo(raw / "sofa-1-phone.jpg")
    (raw / "sofa-2-phone.jpg").write_bytes((raw / "sofa-1-phone.jpg").read_bytes())
    with pytest.raises(ValueError, match="duplicate"):
        prepare(raw, out)


def test_coverage_reports_missing_categories():
    a = [{"category": "sofa"}, {"category": "sofa"}, {"category": "bed"}]
    b = [{"category": "shoes"}]
    cov = coverage(a, b)
    assert cov["A"]["sofa"] == 2 and cov["both"]["shoes"] == 1
    assert "sofa" not in cov["missing"] and "wall_art" in cov["missing"]


def test_doc_table_is_replaced_between_markers(tmp_path):
    doc = tmp_path / "T.md"
    doc.write_text("intro\n<!-- A-TABLE-START -->\nold\n<!-- A-TABLE-END -->\nend\n", encoding="utf-8")
    rows = [{"id": "qA01", "category": "sofa", "source": "phone", "taken_on": "", "original_name": "sofa-1-phone.jpg"}]
    assert update_doc(rows, doc)
    text = doc.read_text(encoding="utf-8")
    assert "qA01" in text and "old" not in text and text.startswith("intro") and text.rstrip().endswith("end")
    assert render_table(rows).count("\n") == 2
    doc.write_text("no markers here", encoding="utf-8")
    assert update_doc(rows, doc) is False


def test_out_of_catalog_names_and_coverage(tmp_path):
    assert parse_query_name("other-pizza_cutter-1-phone") == ("other", "pizza_cutter", "phone")
    assert parse_query_name("sofa-2-camera") == ("sofa", "", "camera")
    with pytest.raises(ValueError):
        parse_query_name("fan-1-phone")                # not a catalog category and not other-...
    with pytest.raises(ValueError):
        parse_query_name("other-1-phone")              # the object name is required
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    make_photo(raw / "chair-1-phone.jpg")
    make_photo(raw / "other-fan-1-phone.jpg", color=(10, 10, 200))
    rows = prepare(raw, out)
    assert [(r["category"], r["object"]) for r in rows] == [("chair", ""), ("other", "fan")]
    cov = coverage(rows, [])
    assert "other" not in cov["A"] and cov["A"]["chair"] == 1
    assert "| fan |" in render_table(rows)
