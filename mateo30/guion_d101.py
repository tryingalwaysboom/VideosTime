# Serie de Navidad «La carta de Mateo» · DÍA 1 — «Empezó por el final». Guía: https://claude.ai/artifact/69dkMKVaNhc7xQywRWXfSN
# (Se guarda como episodio 101 para reutilizar la tubería de la temporada: guion_d101, voz_d101, tmp_d101.)
# Mateo ya escribe su nombre; ahora quiere escribir él solo su primera carta a Santa. 12 episodios hasta Nochebuena.
# La carta completa (nadie la ve hasta el Día 8): NADA PARA MÍ. / TRAE A PAPÁ. / MATEO — en el sobre: SANTA.
# Molde: gancho con algo escribiéndose desde el fotograma 0, Mateo habla antes del segundo 8, dos intentos con gracia,
# el truco UNA vez mientras escribe, giro y dilema; termina en la segunda opción. Sin música. 62 s o más, enteros.
# Mundo visual nuevo: sala de noche, luz dorada del árbol, motas de luz, rótulos de etiqueta de regalo, barra con los huecos de la carta.
# 3 dic: tras el Día 21, gancho de historia pura (seg. 0–3), objetivo y rótulo en L03, pasos numerados en L09 y conclusión en L16 (va antes del dilema L15).
# Lección del día: ante la hoja en blanco, empezar por lo que ya sabes (su nombre, abajo, como firma).
# Dilema: ¿le guías la mano… o que escriba solo, aunque salga chueco? El dibujo que borra es la primera pista (no se llega a ver).
# Voces (eleven_v4): N = mamá narradora (Lily), K = Mateo (Daniela).
VOCES = {"N": "zl7szWVBXnpgrJmAalgz", "K": "tTdCI0IDTgFa2iLQiWu4"}
LINEAS = [
 ("L01", "N", "[warm, surprised] Tu hijo va a escribir su primera carta a Santa… y empezó por el final.", "Tu hijo va a escribir su primera *carta* a *Santa…* y empezó por el *final.*"),
 ("L03", "N", "[warm, gentle reveal] Y empezar por el final es el mejor truco para una hoja en blanco. Este año quiere escribir la carta él solo.", "Y empezar por el *final* es el mejor *truco* para una hoja en *blanco.* Este año quiere escribir la carta él *solo.*"),
 ("L02", "K", "[excited, proud kid] ¡Primero mi nombre! ¡Para que sepa que soy yo!", "¡Primero mi *nombre!* ¡Para que sepa que soy *yo!*"),
 ("L04", "N", "[tense] Faltan doce noches para Navidad. Y la hoja está en blanco.", "Faltan *doce* noches para *Navidad.* Y la hoja está en *blanco.*"),
 ("L05", "N", "Primer intento: dibuja lo que quiere… y lo borra antes de que lo veas.", "Primer *intento:* dibuja lo que quiere… y lo *borra* antes de que lo *veas.*"),
 ("L06", "K", "[frustrated, funny kid] ¡Santa no entiende mis dibujos!", "¡Santa no *entiende* mis *dibujos!*"),
 ("L07", "N", "[amused] Segundo: aprieta el lápiz, mira la hoja… y nada.", "*Segundo:* aprieta el *lápiz,* mira la hoja… y *nada.*"),
 ("L08", "K", "[overwhelmed, funny kid] ¡Es que no sé por dónde empezar!", "¡Es que no sé por *dónde* empezar!"),
 ("L09", "N", "[clear, encouraging] El truco tiene dos pasos. Uno: empieza por lo que ya sabe, su nombre. Dos: lo escribe abajo, como una firma.", "El truco tiene *dos* pasos. *Uno:* empieza por lo que ya *sabe,* su *nombre.* *Dos:* lo escribe *abajo,* como una *firma.*"),
 ("L10", "K", "[very excited, proud kid] ¡Ya no está vacía!", "¡Ya no está *vacía!*"),
 ("L11", "N", "[moved] Cinco letras. Las únicas que sabe. Pero ya es una carta.", "*Cinco* letras. Las *únicas* que sabe. Pero ya es una *carta.*"),
 ("L12", "N", "Luego señala arriba. Ahí va lo que quiere pedir. Y no sabe con qué letra empieza.", "Luego señala *arriba.* Ahí va lo que quiere *pedir.* Y no sabe con qué *letra* empieza."),
 ("L13", "N", "[lower] Quieres llevarle la mano. Él la esconde.", "Quieres llevarle la *mano.* Él la *esconde.*"),
 ("L14", "K", "[soft, hopeful kid] La voy a dejar en la ventana. Para que Santa vaya leyendo.", "La voy a dejar en la *ventana.* Para que Santa vaya *leyendo.*"),
 ("L16", "N", "[warm, confident] Hoja en blanco: primero lo que ya sabe. Su nombre, abajo. Lo demás viene después.", "*Hoja* en blanco: primero lo que ya *sabe.* Su *nombre,* abajo. Lo demás viene *después.*"),
 ("L15", "N", "¿Le guías la mano… o que escriba solo, aunque salga chueco?", "¿Le *guías* la mano… o que escriba *solo,* aunque salga *chueco?*"),
]
