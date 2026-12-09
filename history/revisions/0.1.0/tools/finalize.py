"""Consolida fichas técnicas, decisiones y manifiesto de la actividad."""
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / 'evidence'
D = ROOT / 'docs'
U = D / 'utilities'
T = ROOT / 'recovered/ttqa_140_evidence'
I = ROOT / 'recovered/p24_work_intake_and_evidence'


def load(path):
    """Lee un registro JSON."""
    return json.loads(path.read_text())


def save(path, value):
    """Escribe un registro JSON legible."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def sha(data):
    """Identifica bytes mediante SHA-256."""
    return hashlib.sha256(data).hexdigest()


def main():
    """Consolida la evidencia y documenta sus límites."""
    env=load(E/'environment.json')
    ctx=load(E/'context_replay')['units']
    controls=load(E/'pilot_controls.json')
    # Revalida asociaciones directamente contra las anotaciones del PDF original.
    anchors=[]
    with fitz.open(ROOT/'sources/BABOK_Guide_v3.pdf') as pdf:
        for key in ['P480-APPENDIX-B','P481-APPENDIX-B']:
            obj=ctx[key]['local_content']
            links={x['xref']:x for x in pdf[obj['physical_page']-1].get_links()}
            for cell in obj['cells']:
                for annotation in cell['verified_annotations']:
                    actual=links.get(annotation['annotation_xref'],{})
                    target=actual.get('page',-1)+1
                    name=actual.get('nameddest')
                    matched=target==annotation['target_page'] and name==annotation['anchor'] and cell['row']==annotation['row'] and cell['column']==annotation['column']
                    anchors.append({'unit_id':key,'xref':annotation['annotation_xref'],'row':cell['row'],'column':cell['column'],'expected_page':annotation['target_page'],'actual_page':target,'expected_anchor':annotation['anchor'],'actual_anchor':name,'match':matched})
    assert len(anchors)==104 and all(a['match'] for a in anchors)
    save(E/'appendix_anchor_replay.json',anchors)
    # La clave se revela únicamente después de la recepción del resultado conservado.
    result=load(E/'p24_receipt/evaluation_result.json')
    key=load(I/'history/expected_key.json')
    rows=[]
    for case in result['cases']:
        cid=case['case_id']; exp=key[cid]['declared_expected']; obs=case['verdict']
        rows.append({'case_id':cid,'historical_id':key[cid]['historical_id'],'set':key[cid]['set'],'expected':exp,'observed':obs,'match':exp==obs})
    assert len(rows)==17 and set(key)=={x['case_id'] for x in rows}
    confusion={a:{b:sum(x['expected']==a and x['observed']==b for x in rows) for b in ['pass','fail','inconclusive']} for a in ['pass','fail','inconclusive']}
    save(E/'p24_comparison.json',{'rows':rows,'confusion_expected_rows_observed_columns':confusion,'matches':sum(x['match'] for x in rows),'total':17,'scope':'Agreement with historical experimental key, not independent proof of translation quality.','pc03':'open'})
    (E/'p24_adjudication.md').write_text('# P24-DEF — E28 de contraste complementario\n\nRecepción contractual correcta; diez pruebas de intercambio repetidas. Coincidencia 17/17 (6 pass, 11 fail). El resultado original conserva sus bytes. A17: evidencia de discriminación frente a clave experimental; A18: no se acepta una traducción de producción por esta coincidencia. El mecanismo no garantiza independencia ni evaluación ciega. Falta revisión de suficiencia de evidencia direccional y consolidación de la decisión terminológica vigente. PC03 permanece abierto.\n')
    # Conserva la ficha histórica y añade las secciones de documentación actuales.
    catalog=load(U/'catalog.json'); entries=catalog['entries']; assert len(entries)==39
    historical_catalog=json.loads(json.dumps(catalog))
    save(U/'catalog.gi05-0.11.7.json',historical_catalog)
    details={
      'native/libicuuc':('functional','Normalización y locale mediante ICU; prueba C original repetida.','evidence/icu.log','uloc_forLanguageTag, uloc_getLanguage; unorm2 para normalización (no repetido nativamente en esta revisión).','gcc tools/icu.c -o /tmp/ttqa_icu $(pkg-config --cflags --libs icu-uc icu-i18n)'),
      'native/libicui18n':('functional','Detección de caracteres confundibles.','evidence/icu.log','uspoof_open, uspoof_areConfusableUTF8, uspoof_getSkeletonUTF8, uspoof_close','/tmp/ttqa_icu'),
      'native/libicudata':('located','Datos de ICU usados transitivamente.','evidence/environment.json','ABI 76; sin prueba aislada','ctypes.util.find_library("icudata")'),
      'native/libhunspell':('qualified_limited','Ortografía y análisis morfológico en inglés; español de México no localizado.','evidence/hunspell.json','Hunspell_create, spell, analyze, free_list, destroy','python tools/qualify.py'),
      'python/ctypes':('functional','Acceso directo a Hunspell.','evidence/hunspell.json','CDLL, argtypes, restype, POINTER','python tools/qualify.py'),
      'python/unicodedata':('qualified_limited','NFC y NFKC derivadas; original inalterado.','evidence/unicode.json','normalize','unicodedata.normalize("NFC", text)'),
      'python/hashlib':('qualified_limited','Verificación de identidad e integridad, no de significado.','evidence/source_integrity.json','sha256','hashlib.sha256(data).hexdigest()'),
      'python/rapidfuzz':('qualified_limited','Recuperación de candidatos PT05; no aceptación de términos.','evidence/terminology_retrieval.json','process.extract, fuzz.WRatio','process.extract(query, choices, scorer=fuzz.WRatio)'),
      'python/scikit-learn':('qualified_limited','TF-IDF de nueve unidades; A19 explícito prevalece sobre ranking.','evidence/context_retrieval.json','TfidfVectorizer, cosine_similarity','TfidfVectorizer(ngram_range=(1, 2)).fit_transform(corpus)'),
      'python/numpy':('functional_transitive','Operaciones numéricas en la recuperación léxica.','evidence/context_retrieval.json','Integración mediante scikit-learn; sin control aislado','python tools/qualify.py'),
      'python/scipy':('functional_transitive','Matrices dispersas en TF-IDF.','evidence/context_retrieval.json','Integración mediante scikit-learn; sin control aislado','python tools/qualify.py'),
      'python/pyphen':('functional','Separación silábica es; no se demostró variante es-MX.','evidence/composition.json','Pyphen(lang="es").inserted','pyphen.Pyphen(lang="es").inserted("documentación")'),
      'linguistic-resources/hunspell-en-us':('qualified_limited','Diccionario inglés con controles positivos y negativos.','evidence/hunspell.json','Archivos .aff y .dic; huellas registradas','python tools/qualify.py'),
      'linguistic-resources/pyphen-dictionaries':('functional','Patrones genéricos es; no diccionario ortográfico.','evidence/composition.json','hyph_es.dic','pyphen.Pyphen(lang="es")'),
      'commands/gcc':('functional','Compilación del control C de ICU.','evidence/icu.log','gcc, salida ejecutable','gcc tools/icu.c -o /tmp/ttqa_icu $(pkg-config --cflags --libs icu-uc icu-i18n)'),
      'commands/pkg-config':('functional','Resolución de interfaces ICU.','evidence/icu.log','--cflags --libs','pkg-config --modversion icu-uc icu-i18n'),
      'commands/sha256sum':('functional','Identidad del PDF original.','evidence/pdf_census.json','sha256sum','sha256sum sources/BABOK_Guide_v3.pdf'),
      'python/importlib-metadata':('functional','Censo de versiones Python.','evidence/environment.json','importlib.metadata.version','importlib.metadata.version("PyMuPDF")'),
    }
    additional=[('python/pymupdf','PyMuPDF','qualified_limited','Censo 514 páginas; reproducción de tabla e índice.','evidence/destination_replay/pilot_results.json','fitz.open, Page.get_text, Page.get_links, get_pixmap','fitz.open(path)'),('python/pdfplumber','pdfplumber','functional','Apertura de 514 páginas, extracción de siete muestras.','evidence/pdf_census.json','pdfplumber.open, extract_text','pdfplumber.open(path)'),('python/pypdf','pypdf','functional','Conteo independiente de páginas.','evidence/pdf_census.json','PdfReader.pages','len(PdfReader(path).pages)'),('python/reportlab','reportlab','functional','Composición sintética con fuente Unicode y enlace.','evidence/composition.json','Canvas, TTFont, drawString, linkURL','canvas.Canvas(path)'),('python/pillow','Pillow','functional','Lectura de render y dimensiones.','evidence/composition.json','Image.open','Image.open(path)'),('python/fonttools','fonttools','located','Inspección de fuentes pendiente.','evidence/environment.json','fontTools.ttLib.TTFont (no probado)','import fontTools'),('python/jsonschema','jsonschema','qualified_limited','Recepción original y diez pruebas de intercambio.','evidence/exchange_replay/test_results.json','Draft202012Validator.validate','python recovered/p24_work_intake_and_evidence/tests/check_exchange.py ROOT OUTPUT'),('python/lxml','lxml','located','Intercambio XML pendiente.','evidence/environment.json','lxml.etree (no probado)','import lxml'),('python/spacy','spacy','located','Modelos y segmentación aún no cualificados.','evidence/environment.json','spacy.load (no probado)','import spacy'),('python/language-tool-python','language-tool-python','unavailable','No instalado según metadata; servicio no investigado.','evidence/environment.json','No probado','No ejecutar sin disponibilidad'),('python/pytest','pytest','located','Framework de pruebas candidato; no se utilizó para estos controles.','evidence/environment.json','pytest (no probado)','python -m pytest --version'),('python/pypdfium2','pypdfium2','located','Renderizador alternativo pendiente.','evidence/environment.json','PdfDocument (no probado)','import pypdfium2'),('python/sqlite3',None,'functional','Control transaccional en memoria de nueve IDs únicos.','evidence/sqlite_control.json','connect, execute, executemany','sqlite3.connect(":memory:")'),('linguistic-resources/hunspell-es-mx',None,'not_located','No se encontró .aff/.dic es_MX en rutas inspeccionadas.','evidence/hunspell.json','Contrato Hunspell pendiente','No ejecutar sin diccionario validado'),('commands/pdftoppm',None,'located','Renderizador alternativo localizado.','evidence/environment.json','pdftoppm (no probado)','pdftoppm -png input.pdf output'),('commands/pdftotext',None,'located','Extractor alternativo localizado.','evidence/environment.json','pdftotext (no probado)','pdftotext input.pdf output.txt'),('commands/fc-list',None,'located','Inventario de fuentes pendiente.','evidence/environment.json','fc-list (no probado)','fc-list')]
    for id_, pkg, state, purpose, ev, interface, example in additional:
        entries.append({'id':id_,'path':f'docs/utilities/{id_}.md','version':env['packages'].get(pkg) if pkg else None,'status':'new_candidate','evidence':[]})
        details[id_]=(state,purpose,ev,interface,example)
    priorities={'native/libespeak','native/libpocketsphinx','native/libsphinxbase','python/wave','python/cmudict','commands/espeak','linguistic-resources/espeak-data','linguistic-resources/pocketsphinx','linguistic-resources/cmudict-data'}
    package_alias={'scikit-learn':'scikit-learn','importlib-metadata':None,'pymupdf':'PyMuPDF','pillow':'Pillow'}
    native_alias={'libicuuc':'icuuc','libicui18n':'icui18n','libicudata':'icudata','libhunspell':'hunspell-1.7','libespeak':'espeak','libpocketsphinx':'pocketsphinx','libsphinxbase':'sphinxbase'}
    for item in entries:
        ident=item['id']; category,name=ident.split('/'); path=ROOT/item['path']; path.parent.mkdir(parents=True,exist_ok=True)
        prior=path.read_text() if path.exists() else f'# {name}\n'
        is_historical=item['status']!='new_candidate'
        state,purpose,ev,interface,example=details.get(ident,('historical_not_retested' if is_historical else 'located','Conservar como recurso de referencia; no hay prueba específica TTQA en esta revisión.','evidence/environment.json','Véase ficha histórica; no se verificó interfaz adicional.','No ejecutado en esta revisión.'))
        if ident in priorities:
            priority='diferida: audio/fonética, fuera del objetivo inmediato de PDF escrito'
        elif state in ['qualified_limited','functional']:
            priority='alta o media según actividad; alcance limitado a la prueba'
        else:
            priority='por determinar mediante prueba y requisito concreto'
        version=env['packages'].get(package_alias.get(name,name)) if category=='python' else None
        location=env['native'].get(native_alias.get(name,'')) if category=='native' else env['commands'].get(name) if category=='commands' else None
        if ident=='linguistic-resources/hunspell-en-us': location='/usr/share/hunspell/en_US.aff y en_US.dic'
        if ident=='linguistic-resources/pyphen-dictionaries': location=env['pyphen_spanish'].get('es')
        if category=='python' and version: location='Distribución del intérprete actual; consultar importlib.metadata'
        if category=='python' and name in ['ctypes','subprocess','unicodedata','hashlib','sqlite3','wave','importlib-metadata']: version='Python '+env['python'].split()[0];location='Biblioteca estándar / intérprete actual'
        if category=='commands' and location and state=='historical_not_retested': state='located_not_retested'
        if category=='native' and location and state=='historical_not_retested': state='located_not_retested'
        if category=='python' and version and state=='historical_not_retested': state='located_not_retested'
        evidence_note='Fuentes históricas en sources/gi05-11-0.11.7-evidence.zip (rutas originales de la ficha).' if is_historical else 'Nueva ficha TTQA.'
        section=f'''\n\n---\n\n## TTQA — revisión 0.1.0\n\n### Identificación\n\n- ID: `{ident}`.\n- Versión actual observada: {version or location or 'no verificada en esta revisión'}.\n- Estado TTQA: `{state}`. Estado histórico: `{item['status']}`.\n\n### Propósito\n\n{purpose}\n\n### Ubicación\n\n{location or 'Ruta actual específica no confirmada; consultar censo y ficha histórica.'}\n\n### Dependencias\n\n{category}: consultar dependencias e interfaces de la ficha histórica y `evidence/environment.json`. La resolución completa de dependencias no se verificó individualmente para recursos sin prueba.\n\n### Interfaces\n\n{interface}\n\n### Integración\n\n{purpose} La utilización en producción requiere conservar la identidad de entrada y registrar el resultado.\n\n### Ejemplos\n\n```text\n{example}\n```\n\n### Contratos\n\nEntradas y salidas delimitadas por el control citado. Para recursos nativos se deben validar códigos de error, longitudes, propiedad y liberación de memoria. No se atribuye un contrato no probado a una capacidad histórica.\n\n### Pruebas funcionales\n\nEstado `{state}`. Evidencia: `{ev}`. Solo se atribuye el alcance descrito; un recurso localizado no equivale a cualificación.\n\n### Limitaciones\n\nPrioridad: {priority}. No demuestra equivalencia semántica ni aceptación del documento.\n\n### Licenciamiento\n\nPendiente verificar condiciones aplicables a la distribución y adopción. No se redistribuyen binarios ni fuentes tipográficas del sistema. Consultar metadatos del paquete, licencia del proveedor y restricciones de datos.\n\n### Evidencia\n\n- `{ev}`\n- {evidence_note}\n\n### Historial\n\n- 0.1.0: clasificación TTQA y registro de alcance comprobado en el entorno actual.\n'''
        path.write_text(prior.rstrip()+section)
        item.update(ttqa_revision='0.1.0',ttqa_status=state,ttqa_purpose=purpose,ttqa_evidence=[ev],ttqa_priority=priority,current_version=version,current_location=location)
    catalog['ttqa_revision']='0.1.0'; catalog['source_revision']='GI05-11 0.11.7'; catalog['historical_count']=39; catalog['additional_count']=len(additional); save(U/'catalog.json',catalog)
    counts=Counter(x['ttqa_status'] for x in entries)
    (U/'README.md').write_text((U/'README.md').read_text()+'\n\n## TTQA 0.1.0\n\n'+f'39 fichas recuperadas y {len(additional)} fichas adicionales. Los estados históricos no se sustituyen por supuestas cualificaciones actuales.\n\n| ID | Estado TTQA | Evidencia |\n|---|---|---|\n'+'\n'.join(f'| [{x["id"]}]({x["id"]}.md) | {x["ttqa_status"]} | {x["ttqa_evidence"][0]} |' for x in entries)+'\n')
    # Conserva nombres canónicos del documento rector, sin reinterpretar sus IDs.
    method=next((ROOT/'sources').glob('Proceso*.md')).read_text()
    activities=re.findall(r'^## \*\*\d+\. (A\d\d) — (.*?)\*\*',method,re.M)
    assert len(activities)==36
    mappings=['IA','SHA-256','IA + JSON Schema','IA + censo','PyMuPDF + pypdf','PyMuPDF + Python','PyMuPDF + ICU + IA','Python + IA','Unicode + PyMuPDF','SHA-256 + controles','IA','PT05 + RapidFuzz + IA','A19 + Python','PT03 + IA','TF-IDF + A19','checkpoint + IA','pruebas + IA','piloto + IA','A19 + TF-IDF','IA','Python + ICU','IA bilingüe','Hunspell + RapidFuzz + IA','IA + controles','IA','IA + regresiones','SHA-256 + criterios','Python','IA + recuperación','PyMuPDF + ReportLab + Pyphen','PyMuPDF + renderizado','IA + pruebas','criterios + evidencia','PDF + manifiesto','ZIP + SHA-256','métricas + IA']
    automatic={2,6,9,10,16,21,28,31,34,35}; hybrid={3,4,5,7,8,12,13,14,15,17,18,19,23,24,26,27,29,30,32,33,36}
    with (D/'activity_matrix.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['activity_id','canonical_activity','mechanisms','execution_class','qualification_scope'])
        for i,((aid,name),m) in enumerate(zip(activities,mappings),1):
            w.writerow([aid,name,m,'deterministic_controls_possible' if i in automatic else 'hybrid' if i in hybrid else 'ai_required','Controls only; full activity acceptance depends on criteria and document evidence'])
    # Primer lote de producción: paquetes reales; no inventa aceptación ni traducción nueva.
    batch=['P24-DEF','P12-SEC12','P452-BA','P452-ANALYST']
    b=ROOT/'production/batch-001'; b.mkdir(parents=True,exist_ok=True)
    records=[]
    for index,k in enumerate(batch,1):
        path=b/f'{k}.json';save(path,ctx[k]); records.append({'order':index,'unit_id':k,'context_file':path.relative_to(ROOT).as_posix(),'sha256':sha(path.read_bytes()),'context_digest':ctx[k]['context_digest'],'state':'prepared_not_accepted','pc03':'open','next':'review existing candidate or translate with verified term decisions; evaluate both directions'})
    save(b/'batch_plan.json',{'batch_id':'batch-001','scope':'Four prose/glossary units; not four complete pages','source_sha256':ctx[batch[0]]['source_sha256'],'units':records,'entry_gate':'PC03 remains open; candidate generation may proceed as controlled pilot, not accepted production','remaining_pilot_units':[k for k in ctx if k not in batch]})
    # Estado explícito de la actividad de cualificación, separado de los IDs del proceso rector.
    status_rows=[('A01','completed','5 archivos ZIP verificados; PDF identificado'),('A02','completed','Censo efectivo del entorno'),('A03','completed','39 fichas recuperadas'),('A04','completed','Clasificación y estados actuales'),('A05','completed','Herramientas adicionales localizadas y pruebas acotadas'),('A06','partial','ICU y Hunspell; encabezados Hunspell no localizados'),('A07','partial','en_US probado; es-MX no localizado; patrones es genéricos'),('A08','completed','ICU C y Unicode Python'),('A09','partial','Ortografía y morfología inglés; español y generación pendientes'),('A10','completed_limited','Recuperación PT05, no equivalencia conceptual'),('A11','completed_limited','TF-IDF nueve unidades, no recuperación global cualificada'),('A12','completed_limited','Censo 514 y reproducción de pilotos'),('A13','completed_limited','Composición sintética y dos pilotos; no PDF completo'),('A14','completed','Recepción original recuperada y ejecutada'),('A15','completed_limited','17/17 frente a clave; suficiencia de evidencia e independencia pendientes'),('A16','partial','Controles de nueve unidades; evaluación semántica completa pendiente'),('A17','completed_as_analysis','Clasificación propuesta de mecanismos deterministas'),('A18','completed_as_analysis','Clasificación propuesta de IA e híbridos'),('A19','completed_preparation','Cuatro paquetes reales; sin nueva traducción aceptada'),('A20','completed','Expediente y manifiesto final')]
    save(E/'activity_status.json',[{'id':a,'state':s,'evidence_summary':r} for a,s,r in status_rows])
    summary={'revision':'0.1.0','source_integrity':load(E/'source_integrity.json'),'catalog_total':len(entries),'historical_fiches':39,'additional_fiches':len(additional),'catalog_states':dict(counts),'pages':514,'blank_extraction_pages':sum(x['characters']==0 for x in load(E/'pdf_census.json')['pages']),'raw_vs_sorted_different_pages':sum(x['raw_differs_sorted'] for x in load(E/'pdf_census.json')['pages']),'source_links':sum(x['links'] for x in load(E/'pdf_census.json')['pages']),'context_digests_matched':9,'appendix_anchors_verified':104,'p24_agreement':17,'exchange_tests_passed':10,'pc03_closed':0,'new_accepted_translations':0,'first_batch_units':batch,'status_counts':dict(Counter(s for _,s,_ in status_rows))}
    save(E/'qualification_summary.json',summary)
    save(ROOT/'checkpoint.json',{'revision':'0.1.0','parent_ttqa':'1.4.0','source_sha256':ctx['P24-DEF']['source_sha256'],'state':'qualification_partial_with_production_batch_prepared','pc03':{k:'open' for k in ctx},'next_actions':['Locate and qualify es-MX dictionary or documented substitute without treating general es as regional validation.','Review directional evidence and reconcile P24-DEF term policy; compare existing candidate against current A19.','Execute A19–A27 on batch-001; preserve each candidate, result, correction and acceptance decision.','Qualify other five pilot units and expand full document unit census before scaling production.'],'batch':'production/batch-001/batch_plan.json','evidence':'evidence/qualification_summary.json','manifest':'manifest.json'})
    (D/'qualification_report.md').write_text('# Investigación, recuperación y cualificación TTQA — 0.1.0\n\n'+f'Fichas históricas: 39. Adicionales: {len(additional)}. Original: 514 páginas; 511 difieren entre extracción raw y sort=True, indicador de orden de lectura, no error demostrado por página. 3 páginas sin texto extraído. Se contabilizan 2488 enlaces devueltos por get_links. PyMuPDF 1.26.7 reproduce pilotos. 9 contextos coinciden, 104 anotaciones de matriz revalidadas por XREF, destino y nombre; 17/17 veredictos coinciden con clave histórica, 10/10 pruebas de intercambio. Ninguna nueva unidad aceptada.\n\n## Estado de actividades de cualificación\n\n| ID | Estado | Evidencia |\n|---|---|---|\n'+'\n'.join(f'| {a} | {s} | {r} |' for a,s,r in status_rows)+'\n\n## Límites\n\nEl modelo juzga significado; bibliotecas deterministas no sustituyen una evaluación bilingüe. La recepción no cierra PC03. No se hizo una revisión semántica completa de las nueve unidades ni se produjo la traducción integral. Las pruebas PDF son parciales. No hay diccionario es-MX localizado ni verificación de licencias para distribución. No se usó GitHub, Codex ni Work en esta ejecución.\n\n## Entregables\n\nE01 environment.json; E02 docs/utilities/catalog.json; E03 docs/activity_matrix.csv; E04 tools/ y evidence/; E05 qualification_summary.json; E06 terminology_retrieval.json y hunspell.json; E07 p24_receipt y p24_comparison.json; E08 pilot_controls.json, context_replay y appendix_anchor_replay.json; E09 production/batch-001; E10 manifest.json y checkpoint.json.\n')
    (ROOT/'README.md').write_text('# TTQA — cualificación de herramientas 0.1.0\n\nExpediente acumulativo ejecutado en ChatGPT convencional y Python, sin GitHub, Codex ni Work. Contiene los originales ZIP y PDF, sus fichas recuperadas, controles, resultados, plan de lote y checkpoint. El PDF original se conserva solo para reproducir las pruebas; no es un PDF traducido ni implica autorización de redistribución.\n\n## Recuperación\n\nVerificar cada archivo con manifest.json. Para una nueva iteración conservar este ZIP sin alterar; copiar el árbol a un directorio nuevo. Los scripts `tools/qualify.py` y `tools/finalize.py` contienen los controles y consolidación de esta revisión. No ejecutar finalize.py sobre las fichas ya ampliadas: recrear fichas originales desde el ZIP GI05 antes de repetir. Los controles de recepción requieren destinos nuevos; consultar el README original en recovered/p24_work_intake_and_evidence.\n\nConsultar `docs/qualification_report.md`, `docs/utilities/README.md`, `checkpoint.json` y `production/batch-001/batch_plan.json`.\n')
    (ROOT/'pyproject.toml').write_text('[project]\nname = "ttqa-qualification"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = [\n'+''.join(f'  "{pkg}=={env["packages"][pkg]}",\n' for pkg in ['PyMuPDF','pdfplumber','pypdf','reportlab','Pillow','jsonschema','rapidfuzz','scikit-learn','numpy','scipy','pyphen'])+']\n')
    print(summary)


if __name__=='__main__':
    main()
