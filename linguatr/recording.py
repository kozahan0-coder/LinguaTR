"""PCM recording utilities independent of Qt."""
import wave
from pathlib import Path

def write_pcm16(path,raw,rate,channels):
    if not isinstance(raw,bytes) or type(rate) is not int or not 8000<=rate<=192000 or channels not in (1,2): raise ValueError('Geçersiz ses biçimi')
    size=2*channels
    if len(raw)<rate*size//4 or len(raw)>rate*size*95:raise ValueError('Kayıt çok kısa veya uzun')
    raw=raw[:len(raw)//size*size]
    with wave.open(str(Path(path)),'wb') as w:
        w.setnchannels(channels);w.setsampwidth(2);w.setframerate(rate);w.writeframes(raw)
    return len(raw)/size/rate


def whisper_wav(source, target):
    """Convert PCM16 stereo/other supported sample rates to 16 kHz mono without extra dependencies."""
    import array,sys
    with wave.open(str(source),'rb') as w:
        rate=w.getframerate();channels=w.getnchannels();frames=w.getnframes()
        if w.getsampwidth()!=2 or channels not in (1,2) or not 8000<=rate<=192000 or not .25<=frames/rate<=95:
            raise ValueError('Kayıt biçimi veya süresi geçersiz.')
        raw=w.readframes(frames)
    samples=array.array('h');samples.frombytes(raw)
    if sys.byteorder!='little':samples.byteswap()
    if channels==2:samples=array.array('h',((samples[i]+samples[i+1])//2 for i in range(0,len(samples),2)))
    # Average source samples for downsampling to reduce aliasing; interpolate when upsampling.
    out=array.array('h')
    for i in range(int(len(samples)*16000/rate)):
        pos=i*rate/16000;lo=int(pos);hi=min(len(samples),max(lo+1,int((i+1)*rate/16000)))
        if rate>16000:out.append(sum(samples[lo:hi])//(hi-lo))
        else:
            nxt=min(lo+1,len(samples)-1);out.append(round(samples[lo]+(samples[nxt]-samples[lo])*(pos-lo)))
    if sys.byteorder!='little':out.byteswap()
    return write_pcm16(target,out.tobytes(),16000,1)
