# Pouch pages (QR codes on sample pouches)
Each sample pouch label has a QR code to stoneferrytrading.com/s/<token>/. pouches.json maps pouch number (P01-P49) to lot code and token. lots.json holds the content per lot (12 lots).
To post lab results: fill the lot's "us_lab" block in lots.json (lab_name, report_date, results; optional report_pdf = a file name placed in /s/reports/), then run `python3 _tools/pouch-pages/build.py` and commit + push. Every pouch of that lot updates at once.
