           INFORME TÉCNICO COMPLETO - PROYECTO BATALLA NAVAL                  
                                                                              

Fecha: Enero 2026
Proyecto: Batalla Naval (Battleship)
Lenguaje: Python  con Pygame
Autores: Bermúdez Reynaldo, Noriega Germán, Quiroz Luis, Salazar Juan, Vidal Jesús


                              ÍNDICE GENERAL


PARTE I   - MÓDULOS DE INICIO Y NAVEGACIÓN
          1. main.py         - Punto de entrada
          2. Intro.py        - Pantalla de introducción
          3. menu.py         - Menú principal

PARTE II  - MÓDULOS DE ESTRUCTURAS Y LÓGICA BASE
          4. tableros.py     - Estructuras de datos
          5. barcos.py       - Lógica de colocación
          6. utilidades.py   - Funciones auxiliares
          7. animaciones.py  - Sistema de animaciones
          8. persistencia.py - Guardado de datos
          9. traducciones.py - Internacionalización
          10. name.py        - Entrada de nombres

PARTE III - MÓDULOS DE JUEGO
          11. cpu.py         - Inteligencia artificial
          12. juego.py       - Modo Single Player
          13. multiplayer.py - Modo Local 2 jugadores
          14. network.py     - Modo LAN (con protocolo JSON)


                 PARTE I - MÓDULOS DE INICIO Y NAVEGACIÓN


                         1. MÓDULO: main.py
                        (Punto de Entrada)

DESCRIPCIÓN:
Archivo principal que inicia la ejecución del programa.

VARIABLES:

barcos_detectados : list
    Valor: []
    Uso: Variable global para tracking (no utilizada activamente)

IMPORTACIONES:

- random          : Generación de números aleatorios
- menu_principal  : Función del menú (desde menu.py)
- intro           : Función de introducción (desde Intro.py)
- pygame          : Biblioteca gráfica

FLUJO PRINCIPAL:

1. Ejecuta intro() → Muestra logo con fade in/out
2. Ejecuta menu_principal() → Inicia el menú del juego

CÓDIGO:

if __name__ == "__main__":
    intro()
    menu_principal()

                         2. MÓDULO: Intro.py
                     (Pantalla de Introducción)


DESCRIPCIÓN:
Muestra la pantalla de bienvenida con el logo del juego y efectos de fade.

VARIABLES:

ventana : pygame.Surface
    Valor: pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    Descripción: Ventana en pantalla completa

imagen : pygame.Surface
    Valor: pygame.image.load("Imagenes/Logo.png")
    Descripción: Imagen del logo del juego

rect_logo : pygame.Rect
    Valor: imagen.get_rect(center=ventana.get_rect().center)
    Descripción: Rectángulo centrado para posicionar el logo

FUNCIONES:


intro()

    ENTRADA: Ninguna
    RETORNA: None
    
    ACCIÓN:
    1. Reproduce música de fondo (videoplayback.mp3)
    2. Rellena pantalla de negro
    3. Espera 1 segundo
    4. Ejecuta fade(True) → Aparición gradual del logo
    5. Espera 2 segundos
    6. Ejecuta fade(False) → Desaparición gradual
    7. Desvanece música en 2 segundos


fade(entrando=True)

    ENTRADA:
        entrando : bool
            True  = Fade in (logo aparece)
            False = Fade out (logo desaparece)
    
    RETORNA: None
    
    ACCIÓN:
    - Si entrando=True: alpha va de 0 a 255 (incrementos de 5)
    - Si entrando=False: alpha va de 255 a 0 (decrementos de 5)
    - Cada iteración: set_alpha(), fill negro, blit logo, delay 50ms
    - Al terminar fade out: espera tecla para continuar


                         3. MÓDULO: menu.py
                        (Menú Principal)


DESCRIPCIÓN:
Sistema de menús y navegación del juego.

VARIABLES:

xc, yc            : int    - Coordenadas aleatorias para CPU (0-9)
lang              : str    - Idioma actual ("es" o "en")
nombre_carpeta    : str    - "records"
ventana           : Surface - Pantalla completa
ancho, alto       : int    - Dimensiones de pantalla
frames            : list   - Frames del fondo animado (Fondo/*.PNG)
boton_base        : Surface - Textura de botones
estado            : str    - Estado actual del menú
scroll            : int    - Desplazamiento vertical para registros

FUNCIONES:

cargar_registros(ruta_archivo, lang)

    ENTRADA: ruta_archivo (str), lang (str)
    RETORNA: list[str] - Lista de registros formateados
    ACCIÓN: Lee historial y formatea con traducciones

crear_superficie_registros(registros)

    ENTRADA: registros (list)
    RETORNA: Surface - Superficie con registros dibujados

crear_botones(claves, start_y)

    ENTRADA: claves (list), start_y (int)
    RETORNA: dict - {clave: pygame.Rect}

dibujar_botones(botones, imagen_boton)

    ENTRADA: botones (dict), imagen_boton (Surface)
    RETORNA: None
    ACCIÓN: Dibuja botones con textura y texto

manejar_click(botones, pos, estado)

    ENTRADA: botones (dict), pos (tuple), estado (str)
    RETORNA: str - Nuevo estado
    ACCIÓN: Procesa clicks y cambia estados

menu_principal()

    ENTRADA: Ninguna
    RETORNA: None
    ACCIÓN: Bucle principal del menú

ESTADOS DEL MENÚ:

- "menu"         : Menú principal
- "Jugar"        : Submenú de modos de juego
- "opciones"     : Menú de opciones
- "idioma"       : Selector de idioma
- "registros"    : Submenú de registros
- "reg_sj/mj/lan": Vista de registros específicos
- "instrucciones": Pantalla de instrucciones


              PARTE II - MÓDULOS DE ESTRUCTURAS Y LÓGICA BASE


                      4. MÓDULO: tableros.py
                   (Estructuras de Datos)

DESCRIPCIÓN:
Define las estructuras de datos básicas para los tableros de juego.

FUNCIONES:


matriz()

    ENTRADA: Ninguna
    RETORNA: list (10x10 de None)
    DESCRIPCIÓN: Crea matriz lógica para colocación de barcos del jugador.
    
    ESTRUCTURA:
    [[None, None, ..., None],  # Fila 0
     [None, None, ..., None],  # Fila 1
     ...
     [None, None, ..., None]]  # Fila 9


matrizA()

    ENTRADA: Ninguna
    RETORNA: list (10x10 de None)
    DESCRIPCIÓN: Crea matriz lógica para barcos del CPU.


printmatriz()

    ENTRADA: Ninguna
    RETORNA: list (10x10 de "-")
    DESCRIPCIÓN: Crea tablero visual del jugador.
    Valores posibles: "-", "d", "s", "a", "p", "X", "F"


printmatrizA()

    ENTRADA: Ninguna
    RETORNA: list (10x10 de "-")
    DESCRIPCIÓN: Crea tablero visual del CPU.


recorrer(tab, fila, columna)

    ENTRADA: tab (list), fila (int 0-9), columna (int 0-9)
    RETORNA: any - Contenido de la celda
    DESCRIPCIÓN: Accede al valor en [fila][columna].



                        5. MÓDULO: barcos.py
                    (Lógica de Colocación)


DESCRIPCIÓN:
Funciones para validar y colocar barcos en los tableros.

FUNCIONES:


puedecolocarsese(tab, fila, columna, lon, orientacion)

    ENTRADA:
        tab         : list  - Matriz del tablero
        fila        : int   - Fila inicial (0-9)
        columna     : int   - Columna inicial (0-9)
        lon         : int   - Longitud del barco (1-4)
        orientacion : str   - "horizontal" o "vertical"
    
    RETORNA: bool - True si puede colocarse, False si no
    
    LÓGICA:
    - Verifica que no salga del tablero (fila+lon<=10 o columna+lon<=10)
    - Verifica que cada celda esté vacía (None)


colocar_barcos(tab, fila, columna, lon, BarcoT, orientacion)

    ENTRADA:
        tab         : list  - Matriz (se modifica in-place)
        fila        : int   - Fila inicial
        columna     : int   - Columna inicial
        lon         : int   - Longitud del barco
        BarcoT      : str   - Tipo ("D", "S", "A", "P")
        orientacion : str   - "horizontal" o "vertical"
    
    RETORNA: None
    
    FORMATO DE CELDA:
    (BarcoT, orientacion, "1") → Primera casilla
    (BarcoT, orientacion, "2") → Casillas siguientes


                      6. MÓDULO: utilidades.py
                     (Funciones Auxiliares)


DESCRIPCIÓN:
Funciones auxiliares para conversión de coordenadas y patrones de ataque.

FUNCIONES:

obtener_casilla(x, y)

    ENTRADA: x (int píxeles), y (int píxeles)
    RETORNA: tuple (fila, columna) o None
    
    CÁLCULO:
    Origen: (400, 100), Tamaño celda: 36px
    columna = (x - 400) // 36
    fila = (y - 100) // 36


obtener_casillaCPU(x, y)

    ENTRADA: x (int), y (int)
    RETORNA: tuple (filas, columnas) o None
    DESCRIPCIÓN: Mismo cálculo que obtener_casilla()


transparente(img, alpha)

    ENTRADA: img (Surface), alpha (int 0-255)
    RETORNA: Surface - Copia con transparencia aplicada


letras()

    RETORNA: dict {"a":0, "b":1, ..., "j":9}
    USO: Convertir "a5" a índices numéricos


numeros()

    RETORNA: dict {0:"a", 1:"b", ..., 9:"j"}
    USO: Convertir índices a coordenadas letra


atq1()

    RETORNA: list - 50 coordenadas (patrón diagonal 1)
    DESCRIPCIÓN: Casillas "blancas" del tablero de ajedrez


atq2()

    RETORNA: list - 50 coordenadas (patrón diagonal 2)
    DESCRIPCIÓN: Casillas "negras" del tablero de ajedrez


atq3()

    RETORNA: list - 100 coordenadas (todas)
    DESCRIPCIÓN: Fallback cuando se agotan atq1 y atq2

barcos_hundidos(tablero_cpu)

    ENTRADA: tablero_cpu (list)
    RETORNA: str- ultimo barco hundido o None
    DESCRIPCIÓN: hace una busqueda profunda en donde guarda la informacion de los barcos hundidos y por hundir en el tablero del CPU

                      7. MÓDULO: animaciones.py
                     (Sistema de Animaciones)


DESCRIPCIÓN:
Maneja las animaciones de impactos y fallos en el tablero.

VARIABLES GLOBALES:

frames_X : dict - Estado de frames de IMPACTO por casilla
frames_F : dict - Estado de frames de FALLO por casilla
frame_J  : dict - Frames adicionales (jugador)
frame_JF : dict - Frames adicionales (jugador fallos)

FUNCIONES:


animar_casilla(screen, fila, columna, sprites, frames_dict, pos_ataque, cel, auxmin, fps=26)

    ENTRADA:
        screen      : Surface - Superficie de dibujo
        fila        : int     - Fila (0-9)
        columna     : int     - Columna (0-9)
        sprites     : list    - Lista de frames
        frames_dict : dict    - Estado de animación
        pos_ataque  : tuple   - Posición (x,y) del tablero
        cel         : int     - Tamaño de casilla
        auxmin      : int     - Espacio entre casillas
        fps         : int     - Frames por segundo (default 26)
    
    RETORNA: None
    
    LÓGICA:
    - Si frame < len(sprites): dibuja sprite actual, incrementa
    - Si frame >= len(sprites): dibuja último sprite (estado final)


                      8. MÓDULO: persistencia.py
                       (Guardado de Datos)

DESCRIPCIÓN:
Maneja la persistencia del récord máximo.

VARIABLES:

BASE_DIR : str - Directorio base del archivo

FUNCIONES:


cargar_high_score()

    ENTRADA: Ninguna
    RETORNA: int - Récord guardado (0 si no existe)


guardar_high_score(score)

    ENTRADA: score (int)
    RETORNA: None
    ACCIÓN: Escribe score en "highscore.txt"



                      9. MÓDULO: traducciones.py
                     (Internacionalización)

DESCRIPCIÓN:
Sistema completo de idiomas (español e inglés).

FUNCIONES:


guardar_idioma(lang)

    ENTRADA: lang (str "es" o "en")
    RETORNA: None
    ACCIÓN: Guarda en "lang.txt"


cargar_idioma()

    ENTRADA: Ninguna
    RETORNA: str - "es" por defecto si no existe


DICCIONARIOS DE TRADUCCIÓN:

trad_menu    : Menú principal (Jugar, Opciones, Salir, etc.)
trad_instr   : Pantalla de instrucciones
trad_reg     : Registros/historial (finalizado, cancelado, abandono)
trad_barcos  : Nombres de barcos (D, S, A, P, X)
trad_juego   : Modo Single Player (colocar_barcos, controles, etc.)
trad_name    : Entrada de nombres
trad_ods     : Eventos ODS (preguntas y respuestas)
trad_mult    : Modo multijugador local
trad_net     : Modo LAN

USO:
    lang = cargar_idioma()
    texto = trad_menu["Jugar"][lang]  # "Jugar" o "Play"


                         10. MÓDULO: name.py
                    (Entrada de Nombres)

DESCRIPCIÓN:
Interfaz para ingresar nombres en modo multijugador.

FUNCIONES:

pedir_nombres(name1, name2)

    ENTRADA: name1 (str), name2 (str) - Placeholders no usados
    RETORNA: tuple (nombre1, nombre2)
    
    FLUJO:
    1. Muestra "Nombre del Jugador 1:"
    2. Usuario escribe (máx 12 caracteres)
    3. ENTER confirma → pasa a Jugador 2
    4. Repite para Jugador 2
    5. Retorna ambos nombres
    
    EASTER EGG:
    Si nombres == ("soda", "pop"): Abre video de YouTube


                      PARTE III - MÓDULOS DE JUEGO


                         11. MÓDULO: cpu.py
                     (Inteligencia Artificial)


DESCRIPCIÓN:
Genera tablero CPU y algoritmo de ataque.

VARIABLES:

barcos_cpu : dict  - Configuración de barcos CPU
tab_ataq   : list  - Matriz de colocación
matzA      : list  - Tablero visual CPU (10x10)
totalA     : int   - Barcos por colocar (10)
cp         : str   - Tipo barco actual

FUNCIONES:

cpu()

    ENTRADA: Ninguna
    RETORNA: list (10x10) - Tablero CPU con barcos colocados
    ACCIÓN: Coloca aleatoriamente D×4, S×3, A×2, P×1


cpu_atq(xc, yc, barcos_detectados=None, ataques_previos=None)

    ENTRADA:
        xc, yc             : int   - Coordenadas iniciales
        barcos_detectados  : tuple - Último impacto exitoso
        ataques_previos    : set   - Casillas ya atacadas
    
    RETORNA: tuple (x, y, posición, ataques_actualizados) o None
    
    LÓGICA:
    - Si hay impacto previo: ataca casillas adyacentes
    - Si no: usa patrones mat1/mat2, luego mat3 como fallback


                         12. MÓDULO: juego.py
                       (Modo Single Player)

DESCRIPCIÓN:
Implementa el modo de juego contra la CPU.

VARIABLES PRINCIPALES:

BASE_DIR          : str     - Directorio base
screen            : Surface - Ventana (1200x600)
clock             : Clock   - Control de FPS
running           : bool    - Flag del bucle principal
matriz_jugador    : list    - Matriz lógica de colocación
tablero_jugador   : list    - Tablero visual jugador (10x10)
tablero_cpu       : list    - Tablero CPU (10x10)
impactos_jugador  : int     - Impactos al CPU (0-20)
impactos_cpu      : int     - Impactos al jugador (0-20)
rondas            : int     - Contador de ataques
puntaje           : int     - max(0, 200-(rondas*2))
max_puntaje       : int     - Récord máximo
casilla           : int     - 32px inicial, 16px post-swap
casilla_mini      : int     - 16px inicial, 32px post-swap
barcos            : dict    - {D:4×1, S:3×2, A:2×3, P:1×4}
id_colocar        : str     - Tipo actual ('D','S','A','P')
orientacion       : str     - 'horizontal' o 'vertical'
barcos_no_colocados: int    - Pendientes (0-10)
tablero_pos       : tuple   - Posición tablero principal
tablero_mini_pos  : tuple   - Posición tablero ataque
tableros_inter    : bool    - Si se intercambiaron tableros
turno             : str     - "Jugador" o "CPU"
ultimo_impacto    : tuple   - Último impacto CPU (para IA)
miku, easter_egg  : bool    - Flags de easter eggs

FUNCIONES:

guardar_resultado(nombre_carpeta, ganador)

    ENTRADA: nombre_carpeta (str), ganador (str)
    RETORNA: None
    ACCIÓN: Guarda "fecha|ganador|finalizado" en historial_sj.txt


cargar_musica(carpeta, base, cantidad)

    ENTRADA: carpeta (str), base (str), cantidad (int)
    RETORNA: list[str] - Rutas MP3 ["base.mp3", "base1.mp3"...]


juego(xc, yc, ataques_previos=None)

    ENTRADA: xc (int 0-9), yc (int 0-9), ataques_previos (set)
    RETORNA: None
    ACCIÓN: Ejecuta partida completa (colocación + combate)

FLUJO:

1. Inicializa pygame y recursos
2. Fase colocación: Click coloca, R rota
3. Intercambio de tableros
4. Fase combate: Click ataca, SPACE pasa turno
5. Victoria (20 impactos) o Derrota (CPU 20)


                       13. MÓDULO: multiplayer.py
                      (Modo Local 2 Jugadores)

DESCRIPCIÓN:
Modo multijugador local con eventos ODS.

VARIABLES:

EVENTOS_ODS        : dict - 3 preguntas ODS con opciones
n1, n2             : str  - Nombres de jugadores
cell               : int  - Tamaño casilla (36px)
aux                : int  - Espacio entre celdas (4px)
grid_pos           : tuple- Posición centrada
p1, p2             : list - Tableros de cada jugador
ships_p1, ships_p2 : list - Barcos colocados
remaining1, remaining2: int - Casillas restantes
turn               : int  - Turno actual (1 o 2)
winner             : int  - Ganador (1 o 2)

FUNCIONES PRINCIPALES:

juego_multijugador(n1, n2, nombre_carpeta)

    ENTRADA: n1 (str), n2 (str), nombre_carpeta (str)
    RETORNA: None
    ACCIÓN: Ejecuta partida completa 2 jugadores


load_gif_frames(path, size=None)

    ENTRADA: path (str), size (tuple opcional)
    RETORNA: tuple (frames[], duración)


blit_background()

    ACCIÓN: Dibuja fondo animado o estático


show_message(msg, duration_ms, color, y_offset)

    ACCIÓN: Muestra mensaje temporal


placement_phase(player_num)

    ENTRADA: player_num (int 1 o 2)
    RETORNA: tuple (tablero, lista_barcos) o None


attack_phase(attacker, defender_board, defender_remaining, is_multicount)

    ENTRADA: attacker (int), defender_board (list), 
             defender_remaining (int), is_multicount (bool)
    RETORNA: tuple (hit, ods_event, remaining)


show_ods_menu(event_key, was_multicount_active)

    ENTRADA: event_key (str "O1","O2","O3"), was_multicount_active (bool)
    RETORNA: bool - True si respuesta correcta


apply_ods_penalty(board, ships_list, count)

    ENTRADA: board (list), ships_list (list), count (int)
    RETORNA: int - Casillas destruidas

FLUJO:

1. Jugador 1 coloca barcos
2. Jugador 2 coloca barcos
3. Combate alternando turnos
4. Eventos ODS: correcta (-3 enemigo) / incorrecta (-2 propio)
5. Victoria cuando remaining <= 0


                         14. MÓDULO: network.py
              (Modo LAN - PROTOCOLO JSON DETALLADO)

DESCRIPCIÓN:
Modo multijugador en red local usando sockets TCP y protocolo JSON.

                    CONSTANTES DE RED

PUERTO_DEFAULT    = 5555    # Puerto TCP por defecto
BUFFER_SIZE       = 4096    # Tamaño del buffer de recepción
TIMEOUT_CONEXION  = 60      # Timeout en segundos

TIPOS DE MENSAJE (Protocolo de comunicación):

MSG_CONEXION   = "conexion"    # Intercambio inicial de nombres
MSG_DISPARO    = "disparo"     # Coordenadas de ataque
MSG_RESULTADO  = "resultado"   # Respuesta (tocado/agua)
MSG_TURNO      = "turno"       # Control de turnos
MSG_FIN_JUEGO  = "fin_juego"   # Señal de fin
MSG_LISTO      = "listo"       # Colocación completada
MSG_TABLERO    = "tablero"     # Estado del tablero
MSG_ERROR      = "error"       # Mensaje de error


                    ESTRUCTURA DE MENSAJES JSON

Todos los mensajes siguen el formato:
{
    "tipo": "<TIPO_MENSAJE>",
    "datos": { <DATOS_ESPECÍFICOS> }
}

EJEMPLOS DE MENSAJES:

1. MSG_CONEXION - Intercambio de nombres:
   Envío:    {"tipo": "conexion", "datos": {"nombre": "Jugador1"}}
   Respuesta:{"tipo": "conexion", "datos": {"nombre": "Jugador2"}}

2. MSG_LISTO - Señal de barcos colocados:
   {"tipo": "listo", "datos": {}}

3. MSG_DISPARO - Envío de ataque:
   {"tipo": "disparo", "datos": {"fila": 3, "columna": 7}}

4. MSG_RESULTADO - Respuesta al disparo:
   Impacto: {"tipo": "resultado", "datos": {"resultado": "tocado"}}
   Fallo:   {"tipo": "resultado", "datos": {"resultado": "agua"}}

5. MSG_ERROR - Mensaje de error:
   {"tipo": "error", "datos": {"error": "Mensaje inválido"}}


                    FUNCIONES DE RED (Detalle)


crear_mensaje(tipo, datos=None)

    ENTRADA:
        tipo  : str  - Tipo de mensaje
        datos : dict - Datos del mensaje (default {})
    
    RETORNA: dict - {"tipo": tipo, "datos": datos}
    
    EJEMPLO:
        msg = crear_mensaje(MSG_DISPARO, {'fila': 5, 'columna': 3})
        # {'tipo': 'disparo', 'datos': {'fila': 5, 'columna': 3}}


mensaje_a_bytes(mensaje)

    ENTRADA: mensaje (dict)
    RETORNA: bytes - JSON codificado UTF-8
    
    PROCESO:
    1. Extrae 'tipo' y 'datos'
    2. json.dumps() → string JSON
    3. .encode('utf-8') → bytes


mensaje_desde_json(json_str)

    ENTRADA: json_str (str)
    RETORNA: dict - Mensaje parseado o mensaje de error
    
    MANEJO DE ERRORES:
    Retorna {'tipo': 'error', 'datos': {'error': 'Mensaje inválido'}}


obtener_ip_local()

    ENTRADA: Ninguna
    RETORNA: str - IP local de la máquina
    
    PROCESO:
    1. Crea socket UDP temporal
    2. Conecta a 8.8.8.8:80 (sin enviar datos)
    3. Obtiene IP local
    4. Retorna IP (o "127.0.0.1" si falla)


enviar_mensaje(sock, mensaje)

    ENTRADA: sock (socket), mensaje (dict)
    RETORNA: bool - True si exitoso
    
    PROTOCOLO DE ENVÍO:
    1. Convierte mensaje a bytes (JSON UTF-8)
    2. Envía 4 bytes con LONGITUD (big-endian)
    3. Envía datos del mensaje
    
    FORMATO DE TRAMA:
    [4 bytes: longitud][N bytes: datos JSON]


recibir_mensaje(sock)

    ENTRADA: sock (socket)
    RETORNA: dict o None
    
    PROTOCOLO DE RECEPCIÓN:
    1. Lee 4 bytes (longitud)
    2. Convierte a entero (big-endian)
    3. Lee exactamente esa cantidad de bytes
    4. Decodifica UTF-8 y parsea JSON

                    FLUJO DE COMUNICACIÓN

FASE 1: ESTABLECIMIENTO DE CONEXIÓN

SERVIDOR:
1. socket.socket(AF_INET, SOCK_STREAM)
2. setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
3. bind(('', PUERTO_DEFAULT))
4. listen(1)
5. sock, addr = accept()
6. Envía MSG_CONEXION con nombre
7. Recibe MSG_CONEXION con nombre oponente

CLIENTE:
1. socket.socket(AF_INET, SOCK_STREAM)
2. connect((ip_servidor, puerto))
3. Recibe MSG_CONEXION del servidor
4. Envía MSG_CONEXION con nombre


FASE 2: SINCRONIZACIÓN DE COLOCACIÓN

Ambos jugadores:
1. Colocan barcos localmente
2. Envían MSG_LISTO
3. Esperan MSG_LISTO del oponente


FASE 3: COMBATE POR TURNOS


ATACANTE (mi_turno = True):
1. Click en casilla (r, c)
2. Envía MSG_DISPARO con fila y columna
3. Espera MSG_RESULTADO
4. Procesa 'tocado' o 'agua'
5. mi_turno = False

DEFENSOR (mi_turno = False):
1. Recibe MSG_DISPARO
2. Verifica impacto en mi_tablero[r][c]
3. Envía MSG_RESULTADO
4. mi_turno = True

                    VARIABLES DE network.py

CONEXIÓN:

sock           : socket - Socket activo
es_servidor    : bool   - True=host, False=cliente
ip_servidor    : str    - IP del servidor (solo cliente)
puerto         : int    - Puerto TCP (default 5555)
nombre_local   : str    - Nombre del jugador local
nombre_remoto  : str    - Nombre del oponente
conectado      : bool   - Estado de conexión

TABLEROS:

mi_tablero      : list - Tablero propio (10x10)
tablero_enemigo : list - Tablero de ataques (10x10)
mi_ships        : list - Barcos [(r,c,lon,orient,symbol),...]

ESTADO:

mi_turno          : bool - True si es mi turno
winner            : str  - Nombre del ganador
game_over         : bool - True cuando hay ganador
mi_remaining      : int  - Casillas propias (inicia 20)
enemigo_remaining : int  - Casillas enemigas (inicia 20)

                    FUNCIONES DE JUEGO EN network.py

juego_en_red(es_servidor, ip_servidor, puerto, nombre_local, nombre_carpeta)

    ENTRADA:
        es_servidor    : bool
        ip_servidor    : str
        puerto         : int
        nombre_local   : str
        nombre_carpeta : str
    RETORNA: None


menu_lan()

    RETORNA: tuple (es_servidor, ip, puerto, nombre) o None


input_ip_dialog()

    RETORNA: str (IP) o None


Funciones internas:

show_message()              - Mensaje temporal
obtener_casilla_tablero()   - Mouse a casilla
empty_board()               - Tablero vacío
can_place()                 - Validar posición
place_ship()                - Colocar barco
dibujar_tablero_principal() - Dibuja tablero grande
dibujar_tablero_ataque()    - Dibuja tablero mini
dibujar_preview_barco()     - Previsualización
blit_menu_background()      - Fondo animado menú
blit_game_background()      - Fondo del juego
placement_phase()           - Fase de colocación


                    DIAGRAMA DE SECUENCIA - PARTIDA LAN


SERVIDOR                              CLIENTE
   |                                     |
   | <---- Conexión TCP ------------------
   |                                     |
   | --- MSG_CONEXION {nombre} --------> |
   | <--- MSG_CONEXION {nombre} -------- |
   |                                     |
   | [Colocación de barcos]              |
   | [Colocación de barcos]              |
   |                                     |
   | --- MSG_LISTO {} -----------------> |
   | <--- MSG_LISTO {} ----------------- |
   |                                     |
   | [SERVIDOR ATACA PRIMERO]            |
   |                                     |
   | --- MSG_DISPARO {fila, col} ------> |
   | <--- MSG_RESULTADO {resultado} ---- |
   |                                     |
   | [CLIENTE ATACA]                     |
   |                                     |
   | <--- MSG_DISPARO {fila, col} ------ |
   | --- MSG_RESULTADO {resultado} ----> |
   |                                     |
   | [Continúa hasta remaining <= 0]     |
   |                                     |
   | --- Cierre de socket ---------------


                         APÉNDICES


                    DIAGRAMA DE DEPENDENCIAS

                            main.py
                               │
                    ┌──────────┴──────────┐
                    │                     │
                 Intro.py              menu.py
                    │                     │
                 pygame            ┌──────┴──────┐
                                   │             │
                              juego.py    multiplayer.py ──── network.py
                                   │             │                │
                    ┌──────────────┼─────────────┤                │
                    │              │             │                │
              tableros.py    barcos.py    traducciones.py    socket/json
                    │              │             │
                    └──────┬───────┘             │
                           │                     │
                    utilidades.py          persistencia.py
                           │
                    animaciones.py



                    RESUMEN DE ARCHIVOS


┌─────────────────┬────────┬─────────────────────────────────────────┐
│ Archivo         │ Líneas │ Propósito                               │
├─────────────────┼────────┼─────────────────────────────────────────┤
│ main.py         │   12   │ Punto de entrada                        │
│ Intro.py        │   32   │ Pantalla de introducción                │
│ menu.py         │  280   │ Menú principal y navegación             │
│ tableros.py     │   19   │ Estructuras de tableros                 │
│ barcos.py       │   26   │ Lógica de colocación                    │
│ utilidades.py   │  120   │ Funciones auxiliares                    │
│ animaciones.py  │   28   │ Sistema de animaciones                  │
│ persistencia.py │   15   │ Guardado de récords                     │
│ traducciones.py │  220   │ Sistema de idiomas                      │
│ name.py         │   50   │ Entrada de nombres                      │
│ cpu.py          │  110   │ Inteligencia artificial                 │
│ juego.py        │  585   │ Modo Single Player                      │
│ multiplayer.py  │ 1375   │ Modo Local 2 jugadores                  │
│ network.py      │ 1106   │ Modo LAN                                │
└─────────────────┴────────┴─────────────────────────────────────────┘

Total aproximado: ~4000 líneas de código



                    CONTROLES DEL JUEGO


FASE DE COLOCACIÓN (todos los modos):

Click izquierdo  → Colocar barco
Tecla R          → Rotar orientación
Tecla SPACE      → Confirmar colocación (multijugador)

FASE DE COMBATE - SINGLE PLAYER:

Click izquierdo  → Disparar
Tecla SPACE      → Pasar turno al CPU
Tecla M          → Cambiar música
Tecla S          → Debug (mostrar tableros)
Tecla I          → Rendirse

FASE DE COMBATE - MULTIJUGADOR/LAN:

Click izquierdo  → Disparar
Tecla ESC        → Salir

GENERALES:
----------
Tecla ESC        → Salir/Volver

Muchas Gracias, Esperemos le haya gustado :)