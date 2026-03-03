import pygame
import sys
import os
import time
import socket
import json
import random
import glob

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# CONSTANTES DE RED

PUERTO_DEFAULT = 5555
BUFFER_SIZE = 4096
TIMEOUT_CONEXION = 60

MSG_CONEXION = "conexion"
MSG_DISPARO = "disparo"
MSG_RESULTADO = "resultado"
MSG_TURNO = "turno"
MSG_FIN_JUEGO = "fin_juego"
MSG_LISTO = "listo"
MSG_TABLERO = "tablero"
MSG_ERROR = "error"

# FUNCIONES DE RED

def crear_mensaje(tipo, datos=None):
    return {'tipo': tipo, 'datos': datos or {}}

def mensaje_a_bytes(mensaje):
    return json.dumps({'tipo': mensaje['tipo'], 'datos': mensaje['datos']}).encode('utf-8')

def mensaje_desde_json(json_str):
    try:
        data = json.loads(json_str)
        return crear_mensaje(data['tipo'], data.get('datos', {}))
    except:
        return crear_mensaje(MSG_ERROR, {'error': 'Mensaje inválido'})

def obtener_ip_local():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def enviar_mensaje(sock, mensaje):
    try:
        if sock:
            datos = mensaje_a_bytes(mensaje)
            sock.sendall(len(datos).to_bytes(4, 'big'))
            sock.sendall(datos)
            return True
        return False
    except:
        return False

def recibir_mensaje(sock):
    try:
        if sock:
            longitud_bytes = sock.recv(4)
            if not longitud_bytes:
                return None
            longitud = int.from_bytes(longitud_bytes, 'big')
            datos = b''
            while len(datos) < longitud:
                chunk = sock.recv(min(BUFFER_SIZE, longitud - len(datos)))
                if not chunk:
                    return None
                datos += chunk
            return mensaje_desde_json(datos.decode('utf-8'))
        return None
    except socket.timeout:
        return None
    except:
        return None


def transparente(imagen, alpha):
#Aplica transparencia a una imagen (igual que en juego.py)
    img = imagen.copy()
    img.set_alpha(alpha)
    return img

# FUNCIÓN PRINCIPAL DEL JUEGO EN RED

def juego_en_red(es_servidor=True, ip_servidor="", puerto=PUERTO_DEFAULT, 
                 nombre_local="Jugador", nombre_carpeta="records"):

#Función principal del modo multijugador en red con estilo visual de juego.py.
    
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((1200, 600))
    pygame.display.set_caption("Batalla Naval - Modo LAN")
    clock = pygame.time.Clock()

    ancho, alto = screen.get_size()
    
    # CONFIGURACIÓN IGUAL A JUEGO.PY
    
    casilla = 32
    casilla_mini = 16
    borde = 4
    borde_mini = 2

    # Posiciones de tableros (IGUAL que juego.py)
    tablero_pos = (400, 100)          # Tablero grande (tus barcos)
    tablero_mini_pos = (50, 100)      # Tablero mini (donde atacas)

    tablero_tam = (364, 364)
    tablero_mini_tam = (182, 182)

    MULTICOUNT_EVENT = pygame.USEREVENT + 1

    # CARGA DE RECURSOS GRÁFICOS (IGUAL QUE JUEGO.PY)
    
    # Fondo principal (igual que juego.py)
    fondo = pygame.image.load(os.path.join(BASE_DIR, "battleship", "fondo.png"))
    fondo = pygame.transform.scale(fondo, (1200, 600))

    # Oscurecedor del fondo (util1.png)
    oscurecer_fondo = pygame.image.load(os.path.join(BASE_DIR, "battleship", "util1.png"))
    oscurecer_fondo = pygame.transform.scale(oscurecer_fondo, (1200, 600))

    # Barra de información (util2.png)
    barra_info = pygame.image.load(os.path.join(BASE_DIR, "battleship", "util2.png"))
    barra_info = pygame.transform.scale(barra_info, (1200, 80))

    # Marcos (igual que juego.py)
    marco_base = pygame.image.load(os.path.join(BASE_DIR, "battleship", "marco.png"))
    marco_img = pygame.transform.scale(marco_base, (214, 214))
    marco_mini_img = pygame.transform.scale(marco_base, (112, 112))

    # Tableros
    tablero_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png"))
    tablero_img = pygame.transform.scale(tablero_img, tablero_tam)

    tablero_mini_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png"))
    tablero_mini_img = pygame.transform.scale(tablero_mini_img, tablero_mini_tam)

    # Casillas
    casilla_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
    casilla_img = pygame.transform.scale(casilla_img, (casilla, casilla))

    casilla_mini_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
    casilla_mini_img = pygame.transform.scale(casilla_mini_img, (casilla_mini, casilla_mini))

    # Imágenes de barcos (igual que juego.py)
    s_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "subma1.png"))
    s_img = pygame.transform.scale(s_img, (casilla * 2, casilla))

    d_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "desc.png"))
    d_img = pygame.transform.scale(d_img, (casilla, casilla))

    p_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "portA.png"))
    p_img = pygame.transform.scale(p_img, (casilla * 4, casilla))

    a_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "acora1.png"))
    a_img = pygame.transform.scale(a_img, (casilla * 3, casilla))

    img_map = {
        'd': d_img,
        's': s_img,
        'a': a_img,
        'p': p_img,
    }

    # Imágenes de impacto/fallo (igual que juego.py)
    impacto_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "x", "f9.png")), (casilla, casilla)), 128)

    fallo_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "f", "f8.png")), (casilla, casilla)), 128)

    impacto_mini_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "x", "f9.png")), (casilla_mini, casilla_mini)), 128)

    fallo_mini_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "f", "f8.png")), (casilla_mini, casilla_mini)), 128)

    # Fondo animado del menú (para pantallas de conexión)
    menu_frames = []
    menu_frame_index = 0
    menu_frame_last = 0
    MENU_FRAME_DELAY = 150
    
    ruta_fondo_menu = r"Fondo\*.PNG"
    archivos_menu = sorted(glob.glob(ruta_fondo_menu))
    if archivos_menu:
        menu_frames = [pygame.transform.scale(pygame.image.load(img), (ancho, alto)) for img in archivos_menu]

    def blit_menu_background():
        #Dibuja el fondo animado del menú principal.
        nonlocal menu_frame_index, menu_frame_last
        if menu_frames:
            now = pygame.time.get_ticks()
            if now - menu_frame_last > MENU_FRAME_DELAY:
                menu_frame_index = (menu_frame_index + 1) % len(menu_frames)
                menu_frame_last = now
            screen.blit(menu_frames[menu_frame_index], (0, 0))
        else:
            screen.fill((10, 10, 50))

    def blit_game_background():
        #Dibuja el fondo del juego IGUAL que juego.py.
        screen.fill("blue")
        screen.blit(fondo, (0, 0))
        beta = transparente(oscurecer_fondo, 140)
        screen.blit(beta, (0, 0))
        screen.blit(barra_info, (0, 0))

    # SISTEMA DE AUDIO
    
    multipos_path = None
    multib_path = None
    multicount_sound = None
    alarm_sound = None
    selectmulti_sound = None
    missmulti_sound = None
    hitmulti_sound = None
    victory_sound = None
    
    try:
        multipos_path = os.path.join(BASE_DIR, "battleship", "multipos.mp3")
        _ = pygame.mixer.Sound(multipos_path)
    except:
        multipos_path = None
    
    try:
        multib_path = os.path.join(BASE_DIR, "battleship", "multib.mp3")
        _ = pygame.mixer.Sound(multib_path)
    except:
        multib_path = None
    
    try:
        multicount_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "multicount.mp3"))
        multicount_sound.set_volume(0.6)
    except:
        multicount_sound = None
    
    try:
        alarm_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "alarma.mp3"))
        alarm_sound.set_volume(0.6)
    except:
        alarm_sound = None
    
    try:
        selectmulti_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "selectmulti.mp3"))
    except:
        selectmulti_sound = None
    
    try:
        missmulti_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "missmulti.mp3"))
    except:
        missmulti_sound = None
    
    try:
        hitmulti_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "hitmulti.mp3"))
    except:
        hitmulti_sound = None
    
    try:
        victory_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleship", "victory.mp3"))
    except:
        victory_sound = None

    # FUENTES (igual que juego.py)
    
    fuente_grande = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 50)
    fuente = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 24)
    fuente_mini = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 16)

    # FUNCIONES DE UTILIDAD

    def show_message(msg, duration_ms=800, color=(255, 255, 255), y_offset=0):
        start = pygame.time.get_ticks()
        surf_text = fuente.render(msg, True, color)
        while pygame.time.get_ticks() - start < duration_ms:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            blit_game_background()
            y = alto // 2 - surf_text.get_height() // 2 + y_offset
            screen.blit(surf_text, (ancho // 2 - surf_text.get_width() // 2, y))
            pygame.display.flip()
            clock.tick(60)

    def obtener_casilla_tablero(mx, my, pos, tam_casilla, borde_casilla):
        #Obtiene la casilla del tablero según la posición del mouse.
        x0, y0 = pos
        if mx < x0 or my < y0:
            return None
        grid_size = 10 * (tam_casilla + borde_casilla)
        if mx > x0 + grid_size or my > y0 + grid_size:
            return None
        c = (mx - x0) // (tam_casilla + borde_casilla)
        r = (my - y0) // (tam_casilla + borde_casilla)
        if 0 <= r < 10 and 0 <= c < 10:
            return (r, c)
        return None

    # ESTRUCTURAS DE DATOS

    def empty_board():
        return [["-" for _ in range(10)] for _ in range(10)]

    mi_tablero = empty_board()
    tablero_enemigo = empty_board()
    mi_ships = []

    barcos = {
        'D': {'contador': 4, 'lon': 1, 'matriz': "d", 'imagen': d_img},
        'S': {'contador': 3, 'lon': 2, 'matriz': "s", 'imagen': s_img},
        'A': {'contador': 2, 'lon': 3, 'matriz': "a", 'imagen': a_img},
        'P': {'contador': 1, 'lon': 4, 'matriz': "p", 'imagen': p_img}
    }

    barcos_template = [("D", 4, 1), ("S", 3, 2), ("A", 2, 3), ("P", 1, 4)]

    # FUNCIONES DE COLOCACIÓN

    def can_place(board, r, c, length, orient):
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
        if orient == "horizontal":
            for i in range(length):
                board[r][c + i] = symbol
        else:
            for i in range(length):
                board[r + i][c] = symbol
        ships_list.append((r, c, length, orient, symbol))

    # FUNCIONES DE DIBUJO (ESTILO JUEGO.PY)

    def dibujar_tablero_principal(board, ships_list, mostrar_ataques=False):
        #Dibuja el tablero principal del jugador (grande, posición 400,100).
        # Dibujar fondo del tablero
        screen.blit(tablero_img, tablero_pos)
        
        # Dibujar casillas (igual que juego.py)
        for fila in range(10):
            for columna in range(10):
                x = tablero_pos[0] + columna * (casilla + borde) + borde
                y = tablero_pos[1] + fila * (casilla + borde) + borde
                screen.blit(casilla_img, (x, y))
        
        # Dibujar barcos (igual que juego.py)
        for ship in ships_list:
            r, c, length, orient, symbol = ship
            img = img_map.get(symbol)
            if img:
                if orient == "horizontal":
                    img_scaled = pygame.transform.scale(img, (casilla * length + borde * (length - 1), casilla))
                else:
                    img_scaled = pygame.transform.scale(img, (casilla * length + borde * (length - 1), casilla))
                    img_scaled = pygame.transform.rotate(img_scaled, 270)
                
                px = tablero_pos[0] + c * (casilla + borde) + borde
                py = tablero_pos[1] + r * (casilla + borde) + borde
                screen.blit(img_scaled, (px, py))
        
        # Dibujar ataques recibidos (igual que juego.py en tableros_inter)
        if mostrar_ataques:
            for fila in range(10):
                for columna in range(10):
                    x = tablero_pos[0] + columna * (casilla + borde) + borde
                    y = tablero_pos[1] + fila * (casilla + borde) + borde
                    if board[fila][columna] == 'X':
                        screen.blit(impacto_mini_img, (x, y))
                    elif board[fila][columna] == 'F':
                        screen.blit(fallo_mini_img, (x, y))

    def dibujar_tablero_ataque(board):
        #Dibuja el tablero de ataque (pequeño, posición 50,100).
        # Dibujar fondo del tablero
        screen.blit(tablero_mini_img, tablero_mini_pos)
        
        # Dibujar casillas (igual que juego.py)
        for fila in range(10):
            for columna in range(10):
                x = tablero_mini_pos[0] + columna * (casilla_mini + borde_mini) + borde_mini
                y = tablero_mini_pos[1] + fila * (casilla_mini + borde_mini) + borde_mini
                screen.blit(casilla_mini_img, (x, y))
                
                # Dibujar impactos/fallos
                if board[fila][columna] == 'X':
                    screen.blit(impacto_mini_img, (x, y))
                elif board[fila][columna] == 'F':
                    screen.blit(fallo_mini_img, (x, y))
        
        # Dibujar marco (igual que juego.py - posición (36, 82))
        screen.blit(marco_img, (36, 82))

    def dibujar_preview_barco(fila, columna, lon, orientacion, imagen, valido):
        #Dibuja previsualización del barco al colocar (igual que juego.py).
        if orientacion == "horizontal":
            img_prev = imagen
        else:
            img_prev = pygame.transform.rotate(imagen, 270)
        
        img_prev = transparente(img_prev, 140)
        
        if not valido:
            img_prev = img_prev.copy()
            img_prev.fill((255, 0, 0, 120), special_flags=pygame.BLEND_RGBA_MULT)
        
        # Posición igual que juego.py: 400 + columna*36 + borde
        x = 400 + columna * 36 + borde
        y = 100 + fila * 36 + borde
        screen.blit(img_prev, (x, y))

    # FASE DE CONEXIÓN
    
    sock = None
    nombre_remoto = "Oponente"
    conectado = False
    
    if es_servidor:
        try:
            server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_sock.bind(('', puerto))
            server_sock.listen(1)
            server_sock.settimeout(1.0)
            
            ip_local = obtener_ip_local()
            esperando = True
            
            while esperando:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        server_sock.close()
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        server_sock.close()
                        return
                
                blit_menu_background()
                text1 = fuente.render(f"Tu IP: {ip_local}", True, (255, 255, 0))
                text2 = fuente.render(f"Puerto: {puerto}", True, (255, 255, 255))
                text3 = fuente.render("Esperando conexión...", True, (200, 200, 200))
                text4 = fuente_mini.render("Presiona ESC para cancelar", True, (150, 150, 150))
                
                screen.blit(text1, (ancho // 2 - text1.get_width() // 2, alto // 2 - 60))
                screen.blit(text2, (ancho // 2 - text2.get_width() // 2, alto // 2 - 20))
                screen.blit(text3, (ancho // 2 - text3.get_width() // 2, alto // 2 + 20))
                screen.blit(text4, (ancho // 2 - text4.get_width() // 2, alto // 2 + 60))
                pygame.display.flip()
                clock.tick(60)
                
                try:
                    sock, addr = server_sock.accept()
                    sock.settimeout(0.5)
                    esperando = False
                    conectado = True
                except socket.timeout:
                    continue
            
            server_sock.close()
            
            enviar_mensaje(sock, crear_mensaje(MSG_CONEXION, {'nombre': nombre_local}))
            resp = recibir_mensaje(sock)
            if resp and resp['tipo'] == MSG_CONEXION:
                nombre_remoto = resp['datos'].get('nombre', 'Oponente')
            
        except Exception as e:
            show_message(f"Error: {e}", duration_ms=3000, color=(255, 0, 0))
            return
    
    else:
        blit_menu_background()
        text = fuente.render(f"Conectando a {ip_servidor}:{puerto}...", True, (255, 255, 255))
        screen.blit(text, (ancho // 2 - text.get_width() // 2, alto // 2))
        pygame.display.flip()
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((ip_servidor, puerto))
            sock.settimeout(0.5)
            conectado = True
            
            resp = recibir_mensaje(sock)
            if resp and resp['tipo'] == MSG_CONEXION:
                nombre_remoto = resp['datos'].get('nombre', 'Oponente')
            
            enviar_mensaje(sock, crear_mensaje(MSG_CONEXION, {'nombre': nombre_local}))
            
        except Exception as e:
            show_message(f"Error de conexión: {e}", duration_ms=3000, color=(255, 0, 0))
            return
    
    if not conectado:
        show_message("No se pudo conectar", duration_ms=2000, color=(255, 0, 0))
        return
    
    show_message(f"¡Conectado con {nombre_remoto}!", duration_ms=1500, color=(0, 255, 0))

    # FASE DE COLOCACIÓN DE BARCOS

    def placement_phase():
        try:
            if multipos_path:
                pygame.mixer.music.load(multipos_path)
                pygame.mixer.music.set_volume(0.3)
                pygame.mixer.music.play(-1)
        except:
            pass
        
        id_colocar = 'D'
        orientacion = 'horizontal'
        barcos_no_colocados = 10
        
        for key in barcos:
            if key == 'D': barcos[key]['contador'] = 4
            elif key == 'S': barcos[key]['contador'] = 3
            elif key == 'A': barcos[key]['contador'] = 2
            elif key == 'P': barcos[key]['contador'] = 1
        
        placing = True
        
        while placing:
            # Dibujar fondo IGUAL que juego.py
            blit_game_background()
            
            # Dibujar tablero principal (igual que juego.py)
            screen.blit(tablero_img, tablero_pos)
            
            # Dibujar casillas del tablero (igual que juego.py)
            for fila in range(10):
                for columna in range(10):
                    x = tablero_pos[0] + columna * (casilla + borde) + borde
                    y = tablero_pos[1] + fila * (casilla + borde) + borde
                    screen.blit(casilla_img, (x, y))
            
            # Dibujar barcos ya colocados (igual que juego.py)
            for ship in mi_ships:
                r, c, length, orient, symbol = ship
                img = img_map.get(symbol)
                if img:
                    if orient == "horizontal":
                        img_dib = img
                    else:
                        img_dib = pygame.transform.rotate(img, 270)
                    
                    px = tablero_pos[0] + c * (casilla + borde) + borde
                    py = tablero_pos[1] + r * (casilla + borde) + borde
                    screen.blit(img_dib, (px, py))
            
            # Dibujar tablero mini vacío
            screen.blit(tablero_mini_img, tablero_mini_pos)
            for fila in range(10):
                for columna in range(10):
                    x = tablero_mini_pos[0] + columna * (casilla_mini + borde_mini) + borde_mini
                    y = tablero_mini_pos[1] + fila * (casilla_mini + borde_mini) + borde_mini
                    screen.blit(casilla_mini_img, (x, y))
            
            # Dibujar marco (igual que juego.py - posición (36, 82))
            screen.blit(marco_img, (36, 82))
            
            # Previsualización (igual que juego.py)
            if barcos_no_colocados > 0:
                mouse = pygame.mouse.get_pos()
                pos = obtener_casilla_tablero(mouse[0], mouse[1], tablero_pos, casilla, borde)
                if pos:
                    fila, columna = pos
                    info = barcos[id_colocar]
                    lon = info['lon']
                    img = info['imagen']
                    valido = can_place(mi_tablero, fila, columna, lon, orientacion)
                    
                    # Previsualización igual que juego.py
                    img_prev = pygame.transform.rotate(img, 270) if orientacion == 'vertical' else img
                    img_prev = transparente(img_prev, 140)
                    
                    if not valido:
                        img_prev = img_prev.copy()
                        img_prev.fill((255, 0, 0, 120), special_flags=pygame.BLEND_RGBA_MULT)
                    
                    screen.blit(img_prev, (400 + columna * 36 + borde, 100 + fila * 36 + borde))
            
            # Texto informativo
            if barcos_no_colocados > 0:
                text_s = f"Colocar: {id_colocar} - Cantidad: {barcos[id_colocar]['contador']} - {orientacion}"
                text_i = "Click: colocar | R: rotar | SPACE: confirmar"
            else:
                text_s = "¡Colocación lista!"
                text_i = "Presiona SPACE para continuar"
            
            screen.blit(fuente.render(text_s, True, "white"), (10, 10))
            screen.blit(fuente_mini.render(text_i, True, "white"), (10, 40))
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    if sock: sock.close()
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and barcos_no_colocados > 0:
                        orientacion = "vertical" if orientacion == "horizontal" else "horizontal"
                    
                    if event.key == pygame.K_SPACE and barcos_no_colocados == 0:
                        placing = False
                    
                    if event.key == pygame.K_ESCAPE:
                        if sock: sock.close()
                        return False
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if barcos_no_colocados > 0:
                        mouse = pygame.mouse.get_pos()
                        pos = obtener_casilla_tablero(mouse[0], mouse[1], tablero_pos, casilla, borde)
                        if pos:
                            fila, columna = pos
                            info = barcos[id_colocar]
                            if info['contador'] > 0 and can_place(mi_tablero, fila, columna, info['lon'], orientacion):
                                place_ship(mi_tablero, mi_ships, fila, columna, info['lon'], orientacion, info['matriz'])
                                info['contador'] -= 1
                                barcos_no_colocados -= 1
                                
                                try:
                                    if selectmulti_sound: selectmulti_sound.play()
                                except: pass
                                
                                if info['contador'] == 0:
                                    orden = ['D', 'S', 'A', 'P']
                                    pos_barco = orden.index(id_colocar)
                                    if pos_barco + 1 < len(orden):
                                        id_colocar = orden[pos_barco + 1]

            pygame.display.flip()
            clock.tick(60)
        
        return True

    if not placement_phase():
        return

    enviar_mensaje(sock, crear_mensaje(MSG_LISTO, {}))
    
    # Esperar oponente
    oponente_listo = False
    while not oponente_listo:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sock.close()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                sock.close()
                return
        
        blit_game_background()
        text = fuente.render(f"Esperando a {nombre_remoto}...", True, (255, 255, 255))
        screen.blit(text, (ancho // 2 - text.get_width() // 2, alto // 2))
        pygame.display.flip()
        clock.tick(60)
        
        msg = recibir_mensaje(sock)
        if msg and msg['tipo'] == MSG_LISTO:
            oponente_listo = True
            
    # FASE DE COMBATE - Intercambiar tableros como en juego.py
    
    try:
        pygame.mixer.music.stop()
    except: pass

    try:
        if multib_path:
            pygame.mixer.music.load(multib_path)
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)
    except: pass

    # Intercambiar tableros como en juego.py (tableros_inter)
    # Ahora el tablero mini es donde atacas y el grande es donde están tus barcos
    tablero_pos_actual = tablero_mini_pos
    tablero_mini_pos_actual = tablero_pos
    
    # Ajustar tamaños como en juego.py después del intercambio
    casilla_actual = casilla_mini
    casilla_mini_actual = casilla
    borde_actual = borde_mini
    borde_mini_actual = borde

    mi_remaining = sum(lon * cnt for (_, cnt, lon) in barcos_template)
    enemigo_remaining = mi_remaining

    mi_turno = es_servidor
    winner = None
    multicount_played = False
    game_over = False
    
    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sock.close()
                pygame.quit()
                sys.exit()
            
            if event.type == MULTICOUNT_EVENT:
                try:
                    if multicount_sound: multicount_sound.play()
                except: pass
                try:
                    pygame.time.set_timer(MULTICOUNT_EVENT, 0)
                except: pass
            
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                sock.close()
                return
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and mi_turno:
                mx, my = pygame.mouse.get_pos()
                # Atacar en el tablero mini (ahora grande, a la derecha)
                cell_pos = obtener_casilla_tablero(mx, my, tablero_mini_pos_actual, casilla_mini_actual, borde_mini_actual)
                if cell_pos:
                    r, c = cell_pos
                    
                    if tablero_enemigo[r][c] in ("X", "F"):
                        continue
                    
                    enviar_mensaje(sock, crear_mensaje(MSG_DISPARO, {'fila': r, 'columna': c}))
                    
                    resultado = None
                    while resultado is None:
                        resultado = recibir_mensaje(sock)
                        pygame.time.wait(10)
                    
                    if resultado['tipo'] == MSG_RESULTADO:
                        if resultado['datos']['resultado'] == 'tocado':
                            tablero_enemigo[r][c] = "X"
                            enemigo_remaining -= 1
                            try:
                                if hitmulti_sound: hitmulti_sound.play()
                            except: pass
                            show_message("¡Impacto!", duration_ms=800, color=(0, 255, 0))
                        else:
                            tablero_enemigo[r][c] = "F"
                            try:
                                if missmulti_sound: missmulti_sound.play()
                            except: pass
                            show_message("Agua", duration_ms=800, color=(100, 100, 255))
                        
                        if enemigo_remaining <= 0:
                            winner = nombre_local
                            game_over = True
                        else:
                            mi_turno = False
        
        if not mi_turno and not game_over:
            msg = recibir_mensaje(sock)
            if msg and msg['tipo'] == MSG_DISPARO:
                r = msg['datos']['fila']
                c = msg['datos']['columna']
                
                if mi_tablero[r][c] in ("d", "s", "a", "p"):
                    mi_tablero[r][c] = "X"
                    mi_remaining -= 1
                    enviar_mensaje(sock, crear_mensaje(MSG_RESULTADO, {'resultado': 'tocado'}))
                    show_message("¡Te han dado!", duration_ms=800, color=(255, 0, 0))
                else:
                    mi_tablero[r][c] = "F"
                    enviar_mensaje(sock, crear_mensaje(MSG_RESULTADO, {'resultado': 'agua'}))
                
                if mi_remaining <= 0:
                    winner = nombre_remoto
                    game_over = True
                else:
                    mi_turno = True
                
                if not multicount_played and (mi_remaining == 3 or enemigo_remaining == 3):
                    try:
                        pygame.mixer.music.stop()
                    except: pass
                    try:
                        if alarm_sound: alarm_sound.play()
                    except: pass
                    try:
                        if multicount_sound:
                            pygame.time.set_timer(MULTICOUNT_EVENT, 700)
                    except: pass
                    multicount_played = True
                    show_message("¡PELIGRO! 3 casillas restantes", duration_ms=1500, color=(255, 0, 0))
        
        # Dibujar pantalla (estilo juego.py después del intercambio)
        blit_game_background()
        
        # Tablero de tus barcos (ahora pequeño, a la izquierda)
        screen.blit(tablero_mini_img, tablero_pos_actual)
        for fila in range(10):
            for columna in range(10):
                x = tablero_pos_actual[0] + columna * (casilla_actual + borde_actual) + borde_actual
                y = tablero_pos_actual[1] + fila * (casilla_actual + borde_actual) + borde_actual
                screen.blit(casilla_mini_img, (x, y))
                
                # Mostrar ataques recibidos
                if mi_tablero[fila][columna] == 'X':
                    screen.blit(impacto_mini_img, (x, y))
                elif mi_tablero[fila][columna] == 'F':
                    screen.blit(fallo_mini_img, (x, y))
        
        # Dibujar barcos en el tablero pequeño (tus barcos)
        for ship in mi_ships:
            r, c, length, orient, symbol = ship
            img = img_map.get(symbol)
            if img:
                # Escalar al tamaño mini
                if orient == "horizontal":
                    img_mini = pygame.transform.scale(img, (casilla_actual * length + borde_actual * (length - 1), casilla_actual))
                else:
                    img_mini = pygame.transform.scale(img, (casilla_actual * length + borde_actual * (length - 1), casilla_actual))
                    img_mini = pygame.transform.rotate(img_mini, 270)
                
                px = tablero_pos_actual[0] + c * (casilla_actual + borde_actual) + borde_actual
                py = tablero_pos_actual[1] + r * (casilla_actual + borde_actual) + borde_actual
                screen.blit(img_mini, (px, py))
        
        # Tablero de ataque (ahora grande, a la derecha)
        screen.blit(tablero_img, tablero_mini_pos_actual)
        for fila in range(10):
            for columna in range(10):
                x = tablero_mini_pos_actual[0] + columna * (casilla_mini_actual + borde_mini_actual) + borde_mini_actual
                y = tablero_mini_pos_actual[1] + fila * (casilla_mini_actual + borde_mini_actual) + borde_mini_actual
                screen.blit(casilla_img, (x, y))
                
                # Mostrar impactos en enemigo
                if tablero_enemigo[fila][columna] == 'X':
                    screen.blit(impacto_img, (x, y))
                elif tablero_enemigo[fila][columna] == 'F':
                    screen.blit(fallo_img, (x, y))
        
        # Dibujar marco (igual que juego.py - posición (36, 82))
        screen.blit(marco_img, (36, 82))
        
        # Texto de turno
        if mi_turno:
            turno_text = fuente.render("Tu turno - Ataca en el tablero grande", True, (0, 255, 0))
        else:
            turno_text = fuente.render(f"Turno de {nombre_remoto}...", True, (255, 255, 0))
        screen.blit(turno_text, (10, 10))
        
        info_text = fuente_mini.render(f"Tus barcos: {mi_remaining} | Enemigo: {enemigo_remaining}", True, (200, 200, 200))
        screen.blit(info_text, (10, 40))
        
        pygame.display.flip()
        clock.tick(60)

    # PANTALLA DE VICTORIA
    
    try:
        if multicount_sound: multicount_sound.stop()
    except: pass
    try:
        if alarm_sound: alarm_sound.stop()
    except: pass
    try:
        pygame.mixer.music.stop()
    except: pass
    
    try:
        if victory_sound: victory_sound.play()
    except: pass

    blit_game_background()
    if winner == nombre_local:
        win_text = fuente_grande.render("¡VICTORIA!", True, (0, 255, 0))
    else:
        win_text = fuente_grande.render("DERROTA", True, (255, 0, 0))
    
    sub_text = fuente.render("Presiona SPACE para volver al menú", True, (200, 200, 200))
    
    screen.blit(win_text, (ancho // 2 - win_text.get_width() // 2, alto // 2 - 40))
    screen.blit(sub_text, (ancho // 2 - sub_text.get_width() // 2, alto // 2 + 20))
    pygame.display.flip()
    
    try:
        ruta_archivo = os.path.join(nombre_carpeta, "historial_lan.txt")
        with open(ruta_archivo, "a", encoding="utf-8") as f:
            tiempo_actual = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            f.write(f"{tiempo_actual}|{winner}|finalizado\n")
    except: pass
    
    if sock:
        sock.close()
    
    espera = True
    while espera:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:     
                pygame.quit()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                espera = False
    
    # Restaurar pantalla completa para el menú principal
    pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

    return

# MENÚ LAN

def menu_lan():
    pygame.init()
    screen = pygame.display.get_surface() or pygame.display.set_mode((1200, 600))
    clock = pygame.time.Clock()
    
    ancho, alto = screen.get_size()
    
    try:
        font = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 28)
        font_small = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 20)
    except:
        font = pygame.font.SysFont("Arial", 28)
        font_small = pygame.font.SysFont("Arial", 20)
    
    ruta_fondo = r"Fondo\*.PNG"
    archivos = sorted(glob.glob(ruta_fondo))
    
    frames = []
    if archivos:
        frames = [pygame.transform.scale(pygame.image.load(img), (ancho, alto)) for img in archivos]
    
    FRAME_DELAY = 150
    frame_index = 0
    last_update = pygame.time.get_ticks()
    
    btn_servidor = pygame.Rect(ancho // 2 - 150, alto // 2 - 80, 300, 60)
    btn_cliente = pygame.Rect(ancho // 2 - 150, alto // 2, 300, 60)
    btn_volver = pygame.Rect(ancho // 2 - 150, alto // 2 + 80, 300, 60)
    
    running = True
    while running:
        now = pygame.time.get_ticks()
        if now - last_update > FRAME_DELAY:
            frame_index = (frame_index + 1) % len(frames) if frames else 0
            last_update = now
        
        if frames:
            screen.blit(frames[frame_index], (0, 0))
        else:
            screen.fill((10, 10, 50))
        
        titulo = font.render("MODO LAN", True, (255, 255, 0))
        screen.blit(titulo, (ancho // 2 - titulo.get_width() // 2, 100))
        
        mx, my = pygame.mouse.get_pos()
        
        for btn, texto in [(btn_servidor, "Crear partida (Servidor)"), 
                          (btn_cliente, "Unirse a partida (Cliente)"),
                          (btn_volver, "Volver")]:
            color = (80, 120, 180) if btn.collidepoint(mx, my) else (60, 80, 120)
            pygame.draw.rect(screen, color, btn, border_radius=10)
            pygame.draw.rect(screen, (100, 150, 255), btn, 2, border_radius=10)
            
            text = font_small.render(texto, True, (255, 255, 255))
            screen.blit(text, (btn.x + btn.width // 2 - text.get_width() // 2,
                              btn.y + btn.height // 2 - text.get_height() // 2))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_servidor.collidepoint(mx, my):
                    return (True, "", PUERTO_DEFAULT, "Host")
                elif btn_cliente.collidepoint(mx, my):
                    ip = input_ip_dialog()
                    if ip:
                        return (False, ip, PUERTO_DEFAULT, "Cliente")
                elif btn_volver.collidepoint(mx, my):
                    return None
        
        pygame.display.flip()
        clock.tick(60)
    
    return None


def input_ip_dialog():
    pygame.init()
    screen = pygame.display.get_surface() or pygame.display.set_mode((1200, 600))
    clock = pygame.time.Clock()
    
    ancho, alto = screen.get_size()
    
    try:
        font = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 28)
        font_small = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 20)
    except:
        font = pygame.font.SysFont("Arial", 28)
        font_small = pygame.font.SysFont("Arial", 20)
    
    ruta_fondo = r"Fondo\*.PNG"
    archivos = sorted(glob.glob(ruta_fondo))
    
    frames = []
    if archivos:
        frames = [pygame.transform.scale(pygame.image.load(img), (ancho, alto)) for img in archivos]
    
    FRAME_DELAY = 150
    frame_index = 0
    last_update = pygame.time.get_ticks()
    
    ip_text = ""
    input_rect = pygame.Rect(ancho // 2 - 150, alto // 2, 300, 50)
    btn_conectar = pygame.Rect(ancho // 2 - 100, alto // 2 + 70, 200, 50)
    
    running = True
    while running:
        now = pygame.time.get_ticks()
        if now - last_update > FRAME_DELAY:
            frame_index = (frame_index + 1) % len(frames) if frames else 0
            last_update = now
        
        if frames:
            screen.blit(frames[frame_index], (0, 0))
        else:
            screen.fill((10, 10, 50))
        
        titulo = font.render("Ingresa la IP del servidor:", True, (255, 255, 255))
        screen.blit(titulo, (ancho // 2 - titulo.get_width() // 2, alto // 2 - 80))
        
        pygame.draw.rect(screen, (255, 255, 255), input_rect, border_radius=5)
        pygame.draw.rect(screen, (0, 0, 0), input_rect, 2, border_radius=5)
        
        ip_surf = font.render(ip_text, True, (0, 0, 0))
        screen.blit(ip_surf, (input_rect.x + 10, input_rect.y + 10))
        
        mx, my = pygame.mouse.get_pos()
        color = (80, 120, 180) if btn_conectar.collidepoint(mx, my) else (60, 80, 120)
        pygame.draw.rect(screen, color, btn_conectar, border_radius=10)
        pygame.draw.rect(screen, (100, 150, 255), btn_conectar, 2, border_radius=10)
        
        btn_text = font_small.render("Conectar", True, (255, 255, 255))
        screen.blit(btn_text, (btn_conectar.x + btn_conectar.width // 2 - btn_text.get_width() // 2,
                              btn_conectar.y + btn_conectar.height // 2 - btn_text.get_height() // 2))
        
        hint = font_small.render("Presiona ESC para cancelar", True, (150, 150, 150))
        screen.blit(hint, (ancho // 2 - hint.get_width() // 2, alto // 2 + 140))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key == pygame.K_RETURN:
                    if ip_text:
                        return ip_text
                elif event.key == pygame.K_BACKSPACE:
                    ip_text = ip_text[:-1]
                else:
                    if event.unicode in "0123456789.":
                        ip_text += event.unicode
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_conectar.collidepoint(mx, my) and ip_text:
                    return ip_text
        
        pygame.display.flip()
        clock.tick(60)
    
    return None


if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((1200, 600))
    
    resultado = menu_lan()
    if resultado:
        es_servidor, ip, puerto, nombre = resultado
        juego_en_red(es_servidor, ip, puerto, nombre)
