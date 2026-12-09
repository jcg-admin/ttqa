"""Censa capacidades y comprueba controles acotados de TTQA."""
import ctypes as ct
import ctypes.util
import csv
import hashlib
import importlib.metadata as md
import json
import platform
import re
import shutil
import subprocess
import sys
import unicodedata as ud
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'evidence'


def save(name, data):
    """Persiste resultados estructurados."""
    (EVIDENCE / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def digest(data):
    """Identifica los bytes originales."""
    return hashlib.sha256(data).hexdigest()


def hunspell():
    """Prueba ortografía y morfología, liberando los recursos nativos."""
    lib = ct.CDLL(ctypes.util.find_library('hunspell-1.7'))
    ptr = ct.POINTER(ct.c_char_p)
    def bind(name, args, result):
        fn = getattr(lib, 'Hunspell_' + name)
        fn.argtypes, fn.restype = args, result
        return fn
    create = bind('create', [ct.c_char_p]*2, ct.c_void_p)
    destroy = bind('destroy', [ct.c_void_p], None)
    spell = bind('spell', [ct.c_void_p, ct.c_char_p], ct.c_int)
    analyze = bind('analyze', [ct.c_void_p, ct.POINTER(ptr), ct.c_char_p], ct.c_int)
    free = bind('free_list', [ct.c_void_p, ct.POINTER(ptr), ct.c_int], None)
    path = Path('/usr/share/hunspell')
    h = create(str(path/'en_US.aff').encode(), str(path/'en_US.dic').encode())
    assert h
    try:
        words = {w: bool(spell(h, w.encode())) for w in ['computer', 'computers', 'computerrr', 'stakeholder', 'stakeholders']}
        out = ptr()
        n = analyze(h, ct.byref(out), b'computers')
        assert n >= 0
        try:
            analysis = [out[i].decode() for i in range(n)]
        finally:
            if out:
                free(h, ct.byref(out), n)
        assert words['computer'] and words['computers'] and not words['computerrr'] and analysis
        return {'status':'functional_en_US', 'spelling':words,'analysis':analysis,'resources':{p.name:digest(p.read_bytes()) for p in path.glob('en_US.*')},'es_MX':'not_located'}
    finally:
        destroy(h)


def text_parts(obj):
    """Extrae textos identificados, sin alterar la representación original."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('text','label') and isinstance(v, str):
                yield v
            elif isinstance(v, (dict, list)):
                yield from text_parts(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from text_parts(item)


def main():
    """Ejecuta pruebas y conserva resultados por unidad."""
    import fitz
    import pdfplumber
    import pypdf
    import pyphen
    from rapidfuzz import process, fuzz
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from PIL import Image
    import sqlite3
    names = ['PyMuPDF','pdfplumber','pypdf','reportlab','Pillow','fonttools','jsonschema','lxml','spacy','language-tool-python','pytest','rapidfuzz','scikit-learn','numpy','scipy','pyphen','textblob','pypdfium2','cmudict','faker','uv']
    packages = {}
    for name in names:
        try:
            packages[name] = md.version(name)
        except md.PackageNotFoundError:
            packages[name] = None
    commands = {x:shutil.which(x) for x in ['gcc','pkg-config','ldconfig','dpkg-query','uconv','sha256sum','pip','uv','espeak','pdftoppm','pdftotext','fc-list']}
    native = {x:ctypes.util.find_library(x) for x in ['icuuc','icui18n','icudata','hunspell-1.7','espeak','pocketsphinx','sphinxbase']}
    save('environment.json', {'python':sys.version,'platform':platform.platform(),'packages':packages,'commands':commands,'native':native,'headers':{x:Path(x).exists() for x in ['/usr/include/unicode/ubrk.h','/usr/include/unicode/uspoof.h','/usr/include/hunspell/hunspell.h']},'dictionary_files':[str(p) for p in Path('/usr/share/hunspell').glob('*')],'pyphen_spanish':{k:str(v) for k,v in pyphen.LANGUAGES.items() if k.startswith('es')},'disk_free_bytes':shutil.disk_usage(ROOT).free})
    assert ud.normalize('NFC','definicio\u0301n') == 'definición'
    assert ud.normalize('NFKC','ﬁ') == 'fi'
    save('unicode.json', {'nfc':'definición','nfkc_ligature':'fi','original_preserved':True,'compatibility_normalization':'derived_only','unicode_version':ud.unidata_version})
    save('hunspell.json', hunspell())
    contexts = json.loads((EVIDENCE/'context_replay').read_text())['units']
    historical = json.loads((ROOT/'recovered/ttqa_140_evidence/evidence/recovered_a19.json').read_text())['units']
    terms = list(csv.DictReader((ROOT/'recovered/ttqa_140_evidence/basis/terminology_pilot.csv').open()))
    choices = {t['concept_id']: t['source_designation'] for t in terms}
    queries = ['stakeholders','business analyst','business analysis','solutoin','value']
    hits = {q:process.extract(q, choices, scorer=fuzz.WRatio, limit=3) for q in queries}
    save('terminology_retrieval.json', {'queries':hits,'terms':terms,'policy':'Propuestas PT05; similitud no equivale a decisión terminológica ni fidelidad.'})
    ids = list(contexts)
    corpus = [' '.join(text_parts(contexts[k]['local_content'])) for k in ids]
    vec = TfidfVectorizer(ngram_range=(1,2), lowercase=True)
    matrix = vec.fit_transform(corpus)
    similarities = cosine_similarity(matrix)
    retrieval = {key:[{'unit_id':ids[i],'score':float(similarities[j,i])} for i in sorted(range(len(ids)),key=lambda i: -similarities[j,i]) if i != j][:3] for j,key in enumerate(ids)}
    save('context_retrieval.json', {'units':retrieval,'features':matrix.shape[1],'scope':'nine pilot units; lexical ranking only; explicit A19 dependencies remain authoritative'})
    source = ROOT/'sources/BABOK_Guide_v3.pdf'
    pages = []
    with fitz.open(source) as pdf:
        assert len(pdf) == 514
        for index,page in enumerate(pdf):
            raw = page.get_text()
            ordered = page.get_text(sort=True)
            pages.append({'physical_page':index+1,'characters':len(raw),'raw_sha256':digest(raw.encode()),'sorted_sha256':digest(ordered.encode()),'raw_differs_sorted':raw!=ordered,'blocks':len(page.get_text('blocks')),'links':len(page.get_links())})
        for index in [23,110,479,480,502]:
            pdf[index].get_pixmap(matrix=fitz.Matrix(0.85,0.85)).save(EVIDENCE/f'source-page-{index+1}.png')
    with pdfplumber.open(source) as doc:
        assert len(doc.pages)==514
        sample = {str(i+1):len(doc.pages[i].extract_text() or '') for i in [11,23,110,451,479,480,502]}
    assert len(pypdf.PdfReader(source).pages)==514
    save('pdf_census.json', {'source_sha256':digest(source.read_bytes()),'pymupdf':fitz.VersionBind,'page_count':len(pages),'pdfplumber_sample_chars':sample,'pypdf_page_count':514,'pages':pages,'limitation':'Sorted text does not establish logical reading order.'})
    checks=[]
    for key in ids:
        unit = contexts[key]
        obj = unit['local_content']
        parts = list(text_parts(obj))
        result={'unit_id':key,'context_digest_match':unit['context_digest']==historical[key]['context_digest'],'source_identity_match':unit['source_sha256']==digest(source.read_bytes()),'text_parts':len(parts),'nfc_changes':sum(ud.normalize('NFC',t)!=t for t in parts),'pc02':unit['pc02'],'pc03':'open','semantic_acceptance':False,'retrieved_context':retrieval[key]}
        if 'content' in obj:
            result['block_hashes_match']=all(digest(x['text'].encode())==x['text_sha256'] for x in obj['content'] if 'text_sha256' in x)
        if 'cells' in obj:
            positions=[(x['row'],x['column']) for x in obj['cells']]
            result.update(cells=len(positions),unique_cell_positions=len(set(positions))==len(positions),verified_annotations=sum(len(x.get('verified_annotations',[])) for x in obj['cells']))
        if 'relations' in obj:
            labels={x['label'] for x in obj['labels']}
            result.update(labels=len(labels),relations=len(obj['relations']),valid_relation_endpoints=all(a in labels and b in labels for a,b in obj['relations']))
        assert result['context_digest_match'] and result['source_identity_match']
        assert all(result.get(x,True) for x in ['block_hashes_match','unique_cell_positions','valid_relation_endpoints'])
        checks.append(result)
    save('pilot_controls.json', checks)
    hyphen = pyphen.Pyphen(lang='es')
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    pdfmetrics.registerFont(TTFont('DejaVu',font))
    path=EVIDENCE/'composition_control.pdf'
    c=canvas.Canvas(str(path), pagesize=(420,260))
    c.setFont('DejaVu',12)
    text='Evaluación técnica: información, solución, análisis y México.'
    assert pdfmetrics.stringWidth(text,'DejaVu',12)<380
    c.drawString(20,210,text)
    c.drawString(20,185,'Separación silábica: '+hyphen.inserted('documentación'))
    c.linkURL('https://example.org',(20,150,180,168),relative=0)
    c.drawString(20,155,'Enlace de prueba')
    c.save()
    with fitz.open(path) as doc:
        assert text in doc[0].get_text() and len(doc[0].get_links())==1
        doc[0].get_pixmap().save(EVIDENCE/'composition_control.png')
    with Image.open(EVIDENCE/'composition_control.png') as img:
        dimensions=img.size
    save('composition.json',{'text_readback':True,'link_readback':True,'render_size':dimensions,'hyphenation_es':hyphen.inserted('documentación'),'limitation':'Synthetic control; not a full page reconstruction or Mexico-specific hyphenation.'})
    with sqlite3.connect(':memory:') as db:
        db.execute('create table units(id text primary key, sha text)')
        db.executemany('insert into units values (?,?)',[(k,contexts[k]['context_digest']) for k in ids])
        assert db.execute('select count(*) from units').fetchone()[0]==9
    save('sqlite_control.json', {'unique_units':9,'scope':'in-memory transactional control'})


if __name__=='__main__':
    main()
