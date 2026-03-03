# Aquí está todo lo relacionado con los idiomas :)
# Miento, no todo :P

def guardar_idioma(lang):
    with open("lang.txt", "w", encoding="utf-8") as f:
        f.write(lang)

def cargar_idioma():
    try:
        with open("lang.txt", "r", encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        return "es"

trad_menu = {
    "Jugar": {"es": "Jugar", "en": "Play"},
    "Contra CPU": {"es": "Contra CPU", "en": "Vs CPU"},
    "Multiplayer": {"es": "Multijugador", "en": "Multiplayer"},
    "Partida LAN": {"es": "Partida LAN", "en": "LAN Game"},
    "Instrucciones": {"es": "Instrucciones", "en": "Instructions"},
    "Opciones": {"es": "Opciones", "en": "Options"},
    "Records": {"es": "Registros", "en": "Records"},
    "Salir": {"es": "Salir", "en": "Exit"},
    "Idioma": {"es": "Idioma", "en": "Language"},
    "Volver": {"es": "Volver", "en": "Back"},
    "Español": {"es": "Español", "en": "Español"},
    "English": {"es": "English", "en": "English"}
}

trad_instr = {
    "titulo": {"es": "Instrucciones", "en": "Instructions"},
    "sub1": {"es": "Objetivo del juego:", "en": "Game Objective:"},
    "obj1": {
        "es": "- Hundir todos los barcos del oponente antes de que él hunda los tuyos.",
        "en": "- Sink all of the opponent's ships before they sink yours."},
    "obj2": {
        "es": "- Cada jugador coloca sus barcos en un tablero y luego se dispara por turnos.",
        "en": "- Each player places their ships on a board and then takes turns firing shots."},
    "obj3": {"es": "Barcos disponibles:", "en": "Available Ships:"},
    "obj4": {"es": "- Destructor - 4 barcos. 1 casilla", "en": "- Destroyer - 4 ships. 1 cell"},
    "obj5": {"es": "- Submarino - 3 barcos. 2 casillas", "en": "- Submarine - 3 ships. 2 cells"},
    "obj6": {"es": "- Acorazado - 2 barcos. 3 casillas", "en": "- Battleship - 2 ships. 3 cells"},
    "obj7": {"es": "- Portaaviones - 1 barco. 4 casillas", "en": "- Aircraft Carrier - 1 ship. 4 cells"},
    "sub2": {"es": "Controles:", "en": "Controls:"},
    "sub3": {"es": "Contra CPU:", "en": "Vs CPU:"},
    "ctrl1": {"es": "- Clic izquierdo - Colocar barcos / Atacar CPU", "en": "- Left Click - Place ships / Attack CPU"},
    "ctrl2": {"es": "- R - Rotar barco", "en": "- R - Rotate ship"},
    "ctrl3": {"es": "- S - Mostrar matrices en consola (debug)", "en": "- S - Show boards in console (debug)"},
    "ctrl4": {"es": "- M - Cambiar música", "en": "- M - Change music"},
    "ctrl5": {"es": "- I - Rendirse", "en": "- I - Surrender"},
    "ctrl6": {"es": "- ESPACIO - Pasar turno al CPU tras tu ataque", "en": "- SPACE - End turn to CPU after your attack"},
    "sub4": {"es": "Multijugador Local y LAN:", "en": "Local and LAN Multiplayer:"},
    "ctrl7": {"es": "- Clic izquierdo - Colocar barcos / Atacar oponente", "en": "- Left Click - Place ships / Attack opponent"},
    "ctrl8": {"es": "- SPACE - Terminar colocación", "en": "- SPACE - Finish placement"},
    "ctrl9": {"es": "- ESC - Salir del juego", "en": "- ESC - Exit game"},
}

trad_reg = {
    'finalizado': {'es': ' ganó la partida.', 'en': ' won the game.'},
    'cancelado': {'es': ' canceló la partida.', 'en': ' cancelled the game.'},
    'abandono': {'es': ' abandonó la partida.', 'en': ' abandoned the game.'},

    'no_disponible': {'es': 'No hay registros disponibles.', 'en': 'No records available.'}
}

trad_barcos = {
    'D': {'es': 'Destructor',   'en': 'Destroyer'},
    'S': {'es': 'Submarino',    'en': 'Submarine'},
    'A': {'es': 'Acorazado',    'en': 'Battleship'},
    'P': {'es': 'Portaaviones', 'en': 'Aircraft Carrier'},
    'X': {'es': 'Impacto',      'en': 'Hit'}
}

trad_juego = {
    "colocar_barcos": {
        "es": "Coloca {bar}: {cantidad} restantes, Orientación: {orientacion}",
        "en": "Place {bar}: {cantidad} remaining, Orientation: {orientacion}"},
    "colocacion_lista" : {
        "es": "Colocación de barcos finalizada. ¡Listo para jugar!",
        "en": "Ship placement complete. Ready to play!"},
    "controles1" : {
        "es": "Presiona R para cambiar orientación. ESC para salir.",
        "en": "Press R to change orientation. ESC to exit."},
    "controles2" : {
        "es": "Presiona ESPACIO para terminar tu turno, I para rendirse, M para cambiar música, S para debug. ESC para salir.",
        "en": "Press SPACE to end your turn, I to surrender, M to change music, S for debug. ESC to exit."},
    "turno_cpu" : {
        "es": "Turno del cpu",
        "en": "CPU's turn"},
    "tab_cpu" : {
        "es": "\nTablero CPU\n",
        "en": "\nCPU Board\n"},
    "nuevo_record" : {
        "es": "¡Nuevo récord!",
        "en": "New record!"},
    "tf1" : {
        "es": "Partida terminada, Ganador: Jugador",
        "en": "Game Over, Winner: Player"},
    "tf2" : {
        "es": "Puntuación:",
        "en": "Score:"},
    "tf3" : {
        "es": "Máxima puntuación:",
        "en": "High Score:"},
    "tf4" : {
        "es": "Partida terminada, Ganador: CPU",
        "en": "Game Over, Winner: CPU"},
    "tf5":
      {"es": "El jugador se ha rendido, Ganador: CPU",
        "en": "The player has surrendered, Winner: CPU"}
}

trad_name = {
    "nombres": {
        "es": "Nombre del Jugador",
        "en": "Player Name"},
    "confirmar": {
        "es": "Presiona ENTER para confirmar",
        "en": "Press ENTER to confirm"}
}

trad_ods = {
    "titulo": {
        "es": "⚡ EVENTO ODS ⚡",
        "en": "⚡ ODS EVENT ⚡"},
    "respuesta": {
        "es": "Haz clic en una opción para responder",
        "en": "Click on an option to answer"},
    "ods1": {
        "es": "Para propiciar la adquisición de toda necesidad básica es necesario:",
        "en": "To ensure the acquisition of all basic needs it is necessary:"},
    "res1": {
        "es": "Hambre Cero",
        "en": "Zero Hunger"},
    "res2": {
        "es": "Salud y Bienestar",
        "en": "Good Health and Well-being"},
    "res3": {
        "es": "Fin de la Pobreza",
        "en": "No Poverty"},
    "ods2": {
        "es": "Una sociedad que trate a todo ser humano por igual se caracteriza por:",
        "en": "A society that treats every human being equally is characterized by:"},
    "res4": {
        "es": "Agua limpia y saneamiento",
        "en": "Clean Water and Sanitation"},
    "res5": {
        "es": "Igualdad de género",
        "en": "Gender Equality"},
    "res6": {
        "es": "Acción por el clima",
        "en": "Climate Action"},
    "ods3": {
        "es": "La estabilidad profesional de un adulto depende de su:",
        "en": "Professional stability of an adult depends on their:"},
    "res7": {
        "es": "Educación de calidad",
        "en": "Quality Education"},
    "res8": {
        "es": "Trabajo decente",
        "en": "Decent Work"},
    "res9": {
        "es": "Innovación e infraestructura",
        "en": "Innovation and Infrastructure"},
    "correcta": {
        "es": "¡Respuesta correcta!",
        "en": "Correct answer!"},
    "incorrecta": {
        "es": "Respuesta incorrecta.",
        "en": "Incorrect answer."}
}

trad_mult = {
    "colocar": {
        "es": "Colocación",
        "en": "Placement"},
    "controles": {
        "es": "Click para colocar. R = rotar. SPACE para terminar.",
        "en": "Click to place. R = rotate. SPACE to finish."},
    "rest": {
        "es": "restante(s), longitud",
        "en": "remaining, length"},
    "turno1": {
        "es": "Turno de ",
        "en": ""},
    "turno2": {
        "es": " para colocar.",
        "en": "'s turn to place."},
    "atq": {
        "es": "Ataque de",
        "en": "Attack by"},
    "hit": {
        "es": "¡Acertado!",
        "en": "Hit!"},
    "miss": {
        "es": "Fallo.",
        "en": "Miss."},
    "turno_actual": {
        "es": "Turno: ",
        "en": "Turn: "},
    "riesgo": {
        "es": "PELIGRO INMINENTE - 3 RESTANTES",
        "en": "IMMINENT DANGER - 3 REMAINING"},
    "victoria1": {
        "es": "¡",
        "en": ""},
    "victoria2": {
        "es": " gana! Presiona una tecla para volver al menú.",
        "en": " wins! Press any key to return to the menu."}
}

trad_net = {
    'titulo': {
        'es': 'Batalla Naval - Modo LAN',
        'en': 'Battleship - LAN Mode'},
    'impactos': {
        'es': 'Impactos: ',
        'en': 'Hits: '},
    'flota': {
        'es': 'MI FLOTA',
        'en': 'MY FLEET'},
    'oponente': {
        'es': 'Oponente',
        'en': 'Opponent'},
    'servidor': {
        'es': 'Iniciando servidor en puerto ',
        'en': 'Starting server on port '},
    'ip': {
        'es': 'Tu IP: ',
        'en': 'Your IP: '},
    'puerto': {
        'es': 'Puerto: ',
        'en': 'Port: '},
    'esperando': {
        'es': 'Esperando conexión...',
        'en': 'Waiting for connection...'},
    'cancelar': {
        'es': 'Presiona ESC para cancelar',
        'en': 'Press ESC to cancel'},
    'error_server': {
        'es': 'Error al iniciar servidor: ',
        'en': 'Error starting server: '},
    'error_conexion': {
        'es': 'Error de conexión: ',
        'en': 'Connection error: '},
    'conectando': {
        'es': 'Conectando a ',
        'en': 'Connecting to '},
    'no_conectado': {
        'es': 'No se pudo establecer conexión',
        'en': 'Could not establish connection'},
    'conectado': {
        'es': '¡Conectado con ',
        'en': 'Connected with '},
    'esperando_colocacion': {
        'es': 'Esperando a que el oponente coloque sus barcos...',
        'en': 'Waiting for opponent to place their ships...'},
    'esperando_oponente': {
        'es': 'Esperando al oponente...',
        'en': 'Waiting for opponent...'},
    'atacado': {
        'es': "¡Te han dado!",
        'en': "You've been hit!"},
    'tu_turno': {
        'es': "Tu turno - Haz clic para atacar",
        'en': "Your turn - Click to attack"},
    'turno_oponente1': {
        'es': "Turno de ",
        'en': ""},
    'turno_oponente2': {
        'es': "...",
        'en': "'s turn..."},
    'tus_barcos': {
        'es': "Tus barcos: ",
        'en': "Your ships: "},
    'barcos_rivales': {
        'es': "Enemigo: ",
        'en': "Enemy: "},
    'victoria': {
        'es': "¡VICTORIA!",
        'en': "VICTORY!"},
    'derrota': {
        'es': "DERROTA",
        'en': "DEFEAT"},
    'salir': {
        'es': "Presiona una tecla para salir",
        'en': "Press any key to exit"},
    'modo': {
        'es': "MODO LAN",
        'en': "LAN MODE"},
    'crear_partida': {
        'es': "Crear partida (Servidor)",
        'en': "Host Game"},
    'unirse_partida': {
        'es': "Unirse a partida (Cliente)",
        'en': "Join Game"},
    'ingresar_ip': {
        'es': "Ingresa la IP del servidor:",
        'en': "Enter the server IP:"},
    'conectar': {
        'es': "Conectar",
        'en': "Connect"},
    'presiona_esc': {
        'es': "Presiona ESC para cancelar",
        'en': "Press ESC to cancel"},
}