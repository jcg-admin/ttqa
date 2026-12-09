"""Consolida expedientes TTQA sin cambiar su contenido de traducción."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

REVISION = "0.3.2"
SOURCES = (
    ("0.1.0", "ttqa-tool-qualification-0.1.0.zip",
     "478c223dad58cb7aaa22d8f6e44ba01323feb7cdc4409d53a949301d2643ecf5"),
    ("0.2.0", "ttqa-production-0.2.0.zip",
     "b4a88b9bc7be86e22738fe8ec0a560d9c6dc3bc8a125c2411cba46e9cb98af2f"),
    ("0.3.0", "ttqa-production-0.3.0.zip",
     "8dac3eec749f300cfa77758b9be9e2722337ffa00c07d59e070070a493be42d7"),
    ("0.3.1", "ttqa-production-0.3.1.zip",
     "34632f25dbff1efc4cf1672267fbff26e878bc054c2a3688b6c6c9f55a5d0228"),
)
PROVENANCE = "evidence/consolidation_provenance.json"
REPORT = "docs/packaging_policy.md"
SCRIPT = "tools/consolidate_archives.py"


def digest(data):
    """Calcula la huella sobre los bytes originales."""
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    """Serializa registros estructurados de forma determinista."""
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def require(condition, message):
    """Detiene la consolidación al detectar una discrepancia."""
    if not condition:
        raise ValueError(message)


def safe_name(name):
    """Rechaza rutas ambiguas o que escapen del expediente."""
    path = PurePosixPath(name)
    require(not path.is_absolute() and ".." not in path.parts
            and "\\" not in name and path.as_posix() == name,
            f"Ruta no admitida: {name}")
    return name


def verify_manifest(archive):
    """Comprueba CRC, cobertura exacta, tamaños y huellas registradas."""
    require(archive.testzip() is None, "CRC incorrecto")
    names = archive.namelist()
    require(len(names) == len(set(names)), "Rutas duplicadas en ZIP")
    for name in names:
        safe_name(name)
    manifest = json.loads(archive.read("manifest.json"))
    entries = manifest["files"]
    listed = {entry["path"] for entry in entries}
    require(len(listed) == len(entries), "Rutas duplicadas en manifiesto")
    require(set(names) == listed | {"manifest.json"},
            "Cobertura incorrecta del manifiesto")
    for entry in entries:
        data = archive.read(entry["path"])
        require(len(data) == entry["bytes"],
                f"Tamaño incorrecto: {entry['path']}")
        require(digest(data) == entry["sha256"],
                f"SHA-256 incorrecto: {entry['path']}")
    return manifest


def recover_sources(directory):
    """Recupera las cuatro revisiones y comprueba sus relaciones de padre."""
    recovered = []
    previous = None
    for revision, name, expected in SOURCES:
        path = directory / name
        raw = path.read_bytes()
        require(digest(raw) == expected, f"Identidad incorrecta: {name}")
        with ZipFile(path) as archive:
            manifest = verify_manifest(archive)
            require(manifest["revision"] == revision,
                    f"Revisión incorrecta: {name}")
            files = {member: archive.read(member)
                     for member in archive.namelist()}
        if previous:
            parent_path = f"history/{previous['name']}"
            require(parent_path in files, f"Padre omitido: {name}")
            require(digest(files[parent_path]) == previous["sha256"],
                    f"Padre divergente: {name}")
        previous = {"revision": revision, "name": name, "sha256": expected,
                    "raw": raw, "files": files,
                    "manifest_entries": len(manifest["files"])}
        recovered.append(previous)
    return recovered


def combine_paths(recovered):
    """Mantiene la revisión más reciente de cada ruta original."""
    files = {}
    changes = []
    owners = {}
    for source in recovered:
        revision = source["revision"]
        for name, data in sorted(source["files"].items()):
            if name == "manifest.json":
                continue
            if name in files and files[name] != data:
                changes.append({"path": name, "from": owners[name],
                                "to": revision})
            files[name] = data
            owners[name] = revision
    return files, changes


def build_checkpoint(recovered):
    """Recupera campos omitidos sin alterar decisiones de aceptación."""
    previous = json.loads(recovered[-2]["files"]["checkpoint.json"])
    latest = json.loads(recovered[-1]["files"]["checkpoint.json"])
    state = dict(previous)
    state.update(latest)
    state.update({"revision": REVISION, "parent": "0.3.1",
                  "parent_sha256": recovered[-1]["sha256"],
                  "change_scope": "packaging_and_recovery_only",
                  "previous_checkpoint":
                      "history/revisions/0.3.1/checkpoint.json",
                  "previous_pending_0_3_0": previous.get("next", []),
                  "consolidation_provenance": PROVENANCE})
    for key in ("pc03", "accepted_memory_count", "chapter_01", "inventory",
                "orthography", "next"):
        require(state[key] == latest[key], f"Estado alterado: {key}")
    return json_bytes(state)


def build_readme():
    """Documenta el estado vigente y el orden de recuperación."""
    return """# TTQA 0.3.2 — Consolidación de expedientes

Corrección exclusivamente documental y de empaquetado. No ejecuta una nueva
traducción ni modifica los resultados semánticos, ortográficos o estructurales.
No requiere GitHub, Codex ni Work.

## Recuperación

1. Verificar el ZIP con `python tools/consolidate_archives.py verify RUTA_ZIP`.
2. Consultar `checkpoint.json` y `docs/packaging_policy.md`.
3. Consultar `production/`, `inventory/`, `exchange_030/`, `resources/` y
   `workspace/` directamente desde la raíz. No se necesita extraer un ZIP
   histórico para acceder a estas rutas.
4. Consultar `evidence/consolidation_provenance.json` para conocer la revisión
   y huella exacta de cada archivo original.

Se conservan 514 páginas inventariadas, 11,340 bloques físicos, nueve unidades
piloto provisionales, el candidato de diez páginas del capítulo 1 y la
cualificación ortográfica es-MX de 0.3.1. PC03 sigue abierto para las nueve
unidades; la memoria aceptada sigue vacía. Las 78 alertas ortográficas requieren
revisión contextual. El estado semántico no cambia.

Los archivos de intercambio están separados de la evidencia del productor.
Para una evaluación separada, entregar exclusivamente el expediente de
intercambio pertinente, no este paquete acumulativo.

Los expedientes originales se mantienen byte por byte en `history/`. Las
versiones desplazadas de archivos con la misma ruta quedan directamente
accesibles en `history/revisions/`. Los manifiestos y puntos de recuperación
anteriores también se conservan allí. Los scripts históricos se preservan,
pero no se vuelven a ejecutar sobre el estado vigente sin revisar sus rutas,
responsabilidades y salidas. Algunos usan rutas o versiones anteriores.

## Reproducción de esta consolidación

```sh
python tools/consolidate_archives.py build --source-dir history --output ../ttqa-production-0.3.2.zip
python tools/consolidate_archives.py verify ../ttqa-production-0.3.2.zip
```

Ejecutar desde el directorio extraído. Los cuatro ZIP históricos y el código
fuente necesario para esta corrección están incluidos. No se requiere red.
""".encode()


def build_policy():
    """Fija reglas de continuidad y preservación del historial."""
    return """# Política de consolidación y recuperación de expedientes TTQA

Revisión de empaquetado: 0.3.2. No modifica el proceso rector 0.1.0 ni sus
criterios de aceptación. Recupera las cuatro revisiones publicadas desde
0.1.0 hasta 0.3.1 y conserva su población completa de rutas.

## Reglas para nuevas versiones

1. Recuperar y verificar el expediente padre antes de modificarlo.
2. Partir de la estructura completa de trabajo. Mantener las rutas de los
   productos, inventarios, recursos, funciones, pruebas, evidencia, contexto,
   memoria de traducción y contratos que no hayan sido retirados expresamente.
3. Incorporar los nuevos artefactos. Si una ruta cambia de contenido, conservar
   la versión anterior con su procedencia, huella y ubicación de recuperación.
4. No retirar silenciosamente archivos. Una sustitución o baja debe quedar
   justificada, trazada y recuperable.
5. Conservar los originales, la población inicial, las revisiones, los
   descartes, los supervivientes, el código fuente y las dependencias.
6. Regenerar el punto de recuperación y el manifiesto, sin cambiar estados
   metodológicos no respaldados por nueva evidencia.
7. Verificar el ZIP definitivo mediante una nueva lectura: CRC, rutas únicas,
   cobertura exacta del manifiesto y SHA-256 de cada archivo.
8. Comprobar que cada entrada de los expedientes padres sigue recuperable byte
   por byte, ya sea en su ruta vigente o en su revisión histórica explícita.
9. Publicar el expediente solo después de esas verificaciones.

## Distinciones de alcance

La revisión más reciente de una ruta queda en la raíz, pero ello no convierte
una evaluación histórica en vigente para un candidato distinto. `production/`
contiene candidatos, no traducciones aceptadas automáticamente. El fichero
`evidence/activity_status.json` conserva el estado registrado en 0.3.0; la
cualificación de 0.3.1 se encuentra en sus propios registros de evidencia,
`workspace/` y el checkpoint consolidado. Consultar la procedencia de cada
artefacto cuando se recuperen actividades de diferentes iteraciones.

El catálogo y sus 56 fichas mantienen las ampliaciones más recientes. No se
unifican ni modifican contratos de intercambio diferentes. No se vuelven a
correr scripts históricos, ni se demuestra aquí su portabilidad. La regla de
preservación se aplica también al código sustituido, disponible bajo
`history/revisions/`, además de los ZIP originales.

## Evidencia y criterios

- Integridad y procedencia: `evidence/consolidation_provenance.json`.
- Código de recuperación, consolidación y verificación:
  `tools/consolidate_archives.py`.
- Estado metodológico: `checkpoint.json` y puntos de recuperación históricos.
- Manifiesto de la versión: `manifest.json`.

El siguiente avance de producción conserva la versión 0.4.0 prevista. Esta
revisión no declara cerrados PC03, las alertas ortográficas, la cualificación
semántica ni la traducción integral del BABOK.
""".encode()


def provenance_map(recovered, files, changes):
    """Vincula cada versión original con una ruta de bytes idénticos."""
    records = []
    archived_versions = 0
    for source in recovered:
        revision = source["revision"]
        for name, data in sorted(source["files"].items()):
            target = name
            if target not in files or files[target] != data:
                target = f"history/revisions/{revision}/{name}"
                require(target not in files or files[target] == data,
                        f"Colisión histórica: {target}")
                files[target] = data
                archived_versions += 1
            records.append({"source_revision": revision, "source_path": name,
                            "recovery_path": target, "bytes": len(data),
                            "sha256": digest(data)})
    return {"revision": REVISION,
            "source_archives": [{"revision": item["revision"],
                                 "name": item["name"],
                                 "sha256": item["sha256"],
                                 "manifest_entries": item["manifest_entries"],
                                 "recovery_path": f"history/{item['name']}"}
                                for item in recovered],
            "source_file_versions": len(records),
            "source_manifest_entries": sum(item["manifest_entries"]
                                           for item in recovered),
            "supersession_events": changes,
            "direct_historical_versions": archived_versions,
            "files": records}


def write_archive(output, files):
    """Escribe el ZIP en orden estable y conserva los bytes de los insumos."""
    require(not output.exists(), f"No se sobrescribe una salida: {output}")
    entries = [{"path": name, "bytes": len(data), "sha256": digest(data)}
               for name, data in sorted(files.items())]
    files["manifest.json"] = json_bytes({"revision": REVISION,
                                         "algorithm": "SHA-256",
                                         "files": entries})
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w") as archive:
        for name, data in sorted(files.items()):
            info = ZipInfo(safe_name(name))
            info.compress_type = (ZIP_STORED if name.endswith(
                (".zip", ".gz", ".tgz", ".png", ".jpg")) else ZIP_DEFLATED)
            archive.writestr(info, data)


def verify_output(output):
    """Verifica el manifiesto y todas las correspondencias históricas."""
    with ZipFile(output) as archive:
        manifest = verify_manifest(archive)
        require(manifest["revision"] == REVISION, "Revisión de salida inválida")
        provenance = json.loads(archive.read(PROVENANCE))
        require(len(provenance["files"]) == provenance["source_file_versions"],
                "Cobertura de procedencia incorrecta")
        for record in provenance["files"]:
            data = archive.read(record["recovery_path"])
            require(len(data) == record["bytes"] and
                    digest(data) == record["sha256"],
                    f"Versión histórica no recuperable: {record['source_path']}")
        for record in provenance["source_archives"]:
            require(digest(archive.read(record["recovery_path"])) == record["sha256"],
                    f"ZIP histórico alterado: {record['name']}")
        counts = Counter(name.split("/")[0] for name in archive.namelist())
        state = json.loads(archive.read("checkpoint.json"))
        for key in ("pc03", "accepted_memory_count", "chapter_01", "inventory",
                    "orthography", "next"):
            historical = json.loads(archive.read(
                "history/revisions/0.3.1/checkpoint.json"))
            require(state[key] == historical[key], f"Estado alterado: {key}")
        return {"revision": REVISION, "zip_bytes": output.stat().st_size,
                "zip_sha256": digest(output.read_bytes()),
                "zip_entries": len(archive.namelist()),
                "manifest_verified": len(manifest["files"]),
                "source_file_versions_verified": len(provenance["files"]),
                "source_archives_verified": len(provenance["source_archives"]),
                "supersession_events": len(provenance["supersession_events"]),
                "direct_historical_versions": provenance["direct_historical_versions"],
                "root_counts": dict(sorted(counts.items())),
                "crc": "pass", "manifest_coverage": "pass",
                "historical_recovery": "pass", "methodological_state": "unchanged"}


def build(source_dir, output):
    """Recupera, consolida, preserva versiones y verifica la salida."""
    recovered = recover_sources(source_dir)
    files, changes = combine_paths(recovered)
    for source in recovered:
        name = f"history/{source['name']}"
        require(name not in files or files[name] == source["raw"],
                f"ZIP histórico inconsistente: {name}")
        files[name] = source["raw"]
    files["README.md"] = build_readme()
    files["checkpoint.json"] = build_checkpoint(recovered)
    files[REPORT] = build_policy()
    files[SCRIPT] = Path(__file__).read_bytes()
    provenance = provenance_map(recovered, files, changes)
    files[PROVENANCE] = json_bytes(provenance)
    write_archive(output, files)
    return verify_output(output)


def main():
    """Proporciona comandos explícitos de construcción y verificación."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("build")
    create.add_argument("--source-dir", type=Path, required=True)
    create.add_argument("--output", type=Path, required=True)
    check = commands.add_parser("verify")
    check.add_argument("archive", type=Path)
    args = parser.parse_args()
    if args.command == "build":
        result = build(args.source_dir, args.output)
    else:
        result = verify_output(args.archive)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
