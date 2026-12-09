"""Comprueba los contratos del censo de código sin ejecutar el código censado."""

import io
import json
import shutil
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.inspection import code_inventory as census


def make_zip(entries):
    """Crea una entrada controlada con rutas explícitas."""
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        for name, data in entries:
            archive.writestr(name, data)
    return stream.getvalue()


def make_tar(entries):
    """Crea un TAR comprimido para comprobar archivos anidados."""
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for name, data in entries:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return stream.getvalue()


class InventoryTests(unittest.TestCase):
    """Comprueba inventario, identidad, límites y clasificación."""

    def test_recursive_members_and_languages(self):
        """Incluye fuentes anidadas, cabeceras, scripts y configuración."""
        nested = make_tar([("native.h", b"int f(void);"),
                           ("run", b"#!/bin/sh\necho hello\n")])
        data = make_zip([("code.py", b"def f(): return 1\n"),
                         ("nested.tgz", nested),
                         ("pyproject.toml", b"[project]\n")])
        entries, issues = census.inventory(data, "input.zip")
        self.assertFalse(issues)
        kinds = {entry.path: entry.language for entry in entries}
        self.assertEqual(kinds["code.py"], "python")
        self.assertEqual(kinds["nested.tgz!/native.h"], "c_header")
        self.assertEqual(kinds["nested.tgz!/run"], "shell")
        self.assertEqual(kinds["pyproject.toml"], "toml")

    def test_additional_distribution_sources(self):
        """Incluye fuentes PHP y configuraciones halladas en RLA-ES."""
        data = make_zip([("check.php", b"<?php echo 1;"),
                         ("debian/rules", b"#!/usr/bin/make -f\n"),
                         ("dictionary.conf", b"[Dictionary]\n"),
                         ("dictionaries.xcu", b"<config/>"),
                         ("META-INF/manifest.xml", b"<manifest/>"),
                         ("debian/control", b"Source: resource\n")])
        entries, issues = census.inventory(data, "resources.zip")
        self.assertFalse(issues)
        kinds = {entry.path: entry.language for entry in entries}
        self.assertEqual(kinds["check.php"], "php")
        self.assertEqual(kinds["debian/rules"], "make")
        self.assertEqual(kinds["dictionary.conf"], "configuration")
        self.assertEqual(kinds["dictionaries.xcu"], "xml_configuration")
        self.assertEqual(kinds["META-INF/manifest.xml"], "xml_configuration")
        self.assertEqual(kinds["debian/control"], "package_configuration")

    def test_unsafe_member_and_duplicate_are_reported(self):
        """Rechaza rutas inseguras y miembros ZIP ambiguos."""
        data = make_zip([("../outside.py", b"x=1"),
                         ("same.py", b"x=2"),
                         ("same.py", b"x=3")])
        entries, issues = census.inventory(data, "unsafe.zip")
        self.assertFalse(entries)
        self.assertEqual({item["kind"] for item in issues},
                         {"unsafe_path", "duplicate_member"})

    def test_archive_depth_limit_and_invalid_archive(self):
        """No confunde archivos no inspeccionados con un censo completo."""
        nested = make_zip([("x.py", b"x = 1")])
        data = make_zip([("level.zip", nested), ("bad.zip", b"invalid")])
        entries, issues = census.inventory(data, "root.zip", max_depth=0)
        self.assertEqual(len(entries), 2)
        self.assertEqual({item["kind"] for item in issues}, {"depth_limit"})
        _, deeper = census.inventory(data, "root.zip", max_depth=3)
        self.assertIn("invalid_archive", {item["kind"] for item in deeper})

    def test_exact_duplicates_distinguish_occurrences(self):
        """Agrupa por bytes y conserva los localizadores distintos."""
        data = make_zip([("a.py", b"x=1"), ("b.py", b"x=1"),
                         ("c.py", b"x=2")])
        entries, _ = census.inventory(data, "root.zip")
        groups = census.exact_duplicates(entries)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["paths"], ["a.py", "b.py"])
        self.assertEqual(groups[0]["sha256"], census.digest(b"x=1"))

    def test_origin_classification(self):
        """Distingue TTQA, antecedentes y distribuciones de terceros."""
        self.assertEqual(census.classify_origin("tools/a.py"), "ttqa")
        self.assertEqual(census.classify_origin(
            "sources/gi05-11-0.11.7-evidence.zip!/run.py"), "gi05")
        self.assertEqual(census.classify_origin(
            "resources/rla-es-master.zip!/tools/x.c"), "third_party")
        self.assertEqual(census.classify_origin(
            "sources/p24_evaluation_expediente.zip!/evaluate.py"), "ttqa")

    def test_manifest_rejects_tampering_and_extra_file(self):
        """Comprueba huellas y cobertura antes de analizar fuentes."""
        entry = {"path": "x.py", "bytes": 3,
                 "sha256": census.digest(b"x=1")}
        manifest = json.dumps({"files": [entry]}).encode()
        good = make_zip([("x.py", b"x=1"), ("manifest.json", manifest)])
        self.assertEqual(census.verify_manifest(good), 1)
        bad = make_zip([("x.py", b"x=2"), ("manifest.json", manifest)])
        with self.assertRaises(ValueError):
            census.verify_manifest(bad)
        extra = make_zip([("x.py", b"x=1"), ("other.py", b""),
                          ("manifest.json", manifest)])
        with self.assertRaises(ValueError):
            census.verify_manifest(extra)


class PythonTests(unittest.TestCase):
    """Comprueba contratos de análisis estático, sin importar fuentes."""

    SOURCE = b'''"""Module fixture."""
import os as system
from pathlib import Path
LIMIT = 4
class Parent:
    pass
class Child(Parent):
    size: int = 3
    def __init__(self, value: int = 0):
        self.value = value
    @property
    def name(self) -> str:
        return "BABOK"
    @name.setter
    def name(self, value: str) -> None:
        self.value = value
    def run(self, *, flag: bool = True) -> int:
        def nested():
            return 1
        return self.helper() + nested()
    def helper(self):
        return operation(2)
async def operation(x: int, /, *args, **kwargs) -> int:
    return x
root = Path("/mnt/data/book.pdf")
'''

    def test_classes_methods_properties_and_signatures(self):
        """Distingue métodos, funciones locales y propiedades."""
        report = census.analyze_python(self.SOURCE, "fixture.py")
        self.assertEqual(report["status"], "parsed")
        symbols = report["symbols"]
        self.assertEqual(sum(s["kind"] == "class" for s in symbols), 2)
        by_name = {s["qualified_name"]: s for s in symbols}
        self.assertEqual(by_name["Child.run"]["kind"], "method")
        self.assertEqual(by_name["Child.run.nested"]["kind"], "function")
        self.assertIn("flag: bool=True", by_name["Child.run"]["signature"])
        self.assertTrue(by_name["operation"]["async"])
        self.assertEqual(by_name["operation"]["returns"], "int")
        props = [s for s in symbols if s["qualified_name"] == "Child.name"]
        self.assertEqual(len(props), 2)
        self.assertTrue(all(s["property"] for s in props))
        self.assertIn("Parent", by_name["Child"]["bases"])
        self.assertTrue(any(a["name"] == "self.value" for a in report["attributes"]))
        self.assertTrue(any(a["name"] == "LIMIT" for a in report["constants"]))

    def test_imports_coupling_and_calls(self):
        """Conserva dependencias, localizadores y llamadas candidatas."""
        report = census.analyze_python(self.SOURCE, "fixture.py")
        self.assertTrue(any(i["alias"] == "system" for i in report["imports"]))
        self.assertTrue(any(i["module"] == "pathlib" for i in report["imports"]))
        self.assertTrue(any(c["value"] == "/mnt/data/book.pdf"
                            for c in report["coupling"]))
        self.assertTrue(any(c["kind"] == "project_literal"
                            for c in report["coupling"]))
        self.assertTrue(any(c["target"] == "self.helper" and
                            c["caller"] == "Child.run" for c in report["calls"]))

    def test_syntax_error_preserved(self):
        """Una fuente inválida queda inventariada con diagnóstico."""
        report = census.analyze_python(b"def x(:\n", "bad.py")
        self.assertEqual(report["status"], "parse_error")
        self.assertTrue(report["diagnostic"])

    def test_structural_duplicates_are_candidates(self):
        """Agrupa cuerpos iguales sin declarar equivalencia semántica."""
        first = census.analyze_python(b"def one(x):\n return x+1\n", "a.py")
        second = census.analyze_python(b"def two(x):\n return x+1\n", "b.py")
        groups = census.structural_duplicates([first, second])
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["status"], "candidate_not_equivalence")
        self.assertEqual(len(groups[0]["symbols"]), 2)

    def test_consumer_candidates_are_not_execution_claims(self):
        """Recupera una llamada local y una importación entre módulos."""
        first = census.analyze_python(
            b"def foo(x): return x\ndef go(): return foo(2)\n", "tools/a.py")
        second = census.analyze_python(
            b"from a import foo as transform\ntransform(3)\n", "tools/b.py")
        links = census.consumer_candidates([first, second])
        self.assertTrue(any(x["target"] == "foo" and
                            x["resolution"] == "local_candidate" for x in links))
        self.assertTrue(any(x["target"] == "transform" and
                            x["resolution"] == "import_candidate" for x in links))
        self.assertTrue(all(x["status"] == "static_candidate" for x in links))


@unittest.skipUnless(shutil.which("clang"), "Clang unavailable")
class CTests(unittest.TestCase):
    """Comprueba el alcance del AST nativo con un archivo controlado."""

    def test_c_declarations_not_system_headers(self):
        """Recupera declaraciones propias y excluye cabeceras externas."""
        data = b'''#include <stdio.h>
#define LIMIT 4
struct Item { int value; };
typedef struct Item Item;
enum State { READY };
int declared(int value);
int process(Item x) { return x.value; }
'''
        report = census.analyze_c(data, "fixture.c")
        self.assertEqual(report["status"], "parsed")
        symbols = report["symbols"]
        self.assertTrue(any(s["name"] == "process" and s["definition"]
                            for s in symbols))
        self.assertTrue(any(s["name"] == "declared" and not s["definition"]
                            for s in symbols))
        self.assertTrue(any(s["kind"] == "RecordDecl" and s["name"] == "Item"
                            for s in symbols))
        self.assertTrue(any(s["kind"] == "EnumDecl" and s["name"] == "State"
                            for s in symbols))
        self.assertFalse(any(s["name"] == "printf" for s in symbols))
        self.assertIn("LIMIT", [m["name"] for m in report["macros"]])

    def test_c_invalid_syntax_is_not_success(self):
        """Conserva el diagnóstico de análisis de una fuente inválida."""
        report = census.analyze_c(b"int broken( {\n", "bad.c")
        self.assertNotEqual(report["status"], "parsed")
        self.assertTrue(report["attempts"])
        self.assertNotEqual(report["attempts"][0]["returncode"], 0)


if __name__ == "__main__":
    unittest.main()
