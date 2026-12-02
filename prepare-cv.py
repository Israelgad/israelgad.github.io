"""Prepare a web copy of the supplied CV; never change the original PDF."""
import hashlib
import json
import sys
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
source_path = Path(sys.argv[1])
original_hash = hashlib.sha256(source_path.read_bytes()).hexdigest()
source = fitz.open(source_path)
document = fitz.open(source_path)
page = document[0]
website = json.loads((ROOT / 'site-data.json').read_text(encoding='utf-8'))['site_url'].rstrip('/') + '/'

# Sanitize the source page too: PDF form objects copied below must not retain
# hidden phone text or the superseded URL outside their visible clip.
source[0].add_redact_annot(fitz.Rect(46, 195, 570, 215), fill=(1, 1, 1))
source[0].add_redact_annot(fitz.Rect(68, 245, 570, 260), fill=(1, 1, 1))
source[0].apply_redactions(images=0, graphics=0)

# Replace the contact rows while preserving the original email typography and icon.
# The phone row is excluded from the web copy at the owner's earlier request.
for link in page.get_links():
    if link.get('uri', '').startswith(('mailto:', 'https://sites.google.com/')):
        page.delete_link(link)
page.add_redact_annot(fitz.Rect(46, 195, 570, 260), fill=(1, 1, 1))
page.apply_redactions(images=0, graphics=0)
email_clip = fitz.Rect(46, 218, 255, 237)
page.show_pdf_page(email_clip + (0, -22.515, 0, -22.515), source, 0, clip=email_clip)
icon_clip = fitz.Rect(46, 240, 66, 260)
page.show_pdf_page(icon_clip + (0, -22.516, 0, -22.516), source, 0, clip=icon_clip)
display = website.removeprefix('https://')
page.insert_text((69.792, 232.848), display, fontname='tiro', fontsize=10.5, color=(0.1, 0.1, 0.1))
email_rect = fitz.Rect(69, 199, 252, 214)
page.insert_link({'kind': fitz.LINK_URI, 'from': email_rect, 'uri': 'mailto:israelgarcia_dominguez@hotmail.com'})
web_width = fitz.get_text_length(display, fontname='tiro', fontsize=10.5)
page.insert_link({'kind': fitz.LINK_URI, 'from': fitz.Rect(69.792, 222, 69.792 + web_width, 237), 'uri': website})

destination = ROOT / 'static' / 'assets' / 'Israel-Garcia-Dominguez-CV.pdf'
document.save(destination, garbage=4, deflate=True)
document.close()
check = fitz.open(destination)
all_text = ''.join(page.get_text() for page in check)
assert len(check) == len(source) == 3
assert 'chatgpt.site' not in all_text
assert '+49' not in all_text and '335730' not in all_text
assert display in all_text
assert website in [link.get('uri') for link in check[0].get_links()]
assert not any('chatgpt.site' in link.get('uri', '') for pdf_page in check for link in pdf_page.get_links())
for index in [1, 2]:
    assert check[index].get_text() == source[index].get_text()
    assert check[index].get_pixmap().samples == source[index].get_pixmap().samples
assert hashlib.sha256(source_path.read_bytes()).hexdigest() == original_hash
output = ROOT / 'output' / 'pdf'
output.mkdir(parents=True, exist_ok=True)
for index, pdf_page in enumerate(check):
    pdf_page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4)).save(output / f'web-cv-{index + 1}.png')
print('Saved 3-page website CV. Website link corrected, phone omitted, original file unchanged.')
