"""Build all three PDFs from the current tables."""
from pathlib import Path
import subprocess
import sys
import fitz

here = Path(__file__).resolve().parent
for script in ('paper.py', 'poster.py'):
    subprocess.run([sys.executable, script], cwd=here, check=True)

with fitz.open(here/'Hidden_Extremes_Paper.pdf') as paper, fitz.open(here/'Hidden_Extremes_Poster.pdf') as poster:
    bookmarks = paper.get_toc()
    paper.insert_pdf(poster)
    contents = paper[1]
    ink = (33/255, 31/255, 27/255)
    def entry(x, text, alias, file, size, right=False):
        path = str(here/'fonts'/file)
        if right:
            x -= fitz.Font(fontfile=path).text_length(text, fontsize=size)
        contents.insert_text((x,586), text, fontname=alias, fontfile=path, fontsize=size, color=ink)
    entry(179,'Scientific poster','Plex','ibm-plex-sans/IBMPlexSans_400Regular.ttf',11.8)
    entry(558,'18','Lora','lora/Lora_400Regular.ttf',11.7,True)
    contents.insert_link(dict(kind=fitz.LINK_GOTO, page=17, **{'from':fitz.Rect(172,571,562,592)}, to=fitz.Point(0,0)))
    paper.set_toc(bookmarks + [[1,'Scientific poster',18]])
    paper.subset_fonts()
    paper.save(here/'Hidden_Extremes_Progress_Check.pdf',garbage=4,deflate=True)
