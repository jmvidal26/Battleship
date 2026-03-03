"""

ARCHIVOS DE AUDIO REQUERIDOS:
- battleship/multipos.mp3: Música de fase de colocación
- battleship/multib.mp3: Música de fase de combate
- battleship/prueba.mp3: Música de eventos ODS
- battleship/selectmulti.mp3: Sonido de selección
- battleship/hitmulti.mp3: Sonido de acierto
- battleship/missmulti.mp3: Sonido de fallo
- battleship/victory.mp3: Sonido de victoria
- battleship/alarma.mp3: Sonido de alarma
- battleship/multicount.mp3: Sonido de cuenta regresiva

Autor: Reynaldo Bermudez
"""

import pygame
import sys
import traceback
import os
import time
import random

from traducciones import cargar_idioma, trad_ods, trad_mult, trad_barcos

# DEFINICIÓN DE PREGUNTAS ODS
# Cada evento ODS contiene:
# - "pregunta": El texto de la pregunta
# - "opciones": Lista de 3 opciones de respuesta
# - "correcta": Índice de la respuesta correcta (0, 1, o 2)

lang = cargar_idioma()

EVENTOS_ODS = {
    "O1": {
        "pregunta": trad_ods['ods1'][lang],
        "opciones": [trad_ods['res1'][lang], trad_ods['res2'][lang], trad_ods['res3'][lang]],
        "correcta": 2  # Opción C: Fin de la pobreza Buena
    },
    "O2": {
        "pregunta": trad_ods['ods2'][lang],
        "opciones": [trad_ods['res4'][lang], trad_ods['res5'][lang], trad_ods['res6'][lang]],
        "correcta": 1  # Opción B: Igualdad de género Buena
    },
    "O3": {
        "pregunta": trad_ods['ods3'][lang],
        "opciones": [trad_ods['res7'][lang], trad_ods['res8'][lang], trad_ods['res9'][lang]],
        "correcta": 0  # Opción A: Educación de calidad buena
    }
}


def juego_multijugador(n1="Jugador 1", n2="Jugador 2", nombre_carpeta="records"):
    """
    Función principal del modo multijugador.
    
    Parámetros:
    n1 = nombre del jugador 1
    n2 = nombre del jugador 2
    nombre_carpeta = carpeta para guardar records
    """
    
 
    # INICIALIZACIÓN DE PYGAME Y CONFIGURACIÓN DE PANTALLA
  
    
    pygame.init()
    screen = pygame.display.get_surface() or pygame.display.set_mode((1200, 600))
    clock = pygame.time.Clock()
    lang = cargar_idioma()

    # Obtener dimensiones de la pantalla
    ancho, alto = screen.get_size()
    
    # Configuración de la cuadrícula
    cell = 36      # Tamaño de cada celda en píxeles
    aux = 4        # Espacio entre celdas en píxeles
    grid_w = 10 * (cell + aux) - aux  # Ancho total de la cuadrícula
    grid_h = 10 * (cell + aux) - aux  # Alto total de la cuadrícula
    grid_pos = (ancho // 2 - grid_w // 2, alto // 2 - grid_h // 2)  # Posición centrada

    # Evento personalizado para el sistema de audio
    MULTICOUNT_EVENT = pygame.USEREVENT + 1


    # CARGA DE RECURSOS GRÁFICOS
   
    # Cargar imagen de casilla
    try:
        casilla_img = pygame.image.load("battleship/casilla.png").convert_alpha()
        casilla_img = pygame.transform.scale(casilla_img, (cell, cell))
    except Exception:
        casilla_img = None

    # Variables para el fondo animado/estático
    fondo = None
    fondo_frames = None
    frame_duration = 100
    fondo_index = 0
    fondo_last = 0

    def load_gif_frames(path, size=None):
        """
        Carga los frames de un GIF animado usando Pillow.
        
        Parámetros:
       
        path : Ruta al archivo GIF
        size : tuple, opcional
            Tamaño (ancho, alto) para redimensionar los frames
        
        Retorna: lista de frames como superficies pygame, duración promedio entre frames
        """
        from PIL import Image, ImageSequence
        im = Image.open(path)
        frames = []
        durations = []
        for frame in ImageSequence.Iterator(im):
            f = frame.convert("RGBA")
            if size: 
                f = f.resize(size, Image.LANCZOS)
            data = f.tobytes()
            surf = pygame.image.fromstring(data, f.size, "RGBA").convert_alpha()
            frames.append(surf)
            durations.append(frame.info.get("duration", 100))
        avg = int(sum(durations) / len(durations)) if durations else 100
        return frames, avg

    # Intentar cargar fondo animado GIF
    try:
        from PIL import Image
        gif_path = "battleship/fondomulti.gif"
        fondo_frames, frame_duration = load_gif_frames(gif_path, (ancho, alto))
        fondo_last = pygame.time.get_ticks()
    except Exception:
        fondo_frames = None

    # Si no hay GIF, intentar cargar imagen estática
    if not fondo_frames:
        candidates = ["battleship/fondomulti.png", "battleship/fondomulti.jpg", 
                     "battleship/Multiplayerbattle.gif", "battleship/fondo.png"]
        for path in candidates:
            try:
                fondo = pygame.image.load(path)
                fondo = pygame.transform.scale(fondo, (ancho, alto)).convert()
                break
            except Exception:
                fondo = None

    def blit_background():
        """
        Dibuja el fondo en la pantalla.
        Soporta (GIF) y estáticos.
        Si no hay fondo cargado, usa un color sólido.
        """
        nonlocal fondo_index, fondo_last
        if fondo_frames:
            now = pygame.time.get_ticks() #now: variable que se encarga de obtener el tiempo actual en milisegundos
            if now - fondo_last >= frame_duration:
                fondo_index = (fondo_index + 1) % len(fondo_frames)
                fondo_last = now
            screen.blit(fondo_frames[fondo_index], (0, 0))
        elif fondo:
            screen.blit(fondo, (0, 0))
        else:
            screen.fill((10, 10, 50))

  
    # INICIALIZACIÓN DEL SISTEMA DE AUDIO
   
    
    try:
        pygame.mixer.init()
    except Exception:
        pass
    
    # Variables para las rutas y sonidos
    multipos_path = None      # Música de colocación
    multib_path = None        # Música de combate
    prueba_path = None        # Música de eventos ODS
    multicount_sound = None   # Sonido de tension
    alarm_sound = None        # Sonido de alarma
    selectmulti_sound = None  # Sonido de selección
    missmulti_sound = None    # Sonido de fallo
    hitmulti_sound = None     # Sonido de acierto
    victory_sound = None      # Sonido de victoria
    
    # Cargar música de colocación
    try:
        multipos_path = "battleship/multipos.mp3"
        _ = pygame.mixer.Sound(multipos_path)
    except Exception:
        multipos_path = None
    
    # Cargar música de combate
    try:
        multib_path = "battleship/multib.mp3"
        _ = pygame.mixer.Sound(multib_path)
    except Exception:
        multib_path = None
    
    # Cargar música de eventos ODS
    try:
        prueba_path = "battleship/prueba.mp3"
        _ = pygame.mixer.Sound(prueba_path)
    except Exception:
        prueba_path = None
    
    # Cargar efectos de sonido
    try:
        multicount_sound = pygame.mixer.Sound("battleship/multicount.mp3")
        multicount_sound.set_volume(0.6)
    except Exception:
        multicount_sound = None
    
    try:
        alarm_sound = pygame.mixer.Sound("battleship/alarma.mp3")
        alarm_sound.set_volume(0.6)
    except Exception:
        alarm_sound = None
    
    try:
        selectmulti_sound = pygame.mixer.Sound("battleship/selectmulti.mp3")
    except Exception:
        selectmulti_sound = None
    
    try:
        missmulti_sound = pygame.mixer.Sound("battleship/missmulti.mp3")
    except Exception:
        missmulti_sound = None
    
    try:
        hitmulti_sound = pygame.mixer.Sound("battleship/hitmulti.mp3")
    except Exception:
        hitmulti_sound = None
    
    try:
        victory_sound = pygame.mixer.Sound("battleship/victory.mp3")
    except Exception:
        victory_sound = None

    
    # CARGA DE FUENTES
    
    
    try:
        font = pygame.font.Font("battleship/Pixel Georgia Bold.ttf", 28)
        font_small = pygame.font.Font("battleship/Pixel Georgia Bold.ttf", 20)
        font_large = pygame.font.Font("battleship/Pixel Georgia Bold.ttf", 36)
    except Exception:
        try:
            font = pygame.font.SysFont("Pixel Georgia Bold", 28)
            font_small = pygame.font.SysFont("Pixel Georgia Bold", 20)
            font_large = pygame.font.SysFont("Pixel Georgia Bold", 36)
        except Exception:
            font = pygame.font.SysFont("Arial", 28)
            font_small = pygame.font.SysFont("Arial", 20)
            font_large = pygame.font.SysFont("Arial", 36)

    
    # FUNCIONES DE UTILIDAD
    

    def show_message(msg, duration_ms=800, color=(255, 255, 255), y_offset=0):
        """
        Muestra un mensaje centrado en pantalla durante un tiempo determinado.
        
        Parámetros:
        -----------
        msg : Texto a mostrar
        duration_ms : Duración en milisegundos (default: 800)
        color : Color RGB del texto (default: blanco)
        y_offset : Desplazamiento vertical desde el centro (default: 0)
        """
        start = pygame.time.get_ticks()
        surf_text = font.render(msg, True, color)
        while pygame.time.get_ticks() - start < duration_ms:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT: #Salir del juego si se cierra la ventana
                    pygame.quit()
                    sys.exit()
                elif ev.type == MULTICOUNT_EVENT:
                    try:
                        if multicount_sound:
                            multicount_sound.play()
                    except Exception:
                        pass
                    try:
                        pygame.time.set_timer(MULTICOUNT_EVENT, 0)
                    except Exception:
                        pass
            blit_background()
            y = alto // 2 - surf_text.get_height() // 2 + y_offset
            screen.blit(surf_text, (ancho // 2 - surf_text.get_width() // 2, y))
            pygame.display.flip()
            clock.tick(60)

    
    # CARGA DE SPRITES DE BARCOS
   
    
    try:
        img_sub = pygame.image.load("battleship/subma1.png").convert_alpha()
        img_des = pygame.image.load("battleship/desc.png").convert_alpha()
        img_porta = pygame.image.load("battleship/portA.png").convert_alpha()
        img_aco = pygame.image.load("battleship/acora1.png").convert_alpha()
        img_hit = pygame.image.load("battleship/r1.png").convert_alpha()
        img_map = {
            'd': img_des,
            's': img_sub,
            'a': img_aco,
            'p': img_porta,
        }
    except Exception:
        img_map = {}

 
    # INICIALIZACIÓN DE TABLEROS Y ESTRUCTURAS DE DATOS
   
    def empty_board():
        """
        Crea un tablero vacío de 10x10.
        
        Retorna:
        --------
        list
            Matriz 10x10 con todas las celdas inicializadas en "-"
        
        Símbolos del tablero:
        - "-": Celda vacía
        - "d": Destructor
        - "s": Submarino
        - "a": Acorazado
        - "p": Portaaviones
        - "X": Impacto (barco tocado)
        - "F": Fallo (agua)
        - "O1", "O2", "O3": Eventos ODS
        """
        return [["-" for _ in range(10)] for _ in range(10)]

    # Tableros de ambos jugadores
    p1 = empty_board()  # Tablero del Jugador 1
    p2 = empty_board()  # Tablero del Jugador 2
    
    # Listas para almacenar información de barcos colocados
    # Cada elemento es una tupla: (fila, columna, longitud, orientación, símbolo)
    ships_p1 = []
    ships_p2 = []

    # Plantilla de barcos disponibles: (símbolo, cantidad, longitud)
    barcos_template = [
        ("D", 4, 1),  # 4 Destructores de longitud 1
        ("S", 3, 2),  # 3 Submarinos de longitud 2
        ("A", 2, 3),  # 2 Acorazados de longitud 3
        ("P", 1, 4),  # 1 Portaaviones de longitud 4
    ]

   
    # FUNCIONES AUXILIARES PARA GRÁFICOS
    

    def make_transparent(surface, alpha):
        """
        Crea una copia de una superficie con transparencia aplicada.
        
        Parámetros:
        surface : pygame.Surface
            Superficie original
        alpha : int
            Valor de transparencia (0-255, donde 0 es completamente transparente)
        
        Retorna:
        pygame.Surface
            Copia de la superficie con transparencia
        """
        surf_copy = surface.copy()
        surf_copy.set_alpha(alpha)
        return surf_copy

    def tint_red(surface):
        """
        Aplica un tinte rojo a una superficie para indicar posición inválida.
        
        Parámetros:
        surface : pygame.Surface
            Superficie a teñir
        
        Retorna:
        pygame.Surface
            Superficie con tinte rojo aplicado
        """
        surf_copy = surface.copy()
        surf_copy.fill((255, 0, 0, 100), special_flags=pygame.BLEND_RGBA_MULT)
        return surf_copy

    def get_cell_from_mouse(mx, my):
        """
        Convierte coordenadas del mouse a posición de celda en el tablero.
        
        Parámetros:
        mx : Coordenada X del mouse
        my : Coordenada Y del mouse
        
        Retorna:
        tuple o None
            (fila, columna) si el mouse está dentro del tablero, None si está fuera
        """
        x0, y0 = grid_pos
        if mx < x0 or my < y0:
            return None
        if mx > x0 + grid_w or my > y0 + grid_h:
            return None
        c = (mx - x0) // (cell + aux)
        r = (my - y0) // (cell + aux)
        if 0 <= r < 10 and 0 <= c < 10:
            return (r, c)
        return None

    
    # FUNCIONES DE DIBUJO
    

    def draw_board(board, show_ships=False):
        """
        Dibuja el tablero de juego en la pantalla.
        
        Parámetros:
        board : list
            Matriz 10x10 del tablero a dibujar
        show_ships : bool
            Si es True, muestra los barcos. Si es False, los oculta (para ataques)
        """
        x0, y0 = grid_pos
        
        # Dibujar marco del tablero
        pad = 6 # Padding alrededor del tablero
        bg_rect = pygame.Rect(x0 - pad, y0 - pad, grid_w + pad * 2, grid_h + pad * 2)
        pygame.draw.rect(screen, (255, 255, 255), bg_rect)
        pygame.draw.rect(screen, (0, 0, 0), bg_rect, 2)
        
        # Dibujar cada celda
        for r in range(10):
            for c in range(10):
                x = x0 + c * (cell + aux)
                y = y0 + r * (cell + aux)
                rect = pygame.Rect(x, y, cell, cell)
                
                # Dibujar imagen de casilla o rectángulo azul
                if casilla_img:
                    screen.blit(casilla_img, (x, y))
                else:
                    pygame.draw.rect(screen, (30, 144, 255), rect)
                pygame.draw.rect(screen, (0, 0, 0), rect, 1)
                
                val = board[r][c]
                
                # Dibujar marcadores de impacto/fallo
                if val == "X":
                    # Cruz roja para impacto
                    pygame.draw.line(screen, (255, 0, 0), (x + 4, y + 4), 
                                   (x + cell - 4, y + cell - 4), 3)
                    pygame.draw.line(screen, (255, 0, 0), (x + cell - 4, y + 4), 
                                   (x + 4, y + cell - 4), 3)
                elif val == "F":
                    # Círculo gris para fallo
                    pygame.draw.circle(screen, (200, 200, 200), 
                                      (x + cell // 2, y + cell // 2), 6)
                elif show_ships and val not in ("-", "O1", "O2", "O3"):
                    # Fallback si no hay sprites
                    if val not in img_map:
                        pygame.draw.rect(screen, (200, 200, 0), rect.inflate(-6, -6))

    def draw_ships_from_list(ships_list):
        """
        Dibuja los barcos en el tablero basándose en una lista de barcos.
        Parámetros:
        ships_list : Lista de tuplas (fila, columna, longitud, orientación, símbolo)
        """
        x0, y0 = grid_pos
        for ship in ships_list:
            r, c, length, orient, symbol = ship
            img = img_map.get(symbol)
            
            if img:
                if orient == "horizontal":
                    total_width = cell * length + aux * (length - 1)
                    surf = pygame.transform.scale(img, (total_width, cell))
                    x = x0 + c * (cell + aux)
                    y = y0 + r * (cell + aux)
                    screen.blit(surf, (x, y))
                else:
                    total_height = cell * length + aux * (length - 1)
                    surf = pygame.transform.scale(img, (total_height, cell))
                    surf = pygame.transform.rotate(surf, 90)
                    x = x0 + c * (cell + aux)
                    y = y0 + r * (cell + aux)
                    screen.blit(surf, (x, y))
            else:
                # Fallback sin imagen
                if orient == "horizontal":
                    total_width = cell * length + aux * (length - 1)
                    x = x0 + c * (cell + aux)
                    y = y0 + r * (cell + aux)
                    pygame.draw.rect(screen, (200, 200, 0), 
                                   pygame.Rect(x, y, total_width, cell))
                else:
                    total_height = cell * length + aux * (length - 1)
                    x = x0 + c * (cell + aux)
                    y = y0 + r * (cell + aux)
                    pygame.draw.rect(screen, (200, 200, 0), 
                                   pygame.Rect(x, y, cell, total_height))

    def draw_ship_preview(r, c, length, orient, symbol, can_place_here):
        """
        Dibuja una previsualización transparente del barco en la posición del cursor.
        
        Parámetros:
        r : Fila de la celda
        c : Columna de la celda
        length : Longitud del barco
        orient : Orientación ("horizontal" o "vertical")
        symbol : Símbolo del tipo de barco
        can_place_here : bool
            Si True, muestra previsualización normal.
            Si False, muestra previsualización teñida de rojo.
        """
        x0, y0 = grid_pos
        img = img_map.get(symbol)
        
        if img:
            if orient == "horizontal":
                total_width = cell * length + aux * (length - 1)
                surf = pygame.transform.scale(img, (total_width, cell))
            else:
                total_height = cell * length + aux * (length - 1)
                surf = pygame.transform.scale(img, (total_height, cell))
                surf = pygame.transform.rotate(surf, 90)
            
            # Aplicar transparencia
            surf = make_transparent(surf, 150)
            
            # Teñir de rojo si no se puede colocar
            if not can_place_here:
                surf = tint_red(surf)
            
            x = x0 + c * (cell + aux)
            y = y0 + r * (cell + aux)
            screen.blit(surf, (x, y))
        else:
            # Fallback sin imagen
            if orient == "horizontal":
                total_width = cell * length + aux * (length - 1)
                x = x0 + c * (cell + aux)
                y = y0 + r * (cell + aux)
                color = (100, 100, 0, 150) if can_place_here else (150, 0, 0, 150)
                preview_surf = pygame.Surface((total_width, cell), pygame.SRCALPHA)
                preview_surf.fill(color)
                screen.blit(preview_surf, (x, y))
            else:
                total_height = cell * length + aux * (length - 1)
                x = x0 + c * (cell + aux)
                y = y0 + r * (cell + aux)
                color = (100, 100, 0, 150) if can_place_here else (150, 0, 0, 150)
                preview_surf = pygame.Surface((cell, total_height), pygame.SRCALPHA)
                preview_surf.fill(color)
                screen.blit(preview_surf, (x, y))

    
    # FUNCIONES DE LÓGICA DE COLOCACIÓN
   
    def can_place(board, r, c, length, orient):
        """
        Verifica si un barco puede ser colocado en la posición especificada.
        
        Parámetros:
        board : Tablero donde se verificará la colocación
        r : Fila inicial
        c : Columna inicial
        length : Longitud del barco
        orient : Orientación ("horizontal" o "vertical")
        
        Retorna:
        bool
            True si se puede colocar, False si hay colisión o está fuera de límites
        """
        if orient == "horizontal":
            if c + length > 10:
                return False
            for i in range(length):
                if board[r][c + i] != "-":
                    return False
            return True
        else:
            if r + length > 10:
                return False
            for i in range(length):
                if board[r + i][c] != "-":
                    return False
            return True

    def place_ship(board, ships_list, r, c, length, orient, symbol):
        """
        Coloca un barco en el tablero y lo registra en la lista de barcos.
        
        Parámetros:
        board : list
            Tablero donde se colocará el barco
        ships_list : list
            Lista donde se registrará el barco
        r : int
            Fila inicial
        c : int
            Columna inicial
        length : int
            Longitud del barco
        orient : str
            Orientación ("horizontal" o "vertical")
        symbol : str
            Símbolo del tipo de barco
        """
        if orient == "horizontal":
            for i in range(length):
                board[r][c + i] = symbol
        else:
            for i in range(length):
                board[r + i][c] = symbol
        ships_list.append((r, c, length, orient, symbol))

    
    # SISTEMA DE EVENTOS ODS
   

    def place_ods_events(board):
        """
        Coloca 3 eventos ODS aleatorios en el tablero.
        Los eventos se colocan en celdas vacías ("-") sin afectar los barcos.
        
        Parámetros:
        board : list
            Tablero donde se colocarán los eventos
        
        Proceso:
        1. Busca todas las celdas vacías en el tablero
        2. Selecciona 3 celdas aleatorias
        3. Asigna un evento ODS diferente a cada celda (O1, O2, O3)
        """
        # Encontrar todas las celdas vacías
        empty_cells = []
        for r in range(10):
            for c in range(10):
                if board[r][c] == "-":
                    empty_cells.append((r, c)) # Agregar celda vacía a la lista
        
        # Seleccionar 3 celdas aleatorias para los eventos ODS
        if len(empty_cells) >= 3:
            selected = random.sample(empty_cells, 3)
            ods_types = ["O1", "O2", "O3"]
            for i, (r, c) in enumerate(selected):
                board[r][c] = ods_types[i]

    def show_ods_menu(ods_type, was_multicount_playing=False):
        """
        Muestra el menú de pregunta ODS con estética bonita.
        
        Parámetros:
        -----------
        ods_type : str
            Tipo de evento ODS ("O1", "O2", o "O3")
        was_multicount_playing : bool
            Indica si multicount se estaba reproduciendo antes del evento ODS
        
        Retorna:
        --------
        bool
            True si el jugador respondió correctamente, False si no
        
       
        """
        # Obtener datos del evento ODS
        evento = EVENTOS_ODS[ods_type]
        pregunta = evento["pregunta"]
        opciones = evento["opciones"]
        correcta = evento["correcta"]
        
        
        # GESTIÓN DE AUDIO: Detener todo y reproducir música de evento ODS
        
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        try:
            pygame.mixer.stop()  # Detiene todos los canales de sonido
        except Exception:
            pass
        
        # Reproducir música de eventos ODS
        try:
            if prueba_path:
                pygame.mixer.music.load(prueba_path)
                pygame.mixer.music.set_volume(0.5)
                pygame.mixer.music.play(-1)  # Loop infinito
        except Exception:
            pass
        
      
        # CONFIGURACIÓN VISUAL DEL MENÚ
        
        
        # Dimensiones del menú (grande y centrado)
        menu_width = 700
        menu_height = 400
        menu_x = ancho // 2 - menu_width // 2
        menu_y = alto // 2 - menu_height // 2
        
        # Colores del menú
        COLOR_FONDO = (20, 30, 60)           # Azul oscuro
        COLOR_BORDE = (100, 150, 255)        # Azul claro
        COLOR_TITULO = (255, 215, 0)         # Dorado
        COLOR_PREGUNTA = (255, 255, 255)     # Blanco
        COLOR_OPCION_NORMAL = (60, 80, 120)  # Azul medio
        COLOR_OPCION_HOVER = (80, 120, 180)  # Azul claro (hover)
        COLOR_TEXTO_OPCION = (255, 255, 255) # Blanco
        
        # Dimensiones de botones de opción
        btn_width = 600
        btn_height = 50
        btn_spacing = 15
        
        # Posición inicial de botones
        btn_start_y = menu_y + 180
        
        # Crear rectángulos de botones
        botones = []
        letras = ["A", "B", "C"]
        for i in range(3):
            btn_x = ancho // 2 - btn_width // 2
            btn_y = btn_start_y + i * (btn_height + btn_spacing)
            botones.append(pygame.Rect(btn_x, btn_y, btn_width, btn_height))
        
        
        # BUCLE DEL MENÚ ODS
        
        running_menu = True
        resultado = None
        
        while running_menu:
            # Obtener posición del mouse para efecto hover
            mx, my = pygame.mouse.get_pos()
            
            # Procesar eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Verificar si se hizo clic en algún botón
                    for i, btn in enumerate(botones):
                        if btn.collidepoint(mx, my):
                            resultado = (i == correcta)
                            running_menu = False
                            break
            
           
            # DIBUJO DEL MENÚ
            
            
            # Dibujar fondo del juego (difuminado/oscurecido)
            blit_background()
            
            # Overlay oscuro semi-transparente
            overlay = pygame.Surface((ancho, alto), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            # Dibujar caja del menú con borde redondeado simulado
            # Sombra
            shadow_rect = pygame.Rect(menu_x + 5, menu_y + 5, menu_width, menu_height)
            pygame.draw.rect(screen, (0, 0, 0), shadow_rect, border_radius=15)
            
            # Fondo del menú
            menu_rect = pygame.Rect(menu_x, menu_y, menu_width, menu_height)
            pygame.draw.rect(screen, COLOR_FONDO, menu_rect, border_radius=15)
            
            # Borde del menú
            pygame.draw.rect(screen, COLOR_BORDE, menu_rect, 4, border_radius=15)
            
            # Barra de título decorativa
            title_bar = pygame.Rect(menu_x, menu_y, menu_width, 60)
            pygame.draw.rect(screen, COLOR_BORDE, title_bar, border_radius=15)
            pygame.draw.rect(screen, COLOR_FONDO, 
                           pygame.Rect(menu_x, menu_y + 30, menu_width, 30))
            
            # Título "EVENTO ODS"
            titulo_surf = font_large.render(trad_ods['titulo'][lang], True, COLOR_TITULO)
            titulo_x = ancho // 2 - titulo_surf.get_width() // 2
            screen.blit(titulo_surf, (titulo_x, menu_y + 15))
            
            # Pregunta (con ajuste de línea si es muy larga)
            # Dividir pregunta en líneas si es necesario
            palabras = pregunta.split()
            lineas = []
            linea_actual = ""
            for palabra in palabras:
                test_linea = linea_actual + " " + palabra if linea_actual else palabra
                test_surf = font.render(test_linea, True, COLOR_PREGUNTA)
                if test_surf.get_width() < menu_width - 40:
                    linea_actual = test_linea
                else:
                    lineas.append(linea_actual)
                    linea_actual = palabra
            if linea_actual:
                lineas.append(linea_actual)
            
            # Dibujar líneas de pregunta
            pregunta_y = menu_y + 80
            for linea in lineas:
                linea_surf = font.render(linea, True, COLOR_PREGUNTA)
                linea_x = ancho // 2 - linea_surf.get_width() // 2
                screen.blit(linea_surf, (linea_x, pregunta_y))
                pregunta_y += 35
            
            # Dibujar botones de opciones
            for i, btn in enumerate(botones):
                # Determinar color según hover
                if btn.collidepoint(mx, my):
                    color_btn = COLOR_OPCION_HOVER
                else:
                    color_btn = COLOR_OPCION_NORMAL
                
                # Dibujar botón con borde redondeado
                pygame.draw.rect(screen, color_btn, btn, border_radius=10)
                pygame.draw.rect(screen, COLOR_BORDE, btn, 2, border_radius=10)
                
                # Texto del botón
                texto_opcion = f"{letras[i]}) {opciones[i]}"
                opcion_surf = font.render(texto_opcion, True, COLOR_TEXTO_OPCION)
                opcion_x = btn.x + 20
                opcion_y = btn.y + btn.height // 2 - opcion_surf.get_height() // 2
                screen.blit(opcion_surf, (opcion_x, opcion_y))
            
            # Instrucción en la parte inferior
            instruccion = font_small.render(trad_ods['respuesta'][lang], True, (180, 180, 180))
            instruccion_x = ancho // 2 - instruccion.get_width() // 2
            screen.blit(instruccion, (instruccion_x, menu_y + menu_height - 35))
            
            pygame.display.flip()
            clock.tick(60)
        
        
        # GESTIÓN DE AUDIO POST-MENÚ: Detener prueba.mp3 y reanudar audio correspondiente
        
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        
        # Si multicount se estaba reproduciendo antes, reanudarlo
        # Si no, reanudar la música de combate normal (multib)
        if was_multicount_playing:
            try:
                if multicount_sound:
                    multicount_sound.play(-1)  # Loop infinito
            except Exception:
                pass
        else:
            try:
                if multib_path:
                    pygame.mixer.music.load(multib_path)
                    pygame.mixer.music.set_volume(0.3)
                    pygame.mixer.music.play(-1)
            except Exception:
                pass
        
        return resultado

    def apply_ods_penalty(board, ships_list, num_to_destroy):
        """
        
        Parámetros:
        -----------
        board : Tablero del jugador afectado
        ships_list : Lista de barcos del jugador afectado
        num_to_destroy : Número de casillas de barco a destruir
        
        Retorna:
        Número de casillas realmente destruidas (puede ser menor si no hay suficientes)
        """
        # Encontrar todas las casillas con barcos no destruidos
        ship_cells = []
        for r in range(10):
            for c in range(10):
                if board[r][c] in ("d", "s", "a", "p"):
                    ship_cells.append((r, c))
        
        # Seleccionar casillas a destruir
        num_to_destroy = min(num_to_destroy, len(ship_cells))
        if num_to_destroy > 0:
            cells_to_destroy = random.sample(ship_cells, num_to_destroy)
            for r, c in cells_to_destroy:
                board[r][c] = "X"
        
        return num_to_destroy


    # FASE DE COLOCACIÓN DE BARCOS

    def placement_phase(player_num, board, ships_list):
        """
        Fase de colocación de barcos para un jugador.
        
        Parámetros:
       
        player_num : Número del jugador (1 o 2)
        board : Tablero del jugador
        ships_list : Lista donde se registrarán los barcos colocados
        
        """
        # Iniciar música de colocación
        try:
            if multipos_path and not pygame.mixer.music.get_busy():
                pygame.mixer.music.load(multipos_path)
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1)
        except Exception:
            pass
        
        # Copiar plantilla de barcos para este jugador
        counts = [(sym, cnt, lon) for (sym, cnt, lon) in barcos_template]
        idx = 0                    # Índice del tipo de barco actual
        orient = "horizontal"      # Orientación actual
        placing = True             # Flag del bucle de colocación
        
        while placing:
            blit_background()
            
            # Mostrar información del jugador
            n_actual = n1 if player_num == 1 else n2
            title = font.render(f"{trad_mult['colocar'][lang]} - {n_actual}", True, (255, 255, 255))
            instr = font.render(trad_mult['controles'][lang], True, (220, 220, 220))
            screen.blit(title, (20, 20))
            screen.blit(instr, (20, 60))

            # Mostrar información del barco actual
            if idx < len(counts):
                sym, cnt, lon = counts[idx]
                status = font.render(f"{trad_barcos[sym][lang]}: {cnt} {trad_mult['rest'][lang]} {lon}", True, (255, 255, 0))
                screen.blit(status, (20, 100))

            # Dibujar tablero y barcos colocados
            draw_board(board, show_ships=True)
            draw_ships_from_list(ships_list)

            # PREVISUALIZACIÓN DEL BARCO
            if idx < len(counts):
                sym, cnt, lon = counts[idx]
                if cnt > 0:
                    mx, my = pygame.mouse.get_pos()
                    cell_pos = get_cell_from_mouse(mx, my)
                    if cell_pos:
                        r, c = cell_pos
                        can_place_here = can_place(board, r, c, lon, orient)
                        draw_ship_preview(r, c, lon, orient, sym.lower(), can_place_here)

            # Procesar eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # Registrar abandono
                        try:
                            ruta_archivo = os.path.join(nombre_carpeta, 
                                                       "historial_mj.txt")
                            with open(ruta_archivo, "a") as f:
                                ahora = time.strftime("%Y-%m-%d %H:%M:%S", 
                                                     time.localtime())
                                f.write(f"{ahora}|{n_actual}|abandono\n")
                        except Exception:
                            pass
                        pygame.quit()
                        sys.exit()
                    if event.key == pygame.K_r:
                        # Rotar orientación
                        orient = "vertical" if orient == "horizontal" else "horizontal"
                    
                    if event.key == pygame.K_SPACE:
                        # Verificar si todos los barcos están colocados
                        all_placed = all(cnt == 0 for (_, cnt, _) in counts)
                        if all_placed:
                            placing = False
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if idx < len(counts):
                        mx, my = pygame.mouse.get_pos()
                        cell_pos = get_cell_from_mouse(mx, my)
                        if cell_pos:
                            r, c = cell_pos
                            sym, cnt, lon = counts[idx]
                            if cnt > 0 and can_place(board, r, c, lon, orient):
                                # Colocar barco
                                place_ship(board, ships_list, r, c, lon, orient, sym.lower())
                                counts[idx] = (sym, cnt - 1, lon)
                                
                                # Reproducir sonido de selección
                                try:
                                    if selectmulti_sound:
                                        selectmulti_sound.play()
                                except Exception:
                                    pass
                                
                                # Avanzar al siguiente tipo si se acabaron
                                if counts[idx][1] == 0 and idx + 1 < len(counts):
                                    idx += 1

            pygame.display.flip()
            clock.tick(30)

    
    # EJECUCIÓN DE LA FASE DE COLOCACIÓN
    
    
    # Jugador 1 coloca sus barcos
    placement_phase(1, p1, ships_p1)
    show_message(f"{trad_mult['turno1'][lang]}{n2}{trad_mult['turno2'][lang]}", duration_ms=2000)
    
    # Jugador 2 coloca sus barcos
    placement_phase(2, p2, ships_p2)

    
    # COLOCACIÓN DE EVENTOS ODS EN AMBOS TABLEROS
    
    
    place_ods_events(p1)  # Eventos ODS en tablero del Jugador 1
    place_ods_events(p2)  # Eventos ODS en tablero del Jugador 2

    
    # PREPARACIÓN DE LA FASE DE COMBATE
    
    
    # Detener música de colocación
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass

    # Iniciar música de combate
    try:
        if multib_path:
            pygame.mixer.music.load(multib_path)
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)
    except Exception:
        pass

    # Calcular casillas de barco restantes para cada jugador
    # Total = suma de (longitud * cantidad) para todos los tipos de barco
    remaining1 = sum(lon * cnt for (_, cnt, lon) in barcos_template)
    remaining2 = remaining1

    # Variables de estado del juego
    turn = 1                      # Turno actual (1 o 2)
    winner = None                 # Ganador (None mientras no haya)
    multicount_played = False     # Flag para el sonido de advertencia
    multicount_scheduled = False  # Flag para el timer de multicount

    
    # FASE DE ATAQUE
   

    def attack_phase(attacker, defender_board, defender_remaining, is_multicount_active=False):
        """
        Fase de ataque de un jugador.
        
        Parámetros:
        attacker : Número del jugador atacante (1 o 2)
        defender_board : Tablero del jugador defensor
        defender_remaining : Casillas de barco restantes del defensor
        is_multicount_active : Indica si multicount está activo (para eventos ODS)
        
        Retorna:
        tupla de (hit, ods_event, new_remaining)
            - hit: True si acertó un barco, False si falló
            - ods_event: Tipo de evento ODS activado o None
            - new_remaining: Nuevo conteo de casillas restantes del defensor
        """
        attacking = True
        n_atacante = n1 if attacker == 1 else n2
        
        while attacking:
            blit_background()
            title = font.render(f"{trad_mult['atq'][lang]} {n_atacante}", True, (255, 255, 255))
            screen.blit(title, (20, 20))

            # Dibujar tablero del defensor (sin mostrar barcos)
            draw_board(defender_board, show_ships=False)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == MULTICOUNT_EVENT:
                    try:
                        if multicount_sound:
                            multicount_sound.play(-1)
                    except Exception:
                        pass
                    try:
                        pygame.time.set_timer(MULTICOUNT_EVENT, 0)
                    except Exception:
                        pass
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        # Registrar abandono
                        try:
                            ruta_archivo = os.path.join(nombre_carpeta, 
                                                       "historial_mj.txt")
                            with open(ruta_archivo, "a") as f:
                                ahora = time.strftime("%Y-%m-%d %H:%M:%S", 
                                                     time.localtime())
                                f.write(f"{ahora}|{n_atacante}|cancelado\n")
                        except Exception:
                            pass
                        pygame.quit()
                        sys.exit()

                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = pygame.mouse.get_pos()
                    x0, y0 = grid_pos
                    
                    # Verificar si el clic está dentro del tablero
                    if (x0 <= mx <= x0 + 10 * (cell + aux) and 
                        y0 <= my <= y0 + 10 * (cell + aux)):
                        
                        c = (mx - x0) // (cell + aux)
                        r = (my - y0) // (cell + aux)
                        cur = defender_board[r][c]
                        
                        # Verificar si ya fue atacada
                        if cur in ("X", "F"):
                            continue
                        
                        
                        # VERIFICAR EVENTO ODS
                        
                        if cur in ("O1", "O2", "O3"):
                            # Marcar celda como atacada (fallo visual)
                            defender_board[r][c] = "F"
                            
                            # Mostrar menú ODS y obtener resultado
                            # Pasar el estado de multicount para reanudar correctamente
                            respuesta_correcta = show_ods_menu(cur, is_multicount_active)
                            
                            if respuesta_correcta:
                                # Respuesta correcta: oponente pierde 3 barcos
                                show_message(trad_ods["correcta"][lang], duration_ms=1500, 
                                           color=(0, 255, 0))
                                destroyed = apply_ods_penalty(defender_board, [], 3)
                                return (False, cur, defender_remaining - destroyed)
                            else:
                                # Respuesta incorrecta: atacante pierde 2 barcos
                                show_message(trad_ods["incorrecta"][lang], duration_ms=1500, 
                                           color=(255, 0, 0))
                                # Retornar señal especial para penalizar al atacante
                                return (False, f"{cur}_WRONG", defender_remaining)
                        
                        
                        # ATAQUE NORMAL
                        
                        if cur in ("d", "s", "a", "p"):
                            # Acierto
                            defender_board[r][c] = "X"
                            try:
                                if hitmulti_sound:
                                    hitmulti_sound.play()
                            except Exception:
                                pass
                            show_message(trad_mult["hit"][lang], duration_ms=1000, 
                                       color=(0, 200, 0), y_offset=40)
                            return (True, None, defender_remaining - 1)
                        else:
                            # Fallo (agua)
                            defender_board[r][c] = "F"
                            try:
                                if missmulti_sound:
                                    missmulti_sound.play()
                            except Exception:
                                pass
                            show_message(trad_mult["miss"][lang], duration_ms=1000, 
                                       color=(200, 0, 0), y_offset=40)
                            return (False, None, defender_remaining)
            
            pygame.display.flip()
            clock.tick(30)
        
        return (False, None, defender_remaining)

    
    # BUCLE PRINCIPAL DE COMBATE
   
    
    game_over = False
    
    while not game_over:
        # Mostrar turno actual
        n_turno = n1 if turn == 1 else n2
        show_message(f"{trad_mult['turno_actual'][lang]}{n_turno}", duration_ms=1300)
        
        if turn == 1:
            # Turno del Jugador 1 (ataca tablero del Jugador 2)
            # Pasar el estado de multicount para manejo de eventos ODS
            hit, ods_event, remaining2 = attack_phase(1, p2, remaining2, multicount_played)
            
            # Verificar si el Jugador 1 respondió incorrectamente a un ODS
            if ods_event and "_WRONG" in str(ods_event):
                # Penalizar al Jugador 1 (pierde 2 barcos)
                destroyed = apply_ods_penalty(p1, ships_p1, 2)
                remaining1 -= destroyed
            
            # Verificar sonido de advertencia
            if hit:
                try:
                    if not multicount_played and (remaining2 == 3 or remaining1 == 3):
                        try:
                            pygame.mixer.music.stop()
                        except Exception:
                            pass
                        try:
                            if alarm_sound:
                                alarm_sound.play()
                        except Exception:
                            pass
                        try:
                            if multicount_sound:
                                pygame.time.set_timer(MULTICOUNT_EVENT, 700)
                                multicount_scheduled = True
                        except Exception:
                            pass
                        multicount_played = True
                        show_message(trad_mult["riesgo"][lang], 
                                   duration_ms=1500, color=(200, 0, 0), y_offset=40)
                except Exception:
                    pass
            
            # Verificar victoria
            if remaining2 <= 0:
                winner = 1
                game_over = True
            elif remaining1 <= 0:
                winner = 2
                game_over = True
            else:
                turn = 2
        
        else:
            # Turno del Jugador 2 (ataca tablero del Jugador 1)
            # Pasar el estado de multicount para manejo de eventos ODS
            hit, ods_event, remaining1 = attack_phase(2, p1, remaining1, multicount_played)
            
            # Verificar si el Jugador 2 respondió incorrectamente a un ODS
            if ods_event and "_WRONG" in str(ods_event):
                # Penalizar al Jugador 2 (pierde 2 barcos)
                destroyed = apply_ods_penalty(p2, ships_p2, 2)
                remaining2 -= destroyed
            
            # Verificar sonido de advertencia
            if hit:
                try:
                    if not multicount_played and (remaining1 == 3 or remaining2 == 3):
                        try:
                            pygame.mixer.music.stop()
                        except Exception:
                            pass
                        try:
                            if alarm_sound:
                                alarm_sound.play()
                        except Exception:
                            pass
                        try:
                            if multicount_sound:
                                pygame.time.set_timer(MULTICOUNT_EVENT, 700)
                                multicount_scheduled = True
                        except Exception:
                            pass
                        multicount_played = True
                        show_message(trad_mult["riesgo"][lang], 
                                   duration_ms=1500, color=(200, 0, 0), y_offset=40)
                except Exception:
                    pass
            
            # Verificar victoria
            if remaining1 <= 0:
                winner = 2
                game_over = True
            elif remaining2 <= 0:
                winner = 1
                game_over = True
            else:
                turn = 1

    
    # PANTALLA DE VICTORIA
    
    
    # Detener todos los sonidos
    try:
        if multicount_sound:
            multicount_sound.stop()
    except Exception:
        pass
    try:
        if alarm_sound:
            alarm_sound.stop()
    except Exception:
        pass
    try:
        pygame.mixer.music.stop()
    except Exception:
        pass
    
    # Reproducir sonido de victoria
    try:
        if victory_sound:
            victory_sound.play()
    except Exception:
        pass

    # Mostrar pantalla de victoria
    screen.fill((0, 0, 0))
    n_ganador = n1 if winner == 1 else n2
    win_text = font.render(f"{trad_mult['victoria1'][lang]}{n_ganador}{trad_mult['victoria2'][lang]}", 
                          True, (255, 255, 0))
    screen.blit(win_text, (ancho // 2 - win_text.get_width() // 2, alto // 2 - 20))
    pygame.display.flip()
    
    # Guardar registro de la partida
    try:
        ruta_archivo = os.path.join(nombre_carpeta, "historial_mj.txt")
        with open(ruta_archivo, "a", encoding="utf-8") as f:
            tiempo_actual = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            f.write(f"{tiempo_actual}|{n_ganador}|finalizado\n")
    except Exception:
        pass
    
    # Esperar input para volver al menú
    espera = True
    while espera:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                espera = False

    return



# PUNTO DE ENTRADA PARA PRUEBAS


if __name__ == "__main__":
    """
    Permite ejecutar el módulo directamente para pruebas.
    """
    pygame.init()
    pygame.display.set_mode((1200, 600))
    juego_multijugador(0, 0, "Jugador 1", "Jugador 2")
