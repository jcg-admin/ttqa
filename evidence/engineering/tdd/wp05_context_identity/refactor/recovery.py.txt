"""Contratos de contexto documental y recuperación léxica."""

import copy
import json

from src.persistence.integrity import digest, file_digest
from src.persistence.json_io import read_json
from src.persistence.manifest import valid_member
from src.terminology.retrieval import index_rows, read_rows


def signature(value):
    """Identifica valores conservando la serialización histórica."""
    data = json.dumps(value, sort_keys=True, ensure_ascii=False,
                      allow_nan=False).encode()
    return digest(data)


def verify_inputs(root, hashes):
    """Comprueba entradas regulares confinadas a la raíz declarada."""
    for name, expected in hashes.items():
        if not valid_member(name):
            raise ValueError(f'Invalid input path: {name}')
        path = root / name
        if (path.resolve() != root.resolve() / name
                or not path.is_file()):
            raise ValueError(f'Invalid input file: {name}')
        if file_digest(path) != expected:
            raise ValueError(f'Input checksum mismatch: {name}')


def verify_context(package, source_sha256, revision, *,
                   expected_digest=None, unit_id=None, plan_revision=None):
    """Comprueba identidad y revisión sin aceptar el contenido semántico."""
    if (package.get('source_sha256') != source_sha256
            or package.get('pt03_revision') != revision):
        raise ValueError('Context source or revision mismatch')
    for key, expected in (('unit_id', unit_id),
                          ('plan_revision', plan_revision)):
        if expected is not None and package.get(key) != expected:
            raise ValueError(f'Context {key} mismatch')
    content = dict(package)
    recorded = content.pop('context_digest', None)
    if expected_digest is not None and recorded != expected_digest:
        raise ValueError('Context differs from expected digest')
    if recorded != signature(content):
        raise ValueError('Context digest mismatch')


def text_parts(obj):
    """Recupera los campos textuales del perfil histórico."""
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ('text', 'label') and isinstance(value, str):
                yield value
            elif isinstance(value, (dict, list)):
                yield from text_parts(value)
    elif isinstance(obj, list):
        for item in obj:
            yield from text_parts(item)


def rank_context(corpus, limit=3):
    """Ordena candidatos léxicos; no infiere dependencias semánticas."""
    if type(limit) is not int or limit < 1:
        raise ValueError('Invalid retrieval limit')
    if not corpus:
        return {}, 0
    ids = list(corpus)
    # La verificación de identidades no necesita cargar scikit-learn.
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
    texts = [corpus[key] for key in ids]
    analyzer = vectorizer.build_analyzer()
    if not any(analyzer(text) for text in texts):
        return {key: [] for key in ids}, 0
    matrix = vectorizer.fit_transform(texts)
    similarities = cosine_similarity(matrix)
    results = {}
    for j, key in enumerate(ids):
        order = sorted(range(len(ids)), key=lambda i: -similarities[j, i])
        results[key] = [
            {'unit_id': ids[i], 'score': float(similarities[j, i])}
            for i in order if i != j and similarities[j, i] > 0][:limit]
    return results, matrix.shape[1]


def context_excerpt(element: dict) -> dict:
    """Selecciona un pasaje o ancla remota según su clase documental."""
    if "content" in element:
        passages = element["content"]
        passage = passages[min(1, len(passages) - 1)] if passages else None
        return {"physical_page": element["physical_page"],
                "passage": passage}
    if "labels" in element:
        return {"physical_page": element["physical_page"],
                "caption": element["caption"], "labels": element["labels"]}
    return {"physical_page": element["physical_page"],
            "caption": element.get("caption"),
            "coordinate_space": element.get("coordinate_space")}


def build_packages(checkpoint, plan, elements, decisions, terms):
    """Construye el perfil A19 desde registros explícitos de entrada."""
    source_hash = checkpoint["source_sha256"]
    pc02 = decisions
    units = {}
    for unit in index_rows(plan["units"], "id").values():
        unit_id = unit["id"]
        decision = pc02[unit_id]
        if decision["representation_version"] != checkpoint["pt03_revision"]:
            raise ValueError(f"PC02 revision mismatch for {unit_id}")
        selected_terms = [terms[key] for key in unit["terms"]]
        dependency_context = [
            {"target": target, "type": kind, "use": operation,
             "reason": reason,
             "target_pc02": pc02[target]["decision"] if target in pc02
             else "external_to_selected_span",
             "selected_context": context_excerpt(elements[target])
             if target in elements else None}
            for target, kind, operation, reason in unit["dependencies"]
        ]
        package = {
            "unit_id": unit_id, "activity_id": plan["activity_id"],
            "source_sha256": source_hash,
            "pt03_revision": checkpoint["pt03_revision"],
            "plan_revision": plan["revision"],
            "local_content": elements[unit_id],
            "scope": decision["scope"],
            "global_context": checkpoint["global_context"],
            "context_dependencies": dependency_context,
            "terminology": selected_terms,
            "invariants": checkpoint["invariants"],
            "pc02": decision["decision"],
            "pc02_evidence": decision["control_evidence"],
            "pc02_pending": decision["pending_dependency"],
            "evaluation": checkpoint["evaluation"],
            "pc03": "open_pending_gp05",
            "next_step": ("prepare_qualification_input" if decision["decision"]
                          == "satisfied" else
                          "verify_retained_document_relationships"),
        }
        package["context_digest"] = signature(package)
        units[unit_id] = package
    return copy.deepcopy(units)


def recover_packages(root, source, *, checkpoint_sha256,
                     variant_path=None, variant_sha256=None):
    """Recupera el perfil PT16 verificado; una variante no lo sustituye."""
    checkpoint_path = root / 'workspace/pt16_checkpoint.json'
    if file_digest(checkpoint_path) != checkpoint_sha256:
        raise ValueError('Checkpoint checksum mismatch')
    checkpoint = read_json(checkpoint_path)
    paths = checkpoint['inputs']
    term_name = 'basis/terminology_pilot.csv'
    plan_name = 'workspace/unit_plan.json'
    representation_name = checkpoint['pt03_path']
    decision_name = checkpoint['pc02_path']
    required = {term_name, plan_name, representation_name, decision_name}
    if not required <= paths.keys():
        raise ValueError('Required input checksum missing from PT16')
    verify_inputs(root, paths)
    source_hash = file_digest(source)
    if source_hash != checkpoint['source_sha256']:
        raise ValueError('Source checksum mismatch')
    representation = read_json(root / representation_name)
    if (representation['source_sha256'] != source_hash
            or representation['representation_version']
            != checkpoint['pt03_revision']):
        raise ValueError('PT03 identity or revision mismatch')
    terms_path = root / term_name
    if (variant_path is None) != (variant_sha256 is None):
        raise ValueError('Variant requires explicit path and checksum')
    if variant_path is not None:
        if file_digest(variant_path) != variant_sha256:
            raise ValueError('Variant checksum mismatch')
        terms_path = variant_path
    plan = read_json(root / plan_name)
    decisions = read_rows(root / decision_name, 'span_id')
    terms = read_rows(terms_path, 'concept_id')
    elements = index_rows([
        *representation['sections'], representation['regular_table'],
        representation['figure'], *representation['appendix']], 'id')
    units = build_packages(checkpoint, plan, elements, decisions, terms)
    return {'units': units, 'loaded_inputs': list(paths),
            'terminology_sha256': file_digest(terms_path),
            'terminology_mode': ('experimental' if variant_path is not None
                                 else 'checkpoint_verified'),
            'source_verified': True,
            'checkpoint_revision': checkpoint['revision']}
