#!/usr/bin/env python3
"""Render a letter .docx to PDF beside it, for measure_pdf.py and for reading the pages.

Usage:  python3 render_pdf.py letter.docx

Tries LibreOffice (soffice) first, then Microsoft Word on Windows. Exit 0 with the PDF written,
2 when neither is on this computer. Then the user opens the docx in Word, saves it as PDF beside it,
and runs measure_pdf.py on that file.
"""
import os
import shutil
import subprocess
import sys

SOFFICE = [r"C:\Program Files\LibreOffice\program\soffice.exe", r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
           "/Applications/LibreOffice.app/Contents/MacOS/soffice"]
WORD_PS = (
    "$ErrorActionPreference = 'Stop'; "
    "$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0; "
    "try { $d = $w.Documents.Open($env:LETTER_DOCX, $false, $true); "
    "$d.ExportAsFixedFormat($env:LETTER_PDF, 17); $d.Close(0) } finally { $w.Quit() }"
)


def find_soffice():
    for n in ("soffice", "libreoffice"):
        p = shutil.which(n)
        if p:
            return p
    return next((p for p in SOFFICE if os.path.exists(p)), None)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    docx = os.path.abspath(sys.argv[1])
    pdf = os.path.splitext(docx)[0] + ".pdf"
    if os.path.exists(pdf):
        os.remove(pdf)
    so = find_soffice()
    if so:
        subprocess.run([so, "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(docx), docx],
                       capture_output=True, text=True, timeout=180)
        if os.path.exists(pdf):
            print(f"wrote {pdf} (LibreOffice)")
            return 0
    if os.name == "nt" and shutil.which("powershell"):
        env = dict(os.environ, LETTER_DOCX=docx, LETTER_PDF=pdf)
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", WORD_PS],
                           capture_output=True, text=True, timeout=240, env=env)
        if os.path.exists(pdf):
            print(f"wrote {pdf} (Microsoft Word)")
            return 0
        err = (r.stderr or r.stdout).strip().splitlines()
        print("Microsoft Word did not render the file: " + (err[-1] if err else "no message"))
    print("no renderer found. Open the docx in Word or LibreOffice, save it as PDF beside the docx, then run measure_pdf.py on it.")
    return 2


if __name__ == "__main__":
    sys.exit(main())
