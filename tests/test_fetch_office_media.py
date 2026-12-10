"""fetch.py reads Word and Excel bodies as words and skips audio, video and images (2026-12-04)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fetch  # noqa: E402
import clean_work  # noqa: E402


def test_media_by_address_type_and_bytes():
    assert fetch.is_media("https://www.utah.gov/pmn/files/1416241.MP3")
    assert fetch.is_media(content_type="audio/mpeg")
    assert fetch.is_media(raw=b"\x00\x00\x00 ftypisom\x00\x00\x02\x00")
    assert fetch.is_media(raw=b"ID3\x04\x00\x00\x00")
    assert not fetch.is_media("https://x.gov/a.pdf", "application/pdf", b"%PDF-1.7")
    assert not fetch.is_media("https://x.gov/agenda", "text/html", b"<html>")


def test_extract_skips_media(tmp_path):
    notes = []
    text, _ = fetch._extract("https://x.gov/files/1.m4a", str(tmp_path / "b"), "", b"\x00\x00\x00 ftypM4A " + b"Z" * 100, notes)
    assert text == "" and "media" in notes


def test_docx_and_xlsx_words(tmp_path):
    import docx
    import openpyxl
    d = docx.Document()
    d.add_paragraph("Gas turbine generator, 250 MW, Oak Ridge Data Center")
    dp = tmp_path / "a.docx"
    d.save(dp)
    notes = []
    text, _ = fetch._extract("https://x.gov/files/1.docx", str(tmp_path / "b1"), "", dp.read_bytes(), notes)
    assert "250 MW, Oak Ridge Data Center" in text and "office" in notes
    wb = openpyxl.Workbook()
    wb.active.append(["Unit", "Capacity MW"])
    wb.active.append(["CT-1", 240])
    xp = tmp_path / "a.xlsx"
    wb.save(xp)
    text, _ = fetch._extract("https://x.gov/files/2.xlsx", str(tmp_path / "b2"), "", xp.read_bytes(), [])
    assert "CT-1\t240" in text


def test_clean_work_flags_copies_that_are_not_text(tmp_path):
    (tmp_path / "a.mp3.txt").write_text("ID3 junk")
    (tmp_path / "b.txt").write_bytes(b"\xd0\xcf\x11\xe0\x00\x00binary")
    (tmp_path / "c.txt").write_text('<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">')
    (tmp_path / "d.txt").write_text("Planning commission minutes. Item 4: backup generators, 60 MW.")
    assert clean_work.not_text(tmp_path / "a.mp3.txt")
    assert clean_work.not_text(tmp_path / "b.txt")
    assert clean_work.not_text(tmp_path / "c.txt")
    assert clean_work.not_text(tmp_path / "d.txt") is None
