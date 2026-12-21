import random, bisect
W,H,FPS,DUR=1080,1920,30,32
STARTS=[0.0,5.1,10.0,17.0,23.0,27.4]
FILES=['l01','l02','l03','l04','l05','l06']
LINES=[
 [("Esta",0.0,0.32),("selfie",0.4,0.72),("la",0.8,0.88),("tomé",1.0,1.173),("en",1.227,1.28),("mi",1.32,1.36),("sala.",1.44,1.84),("Mira",2.24,2.48),("lo",2.56,2.64),("que",2.68,2.72),("le",2.8,2.88),("hace",2.96,3.2),("un",3.36,3.6),("solo",3.68,3.92),("prompt.",4.0,4.72)],
 [("Abre",0.0,0.32),("tu",0.4,0.56),("app",0.68,0.8),("de",0.88,0.96),("IA,",1.04,1.76),("sube",1.84,2.08),("tu",2.16,2.24),("selfie",2.44,2.72),("y",2.88,2.96),("pega",3.12,3.44),("este",3.6,3.84),("texto.",3.92,4.56)],
 [("Le",0.0,0.16),("pides",0.24,0.48),("un",0.56,0.64),("retrato",0.72,1.12),("de",1.16,1.2),("estudio,",1.28,2.08),("fondo",2.16,2.4),("gris,",2.48,3.2),("luz",3.28,3.44),("suave,",3.52,4.16),("y",4.32,4.4),("que",4.48,4.56),("conserve",4.68,5.04),("tu",5.12,5.28),("cara",5.32,5.6),("exacta.",5.68,6.64)],
 [("Lo",0.0,0.16),("envías,",0.28,0.92),("y",1.04,1.12),("esperas",1.32,1.76),("unos",1.88,2.0),("segundos.",2.08,2.96)],
 [("¡Y",0.0,0.16),("listo!",0.24,0.88),("Foto",1.04,1.36),("de",1.4,1.44),("estudio,",1.52,2.16),("sin",2.32,2.48),("pagar",2.56,2.8),("fotógrafo.",2.88,3.76)],
 [("Guarda",0.0,0.36),("el",0.4,0.44),("video",0.48,0.88),("para",0.96,1.12),("tener",1.2,1.44),("el",1.48,1.52),("prompt.",1.6,2.24),("¿Qué",2.48,2.56),("foto",2.72,2.96),("quieres",3.04,3.36),("que",3.4,3.44),("pruebe?",3.52,4.24)],
]
PROMPT="Convierte esta selfie en un retrato profesional de estudio. Fondo gris neutro, luz suave de softbox, camisa oscura. Conserva exactamente mi cara y mis rasgos. Piel natural, sin exceso de retoque."
TS,TE=8.9,13.7
HL=[("retrato profesional de estudio",10.72,12.2),("Fondo gris neutro",12.16,13.3),("luz suave",13.28,14.3),("Conserva exactamente mi cara",14.6,16.7)]
def char_times():
    rnd=random.Random(7); n=len(PROMPT)
    gaps=[rnd.uniform(0.6,1.4)*(0.6 if PROMPT[i]==' ' else 1) for i in range(n)]
    s=sum(gaps); acc=0; out=[]
    for g in gaps:
        out.append(TS+(TE-TS)*acc/s); acc+=g
    return out
CT=char_times()
SEND_T=17.25
