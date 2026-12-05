"""Faithful raster PPTX export of the primary HTML, with editable speaker notes.

Requires rendered 1920x1080 images from render_final_deck.cjs and python-pptx.
Content is edited in the HTML builder; slides are intentionally full-image exports.
"""
from pathlib import Path
import json
from pptx import Presentation
from pptx.util import Inches

ROOT=Path(__file__).resolve().parents[1]

def main():
    records=json.loads((ROOT/'report/exports/presentation_manifest.json').read_text())
    deck=Presentation();deck.slide_width=Inches(13.333333);deck.slide_height=Inches(7.5)
    for i,record in enumerate(records,1):
        slide=deck.slides.add_slide(deck.slide_layouts[6])
        slide.shapes.add_picture(str(ROOT/f'tmp/final_delivery/slides/{i:02}.png'),0,0,
                                 width=deck.slide_width,height=deck.slide_height)
        slide.notes_slide.notes_text_frame.text=('OPTIONAL BACKUP. ' if record['appendix'] else str(record['seconds'])+' seconds. ')+record['note']
    deck.core_properties.title='Team 4 — Optimal Training Load and Fatigue Management'
    deck.core_properties.author='Ahmed Attay Kamal; Ali Mahmoud Ahmed; Ahmed Hassan Bahr'
    deck.core_properties.subject='Faithful image export of the offline HTML; 11 main + 2 optional backup slides'
    deck.save(ROOT/'report/exports/Presentation.pptx')
    print('Saved 13-slide faithful PPTX with speaker notes; edit content via HTML source.')

if __name__=='__main__':main()
