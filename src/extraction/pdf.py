"""Contratos de extracción física PDF mediante PyMuPDF."""

import json
import unicodedata
from dataclasses import asdict
from pathlib import Path

import fitz

from src.documents.identity import read_document
from src.normalization.unicode import (
    NormalizedText, normalize_text, normalize_with_spans,
)
from src.persistence.integrity import digest


def _geometry_json(value):
    """Convierte geometría nativa sin perder su representación numérica."""
    if isinstance(value, (fitz.Point, fitz.Rect, fitz.Quad, fitz.Matrix)):
        return [_geometry_json(item) for item in value]
    if isinstance(value, dict):
        return {key: _geometry_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_geometry_json(item) for item in value]
    if isinstance(value, bytes):
        return value.hex()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f'Unsupported PDF geometry value: {type(value).__name__}')


def _legacy_json(value):
    """Conserva la representación histórica de Rect y Point como cadenas."""
    return json.loads(json.dumps(value, ensure_ascii=False, default=str))


def _target_page(destination: dict, page_count: int) -> int | None:
    """Convierte un destino interno resuelto, no uno externo, a base uno."""
    page = destination.get('page')
    if (destination.get('kind') in (fitz.LINK_GOTO, fitz.LINK_NAMED)
            and type(page) is int and 0 <= page < page_count):
        return page + 1
    return None


def _named_fields(destination: dict, names: dict, count: int) -> dict:
    """Contrasta un destino del motor con el registro de nombres."""
    name = destination.get('nameddest')
    if not isinstance(name, str) or not name:
        return {'named_destination_page': None,
                'named_destination_matches': None}
    page = names.get(name, {}).get('page')
    resolved = page + 1 if type(page) is int and 0 <= page < count else None
    target = _target_page(destination, count)
    return {'named_destination_page': resolved,
            'named_destination_matches': (resolved is not None
                                          and resolved == target)}


def _append_bookmarks(document: fitz.Document, inventory: dict) -> None:
    """Conserva marcadores históricos y destinos estructurados."""
    for index, entry in enumerate(document.get_toc(simple=False), 1):
        level, title, page, destination = entry
        record = {'id': f'S{index:04}', 'level': level, 'title': title,
                  'page': page, 'destination': destination}
        inventory['bookmarks'].append(_legacy_json(record))
        target = _target_page(destination, len(document))
        inventory['bookmark_details'].append({
            **_geometry_json(record), 'target_physical_page': target,
            'page_matches': target == page if target is not None else None,
            **_named_fields(destination, inventory['named_destinations'],
                            len(document))})


def _append_blocks(page: fitz.Page, inventory: dict) -> tuple[int, int]:
    """Conserva los bloques físicos y registra una representación NFC."""
    number = page.number + 1
    original_blocks = page.get_text('blocks')
    count = 0
    for block in original_blocks:
        if block[6] != 0:
            continue
        name = f'P{number:03}-B{block[5]:03}'
        text = block[4]
        identity = digest(text.encode('utf-8'))
        if not text.strip():
            inventory['empty_text_blocks'].append({
                'id': name, 'page': number, 'bbox': list(block[:4]),
                'text': text, 'sha256': identity,
                'state': 'physical_block_empty_or_whitespace'})
            continue
        count += 1
        inventory['blocks'].append({
            'id': name, 'page': number, 'bbox': list(block[:4]),
            'text': text, 'sha256': identity,
            'state': 'physical_block_pending_semantic_review'})
        derived = normalize_text(text)
        record = {'id': name, 'source_sha256': identity,
                  'derived_sha256': digest(derived.encode('utf-8')),
                  'form': 'NFC', 'changed': derived != text,
                  'source_length': len(text), 'derived_length': len(derived)}
        # El texto original sigue siendo la autoridad de los localizadores.
        if derived != text:
            mapping = normalize_with_spans(text)
            record.update({'derived_text': mapping.text,
                           'spans': [list(span) for span in mapping.spans],
                           'coarse_mapping': mapping.coarse_mapping})
        inventory['normalized_blocks'].append(record)
    return count, len(original_blocks)


def _append_page(page: fitz.Page, inventory: dict, page_count: int) -> None:
    """Recupera texto, recursos, posiciones y navegación por página."""
    number = page.number + 1
    count, all_blocks = _append_blocks(page, inventory)
    links = page.get_links()
    images = page.get_images(full=True)
    placements = page.get_image_info(xrefs=True)
    drawings = page.get_drawings()
    for index, link in enumerate(links, 1):
        inventory['links'].append(_legacy_json({'source_page': number,
                                               **link}))
        inventory['link_details'].append({
            'source_page': number, 'link_index': index,
            'target_physical_page': _target_page(link, page_count),
            'link': _geometry_json(link),
            **_named_fields(link, inventory['named_destinations'],
                            page_count)})
    for index, image in enumerate(images, 1):
        inventory['image_resources'].append({
            'page': number, 'index': index, 'resource': _geometry_json(image)})
    for index, placement in enumerate(placements, 1):
        inventory['image_placements'].append({
            'page': number, 'index': index,
            'placement': _geometry_json(placement)})
    for index, drawing in enumerate(drawings, 1):
        inventory['drawings'].append({'page': number, 'index': index,
                                      'path': _geometry_json(drawing)})
    inventory['pages'].append({
        'page': number, 'text_blocks': count, 'images': len(images),
        'drawing_paths': len(drawings), 'rotation': page.rotation})
    inventory['page_geometry'].append({
        'page': number, 'rotation': page.rotation, 'rect': list(page.rect),
        'pdf_label': page.get_label(),
        'mediabox': list(page.mediabox), 'cropbox': list(page.cropbox),
        'cropbox_position': list(page.cropbox_position),
        'rotation_matrix': list(page.rotation_matrix),
        'derotation_matrix': list(page.derotation_matrix)})
    raw = page.get_text()
    ordered = page.get_text(sort=True)
    raw_sha = digest(raw.encode('utf-8'))
    spatial_sha = digest(ordered.encode('utf-8'))
    inventory['page_text'].append({
        'page': number, 'raw_text': raw, 'spatial_text': ordered,
        'raw_sha256': raw_sha, 'spatial_sha256': spatial_sha,
        'reading_order_status': 'not_validated'})
    inventory['census'].append({
        'physical_page': number, 'characters': len(raw),
        'raw_sha256': raw_sha, 'sorted_sha256': spatial_sha,
        'raw_differs_sorted': raw != ordered, 'blocks': all_blocks,
        'links': len(links)})


def extract_inventory(
    path: Path, expected_sha256: str | None = None,
) -> dict:
    """Recupera inventario y representaciones sin modificar el original."""
    snapshot = read_document(path, expected_sha256)
    try:
        document = fitz.open(stream=snapshot.content, filetype='pdf')
    except (fitz.FileDataError, fitz.EmptyFileError) as error:
        raise ValueError(f'Invalid PDF: {path}') from error
    with document:
        if not document.is_pdf:
            raise ValueError(f'Invalid PDF: {path}')
        if document.needs_pass:
            raise ValueError(f'PDF requires a password: {path}')
        inventory = {key: [] for key in (
            'pages', 'blocks', 'bookmarks', 'links', 'census', 'page_text',
            'page_geometry', 'image_resources', 'image_placements',
            'drawings', 'link_details', 'bookmark_details',
            'normalized_blocks', 'empty_text_blocks')}
        inventory.update({
            'identity': asdict(snapshot.identity),
            'named_destinations': _geometry_json(document.resolve_names()),
            'engine': {'name': 'PyMuPDF', 'version': fitz.VersionBind,
                       'unicode_version': unicodedata.unidata_version,
                       'repaired_by_engine': document.is_repaired},
            'geometry_contract': {
                'units': 'PDF points; native PyMuPDF coordinates',
                'page_rect': 'rotation-aware',
                'objects': 'coordinates as returned by each native interface',
                'image_digest': 'MD5 returned by get_image_info',
                'page_index': ('one-based physical page; '
                               'native targets zero-based'),
            }})
        _append_bookmarks(document, inventory)
        for page in document:
            _append_page(page, inventory, len(document))
        names = {row['id'] for row in inventory['blocks']}
        if len(names) != len(inventory['blocks']):
            raise ValueError('Duplicate physical block identifier')
        return inventory


def block_representation(
    block: dict, form: str = 'NFC',
) -> NormalizedText:
    """Recupera texto derivado con intervalos de origen del bloque."""
    text = block['text']
    if digest(text.encode('utf-8')) != block['sha256']:
        raise ValueError('Block hash mismatch')
    return normalize_with_spans(text, form)


def block_locator(inventory: dict, block_id: str) -> dict:
    """Relaciona un bloque local con la identidad documental."""
    for block in inventory['blocks']:
        if block['id'] == block_id:
            return {'document_sha256': inventory['identity']['sha256'],
                    'block_id': block_id, 'page': block['page'],
                    'text_sha256': block['sha256'],
                    'bbox': list(block['bbox'])}
    raise KeyError(f'Unknown block: {block_id}')
