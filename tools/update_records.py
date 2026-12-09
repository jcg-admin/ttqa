"""Actualiza las fichas y el estado recuperable sin modificar el expediente padre."""
import json
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write(path, data):
    """Guarda un registro JSON en UTF-8."""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def append_once(path, text):
    """Agrega la revisión sin duplicarla al repetir la ejecución."""
    old = path.read_text(encoding='utf-8')
    if '## Actualización TTQA 0.3.1' not in old:
        path.write_text(old+'\n\n'+text+'\n', encoding='utf-8')


def main():
    """Construye el registro de integración y sus dependencias."""
    evidence = ROOT / 'evidence'
    inventory = json.loads((evidence/'resource_inventory.json').read_text())
    audit = json.loads((evidence/'orthographic_audit.json').read_text())
    parent = ROOT/'history/ttqa-production-0.3.0.zip'
    with zipfile.ZipFile(parent) as archive:
        checkpoint = json.loads(archive.read('checkpoint.json'))
    counts = Counter()
    for item in audit['files']:
        counts.update(item['counts'])
    state = {'revision': '0.3.1', 'parent': '0.3.0', 'parent_sha256': json.loads((evidence/'parent_verification.json').read_text())['sha256'],
             'pc03': checkpoint['pc03'], 'accepted_memory_count': checkpoint['accepted_memory_count'],
             'inventory': checkpoint['inventory'], 'chapter_01': checkpoint['chapter_01'],
             'orthography': {'status': 'qualified_limited', 'resource': 'expanded',
                             'identity': inventory['expanded'], 'counts': dict(counts), 'review_unique': len(audit['review_queue']),
                             'generation': 'not_qualified'},
             'next': ['resolver las alertas localizadas con PT05 y contexto A19',
                      'evaluación semántica separada de batch-001',
                      'alineación por bloques y evaluación del capítulo 1',
                      'producción del capítulo 2']}
    write(ROOT/'checkpoint.json', state)
    ledger = []
    for item in audit['files']:
        ledger.append({'input': item['file'], 'input_sha256': item['sha256'],
                       'available': True, 'recovered': True, 'included_in_orthography_operation': True,
                       'artifact': 'evidence/orthographic_audit.json', 'structural_verification': 'test_audit',
                       'counts': item['counts'], 'semantic_acceptance': 'not_established',
                       'next': 'revisar alertas según contexto y PT05' if item['counts'].get('review') else 'conservar control; continuar evaluación semántica'})
    write(ROOT/'workspace/unit_ledger.json', ledger)
    write(ROOT/'workspace/assignment.json', {'id': 'TTQA-ES-MX-031', 'scope': 'orthographic qualification',
        'authorities': ['Proceso integral 0.1.0', 'Instrucción 1.3.0', 'PT05 experimental 0.3.0'],
        'input_identity': state['parent_sha256'], 'producer': 'ChatGPT conventional and local Python',
        'verification': 'same session automated regression; no separate AI assessment',
        'artifacts': ['evidence/qualification.json','evidence/orthographic_audit.json','evidence/regressions.log'],
        'resume': 'checkpoint.json'})
    catalog_path = ROOT/'docs/utilities/catalog.json'
    catalog = json.loads(catalog_path.read_text())
    for item in catalog['entries']:
        if item['id'] in ('native/libhunspell','linguistic-resources/hunspell-es-mx'):
            item.update(ttqa_revision='0.3.1', ttqa_status='qualified_limited',
                        ttqa_purpose='Reconocimiento, sugerencias, análisis y raíces en es-MX; generación no cualificada.',
                        ttqa_evidence=['evidence/resource_inventory.json','evidence/qualification.json','evidence/orthographic_audit.json','evidence/regressions.log'],
                        current_location='resources/expanded/es_MX.aff + es_MX.dic' if item['id'].startswith('linguistic') else 'libhunspell-1.7.so.0')
    write(catalog_path, catalog)
    for file in ('linguistic-resources/hunspell-es-mx.md','native/libhunspell.md'):
        append_once(ROOT/'docs/utilities'/file, '''## Actualización TTQA 0.3.1

- Identificación: es_MX ampliado, 66,663 entradas; ABI Hunspell 1.7. Los originales adjuntos permanecen en `resources/`.
- Propósito: control ortográfico auxiliar, no evaluación semántica.
- Ubicación: `resources/expanded/es_MX.aff` y `es_MX.dic`; variantes comparativas `rla_base` y `npm_2_0_0`.
- Dependencias: Python estándar, ctypes y biblioteca compartida Hunspell 1.7.
- Interfaces e integración: `tools/hunspell_native.py` declara las firmas C y libera manejadores/listas; incluye spell, suggest, analyze, stem y generate.
- Ejemplo: `python tools/qualify_es_mx.py`.
- Contratos: no modificar originales, normalizar consulta a NFC, conservar localizadores, no autocorregir. Una exclusión terminológica no prueba aceptación.
- Pruebas: 28/28 ampliado, 27/28 base y npm; 10 regresiones del adaptador. Evidencia en `evidence/qualification.json` y `evidence/regressions.log`.
- Limitaciones: generación devuelve listas vacías en tres casos por variante; no se acredita precisión general ni detección de spanglish. La segmentación por regex no cubre toda la gramática ni locuciones.
- Licenciamiento: la distribución ampliada declara GPL v3+, LGPL v3+ o MPL 1.1+; conservar archivos originales de licencia dentro de los paquetes; revisión de redistribución pendiente.
- Evidencia: `evidence/resource_inventory.json`, `evidence/orthographic_audit.json`, `workspace/unit_ledger.json`.
- Historial: se supera el impedimento de adquisición de 0.3.0, sin alterar las conclusiones históricas.''')
    readme = ROOT/'docs/utilities/README.md'
    text = readme.read_text().replace('| [linguistic-resources/hunspell-es-mx](linguistic-resources/hunspell-es-mx.md) | not_located | evidence/hunspell.json |','| [linguistic-resources/hunspell-es-mx](linguistic-resources/hunspell-es-mx.md) | qualified_limited | evidence/qualification.json |')
    readme.write_text(text)
    append_once(ROOT/'docs/utilities/CHANGELOG.md', '## Actualización TTQA 0.3.1\n\nIntegración de tres variantes es-MX, adaptador nativo, pruebas y auditoría real. Se mantienen las 56 fichas.')


if __name__ == '__main__':
    main()
