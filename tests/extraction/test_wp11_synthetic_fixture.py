"""Prepara un documento sintético propio para verificaciones de extracción."""

from pathlib import Path

import fitz

from src.extraction.pdf import extract_inventory


FIXTURE = (Path(__file__).resolve().parents[1] / 'fixtures' / 'documents'
           / 'wp11_synthetic.pdf')


def _insert_text_with_replacement(document, page, position, visible, actual):
    """Preserva una representación Unicode distinta del texto visible."""
    page.insert_text(position, visible, fontsize=12)
    xref = page.get_contents()[-1]
    utf16 = ('\ufeff' + actual).encode('utf-16-be').hex()
    content = document.xref_stream(xref)
    document.update_stream(
        xref, f'/Span << /ActualText <{utf16}> >> BDC\n'.encode('ascii')
        + content + b'\nEMC\n',
    )


def _table(page):
    """Dibuja encabezado y dos filas con identificadores independientes."""
    x_positions = (30, 140, 275)
    y_positions = (60, 92, 124, 156)
    for x in x_positions:
        page.draw_line((x, y_positions[0]), (x, y_positions[-1]))
    for y in y_positions:
        page.draw_line((x_positions[0], y), (x_positions[-1], y))
    rows = (('Sensor', 'Threshold'), ('SYN-R1', '10 units'),
            ('SYN-R2', '25 units'))
    for y, row in zip(y_positions[:-1], rows, strict=True):
        for x, value in zip(x_positions[:-1], row, strict=True):
            page.insert_text((x + 8, y + 19), value, fontsize=11)


def synthetic_pdf(path: Path) -> None:
    """Escribe una fuente propia de seis páginas sin fecha ni ID variable."""
    with fitz.open() as document:
        for _ in range(6):
            document.new_page(width=320, height=420)
        page = document[0]
        page.insert_text((30, 45), 'SYN-01 | Calibration guide', fontsize=16)
        page.insert_text((30, 76), 'See the threshold table.', fontsize=12)
        page.insert_link({
            'kind': fitz.LINK_GOTO, 'from': fitz.Rect(28, 61, 190, 80),
            'page': 3, 'to': fitz.Point(30, 42),
        })

        page = document[1]
        page.insert_text((30, 45), 'SYN-TERM-02 | Technical term', fontsize=15)
        page.insert_text((30, 77), 'Módulo', fontsize=12)
        # El espacio reserva una posición para la marca combinante.
        _insert_text_with_replacement(
            document, page, (30, 101), 'Módulo ', 'Mo\u0301dulo',
        )
        page.insert_text((30, 132), 'Deliberate error: calibratoin.',
                         fontsize=12)
        # La página física 3 queda deliberadamente vacía.
        page = document[3]
        page.insert_text((30, 42), 'SYN-TAB-04 | Threshold table',
                         fontsize=15)
        _table(page)

        page = document[4]
        page.insert_text((30, 45), 'SYN-FIG-05 | Calibration path',
                         fontsize=15)
        shape = page.new_shape()
        shape.draw_rect(fitz.Rect(35, 72, 95, 112))
        shape.draw_rect(fitz.Rect(195, 72, 255, 112))
        shape.draw_line((95, 92), (195, 92))
        shape.finish(closePath=False)
        shape.commit()
        figure_xref = page.get_contents()[-1]
        document.update_stream(
            figure_xref,
            b'/Figure << /Alt (Two nodes joined by a line) >> BDC\n'
            + document.xref_stream(figure_xref) + b'\nEMC\n',
        )
        page.insert_text((30, 140), 'Figure SYN-FIG-05: Two connected nodes.',
                         fontsize=11)

        page = document[5]
        page.insert_text((30, 45), 'SYN-DEF-06 | Definition', fontsize=15)
        page.insert_text((30, 76), 'A Módulo stores a reference threshold.',
                         fontsize=12)
        page.insert_text((30, 101), 'Return to SYN-TERM-02.', fontsize=12)
        page.insert_link({
            'kind': fitz.LINK_GOTO, 'from': fitz.Rect(28, 86, 180, 105),
            'page': 1, 'to': fitz.Point(30, 45),
        })
        document.set_toc([
            [1, 'Calibration guide', 1], [1, 'Technical term', 2],
            [1, 'Threshold table', 4], [1, 'Definition', 6],
        ])
        document.set_metadata({
            'title': 'TTQA synthetic calibration guide',
            'creator': 'TTQA own synthetic fixture',
        })
        with path.open('xb') as stream:
            stream.write(document.tobytes(no_new_id=True, deflate=True))


def test_wp11_synthetic_fixture_extraction(tmp_path):
    """Coteja reproducción, cobertura física y destinos internos del insumo."""
    regenerated = tmp_path / FIXTURE.name
    synthetic_pdf(regenerated)
    assert regenerated.read_bytes() == FIXTURE.read_bytes()

    inventory = extract_inventory(FIXTURE)
    assert [row['page'] for row in inventory['pages']] == list(range(1, 7))
    blank = inventory['pages'][2]
    assert not any(blank[key] for key in ('text_blocks', 'images',
                                          'drawing_paths'))
    assert inventory['page_text'][2]['raw_text'] == ''

    links = [(row['source_page'], row['target_physical_page'])
             for row in inventory['link_details']]
    assert links == [(1, 4), (6, 2)]
    assert [row['target_physical_page'] for row
            in inventory['bookmark_details']] == [1, 2, 4, 6]
    assert {'SYN-R1', 'SYN-R2'} <= set(
        inventory['page_text'][3]['raw_text'].split(),
    )

    assert {'Módulo', 'Mo\u0301dulo'} <= set(
        inventory['page_text'][1]['raw_text'].splitlines(),
    )
