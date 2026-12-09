"""Cualifica el modelo instalado verificado en un proceso dedicado."""
import ctypes as c
import json
import subprocess
import wave
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly

from tools.research.pocketsphinx_model import resolve_model


def run(root, output, model=None):
    """Consulta pronunciaciones y reconoce audio sintético controlado."""
    base = resolve_model(root, model)
    output.mkdir(parents=True, exist_ok=False)
    p = c.CDLL('libpocketsphinx.so.3')
    s = c.CDLL('libsphinxbase.so.3')
    v, st, i = c.c_void_p, c.c_char_p, c.c_int

    def bind(lib, name, args, result):
        """Declara una interfaz del ABI histórico."""
        f = getattr(lib, name)
        f.argtypes, f.restype = args, result
        return f

    args = bind(p, 'ps_args', [], v)()
    argv = [b'ps', b'-hmm', str(base/'en-us').encode(), b'-dict',
            str(base/'cmudict-en-us.dict').encode(), b'-lm',
            str(base/'en-us.lm.bin').encode(), b'-logfn', b'/dev/null',
            b'-samprate', b'16000']
    arr = (st * len(argv))(*argv)
    config = bind(s, 'cmd_ln_parse_r', [v,v,i,c.POINTER(st),i], v)(
        None,args,len(argv),arr,1)
    assert config
    ps = bind(p, 'ps_init', [v], v)(config)
    assert ps
    lookup = bind(p, 'ps_lookup_word', [v,st], v)
    free = bind(s, 'ckd_free', [v], None)
    start = bind(p,'ps_start_utt',[v],i)
    process = bind(p,'ps_process_raw',
                   [v,c.POINTER(c.c_int16),c.c_size_t,i,i],i)
    end = bind(p,'ps_end_utt',[v],i)
    hyp = bind(p,'ps_get_hyp',[v,c.POINTER(c.c_int32)],st)
    results = {}
    try:
        for word in ('computer','zzzxqvvv','business','analyst',
                     'stakeholder','stakeholder(2)','read','read(2)',
                     'lead','lead(2)','solution','value','context',
                     'México','computadora'):
            ptr = lookup(ps,word.encode())
            try:
                results[word] = c.string_at(ptr).decode() if ptr else None
            finally:
                if ptr:
                    free(ptr)
        audio = []
        for index, (voice, text) in enumerate([
                ('en-us','computer'), ('en-us','business analyst'),
                ('en-us','the solution has value'), ('es-la','computadora'),
                ('en-us','zzzxqvvv'), ('en-us','')]):
            wav = output / f'fixture-{index}.wav'
            if text:
                subprocess.run(['espeak','-v',voice,'-w',str(wav),text],
                               check=True)
            else:
                with wave.open(str(wav),'wb') as f:
                    f.setparams((1,2,22050,0,'NONE','not compressed'))
                    f.writeframes(bytes(44100))
            with wave.open(str(wav),'rb') as f:
                assert f.getnchannels()==1 and f.getsampwidth()==2
                assert f.getframerate()==22050
                raw = np.frombuffer(f.readframes(f.getnframes()),'<i2')
            samples = np.clip(np.rint(resample_poly(raw.astype(float),
                              320,441)), -32768,32767).astype('<i2')
            (output/f'fixture-{index}.pcm').write_bytes(samples.tobytes())
            assert start(ps)==0
            frames = process(ps,samples.ctypes.data_as(
                c.POINTER(c.c_int16)),len(samples),0,1)
            assert frames>=0 and end(ps)==0
            score=c.c_int32()
            result=hyp(ps,c.byref(score))
            audio.append(dict(voice=voice,text=text,source_rate=22050,
                              rate=16000,samples=len(samples),frames=frames,
                              hypothesis=result.decode() if result else None,
                              score=score.value))
    finally:
        bind(p,'ps_free',[v],i)(ps)
    (output/'native_results.json').write_text(json.dumps(
        dict(lookup=results,audio=audio),ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--model', type=Path)
    args = parser.parse_args()
    run(args.root.resolve(), args.output.resolve(), args.model)
