# Índice de utilidades

Revisión 0.11.4. Una ficha por recurso. Estado histórico, funcional o localizado según evidencia previa; no implica nueva prueba.

- [native/libespeak](native/libespeak.md) — functional
- [native/libhunspell](native/libhunspell.md) — functional
- [native/libicuuc](native/libicuuc.md) — functional
- [native/libicui18n](native/libicui18n.md) — functional
- [native/libicudata](native/libicudata.md) — located
- [python/ctypes](python/ctypes.md) — functional
- [python/subprocess](python/subprocess.md) — functional
- [python/unicodedata](python/unicodedata.md) — historical
- [python/importlib-metadata](python/importlib-metadata.md) — historical
- [python/hashlib](python/hashlib.md) — functional
- [python/rapidfuzz](python/rapidfuzz.md) — functional
- [python/textblob](python/textblob.md) — functional
- [python/numpy](python/numpy.md) — historical
- [python/scipy](python/scipy.md) — historical
- [python/scikit-learn](python/scikit-learn.md) — historical
- [python/pyphen](python/pyphen.md) — historical
- [python/cmudict](python/cmudict.md) — historical
- [python/faker](python/faker.md) — historical
- [commands/espeak](commands/espeak.md) — historical
- [commands/uconv](commands/uconv.md) — functional
- [commands/ldconfig](commands/ldconfig.md) — functional
- [commands/dpkg-query](commands/dpkg-query.md) — functional
- [commands/pkg-config](commands/pkg-config.md) — functional
- [commands/sha256sum](commands/sha256sum.md) — functional
- [commands/pip](commands/pip.md) — historical
- [commands/venv](commands/venv.md) — historical
- [commands/uv](commands/uv.md) — historical
- [linguistic-resources/hunspell-en-us](linguistic-resources/hunspell-en-us.md) — historical
- [linguistic-resources/pocketsphinx](linguistic-resources/pocketsphinx.md) — historical
- [linguistic-resources/textblob-en-spelling](linguistic-resources/textblob-en-spelling.md) — historical
- [linguistic-resources/textblob-en-lexicon](linguistic-resources/textblob-en-lexicon.md) — located
- [linguistic-resources/espeak-data](linguistic-resources/espeak-data.md) — historical
- [linguistic-resources/pyphen-dictionaries](linguistic-resources/pyphen-dictionaries.md) — historical
- [linguistic-resources/cmudict-data](linguistic-resources/cmudict-data.md) — historical
- [linguistic-resources/faker-providers](linguistic-resources/faker-providers.md) — historical

## Mantenimiento

Actualizar solo la ficha afectada, registrar versión, evidencia, contrato, restricciones y cambios. Conservar las fichas no modificadas y el índice en cada ZIP sucesor. Separar pruebas nuevas de evidencia heredada.

## Ampliación 0.11.6

- [GCC](commands/gcc.md)
- [wave](python/wave.md)

37 fichas independientes; consultar catalog.json para evidencia actualizada.

## Ampliación 0.11.7

- [libpocketsphinx](native/libpocketsphinx.md)
- [libsphinxbase](native/libsphinxbase.md)

39 fichas independientes.


## TTQA 0.1.0

39 fichas recuperadas y 17 fichas adicionales. Los estados históricos no se sustituyen por supuestas cualificaciones actuales.

| ID | Estado TTQA | Evidencia |
|---|---|---|
| [native/libespeak](native/libespeak.md) | located_not_retested | evidence/environment.json |
| [native/libhunspell](native/libhunspell.md) | qualified_limited | evidence/hunspell.json |
| [native/libicuuc](native/libicuuc.md) | functional | evidence/icu.log |
| [native/libicui18n](native/libicui18n.md) | functional | evidence/icu.log |
| [native/libicudata](native/libicudata.md) | located | evidence/environment.json |
| [python/ctypes](python/ctypes.md) | functional | evidence/hunspell.json |
| [python/subprocess](python/subprocess.md) | located_not_retested | evidence/environment.json |
| [python/unicodedata](python/unicodedata.md) | qualified_limited | evidence/unicode.json |
| [python/importlib-metadata](python/importlib-metadata.md) | functional | evidence/environment.json |
| [python/hashlib](python/hashlib.md) | qualified_limited | evidence/source_integrity.json |
| [python/rapidfuzz](python/rapidfuzz.md) | qualified_limited | evidence/terminology_retrieval.json |
| [python/textblob](python/textblob.md) | located_not_retested | evidence/environment.json |
| [python/numpy](python/numpy.md) | functional_transitive | evidence/context_retrieval.json |
| [python/scipy](python/scipy.md) | functional_transitive | evidence/context_retrieval.json |
| [python/scikit-learn](python/scikit-learn.md) | qualified_limited | evidence/context_retrieval.json |
| [python/pyphen](python/pyphen.md) | functional | evidence/composition.json |
| [python/cmudict](python/cmudict.md) | located_not_retested | evidence/environment.json |
| [python/faker](python/faker.md) | located_not_retested | evidence/environment.json |
| [commands/espeak](commands/espeak.md) | located_not_retested | evidence/environment.json |
| [commands/uconv](commands/uconv.md) | located_not_retested | evidence/environment.json |
| [commands/ldconfig](commands/ldconfig.md) | located_not_retested | evidence/environment.json |
| [commands/dpkg-query](commands/dpkg-query.md) | located_not_retested | evidence/environment.json |
| [commands/pkg-config](commands/pkg-config.md) | functional | evidence/icu.log |
| [commands/sha256sum](commands/sha256sum.md) | functional | evidence/pdf_census.json |
| [commands/pip](commands/pip.md) | located_not_retested | evidence/environment.json |
| [commands/venv](commands/venv.md) | historical_not_retested | evidence/environment.json |
| [commands/uv](commands/uv.md) | located_not_retested | evidence/environment.json |
| [linguistic-resources/hunspell-en-us](linguistic-resources/hunspell-en-us.md) | qualified_limited | evidence/hunspell.json |
| [linguistic-resources/pocketsphinx](linguistic-resources/pocketsphinx.md) | historical_not_retested | evidence/environment.json |
| [linguistic-resources/textblob-en-spelling](linguistic-resources/textblob-en-spelling.md) | historical_not_retested | evidence/environment.json |
| [linguistic-resources/textblob-en-lexicon](linguistic-resources/textblob-en-lexicon.md) | historical_not_retested | evidence/environment.json |
| [linguistic-resources/espeak-data](linguistic-resources/espeak-data.md) | historical_not_retested | evidence/environment.json |
| [linguistic-resources/pyphen-dictionaries](linguistic-resources/pyphen-dictionaries.md) | functional | evidence/composition.json |
| [linguistic-resources/cmudict-data](linguistic-resources/cmudict-data.md) | historical_not_retested | evidence/environment.json |
| [linguistic-resources/faker-providers](linguistic-resources/faker-providers.md) | historical_not_retested | evidence/environment.json |
| [commands/gcc](commands/gcc.md) | functional | evidence/icu.log |
| [python/wave](python/wave.md) | located_not_retested | evidence/environment.json |
| [native/libpocketsphinx](native/libpocketsphinx.md) | located_not_retested | evidence/environment.json |
| [native/libsphinxbase](native/libsphinxbase.md) | located_not_retested | evidence/environment.json |
| [python/pymupdf](python/pymupdf.md) | qualified_limited | evidence/destination_replay/pilot_results.json |
| [python/pdfplumber](python/pdfplumber.md) | functional | evidence/pdf_census.json |
| [python/pypdf](python/pypdf.md) | functional | evidence/pdf_census.json |
| [python/reportlab](python/reportlab.md) | functional | evidence/composition.json |
| [python/pillow](python/pillow.md) | functional | evidence/composition.json |
| [python/fonttools](python/fonttools.md) | located | evidence/environment.json |
| [python/jsonschema](python/jsonschema.md) | qualified_limited | evidence/exchange_replay/test_results.json |
| [python/lxml](python/lxml.md) | located | evidence/environment.json |
| [python/spacy](python/spacy.md) | located | evidence/environment.json |
| [python/language-tool-python](python/language-tool-python.md) | unavailable | evidence/environment.json |
| [python/pytest](python/pytest.md) | located | evidence/environment.json |
| [python/pypdfium2](python/pypdfium2.md) | located | evidence/environment.json |
| [python/sqlite3](python/sqlite3.md) | functional | evidence/sqlite_control.json |
| [linguistic-resources/hunspell-es-mx](linguistic-resources/hunspell-es-mx.md) | qualified_limited | evidence/qualification.json |
| [commands/pdftoppm](commands/pdftoppm.md) | located | evidence/environment.json |
| [commands/pdftotext](commands/pdftotext.md) | located | evidence/environment.json |
| [commands/fc-list](commands/fc-list.md) | located | evidence/environment.json |


## TTQA WP02 — censo estructural

| Recurso | Estado | Evidencia |
|---|---|---|
| [python/ast](python/ast.md) | qualified_limited | `evidence/engineering/code_inventory/python_analysis.json` |
| [python/tokenize](python/tokenize.md) | qualified_limited | `evidence/engineering/code_inventory/python_analysis.json` |
| [python/zipfile](python/zipfile.md) | qualified_limited | `evidence/engineering/code_inventory/expanded_inventory.json` |
| [python/tarfile](python/tarfile.md) | qualified_limited | `evidence/engineering/code_inventory/expanded_inventory.json` |
| [python/tomllib](python/tomllib.md) | qualified_limited | `evidence/engineering/code_inventory/configuration.json` |
| [python/unittest](python/unittest.md) | qualified_limited | `evidence/engineering/tdd/refactor_regression.log` |
| [commands/clang](commands/clang.md) | qualified_limited | `evidence/engineering/code_inventory/native_analysis.json` |
| [python/pathlib](python/pathlib.md) | functional_transitive | `evidence/engineering/code_inventory/original_inventory.json` |
| [python/json](python/json.md) | functional_transitive | `evidence/engineering/code_inventory/summary.json` |
| [python/io](python/io.md) | functional_transitive | `evidence/engineering/code_inventory/expanded_inventory.json` |
| [python/re](python/re.md) | functional_transitive | `evidence/engineering/code_inventory/coupling.json` |
| [python/collections](python/collections.md) | functional_transitive | `evidence/engineering/code_inventory/duplicates.json` |
| [python/dataclasses](python/dataclasses.md) | functional_transitive | `evidence/engineering/code_inventory/files.json` |
| [python/stat](python/stat.md) | functional_transitive | `evidence/engineering/code_inventory/archive_issues.json` |
| [python/shutil](python/shutil.md) | functional_transitive | `evidence/engineering/code_inventory/environment.json` |
| [python/tempfile](python/tempfile.md) | functional_transitive | `evidence/engineering/code_inventory/native_analysis.json` |
| [python/sys](python/sys.md) | functional_transitive | `evidence/engineering/code_inventory/dependencies.json` |
| [python/argparse](python/argparse.md) | functional_transitive | `evidence/engineering/tdd/inventory_runner/real_run.log` |
| [python/platform](python/platform.md) | functional_transitive | `evidence/engineering/code_inventory/environment.json` |
| [python/os](python/os.md) | functional_transitive | `evidence/engineering/tdd/wp02_publication/green.log` |

WP04: consultar `catalog.json`, campo `wp04`, para estado observado y evidencia. Los campos anteriores conservan su alcance histórico.
