#!/usr/bin/env python3
"""Juka animada con sus assets originales: poses sueltas o un clip que mueve la boca con una voz.

  python juka.py poses --salida poses/
  python juka.py clip --audio voz.wav --salida juka.webm              fondo transparente (VP9 alfa)
  python juka.py clip --audio voz.wav --salida juka.mov               fondo transparente (ProRes 4444)
  python juka.py clip --audio voz.wav --salida juka.mp4 --fondo F3EBDE
  python juka.py clip --segundos 4 --salida espera.webm               callada, solo parpadea
Opciones: --mic, --alto 757, --fps 30. Necesita Pillow, numpy y ffmpeg.

La boca y los párpados salen del rig de los episodios. El dibujo no se toca."""
import argparse,math,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter
AQUI=Path(__file__).resolve().parent
INK=(24,22,20)
OJOS=[(332,359,398,404),(461,363,522,414)]; BOCA=(369,442,459,489); CENTRO=(414,468)
POSES={'juka-sonrisa':(0,0),'juka-boca-1':(.18,0),'juka-boca-2':(.38,0),'juka-boca-3':(.62,0),'juka-boca-4':(.95,0),'juka-parpadeo':(0,1),'juka-parpadeo-hablando':(.5,1)}

def _tapa(im,cajas,extra):
    """Cubre ojos o boca con el tono de papel que los rodea."""
    a=np.asarray(im).astype(float); ys,xs=np.mgrid[0:a.shape[0],0:a.shape[1]]; out=im.copy()
    for x0,y0,x1,y1 in cajas:
        cx,cy,rx,ry=(x0+x1)/2,(y0+y1)/2,(x1-x0)/2+14,(y1-y0)/2+14
        e=((xs-cx)/rx)**2+((ys-cy)/ry)**2
        m=(e>1)&(e<((rx+12)/rx)**2)&(a[...,3]>200)&(a[...,:3].sum(2)>480)
        color=tuple(int(v) for v in a[m][:,:3].mean(0))
        s=Image.new('L',im.size,0); ImageDraw.Draw(s).ellipse([x0-extra,y0-extra,x1+extra,y1+extra],fill=255)
        capa=Image.new('RGBA',im.size,color+(255,)); capa.putalpha(s.filter(ImageFilter.GaussianBlur(5))); out.alpha_composite(capa)
    out.putalpha(im.getchannel('A')); return out

class Juka:
    def __init__(self,escala=1.0):
        base=Image.open(AQUI/'juka.png').convert('RGBA'); sin_boca=_tapa(base,[BOCA],20)
        self.s=escala; self.size=tuple(round(v*escala) for v in base.size)
        v=dict(base=base,sin_boca=sin_boca,sin_ojos=_tapa(base,OJOS,17),sin_cara=_tapa(sin_boca,OJOS,17))
        self.v={k:(i if escala==1 else i.resize(self.size,Image.LANCZOS)) for k,i in v.items()}; self._bocas={}
    def boca(self,o,f=0):
        q=int(o*8+.5); k=(q,f%3)
        if k in self._bocas: return self._bocas[k]
        S,s,oo=3,self.s,q/8; w=(70+16*oo)*s*(1-.06*(f%3)*oo); h=(14+46*oo)*s
        t=(int(w*S)+30,int(h*S)+30); caja=[15,15,15+w*S,15+h*S]; r=int(min(w,h)*S*.48)
        im=Image.new('RGBA',t,(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle(caja,r,fill=(46,22,26,255))
        m=Image.new('L',t,0); ImageDraw.Draw(m).rounded_rectangle(caja,r,fill=255)
        det=Image.new('RGBA',t,(0,0,0,0)); dd=ImageDraw.Draw(det)
        if oo>.35: dd.rectangle([15,15,15+w*S,15+h*S*.22],fill=(250,248,244,255))
        dd.ellipse([15+w*S*.2,15+h*S*.58,15+w*S*.8,15+h*S*1.3],fill=(236,112,98,255))
        im.paste(det,(0,0),ImageChops.multiply(det.getchannel('A'),m))
        d.rounded_rectangle(caja,r,outline=INK+(255,),width=max(2,int(6*s*S)))
        self._bocas[k]=im.resize((t[0]//S,t[1]//S),Image.LANCZOS); return self._bocas[k]
    def cuadro(self,abertura=0.,parpadeo=False,f=0):
        """abertura 0 a 1. Con 0 conserva su sonrisa original."""
        habla=abertura>.08; s=self.s
        im=self.v['sin_cara' if habla and parpadeo else 'sin_boca' if habla else 'sin_ojos' if parpadeo else 'base'].copy()
        if parpadeo:
            d=ImageDraw.Draw(im)
            for x0,y0,x1,y1 in OJOS: d.arc([x0*s,(y0+4)*s,x1*s,(y1+20)*s],200,340,fill=INK+(255,),width=max(2,int(8*s)))
        if habla:
            m=self.boca(abertura,f); im.alpha_composite(m,(int(CENTRO[0]*s-m.width/2),int(CENTRO[1]*s-m.height*.42)))
        return im

def parpadea(f): return f%97 in (0,1,2) or f%211 in (0,1)

def microfono(s=1.0):
    S=3; w=int(300*s*S); im=Image.new('RGBA',(w,w),(0,0,0,0)); d=ImageDraw.Draw(im); c,r=w*.30,w*.16
    d.line([c+r*.3,c+r*.3,w*.95,w*.95],fill=(30,30,32,255),width=int(w*.075)); d.line([c+r*.3,c+r*.3,w*.95,w*.95],fill=(70,70,76,255),width=int(w*.035))
    d.ellipse([c-r,c-r,c+r,c+r],fill=(36,36,40,255),outline=INK+(255,),width=int(w*.02))
    for i in range(-4,5):
        for j in range(-4,5):
            x,y=c+i*r*.22,c+j*r*.22
            if (x-c)**2+(y-c)**2<(r*.82)**2: d.ellipse([x-r*.05,y-r*.05,x+r*.05,y+r*.05],fill=(120,120,128,255))
    d.ellipse([c-r*.55,c-r*.75,c-r*.1,c-r*.35],fill=(160,160,170,140)); return im.resize((w//S,w//S),Image.LANCZOS)

def envolvente(audio,fps):
    """Volumen de la voz por cuadro, de 0 a 1."""
    pcm=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(audio),'-ac','1','-ar','16000','-f','s16le','-'],check=True,stdout=subprocess.PIPE).stdout,np.int16).astype(float)
    n=max(1,math.ceil(len(pcm)/16000*fps)); p=16000/fps
    e=np.array([np.sqrt(np.mean(pcm[int(i*p):max(int(i*p)+1,int((i+1)*p))]**2)) if int(i*p)<len(pcm) else 0 for i in range(n)])
    tope=np.percentile(e,95) or 1; e=np.clip(e/tope,0,1)**.8; e[e<.10]=0
    return np.maximum(e,np.r_[0,e[:-1]]*.45)

def clip(a):
    e=envolvente(a.audio,a.fps) if a.audio else np.zeros(round(a.segundos*a.fps))
    J=Juka(a.alto/757); s=J.s; aire=round(18*s); W=(J.size[0]+2*aire+1)//2*2; H=(J.size[1]+2*aire+1)//2*2
    mic=microfono(s*1.05) if a.mic else None; ext=Path(a.salida).suffix.lower()
    fondo=None if not a.fondo else tuple(int(a.fondo.lstrip('#')[i:i+2],16) for i in (0,2,4))
    if ext=='.mp4' and not fondo: sys.exit('El .mp4 no guarda transparencia: usa .webm o .mov, o pon --fondo F3EBDE')
    cod={'.mp4':['-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart'],'.webm':['-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','24','-b:v','0','-auto-alt-ref','0','-row-mt','1','-cpu-used','4'],'.mov':['-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le']}.get(ext)
    if not cod: sys.exit('Salida: .webm, .mov o .mp4')
    au=['-i',str(a.audio)] if a.audio else []
    ac=(['-map','0:v','-map','1:a']+{'.webm':['-c:a','libopus'],'.mov':['-c:a','pcm_s16le'],'.mp4':['-c:a','aac','-b:a','192k']}[ext]) if a.audio else []
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(a.fps),'-i','-']+au+ac+cod+[str(a.salida)],stdin=subprocess.PIPE)
    for f,o in enumerate(e):
        im=Image.new('RGBA',(W,H),(fondo+(255,)) if fondo else (0,0,0,0)); y=aire+round(math.sin(f/a.fps*2.4)*7*s-o*5*s)
        im.alpha_composite(J.cuadro(float(o),parpadea(f+40),f),(aire,y))
        if mic: im.alpha_composite(mic,(min(W-mic.width,round(aire+J.size[0]*.62-mic.width*.3)),min(H-mic.height,round(y+J.size[1]*.80-mic.height*.3))))
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg falló')
    print(f'{a.salida}: {W}x{H}, {len(e)/a.fps:.2f} s')

def main():
    q=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); sub=q.add_subparsers(dest='que',required=True)
    p=sub.add_parser('poses'); p.add_argument('--salida',default='poses')
    c=sub.add_parser('clip'); g=c.add_mutually_exclusive_group(required=True); g.add_argument('--audio'); g.add_argument('--segundos',type=float)
    c.add_argument('--salida',required=True); c.add_argument('--fondo'); c.add_argument('--alto',type=int,default=757); c.add_argument('--fps',type=int,default=30); c.add_argument('--mic',action='store_true')
    a=q.parse_args()
    if a.que=='clip': return clip(a)
    d=Path(a.salida); d.mkdir(parents=True,exist_ok=True); J=Juka()
    for n,(o,b) in POSES.items(): J.cuadro(o,bool(b)).save(d/f'{n}.png')
    J.v['sin_boca'].save(d/'juka-sin-boca.png'); J.v['sin_cara'].save(d/'juka-sin-cara.png'); microfono().save(d/'microfono.png'); print(f'{len(POSES)+3} imágenes en {d}')
if __name__=='__main__': main()
