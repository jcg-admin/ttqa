"""Contrasta representaciones de texto de motores PDF independientes."""

import io
import subprocess
from collections import Counter

from src.documents.identity import DocumentSnapshot
from src.normalization.unicode import collapse_whitespace, normalize_text
from src.persistence.integrity import digest


def extract_alternative(
    snapshot: DocumentSnapshot, engine: str, *,
    diagnostics: dict | None = None,
) -> list[str]:
    """Recupera una cadena por página mediante un motor alternativo."""
    if (digest(snapshot.content) != snapshot.identity.sha256
            or len(snapshot.content) != snapshot.identity.size_bytes):
        raise ValueError('Snapshot identity mismatch')
    if engine == 'pdfplumber':
        import pdfplumber

        with pdfplumber.open(io.BytesIO(snapshot.content)) as document:
            pages = []
            for page in document.pages:
                pages.append(page.extract_text() or '')
                page.close()
            return pages
    if engine == 'pypdf':
        from pypdf import PdfReader

        document = PdfReader(io.BytesIO(snapshot.content))
        return [page.extract_text() or '' for page in document.pages]
    if engine in ('poppler', 'poppler_layout'):
        command = ['pdftotext', '-enc', 'UTF-8', '-eol', 'unix']
        if engine == 'poppler_layout':
            command.append('-layout')
        command.extend(('-', '-'))
        process = subprocess.run(command, input=snapshot.content,
                                 capture_output=True, timeout=180)
        if diagnostics is not None:
            diagnostics.update({
                'command': command, 'exit_code': process.returncode,
                'stderr': process.stderr.decode('utf-8', errors='replace')})
        process.check_returncode()
        text = process.stdout.decode('utf-8')
        if not text.endswith('\f'):
            raise ValueError('Missing Poppler page delimiter')
        return text[:-1].split('\f')
    raise ValueError(f'Unknown PDF engine: {engine}')


def _comparison_key(text: str, profile: str) -> str:
    """Aplica exclusivamente el perfil de comparación solicitado."""
    if profile == 'canonical_nfc':
        return collapse_whitespace(normalize_text(text))
    if profile == 'gp01_gp02_nfkc':
        return ''.join(char for char in normalize_text(text, 'NFKC')
                       if not char.isspace() and char != '\u00ad')
    raise ValueError(f'Unknown text profile: {profile}')


def compare_pages(
    reference: list[str], candidate: list[str], *,
    profile: str = 'canonical_nfc',
) -> list[dict]:
    """Compara secuencia y población de caracteres sin inferir significado."""
    if profile not in ('canonical_nfc', 'gp01_gp02_nfkc'):
        raise ValueError(f'Unknown text profile: {profile}')
    if len(reference) != len(candidate):
        raise ValueError('Page count mismatch')
    rows = []
    for index, (left, right) in enumerate(zip(reference, candidate), 1):
        a = _comparison_key(left, profile)
        b = _comparison_key(right, profile)
        a_population = Counter(char for char in a if not char.isspace())
        b_population = Counter(char for char in b if not char.isspace())
        rows.append({
            'page': index, 'profile': profile,
            'reference_characters': len(left),
            'candidate_characters': len(right),
            'reference_sha256': digest(left.encode('utf-8')),
            'candidate_sha256': digest(right.encode('utf-8')),
            'raw_sequence_equal': left == right,
            'normalized_sequence_equal': a == b,
            'nonspace_multiset_equal': a_population == b_population,
            'reference_only_characters': sum(
                (a_population - b_population).values()),
            'candidate_only_characters': sum(
                (b_population - a_population).values())})
    return rows
