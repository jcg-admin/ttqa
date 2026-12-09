"""Genera vistas de inspección de documentos sin modificar las fuentes."""

from pathlib import Path

import fitz
from PIL import Image, ImageDraw


def montage(sources, target):
    """Compone miniaturas con identificación de la página física."""
    tiles = []
    for path, pages in sources:
        with fitz.open(path) as document:
            for number in pages:
                page = document[number - 1]
                pix = page.get_pixmap(matrix=fitz.Matrix(0.55, 0.55))
                image = Image.frombytes(
                    'RGB', (pix.width, pix.height), pix.samples)
                image.thumbnail((360, 420))
                tile = Image.new('RGB', (380, 460), 'white')
                tile.paste(image, ((380 - image.width) // 2, 25))
                ImageDraw.Draw(tile).text((8, 7), f'{path.name} / {number}',
                                          fill='black')
                tiles.append(tile)
    result = Image.new('RGB', (380 * 4, 460 * ((len(tiles)+3)//4)), '#dddddd')
    for index, tile in enumerate(tiles):
        result.paste(tile, (380*(index % 4), 460*(index//4)))
    result.save(target)


if __name__ == '__main__':
    output = Path('evidence/engineering/wp05_04')
    montage([(Path('sources/BABOK_Guide_v3.pdf'),
              [24, 111, 480, 481, 503, 2, 511, 513])],
            output / 'source_preview.png')
    montage([(path, range(1, count+1)) for path, count in (
        (Path('tests/fixtures/documents/mixed.pdf'), 4),
        (Path('tests/fixtures/documents/named.pdf'), 2),
        (Path('tests/fixtures/documents/other.pdf'), 1))],
        output / 'synthetic_preview.png')
