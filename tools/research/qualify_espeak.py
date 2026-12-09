"""Reproduce controles de eSpeak en un proceso dedicado."""

import argparse
import ctypes as c
import hashlib
import json
import subprocess
import struct
import wave
from array import array
from pathlib import Path

from tools.research.espeak_phonetics import collect_phonemes

DATA = Path('/usr/lib/x86_64-linux-gnu/espeak-data')
LIB = DATA.parent / 'libespeak.so.1.1.48'
EVIDENCE = Path('evidence/engineering/wp06_05')
PREVIOUS = Path('evidence/engineering/wp06_01/inventory')
WORDS = ('México', 'computadora', 'niño', 'canción', 'casa', 'caza',
         'halla', 'haya', 'papa', 'papá', 'Business Analyst',
         'stakeholder', 'solution', 'lead', 'read', '123', '😀',
         'zzqzxq', '', 'México, computadora. Otra frase.')


def sha(path):
    """Calcula identidad de los bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(argv):
    """Registra el resultado efectivo de un comando acotado."""
    result = subprocess.run(argv, capture_output=True, timeout=30)
    return {'argv': argv, 'exit_code': result.returncode,
            'stdout': result.stdout.decode('utf-8', errors='replace'),
            'stderr': result.stderr.decode('utf-8', errors='replace')}


def write(path, value):
    """Persiste resultados JSON sin sobrescribir."""
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def classify(name):
    """Clasifica por ubicación y finalidad del recurso."""
    if name.endswith('_dict'):
        return 'compiled_dictionary'
    if name.startswith('voices/!v/'):
        return 'voice_variant'
    if name.startswith('voices/mb/'):
        return 'mbrola_voice'
    if name.startswith('voices/'):
        return 'voice'
    if name.startswith('mbrola_ph/'):
        return 'mbrola_phoneme_mapping'
    return 'phoneme_or_intonation_data'


def inventory(root, out):
    """Verifica recursos, binario y procedencia del paquete."""
    old = json.loads((root / PREVIOUS / 'linguistic_resources.json')
                     .read_text())['espeak_data']
    expected = {row['path']: row['sha256'] for row in old}
    rows = []
    for p in sorted(DATA.rglob('*')):
        if not p.is_file():
            continue
        name = p.relative_to(DATA).as_posix()
        row = {'path': name, 'sha256': sha(p), 'bytes': p.stat().st_size,
               'category': classify(name),
               'historical_match': expected.get(str(p)) == sha(p)}
        if name.startswith('voices/'):
            row['directives'] = p.read_text(errors='replace').splitlines()
        rows.append(row)
    assert len(rows) == len(expected) == 275
    assert all(r['historical_match'] for r in rows)
    old_lib = json.loads((root / PREVIOUS / 'native_inventory.json')
                         .read_text())['libespeak']['identity']
    assert sha(LIB) == old_lib['sha256']
    write(out / 'inventory.json', rows)
    dictionaries = []
    for p in sorted(DATA.glob('*_dict')):
        buckets, offset = struct.unpack('<II', p.read_bytes()[:8])
        dictionaries.append({'name': p.name, 'hash_buckets': buckets,
                             'rule_offset': offset,
                             'bytes': p.stat().st_size,
                             'header_consistent': buckets == 1024 and
                             8 <= offset < p.stat().st_size})
    write(out / 'dictionary_headers.json', dictionaries)
    write(out / 'rule_traces.json', [command(
        ['espeak', '-q', '-X', '-v', voice, word])
        for voice, word in [('es', 'caza'), ('es-la', 'caza'),
                            ('es-la', 'México'), ('es-la', 'computadora'),
                            ('en-us', 'computer'), ('es-mx', 'México'),
                            ('zz-invalid', 'México')]])
    write(out / 'native.json', {
        'sha256': sha(LIB), 'bytes': LIB.stat().st_size,
        'source_package': command(['dpkg-query', '-W',
                                  '-f=${source:Package} ${source:Version}',
                                  'libespeak1']),
        'version': command(['espeak', '--version']),
        'symbols': command(['nm', '-D', '--defined-only', str(LIB)]),
        'elf': command(['readelf', '-h', str(LIB)]),
        'dependencies': command(['readelf', '-d', str(LIB)]),
        'voices_cli': command(['espeak', '--voices=es']),
        'mbrola_package': command(['dpkg-query', '-W', 'mbrola']),
        'header_installed': any(Path('/usr/include').rglob('speak_lib.h'))})


def bind(lib, name, args, result):
    """Declara una firma del contrato C recuperado."""
    fn = getattr(lib, name)
    fn.argtypes = args
    fn.restype = result
    return fn


def native_controls(out):
    """Ejercita inicialización, selección, fonética y síntesis."""
    lib = c.CDLL('libespeak.so.1')
    i, s, v = c.c_int, c.c_char_p, c.c_void_p
    initialize = bind(lib, 'espeak_Initialize', [i, i, s, i], i)
    terminate = bind(lib, 'espeak_Terminate', [], i)
    voice = bind(lib, 'espeak_SetVoiceByName', [s], i)
    phon = bind(lib, 'espeak_TextToPhonemes', [c.POINTER(v), i, i], s)
    voices = bind(lib, 'espeak_ListVoices', [v], c.POINTER(v))
    rate = initialize(2, 0, None, 0)
    assert rate > 0
    records = []
    samples = array('h')
    callback_type = c.CFUNCTYPE(i, c.POINTER(c.c_short), i, v)

    @callback_type
    def callback(buf, count, events):
        """Copia las muestras mientras el motor conserva el búfer."""
        if buf and count > 0:
            samples.extend(buf[:count])
        return 0

    try:
        listed = voices(None)
        assert listed
        count = 0
        while count < 1000 and listed[count]:
            count += 1
        assert count < 1000
        for name in ('es', 'es-la', 'es-mx', 'en-us', 'zz-invalid'):
            status = voice(name.encode())
            result = {'requested': name, 'status': status, 'words': []}
            if status == 0:
                for text in WORDS:
                    result['words'].append({
                        'text': text,
                        'ascii': collect_phonemes(text, phon, 0),
                        'ipa': collect_phonemes(text, phon, 2)})
            records.append(result)
        # Conserva el contrato histórico de síntesis por callback.
        assert voice(b'es-la') == 0
        bind(lib, 'espeak_SetSynthCallback', [callback_type], None)(
            callback)
        synth = bind(lib, 'espeak_Synth', [v, c.c_size_t, c.c_uint, i,
                     c.c_uint, c.c_uint, c.POINTER(c.c_uint), v], i)
        text = c.create_string_buffer(b'computadora')
        uid = c.c_uint()
        assert synth(c.cast(text, v), c.sizeof(text), 0, 1, 0, 1,
                     c.byref(uid), None) == 0
        assert bind(lib, 'espeak_Synchronize', [], i)() == 0
        assert samples and any(samples)
        with wave.open(str(out / 'native-espeak.wav'), 'wb') as audio:
            audio.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
            audio.writeframes(samples.tobytes())
    finally:
        status = terminate()
        assert status == 0
    write(out / 'phonetics.json', {'sample_rate': rate, 'voices': count,
                                  'records': records,
                                  'terminate_status': status})
    write(out / 'native_audio.json', {'sample_rate': rate,
          'samples': len(samples), 'nonzero': sum(x != 0 for x in samples)})


def historical_audio(root, out):
    """Reproduce los controles WAV y contrasta poblaciones históricas."""
    hist = root / EVIDENCE / 'historical'
    original = json.loads((hist / 'iteration-0.11.6/controls.json')
                          .read_text())['controls']
    records = []
    for lang, text in [('es-la', 'computadora'), ('en-us', 'computer')]:
        name = f'control-{lang}.wav'
        p = out / name
        result = command(['espeak', '-v', lang, '-w', str(p), text])
        assert result['exit_code'] == 0
        with wave.open(str(p)) as audio:
            metrics = {'channels': audio.getnchannels(),
                       'rate': audio.getframerate(),
                       'frames': audio.getnframes(),
                       'sample_width': audio.getsampwidth()}
        records.append({'voice': lang, 'metrics': metrics,
                        'historical_metrics_match':
                        metrics == original[f'audio_{lang}'],
                        'historical_bytes_match': sha(p) == sha(
                            hist / 'iteration-0.11.6' / name)})
    native = json.loads((out / 'native_audio.json').read_text())
    historical = json.loads((hist / 'iteration-0.11.7/espeak.json')
                            .read_text())
    phonetics = json.loads((out / 'phonetics.json').read_text())
    expected = json.loads((hist / 'native_functional_controls.json')
                          .read_text())['espeak']
    esla = next(r for r in phonetics['records']
                if r['requested'] == 'es-la')
    ipa = next(r['ipa'] for r in esla['words']
               if r['text'] == 'computadora')
    write(out / 'historical_comparison.json', {
        'audio_cli': records, 'native_audio_metrics_match':
        native == historical, 'native_wav_match': sha(
            out / 'native-espeak.wav') == sha(
            hist / 'iteration-0.11.7/native-espeak.wav'),
        'ipa_match': ipa == [expected['ipa']],
        'voice_count_match': phonetics['voices'] == expected['voices']})


def main():
    """Ejecuta los controles en un directorio nuevo."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    inventory(args.root, args.output)
    native_controls(args.output)
    historical_audio(args.root, args.output)


if __name__ == '__main__':
    main()
