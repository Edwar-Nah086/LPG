"""Original character banter. No borrowed quotations or characters."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Line:
    speaker: int
    text: str

# Each fighter has a recognisable voice: Zaira is irreverent, Bront deadpan,
# Nox morbid and theatrical, Iria precise and devastatingly polite.
INTRO = {
    ("volt","iron"): ("Bront, Arcadia te paga con energía robada. ¿La armadura incluye recibo?", "Mi santuario necesita luz, no discursos. Ahora empieza tu informe de daños."),
    ("volt","shade"): ("Nox, encontraste los archivos de la Fractura. ¿También encontraste un tutorial?", "Sí. Tu epitafio, en cambio, viene sin manual."),
    ("volt","prism"): ("Bonito brillo, Iria. ¿El selector de colores venía sin el ajuste de modestia?", "Disculpa. Es la luz al final del túnel. No te emociones todavía."),
    ("iron","volt"): ("Demasiadas chispas. Poco metal. Veremos cuánto dura tu batería.", "Más que tu paciencia. Y tengo botón de reinicio."),
    ("iron","shade"): ("Tu capa hace ruido. Eso es todo lo que necesito saber.", "Mi entierro tendrá música. El tuyo, probablemente, una pantalla de carga."),
    ("iron","prism"): ("La red de Arcadia sostiene mi santuario. No puedes apagarla.", "Puedo sellar el Núcleo Cero. Por favor, no me obligues a sellarte a ti también."),
    ("shade","volt"): ("Me dijeron que hoy habría un funeral. ¿Eres la iluminación del evento?", "Sí. Tú eres el presupuesto recortado para los efectos especiales."),
    ("shade","iron"): ("He visto lápidas más flexibles que tú. Ten consideración con el animador.", "El animador cobrará igual. Tú no saldrás igual."),
    ("shade","prism"): ("La exinspectora de Arcadia. ¿Vienes a borrar el archivo o al testigo?", "A sellar el Núcleo Cero. El testigo puede quedarse... si sigue dentro del cuadro."),
    ("prism","volt"): ("Te daré una oportunidad de rendirte. Aparece en el menú de pausa.", "¿Una opción de cobardía? El desarrollador piensa en todo."),
    ("prism","iron"): ("Tu armadura es impresionante. ¿También protege el ego?", "El ego no pesa. Tu próximo error, sí."),
    ("prism","shade"): ("Tu estética fúnebre sería excelente para un obituario.", "Gracias. Ya reservé un espacio para tu foto."),
}
MIRROR = {
    "volt": ("¿Otra Zaira? El desarrollador reutilizó el código, pero no mi talento.", "No soy tu clon. Soy la versión que sí leyó los controles."),
    "iron": ("Dos toneladas de hierro. Alguien va a pagar el mantenimiento de la arena.", "Que lo descuente de los créditos. Yo vine a pelear."),
    "shade": ("Mi reflejo ha decidido independizarse. Qué inconveniente.", "El cementerio tiene dos parcelas. No discutamos por el espacio."),
    "prism": ("Parece que el juego olvidó distinguirnos.", "La barra de vida lo hará por nosotros."),
}
OUTRO_WIN = {
    "volt": (
        "¡Y eso que jugué con moderación! Casi se me acaba el presupuesto de chispas.",
        "La próxima vez prueba el botón de guardia. No es decoración, lo juro.",
        "Qué silencio. ¿Se cerró el chat o simplemente perdiste la dignidad?",
    ),
    "iron": (
        "Informe final: arena en pie. Rival, no tanto. Trabajo terminado.",
        "El médico dijo que necesitas reposo. El botón de revancha no está de acuerdo.",
        "Victoria registrada. Por favor, no hagas que el programador escriba otra escena de derrota.",
    ),
    "shade": (
        "Un minuto de silencio por tu barra de vida. Bueno, tres segundos: el juego tiene temporizador.",
        "Tu epitafio: aquí descansa quien confundió atacar con tener una estrategia.",
        "No te preocupes. La pantalla de revancha es una segunda vida... con peor pronóstico.",
    ),
    "prism": (
        "Gracias por participar. Tu derrota ha sido procesada con absoluta elegancia.",
        "La iluminación fue impecable. El resultado, para ti, un poco sombrío.",
        "Te recomendaría leer los controles, pero el humor del desarrollador no incluye milagros.",
    ),
}
OUTRO_LOSE = {
    "volt": "Esto no cuenta. Mi teclado acaba de presentar su renuncia voluntaria.",
    "iron": "Necesito reparaciones. Y que alguien revise el equilibrio del juego.",
    "shade": "Excelente. Ya tengo experiencia para escribir mi propio obituario.",
    "prism": "Acepto la derrota. No el diseño de la pantalla de resultados.",
}

def opening(first, second):
    a, b = MIRROR[first] if first == second else INTRO[(first,second)]
    return [Line(0,a),Line(1,b)]

def closing(first,second,winner,round_number):
    if winner not in (0,1):
        return [Line(0,"Un empate. Hasta el universo está evitando decidir quién merece el trofeo."),Line(1,"Perfecto. Ni siquiera el cementerio tiene presupuesto para dos.")]
    keys=(first,second); loser=1-winner
    variants=OUTRO_WIN[keys[winner]]
    line=variants[(round_number+(0 if winner==0 else 1))%len(variants)]
    return [Line(winner,line),Line(loser,OUTRO_LOSE[keys[loser]])]
