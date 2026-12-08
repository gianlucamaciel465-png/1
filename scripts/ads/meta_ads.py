# Videos para Meta Ads de Roccé, 08/12/2026. Uso: PIEZA=AD1 python3 scripts/ads/meta_ads.py SALIDA_9x16.mp4
#   AD1 «¿Estampado o bordado?»  quiz + macros táctiles; giro: las dos (frente estampado, espalda bordada en tela de jean).
#   AD2 «3 cosas que no ves en la foto»  notas adhesivas; la 3 (la placa) se guarda para el final.
#   AD3 «¿Cuánto pagarías?»  revelación de precio al final, después de las pruebas (305 g, algodón, bordado, placa).
#   AD4 «¿Blanca o negra?»  fit check alternado (plan de MA v02, ventanas medidas por Roma) con cierre de precio.
#   AD5 «Los primeros 100»  qué tiene un Founder: placa, grupo de WhatsApp con Gianluca, el 001 diseña una prenda.
# Mecánica fija (apuesta abierta desde el cuadro 0, pruebas a favor y en contra, resolución lo más tarde posible).
# Datos de producto y precio: ficha vigente de rocce.shop (08/12/2026). Sin créditos ni descargos dentro del video.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from comun_ads import *

PIEZA = os.environ.get("PIEZA", "AD1")
salida = sys.argv[1]
T = []


def txt(a, b, capa, y=0, x=None, pop=1.0, entra=3, sale=True):
    d = dict(c0=cs(a), c1=cs(b), capa=capa, y=y, pop=pop, entra=entra, sale=sale)
    if x is not None: d["x"] = x
    T.append(d)


YB = 360            # barras de pregunta: debajo del 14 % superior (269 px) que tapa la interfaz de Reels
EXTRA = {}          # efectos puntuales: lista de (t, callable(x, t))

if PIEZA == "AD1":
    PLAN = [
        (0.0, "a1", "3453", 0.0, {}),                                   # macro negra, la mano sobre el estampado
        (1.5, "a2", "5327", 2.0, {"lila": True}),                       # macro espalda blanca: ROCCÉ en relieve
        (3.0, "a3", "3375", 0.9, {}),                                   # frente blanca en la mano
        (4.5, "a4", "3453", 2.6, {}),                                   # macro negra sin dedo (2,5–3,2)
        (5.5, "a5", "4530", 1.0, {}),                                   # espalda blanca en la rambla
        (6.5, "a6", "5325", 12.6, {"lila": True}),                      # macro de las letras: la tela de jean
        (8.0, "a7", "7824", 4.1, {}),                                   # espalda negra, de cerca
        (9.0, "a8", "8004", 2.4, {}),                                   # espalda blanca en el tronco
        (10.0, "fin", "7896", 2.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.40, "osc": True}),
    ]
    DUR = 13.5
    txt(0.0, 3.0, barra("¿Estampado o bordado?", "👀"), y=YB, x=0, sale=False)
    txt(3.0, 5.5, barra("Adelante: estampado."), y=YB, x=0, sale=False)
    txt(5.5, 6.5, barra("¿Y atrás?", "👀"), y=YB, x=0, sale=False)
    txt(6.5, 9.0, barra("ROCCÉ bordado en tela de jean."), y=YB, x=0, sale=False)
    txt(9.0, 10.3, barra("Las dos. En la misma remera."), y=YB, x=0)
    placa_precio(T, txt, 10.3, DUR)
    GOLPES, FINAL, PRECIO_T = [6.5, 9.0], 10.3, 11.15

elif PIEZA == "AD2":
    PLAN = [
        (0.0, "b1", "8002", 0.0, {}),                                   # la blanca colgada, cielo limpio arriba
        (1.5, "b2", "4530", 0.4, {}),                                   # en la mano, se ve la caída de la tela
        (3.0, "b3", "3375", 0.9, {}),                                   # la tela en la mano
        (4.5, "b4", "7857", 2.6, {}),                                   # espalda frente al mar (gráfica entera 2,5–4,0)
        (6.0, "b5", "7887", 0.0, {}),                                   # negra puesta en las piedras (0,0–1,7)
        (7.5, "b6", "5359", 7.5, {}),                                   # la mano con la placa (foco en 8,9)
        (9.0, "b7", "5361", 1.2, {}),                                   # la placa junto a la remera
        (10.5, "fin", "7896", 2.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.40, "osc": True}),
    ]
    DUR = 14.0
    txt(0.0, 1.5, barra("3 cosas que no ves en la foto", "👇"), y=YB, x=0, sale=False)
# v01b: las notas van arriba (y ≈ 270) para no tapar ROCCÉ (en 3375 el pecho está en y ≈ 740 y en 7857 la espalda en
    # y ≈ 660); «Esperá la 3» baja a y 1130 (zona segura de Reels y dentro del 4:5), sobre la parte lisa de la remera.
    txt(3.0, 7.5, barra("Esperá la 3", "👀", size=52), y=1090, x=0, sale=False)   # desde 3,0: en 4530 tapaba la cursiva
    txt(1.6, 4.5, postit(["305 g.", "100 % algodón."], num="1.", size=58), y=300, x=0, pop=1.15)
    txt(4.6, 7.5, postit(["Corte V: hace ver", "la espalda más ancha", "y marca la cintura."], num="2.", ang=2.5, size=50), y=300, x=0, pop=1.15)
    txt(7.6, 10.5, postit(["Viene con esta", "placa Founders."], num="3.", ang=-2.0, size=58), y=300, x=0, pop=1.15)
    placa_precio(T, txt, 10.6, DUR)
    GOLPES, FINAL, PRECIO_T = [1.6, 4.6, 7.6], 10.6, 11.45

elif PIEZA == "AD3":
    PLAN = [
        (0.0, "c1", "5333", 0.2, {"lila": True}),                       # la blanca en el deck y aparece la negra
        (2.0, "c2", "4530", 0.6, {}),                                   # caída de la tela en la mano
        (3.2, "c3", "3375", 1.0, {}),
        (4.4, "c4", "5325", 12.6, {"lila": True}),                      # letras: tela de jean
        (5.6, "c5", "7824", 4.1, {}),                                   # espalda negra
        (6.8, "c6", "5361", 1.3, {}),                                   # placa junto a la remera
        (8.0, "c7", "7857", 2.6, {}),                                   # espalda frente al mar
        (9.2, "fin", "7896", 2.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.40, "osc": True}),
    ]
    DUR = 13.0
    txt(0.0, 9.2, barra("¿Cuánto pagarías por esta remera?", "🤔"), y=YB, x=0, sale=False)
    for (a, b, t) in [(2.1, 3.2, "305 g"), (3.3, 4.4, "100 % ALGODÓN"), (4.5, 5.6, "BORDADO EN TELA DE JEAN"),
                      (5.7, 6.8, "BLANCA Y NEGRA"), (6.9, 8.0, "PLACA FOUNDERS INCLUIDA"), (8.1, 9.2, "ENVÍO GRATIS")]:
        txt(a, b, pastilla(t, 46), y=520, x=0, pop=1.2, entra=2)
    placa_precio(T, txt, 9.3, DUR, cta="Elegí la tuya en rocce.shop")
    GOLPES, FINAL, PRECIO_T = [], 9.3, 10.15

elif PIEZA == "AD4":
    PLAN = [   # plan de MA v02 (Roma doc 12): ventanas con la gráfica entera
        (0.0, "w1", "7857", 5.4, {}), (1.0, "n1", "7793", 3.2, {}), (2.0, "w2", "7884", 3.4, {}),
        (3.0, "n2", "7887", 0.5, {}), (4.0, "w3", "4530", 1.0, {}), (4.5, "n3", "7824", 1.0, {}),
        (5.0, "w4", "8002", 3.0, {}), (5.5, "n4", "3453", 2.5, {}), (6.0, "w5", "5327", 4.4, {"lila": True}),
        (6.5, "n5", "7793", 3.8, {}), (7.0, "w6", "4627", 1.8, {}), (7.5, "n6", "7887", 1.2, {}),
        (8.0, "fin", "7896", 2.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.40, "osc": True}),
    ]
    DUR = 11.5
    txt(0.0, 8.0, barra("¿Blanca o negra?", "👀"), y=560, x=0, sale=True)
    placa_precio(T, txt, 8.05, DUR, cta="Elegí la tuya en rocce.shop")
    GOLPES, FINAL, PRECIO_T = [], 8.0, 8.9

elif PIEZA == "AD5":
    PLAN = [
        (0.0, "d1", "5361", 1.05, {}),                                  # la placa nítida junto a la remera
        (1.8, "d2", "5359", 8.2, {}),                                   # la mano con la placa
        (3.4, "d3", "7887", 0.0, {}),                                   # Gianluca con la negra en las piedras
        (5.4, "d4", "7884", 3.4, {}),                                   # la blanca en las piedras
        (7.2, "d5", "8004", 2.3, {}),                                   # espalda blanca en el tronco (v01b: en 5325 la nota tapaba ROCCÉ)
        (9.2, "fin", "7896", 2.0, {"zoom": 1.22, "cx": 0.455, "cy": 0.40, "osc": True}),
    ]
    DUR = 13.2
    txt(0.0, 1.8, barra("Los primeros 100 compradores", None), y=YB, x=0, sale=False)
    txt(0.0, 1.8, barra("son Founders.", "👀"), y=YB + 118, x=0, sale=False)
    txt(1.8, 3.4, barra("¿Qué tiene un Founder?", "🤔"), y=YB, x=0, sale=False)
    txt(1.9, 3.4, postit(["La placa Founders."], num="1."), y=520, x=0, pop=1.15)
    txt(3.4, 5.4, postit(["Un grupo privado", "de WhatsApp con", "Gianluca, el fundador."], num="2.", ang=2.5), y=430, x=0, pop=1.15)
    txt(5.4, 9.2, postit(["El Founder 001 diseña", "una prenda y se lleva", "un porcentaje de", "la ganancia."], num="3.", ang=-2.0), y=400, x=0, pop=1.15)
    placa_precio(T, txt, 9.3, DUR, cta="Sumate a los primeros 100")
    GOLPES, FINAL, PRECIO_T = [1.9, 3.4, 5.4], 9.3, 10.15

N = cs(DUR)
T0 = {p[1]: p[0] for p in PLAN}
orden = [p[1] for p in PLAN]
DURS = {k: (cs(T0[orden[i + 1]]) if i + 1 < len(orden) else N) - cs(T0[k]) for i, k in enumerate(orden)}
FUENTES = {}
for i, (a, k, n, t0, ex) in enumerate(PLAN):
    base = toma(k, n, t0, zoom=ex.get("zoom", 1.0), cx=ex.get("cx", 0.5), cy=ex.get("cy", 0.5), empuje=ex.get("empuje", 1.0),
                lila=ex.get("lila", False), durs=DURS)
    cuadros = 2 if DURS[k] >= 30 else 1
    d_in = 0 if i == 0 or k == "fin" else (-1 if i % 2 else 1)
    d_out = 0 if k == "fin" or orden[i + 1] == "fin" else (1 if i % 2 else -1)
    base = latigo(base, DURS[k], d_in, d_out, cuadros)
    if ex.get("osc"): base = oscurecer_arriba(base, 1250, 0.66)
    if k == "fin": base = destello(base)
    FUENTES[k] = base

CORTES = [p[0] for p in PLAN[1:]]


def sonido(x, dur):
    musica(x, dur, 120, cortes=CORTES[:-1], golpes=GOLPES, final=FINAL)
    tic(x, PRECIO_T - 0.2, 0.10, 2600)                                   # el tachado
    caja_reg(None)(x, PRECIO_T)                                          # aparece el precio


SEG = []
for i, k in enumerate(orden):
    fin = T0[orden[i + 1]] if i + 1 < len(orden) else N
    SEG.append(seg(T0[k], fin, FUENTES[k], k))

print(PIEZA, "duración", DUR, T0)
render(salida, N, SEG, T, sonido, [], techo=0.8, extra_audio=[], corregir=True)
