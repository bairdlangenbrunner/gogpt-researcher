"""Offline test for the Duke readers shared by the Carolinas scopes (scopes/us-nc/duke_lib.py): plan page PDF links. No network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

d = load_scope_module("us-nc", "duke_lib")
HTML = ('<a href="/-/media/pdfs/our-company/carolinas-resource-plan/2025/appendix-c-quantitative-analysis-web.pdf?rev=abc">Appendix C &ndash; Quantitative Analysis</a>'
        '<a href="/-/media/pdfs/our-company/irp-carolinas/carolinas-irp-mtg-1-summary.pdf?rev=def">Meeting 1 summary</a>'
        '<a href="/-/media/pdfs/our-company/carolinas-resource-plan/2025/00-executive-summary-2025-nc-final-nodocket.pdf?rev=ghi">Executive Summary</a>')


def test_pdf_links():
    got = d.pdf_links(HTML)
    assert len(got) == 3 and got[0]["label"] == "Appendix C - Quantitative Analysis"
    assert got[0]["url"].startswith("https://www.duke-energy.com/-/media/pdfs/our-company/carolinas-resource-plan/2025/appendix-c")


def test_crp_documents_keeps_plan_files_only():
    class P:
        status, text = "200", HTML
    docs = d.crp_documents(lambda url, timeout=0: P)
    assert [x["label"] for x in docs] == ["Appendix C - Quantitative Analysis", "Executive Summary"]
