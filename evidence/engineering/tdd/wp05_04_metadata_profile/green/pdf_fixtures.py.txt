"""Construye documentos PDF controlados sin datos de proyectos reales."""

from pathlib import Path

import fitz


def mixed_pdf(path: Path) -> None:
    """Crea cuatro páginas con navegación, gráficos y órdenes distintos."""
    with fitz.open() as document:
        for _ in range(4):
            document.new_page(width=320, height=420)
        page = document[0]
        # El contenido se inserta en orden opuesto al orden espacial.
        page.insert_text((175, 200), 'SECOND', fontsize=12)
        page.insert_text((25, 50), 'FIRST', fontsize=12)
        page.draw_rect(fitz.Rect(20, 70, 155, 110), color=(0, 0, 0))
        pixels = bytes((40, 100, 170)) * 16
        picture = fitz.Pixmap(fitz.csRGB, 4, 4, pixels, False)
        image = page.insert_image(fitz.Rect(25, 130, 65, 170),
                                  pixmap=picture)
        page.insert_image(fitz.Rect(75, 130, 115, 170), xref=image)
        page.insert_link({'kind': fitz.LINK_GOTO,
                          'from': fitz.Rect(20, 35, 90, 55),
                          'page': 3, 'to': fitz.Point(25, 40)})
        page.insert_link({'kind': fitz.LINK_URI,
                          'from': fitz.Rect(170, 185, 245, 205),
                          'uri': 'https://example.org/'})
        page = document[1]
        page.draw_line(fitz.Point(30, 40), fitz.Point(160, 100),
                       color=(0, 0, 0), width=2)
        page.set_rotation(90)
        # La página 3 es blanca; la 2 carece de texto, pero tiene dibujo.
        page = document[3]
        page.insert_text((25, 40), 'DESTINATION', fontsize=12)
        page.draw_rect(fitz.Rect(20, 60, 230, 110), color=(0, 0, 0))
        page.draw_line(fitz.Point(125, 60), fitz.Point(125, 110))
        page.insert_text((30, 85), 'Input', fontsize=11)
        page.insert_text((135, 85), 'Output', fontsize=11)
        document.set_toc([[1, 'Beginning', 1], [2, 'Graphics', 2],
                          [1, 'Destination', 4]])
        document.set_metadata({'title': 'Controlled mixed document',
                               'creator': 'TTQA fixture'})
        with path.open('xb') as stream:
            stream.write(document.tobytes(no_new_id=True, deflate=True))


def other_pdf(path: Path) -> None:
    """Crea un documento distinto con identificadores locales repetibles."""
    with fitz.open() as document:
        page = document.new_page(width=250, height=250)
        page.insert_text((25, 50), 'México / Control', fontsize=12)
        document.set_metadata({'title': 'Independent document',
                               'creator': 'TTQA fixture'})
        with path.open('xb') as stream:
            stream.write(document.tobytes(no_new_id=True, deflate=True))


def named_pdf(path: Path) -> None:
    """Crea etiquetas físicas, un destino nombrado y un bloque blanco."""
    with fitz.open() as document:
        for _ in range(2):
            document.new_page(width=320, height=420)
        page = document[0]
        page.insert_text((20, 40), ' ')
        page.insert_text((20, 100), 'Text')
        page.insert_link({'kind': fitz.LINK_GOTO,
                          'from': fitz.Rect(20, 90, 50, 110),
                          'page': 1, 'to': fitz.Point(25, 40)})
        document.set_toc([[1, 'Target', 2]])
        document.set_page_labels([{'startpage': 0, 'prefix': 'A-',
                                   'style': 'D', 'firstpagenum': 1}])
        source = document.tobytes(no_new_id=True)
    # Se vuelve a abrir para recuperar las referencias de las anotaciones.
    with fitz.open(stream=source, filetype='pdf') as document:
        destination = document[1].xref
        names = ('<< /Dests << /Names [ (test-target) '
                 f'[{destination} 0 R /XYZ 25 380 0] ] >> >>')
        document.xref_set_key(document.pdf_catalog(), 'Names', names)
        action = '<< /S /GoTo /D (test-target) >>'
        link = document[0].get_links()[0]['xref']
        bookmark = document.get_toc(simple=False)[0][3]['xref']
        document.xref_set_key(link, 'A', action)
        document.xref_set_key(bookmark, 'A', action)
        with path.open('xb') as stream:
            stream.write(document.tobytes(no_new_id=True, deflate=True))
