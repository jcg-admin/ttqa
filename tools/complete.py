"""Documenta responsabilidades operativas y verifica la migración."""
import json
import hashlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from collections import Counter
from reorganize import ROOT, BASE, PARENT, write, digest, verify_archive
from export_exchange import export_exchange

ROLES = {
'coordinator': ('A01–A36, PT16','Coordinar alcance, dependencias y decisiones; no elevar estados sin evidencia.'),
'domain-analysis': ('A11','Comprender conceptos mediante el original, glosario y contexto; registrar ambigüedades.'),
 'terminology-management': ('A12, A19, A23','Administrar PT05, variantes y decisiones por contexto; distinguir propuestas de aceptación.'),
 'document-analysis': ('A05–A10, A13–A16','Inventariar, reconciliar estructuras y justificar límites y dependencias de unidades.'),
 'translator': ('A20, A25','Producir candidatos identificados y correcciones sin sobrescribir revisiones.'),
 'semantic-evaluator': ('A22, A26','Cotejar en ambas direcciones con citas exactas; declarar procedencia e incertidumbre.'),
 'linguistic-evaluator': ('A23','Revisar naturalidad es-MX, ortografía y términos técnicos; no autocorregir alertas.'),
 'document-reconstruction': ('A28–A31','Integrar texto, figuras, tablas y navegación; verificar geometría y cobertura.'),
 'qa': ('A17, A18, A21, A26, A32, A33','Verificar contratos, evidencia y criterios; no confundir controles con aceptación.'),
 'research': ('A17','Censar, probar y cualificar capacidades según necesidad; documentar límites y licencias.'),
 'knowledge-management': ('A27, A35, A36','Preservar artefactos, manifiestos, decisiones y memoria por estado.')}
SKILLS = {
'configuration-recovery':('coordinator','checkpoint.json','Verificar manifiesto; leer estado, recuperar insumos y cotejar identidad antes de actuar.','evidence/reorganization/original_inventory.json'),
'findings-preservation':('knowledge-management','history/changes.json','Registrar hallazgo, localizador, revisión, evidencia y disposición; no duplicar productos.','history/provenance.json'),
'document-preparation':('document-analysis','inventory/blocks.json','Preservar extracción original; cotejar geometría, orden y estructuras; justificar unidades.','inventory/unit_candidates.json'),
'context-engineering':('document-analysis','production/batch-001/batch_plan.json','Resolver dependencias explícitas; seleccionar contexto local y remoto; fijar huellas A19.','inventory/dependencies.json'),
 'terminology-management':('terminology-management','production/terminology_policy_030.json','Consultar PT05 y original; distinguir rótulos formales y usos generales; registrar incertidumbre.','production/formal_terminology.json'),
 'technical-translation':('translator','production/batch-001/batch_plan.json','Producir candidato por bloque; conservar invariantes, revisión y vínculo A19; no aceptar automáticamente.','production/batch-001/candidates'),
 'semantic-evaluation':('semantic-evaluator','exchange/batch-001/contracts/0.3.0/assignment.md','Cotejar original a candidato y viceversa; localizar evidencia; aplicar contrato y declarar independencia real.','tools/receive.py'),
 'orthographic-evaluation':('linguistic-evaluator','docs/utilities/linguistic-resources/hunspell-es-mx.md','Comprobar identidad del diccionario; consultar términos por contexto; persistir alertas sin sustituir texto.','evidence/orthographic_audit.json'),
 'independent-review':('qa','exchange/batch-001/contracts/0.3.0/result_schema.json','Exportar solo entrada autorizada; evaluar en sesión separada; validar resultado; adjudicar sin alterar criterios.','tools/export_exchange.py'),
 'experiment-reproduction':('research','docs/qualification_report.md','Identificar dependencias y entradas; ejecutar en directorio aislado; conservar códigos de salida y limitaciones.','evidence/qualification.json'),
 'document-reconstruction':('document-reconstruction','production/chapter-01/page_candidates.json','Componer por unidades; cotejar texto, figuras, enlaces y renderizado; registrar desbordamientos y pendientes.','production/chapter-01/layout_controls.json'),
 'systematic-debugging':('qa','history/changes.json','Aislar falla, reproducir, formular control negativo, corregir y repetir; no alterar evidencia previa.','evidence/reorganization'),
 'handoff':('coordinator','checkpoint.json','Registrar frontera, insumos, estados, bloqueos y siguiente operación; verificar artefactos antes de transferir.','.agents/workspace/README.md'),
 'publication':('knowledge-management','docs/packaging_policy.md','Consolidar archivos activos, registrar cambios, generar manifiesto y verificar ZIP; no anidar publicaciones anteriores.','history/releases.json')}
TASKS = {
 'tool-qualification':('research','Cualificar herramientas indispensables','docs/qualification_report.md','evidence/qualification_summary.json','Cualificar solo capacidades nuevas requeridas por producción.'),
 'es-mx-orthography':('linguistic-evaluator','Integrar y aplicar Hunspell es-MX','evidence/qualification.json','evidence/orthographic_audit.json','Clasificar las 78 alertas con PT05 y contexto.'),
 'p24-semantic-evaluation':('semantic-evaluator','Conservar contraste histórico y evaluar revisiones vigentes','evidence/p24_comparison.json','evidence/p24_adjudication.json','Obtener evaluación separada real; PC03 abierto.'),
 'document-inventory':('document-analysis','Inventariar las 514 páginas y delimitar unidades','inventory/pages.json','inventory/unit_candidates.json','Reconciliar inventario físico con unidades semánticas.'),
 'batch-001-production':('translator','Producir y evaluar cuatro unidades','production/batch-001/batch_plan.json','production/batch-001/candidates','Recibir evaluación separada de revisión vigente.'),
 'batch-002-production':('translator','Producir y evaluar cinco unidades estructurales','production/batch-002/batch_plan.json','production/batch-002/candidates','Evaluación semántica y continuidad matricial pendientes.'),
 'chapter-01-production':('document-reconstruction','Consolidar capítulo 1','production/chapter-01/page_candidates.json','production/chapter-01/chapter_01_es_mx_draft.pdf','Alinear bloques, corregir, evaluar y reconciliar enlaces.'),
 'archive-reorganization':('knowledge-management','Reorganizar sin pérdida ni cambio de veredictos','history/changes.json','evidence/reorganization/verification.json','Verificar publicación 0.3.3 y retomar 0.4.0.')}


def reference(path):
    """Identifica archivos y árboles sin duplicar sus contenidos."""
    p=ROOT/path
    if p.is_file(): return {'path':path,'sha256':digest(p.read_bytes())}
    if p.is_dir(): return {'path':path,'files':[reference(str(x.relative_to(ROOT))) for x in sorted(p.rglob('*')) if x.is_file()]}
    return {'path':path,'status':'pending_or_missing'}


def document_agents():
    """Crea contratos operativos originales adaptados a TTQA."""
    write('.agents/README.md','# Coordinación operativa TTQA\n\nLeer `context/common.md`, el rol, la asignación de workspace y solo las autoridades y skills pertinentes. No se ejecutan agentes automáticamente. Los roles compatibles pueden coexistir en una sesión; independencia semántica requiere separación efectiva. La documentación formal y los productos canónicos prevalecen.\n\nReferencia de organización: [ehangor/develop/.agents](https://github.com/NestorMonroy/ehangor/tree/develop/.agents), README blob `f95ae211d41dc6c1c143cb25516182d09113f876`, plantilla `907beb2d982fd2b7530f58109d39e4773d4cbb72`, workspace `6244f9fad49f4d194d9cb2f09e0306f08cb3b92b`. Adaptación propia, no copia de sus archivos.\n')
    write('.agents/context/common.md','# Contexto común\n\nObjetivo: traducción íntegra del inglés a español de México, aplicable a n libros. Conservar significado y términos técnicos justificados en inglés; evitar spanglish injustificado. Usar ChatGPT convencional y ejecución local, sin GitHub, Codex o Work como infraestructura. No afirmar independencia inexistente. No alterar PT05 ni PC03 silenciosamente. Distinguir disponibilidad, recuperación, incorporación al contexto, producción y verificación. Preservar código, datos, descartes, revisiones, resultados, huellas y manifiestos. No detener las actividades independientes por un bloqueo local.\n')
    write('.agents/context/assignment-template.md','# Contrato de asignación\n\nCampos obligatorios: role, task_id (semántico y estable, inglés kebab-case), objective, scope, dependencies, authorities, allowed_operations, write_scope, constraints, acceptance_criteria, evidence, reviewer, continuation. Registrar revisión e identidad de ejecución cuando observable; no confundir sesión, rol, actividad ni aceptación. Si un campo no aplica, justificar.\n')
    write('.agents/context/engineering-conventions.md','# Convenciones de ingeniería\n\nIdentificadores y nombres técnicos en inglés; comentarios y documentación en español de México. PEP 8, PEP 257, Clean Code, modularidad y separación de responsabilidades. Conservar fuentes de funciones y pruebas, registrar dependencias y versiones, utilizar rutas relativas cuando sea posible. No imponer una arquitectura definitiva.\n')
    write('.agents/context/methodological-authorities.md','# Autoridades\n\nProceso integral 0.1.0 en `sources/`; instrucción 1.3.0 recuperada mediante `docs/instruction_130_crosswalk.md`; protocolo histórico en `recovered/ttqa_140_evidence/workspace/automated_evaluation_protocol.md`; matriz `docs/activity_matrix.csv`; PT05 experimental en `production/terminology_policy_030.json`; PT16 derivado en `checkpoint.json`. Las propuestas y evidencias históricas no sustituyen autoridades ni decisiones vigentes.\n')
    for name,(scope,desc) in ROLES.items():
        write(f'.agents/roles/{name}.md',f'# {name}\n\n## Responsabilidad\n{desc}\n\n## Alcance\n{scope}.\n\n## Entradas y salidas\nUsar asignación, autoridades y artefactos identificados; entregar evidencia con ruta, revisión, resultado y limitaciones.\n\n## Restricciones y aceptación\nOperar dentro del alcance autorizado; comprobar criterios de la asignación. No declarar PC03 ni independencia sin evidencia. Registrar frontera recuperable.\n')
    for name,(role,authority,steps,evidence) in SKILLS.items():
        write(f'.agents/skills/{name}/SKILL.md',f'# {name}\n\n## Propósito y rol\n{role}.\n\n## Autoridad o entrada\n`{authority}`.\n\n## Procedimiento\n{steps}\n\n## Control y evidencia\nConsultar `{evidence}`; registrar identidad de entradas, resultado observado, limitaciones y siguiente paso. Un fallo afecta solo la operación dependiente.\n\n## Finalización\nEvidencia persistida y comprobada; distinguir estado provisional de aceptación.\n')
    index=['# Persistent Agent Workspace','', 'Cada actividad tiene identidad semántica y referencias a productos canónicos. No es una segunda base de conocimiento.','', '| Actividad | Frontera |','|---|---|']
    for name,(role,objective,source,result,next_step) in TASKS.items():
        prefix=f'.agents/workspace/{name}'
        write(prefix+'/README.md',f'# {name}\n\n{objective}.\n\nFrontera: {next_step}\n')
        assignment={'role':role,'task_id':name,'objective':objective,'scope':'Alcance experimental y documental; conservar estados históricos','dependencies':[source],'authorities':['.agents/context/methodological-authorities.md'],'allowed_operations':'Lectura, comprobación y preparación dentro del alcance; no aceptar sin evidencia','write_scope':'Asignación y resultados explícitamente autorizados','constraints':'Sin evaluación separada simulada ni modificación silenciosa','acceptance_criteria':'Verificar identidad y evidencia; aplicar controles metodológicos correspondientes','evidence':[result],'reviewer':'QA; independencia efectiva si el protocolo la exige','continuation':next_step}
        write(prefix+'/assignment.md','# Asignación recuperada\n\n'+'\n'.join(f'- **{k}**: {v}' for k,v in assignment.items())+'\n')
        write(prefix+'/recovery.json',{'task_id':name,'next':next_step,'status':'recovered_not_newly_accepted','checkpoint':'checkpoint.json'})
        write(prefix+'/manifest.json',{'task_id':name,'source':reference(source),'result':reference(result),'provenance':'reorganización 0.3.3; resultados históricos no modificados','recovery':'recovery.json'})
        index.append(f'| `{name}` | {next_step} |')
    write('.agents/workspace/README.md','\n'.join(index)+'\n')


def run_checks():
    """Reproduce contratos y controles en directorios aislados."""
    results={}
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        with ZipFile(PARENT) as old:
            for rev,prefix in [('0.2.0','exchange'),('0.3.0','exchange_030')]:
                output=tmp/f'{rev}.zip'
                count=export_exchange(ROOT,rev,output)
                with ZipFile(output) as new:
                    expected={n.split('/',1)[1]:old.read(n) for n in old.namelist() if n.startswith(prefix+'/')}
                    assert set(new.namelist())==set(expected)
                    assert all(new.read(n)==b for n,b in expected.items())
                    results[rev]={'entries':count,'all_members_byte_identical':True}
                    if rev=='0.3.0':new.extractall(tmp/'exchange_030')
        # Reproducir el receptor histórico sin alterar sus resultados previos.
        (tmp/'tools').mkdir();(tmp/'evidence').mkdir()
        for n in ['receive.py','test_receive.py']:
            shutil.copyfile(ROOT/'tools'/n,tmp/'tools'/n)
        p=subprocess.run([sys.executable,str(tmp/'tools/test_receive.py')],capture_output=True,text=True)
        results['receiver']={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
        if p.returncode==0:
            results['receiver']['report']=json.loads((tmp/'evidence/receiver_tests.json').read_text())
        # Pruebas de Hunspell con el padre externo verificado, no anidado en la publicación.
        (tmp/'history').mkdir(); (tmp/'history/ttqa-production-0.3.0.zip').symlink_to(BASE/'ttqa-production-0.3.0.zip')
        (tmp/'resources').symlink_to(ROOT/'resources',target_is_directory=True)
        for n in ['hunspell_native.py','qualify_es_mx.py','test_hunspell_native.py']:
            shutil.copyfile(ROOT/'tools'/n,tmp/'tools'/n)
        p=subprocess.run([sys.executable,str(tmp/'tools/test_hunspell_native.py')],capture_output=True,text=True)
        results['hunspell']={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'historical_parent_external':True}
        # Repetir verificaciones estructurales con la ubicación canónica del PDF.
        (tmp/'production').symlink_to(ROOT/'production',target_is_directory=True)
        script=(ROOT/'tools/verify_structures.py').read_text().replace("ROOT.parent/'files/BABOK_Guide_v3.pdf'",repr(str(ROOT/'sources/BABOK_Guide_v3.pdf')))
        # Path espera un objeto Path en algunas operaciones; conservar tipo.
        script=script.replace('PDF='+repr(str(ROOT/'sources/BABOK_Guide_v3.pdf')), 'PDF=Path('+repr(str(ROOT/'sources/BABOK_Guide_v3.pdf'))+')')
        (tmp/'tools/verify_structures.py').write_text(script)
        p=subprocess.run([sys.executable,str(tmp/'tools/verify_structures.py')],capture_output=True,text=True)
        results['structural']={'returncode':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
        if p.returncode==0:results['structural']['report']=json.loads((tmp/'evidence/structural_source_checks.json').read_text())
    return results


def finalize():
    """Verifica disposición y publica manifiesto completo."""
    dispositions=json.loads((ROOT/'history/changes.json').read_text())
    for item in dispositions:
        data=(ROOT/item['destination']).read_bytes() if item['destination'] else (BASE/item['external_file']).read_bytes()
        assert digest(data)==item['sha256']
    assert len(dispositions)==403
    checks=run_checks()
    write('evidence/reorganization/regressions.json',checks)
    summary={'original_paths':len(dispositions),'verified_dispositions':len(dispositions),'actions':dict(Counter(x['action'] for x in dispositions)),'original_parent_manifest':402,'exchange_exports':{k:v for k,v in checks.items() if k in ('0.2.0','0.3.0')},'regression_exit_codes':{k:v['returncode'] for k,v in checks.items() if 'returncode' in v},'unchanged_pc03':json.loads((ROOT/'checkpoint.json').read_text())['pc03'],'accepted_memory_count':0,'legacy_path_portability':'partial; historical scripts preserved, execution on original environment not guaranteed'}
    write('evidence/reorganization/verification.json',summary)
    document_agents()
    write('exchange/batch-001/README.md','# Intercambio batch-001\n\nContratos 0.2.0 y 0.3.0 preservados. `input_manifest.json` vincula nombres de intercambio a rutas canónicas. Ejecutar `python tools/export_exchange.py 0.3.0 /ruta/nueva.zip`. El ZIP exportado contiene exactamente los bytes de los miembros originales, no necesariamente los mismos metadatos ZIP. No incorporar diagnósticos del productor.\n')
    write('history/README.md','# Historial\n\n`releases.json` identifica publicaciones externas verificadas al migrar; no se garantiza su disponibilidad futura. `changes.json` dispone cada ruta anterior; `provenance.json` permite resolver rutas sustituidas. `revisions/` conserva contenidos distintos y referencias a revisiones iguales. No se anidan publicaciones completas. Las fuentes de terceros y los expedientes primarios de evidencia se preservan.\n')
    write('docs/packaging_policy.md','# Política de preservación 0.3.3\n\nConservar estructura activa completa y una ubicación canónica por producto, salvo dependencias justificadas. Verificar población original, SHA-256 y disposición por ruta. Las publicaciones históricas quedan externas con identidad registrada; conservar revisiones distintas y código. Exportar intercambios según contrato, no copiar candidatos permanentemente. Registrar cambios y estado en `.agents/workspace/`, sin duplicar autoridades. Verificar manifiesto, CRC y regresiones antes de publicar. No modificar veredictos por reorganización.\n')
    write('tools/legacy/README.md','# Scripts históricos\n\nLos tres constructores trasladados conservan bytes originales y rutas del entorno previo; no son comandos vigentes. Para reproducirlos, recuperar las entradas y estructura histórica indicadas en `history/changes.json`. No se ejecutan como parte de la migración.\n')
    write('README.md','# TTQA 0.3.3 — reorganización\n\nLeer `.agents/README.md`, `checkpoint.json` y `docs/packaging_policy.md`. Producción, inventario, fuentes, recursos y evidencia siguen accesibles. Intercambio: `python tools/export_exchange.py 0.3.0 /ruta/nueva.zip`. Los ZIP históricos ya no se anidan. Consultar `history/releases.json` y `history/changes.json`. Las traducciones y PC03 no cambian. Los scripts históricos conservan sus dependencias; las regresiones realizadas constan en `evidence/reorganization/regressions.json`.\n')
    for n in ['reorganize.py','complete.py','export_exchange.py']:
        shutil.copyfile(Path(__file__).parent/n,ROOT/'tools'/n)
    entries=[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':digest(p.read_bytes())} for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='__pycache__' and p.suffix!='.pyc' and p!=ROOT/'manifest.json']
    write('manifest.json',{'revision':'0.3.3','algorithm':'SHA-256','files':entries})
    output=BASE/'ttqa-production-0.3.3.zip'
    with ZipFile(output,'x',ZIP_DEFLATED,compresslevel=6) as z:
        for entry in entries:z.write(ROOT/entry['path'],entry['path'])
        z.write(ROOT/'manifest.json','manifest.json')
    with ZipFile(output) as z: assert verify_archive(z)==len(entries)
    print(json.dumps({'archive':str(output),'bytes':output.stat().st_size,'sha256':digest(output.read_bytes()),'files':len(entries)+1,'verification':summary},ensure_ascii=False,indent=2))


if __name__=='__main__':
    finalize()
