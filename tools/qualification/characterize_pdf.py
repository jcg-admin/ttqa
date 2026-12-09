"""Reproduce las expresiones de inventario de los constructores históricos."""

import json
from pathlib import Path

import fitz

from src.persistence.integrity import digest


def legacy_inventory(path: Path) -> dict:
    """Caracteriza el algoritmo físico recuperado de legacy/build.py."""
    pages, blocks, bookmarks, links, census = [], [], [], [], []
    with fitz.open(path) as document:
        for index, entry in enumerate(document.get_toc(simple=False), 1):
            level, title, page, destination = entry
            bookmarks.append({'id': f'S{index:04}', 'level': level,
                              'title': title, 'page': page,
                              'destination': destination})
        for page in document:
            number = page.number + 1
            original_blocks = page.get_text('blocks')
            count = 0
            for block in original_blocks:
                if block[6] != 0 or not block[4].strip():
                    continue
                count += 1
                blocks.append({
                    'id': f'P{number:03}-B{block[5]:03}', 'page': number,
                    'bbox': list(block[:4]), 'text': block[4],
                    'sha256': digest(block[4].encode()),
                    'state': 'physical_block_pending_semantic_review'})
            page_links = page.get_links()
            links.extend({'source_page': number, **link}
                         for link in page_links)
            pages.append({'page': number, 'text_blocks': count,
                          'images': len(page.get_images()),
                          'drawing_paths': len(page.get_drawings()),
                          'rotation': page.rotation})
            raw = page.get_text()
            ordered = page.get_text(sort=True)
            census.append({'physical_page': number,
                           'characters': len(raw),
                           'raw_sha256': digest(raw.encode()),
                           'sorted_sha256': digest(ordered.encode()),
                           'raw_differs_sorted': raw != ordered,
                           'blocks': len(original_blocks),
                           'links': len(page_links)})
    # El constructor histórico serializaba Point y Rect como cadenas.
    result = {'pages': pages, 'blocks': blocks, 'bookmarks': bookmarks,
              'links': links, 'census': census}
    return json.loads(json.dumps(result, ensure_ascii=False, default=str))
