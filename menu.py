import pygame
import os
from juego import juego
import glob
import random
import webbrowser
from multiplayer import juego_multijugador
from network import menu_lan, juego_en_red  # Importar funciones de red
from traducciones import trad_menu, trad_reg, trad_instr, cargar_idioma, guardar_idioma

xc = random.randint(0, 9)
yc = random.randint(0, 9)

lang = cargar_idioma()
nombre_carpeta = "records"
# Verificar si no existe antes de crearla para evitar errores

if not os.path.exists(nombre_carpeta):
    os.makedirs(nombre_carpeta)

pygame.init()

# Colores
Blanco = (255, 255, 255)
Negro = (0, 0, 0)

# Fuente arcade personalizada
fuente = pygame.font.Font(r"Fuentes\ka1.ttf", 23)

# Pantalla completa
ventana = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.display.set_caption("Menu TG")

# Pantalla ajustada
ancho, alto = ventana.get_size()

# Constantes
BOTON_ANCHO, BOTON_ALTO = 300, 60
FRAME_DELAY = 150  # milisegundos por frame

# 🔹 Cargar todos los frames del fondo animado
ruta_fondo = r"Fondo\*.PNG"
archivos = sorted(glob.glob(ruta_fondo))

if not archivos:
    print("⚠️ No se encontraron imágenes en la carpeta Fondo.")
    pygame.quit()
    exit()

frames = [pygame.transform.scale(pygame.image.load(img), (ancho, alto)) for img in archivos]

# 🔹 Cargar textura de madera para los botones
boton_base = pygame.image.load(r"Botones\Pixel madera.webp")
boton_base = pygame.transform.scale(boton_base, (BOTON_ANCHO, BOTON_ALTO))

# 🔹 Traducciones de eventos para registros
def cargar_registros(ruta_archivo, lang='es'):
    registros = []
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
        for linea in reversed(lineas):
            partes = linea.strip().split('|')
            if len(partes) == 3:
                fecha, jugador, evento = partes
                # Como solo existe "finalizado"
                texto_evento = trad_reg[evento][lang]
                registros.append(f"{fecha} - {jugador}{texto_evento}")
    except FileNotFoundError:
        registros.append(trad_reg['no_disponible'][lang])
    return registros

# 🔹 Dibujar registros en una superficie dinámica
def crear_superficie_registros(registros):
    fuente_local = pygame.font.Font(r"Fuentes\ka1.ttf", 23)
    # Calcular altura necesaria: 30 px por línea + margen
    alto_superficie = max(alto, 100 + len(registros) * 30)
    superficie = pygame.Surface((ancho, alto_superficie), pygame.SRCALPHA)

    y = 100
    for registro in registros:
        label = fuente_local.render(registro, True, Negro)
        superficie.blit(label, (50, y))
        y += 30

    return superficie

# 🔹 Función para crear botones
def crear_botones(claves, start_y):
    return {
        clave: pygame.Rect(ancho//2 - BOTON_ANCHO//2, start_y + i*80, BOTON_ANCHO, BOTON_ALTO)
        for i, clave in enumerate(claves)
    }

# 🔹 Dibujar botones
def dibujar_botones(botones, imagen_boton):
    fuente_local = pygame.font.Font(r"Fuentes\ka1.ttf", 23)
    for clave, rect in botones.items():
        ventana.blit(imagen_boton, rect.topleft)
        pygame.draw.rect(ventana, Negro, rect, 3)
        texto_visible = trad_menu.get(clave, {}).get(lang, clave)
        label = fuente_local.render(texto_visible, True, Negro)
        ventana.blit(label, (rect.x + 50, rect.y + 10))

# 🔹 Manejo de clics
def manejar_click(botones, pos, estado):
    global lang
    for clave, rect in botones.items():
        if rect.collidepoint(pos):

            # --- Caso Jugar ---
            if estado == "Jugar":
                if clave == "Contra CPU":

                    juego(xc, yc)
                elif clave == "Multiplayer":
                    from name import pedir_nombres
                    n1, n2 = pedir_nombres("Jugador 1", "Jugador 2")
                    if n1 == "soda" and n2 == "pop":
                        url = "https://youtu.be/5pn4ZdDDo9Q"
                        webbrowser.open(url)
                    else:
                        juego_multijugador(n1, n2, nombre_carpeta)
                elif clave == "Partida LAN":
                    resultado = menu_lan()
                    if resultado:
                        es_servidor, ip, puerto, nombre = resultado
                        juego_en_red(es_servidor, ip, puerto, nombre, nombre_carpeta)

            # --- Caso Registros (submenú) ---
            elif estado == "registros":
                if clave == "Contra CPU":
                    return "reg_sj"
                elif clave == "Multiplayer":
                    return "reg_mj"
                elif clave == "Partida LAN":
                    return "reg_lan"

            # --- Botón Volver separado por estado ---
            if clave == "Volver":
                if estado in ["Jugar", "registros", "opciones", "instrucciones"]:
                    return "menu"
                elif estado == "idioma":
                    return "opciones"
                elif estado in ["reg_sj", "reg_mj", "reg_lan"]:
                    return "registros"

            # --- Otros menús ---
            elif clave == "Jugar":
                return "Jugar"
            elif clave == "Instrucciones":
                return "instrucciones"
            elif clave == "Opciones":
                return "opciones"
            elif clave == "Records":
                return "registros"
            elif clave == "Salir":
                return "salir"
            elif clave == "Idioma":
                return "idioma"
            elif clave == "Español":
                lang = "es"
                guardar_idioma(lang)
            elif clave == "English":
                lang = "en"
                guardar_idioma(lang)

    return estado

# 🔹 Menú principal
def menu_principal():
    global lang
    import name
    botones_menu = crear_botones(["Jugar", "Instrucciones", "Opciones", "Records", "Salir"], alto//2 - 120)
    botones_opciones = crear_botones(["Idioma", "Volver"], alto//2 - 40)
    botones_idioma = crear_botones(["Español", "English", "Volver"], alto//2 - 40)
    botones_jugar = crear_botones(["Contra CPU", "Multiplayer", "Partida LAN", "Volver"], alto//2 - 80)
    botones_registros = crear_botones(["Volver"], alto - 100)


    estado = "menu"
    running = True
    clock = pygame.time.Clock()
    frame_index = 0
    last_update = pygame.time.get_ticks()

    scroll = 0  # desplazamiento vertical

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if estado == "menu":
                    estado = manejar_click(botones_menu, pos, estado)
                    if estado == "salir":
                        running = False
                elif estado == "opciones":
                    estado = manejar_click(botones_opciones, pos, estado)
                elif estado == "idioma":
                    estado = manejar_click(botones_idioma, pos, estado)
                elif estado == "Jugar":
                    estado = manejar_click(botones_jugar, pos, estado)
                elif estado == "registros":
                    estado = manejar_click(botones_jugar, pos, estado)
                elif estado in ["reg_sj", "reg_mj", "reg_lan"]:
                    estado = manejar_click(botones_registros, pos, estado)
                    if estado == "registros":
                        scroll = 0  # reset al salir
                elif estado == "instrucciones":
                    estado = manejar_click(botones_registros, pos, estado)

                # Scroll con rueda del ratón
                if estado in ["reg_sj", "reg_mj", "reg_lan"]:
                    if event.button == 4:  # rueda arriba
                        scroll = min(scroll + 30, 0)
                    elif event.button == 5:  # rueda abajo
                        scroll = max(scroll - 30, alto - superficie_registros.get_height())

            elif event.type == pygame.KEYDOWN and estado == "registros":
                if event.key == pygame.K_UP:
                    scroll = min(scroll + 30, 0)
                elif event.key == pygame.K_DOWN:
                    scroll = max(scroll - 30, alto - superficie_registros.get_height())
                elif event.key == pygame.K_ESCAPE:
                    estado = "menu"
                    scroll = 0  # reset al salir

        # 🔹 Fondo animado con control de velocidad
        now = pygame.time.get_ticks()
        if now - last_update > FRAME_DELAY:
            frame_index = (frame_index + 1) % len(frames)
            last_update = now

        ventana.blit(frames[frame_index], (0, 0))

        # Dibujar botones según estado
        if estado == "menu":
            dibujar_botones(botones_menu, boton_base)
        elif estado == "opciones":
            dibujar_botones(botones_opciones, boton_base)
        elif estado == "idioma":
            dibujar_botones(botones_idioma, boton_base)
        elif estado == "Jugar":
            pygame.mixer.music.stop()
            pygame.mixer.stop()
            dibujar_botones(botones_jugar, boton_base)
        elif estado == "registros":
            # Aquí ya no cargas historial_sj.txt
            # Solo dibujas los botones del submenú de registros
            dibujar_botones(botones_jugar, boton_base)

        elif estado == "reg_sj":
            registros = cargar_registros(os.path.join(nombre_carpeta, "historial_sj.txt"), lang)
            superficie_registros = crear_superficie_registros(registros)
            ventana.blit(superficie_registros, (0, scroll))
            dibujar_botones(botones_registros, boton_base)

        elif estado == "reg_mj":
            registros = cargar_registros(os.path.join(nombre_carpeta, "historial_mj.txt"), lang)
            superficie_registros = crear_superficie_registros(registros)
            ventana.blit(superficie_registros, (0, scroll))
            dibujar_botones(botones_registros, boton_base)

        elif estado == "reg_lan":
            registros = cargar_registros(os.path.join(nombre_carpeta, "historial_lan.txt"), lang)
            superficie_registros = crear_superficie_registros(registros)
            ventana.blit(superficie_registros, (0, scroll))
            dibujar_botones(botones_registros, boton_base)

        elif estado == "instrucciones":
            fuente_local = pygame.font.Font(r"Fuentes\ka1.ttf", 23)

            # Helper para envolver líneas largas al ancho de la pantalla
            def render_wrapped(surface, text, font, color, x, y, max_width, line_height=30):
                if not text:
                    return y + 10
                words = text.split(' ')
                line = ""
                for w in words:
                    test = (line + " " + w).strip()
                    if font.render(test, True, color).get_width() <= max_width:
                        line = test
                    else:
                        surface.blit(font.render(line, True, color), (x, y))
                        y += line_height
                        line = w
                if line:
                    surface.blit(font.render(line, True, color), (x, y))
                    y += line_height
                return y

            # Construcción de líneas (sin duplicar secciones)
            instrucciones = [
                trad_instr["titulo"][lang],
                "",
                trad_instr["sub1"][lang],
                trad_instr["obj1"][lang],
                trad_instr["obj2"][lang],
                trad_instr["obj3"][lang],
                trad_instr["obj4"][lang],
                trad_instr["obj5"][lang],
                trad_instr["obj6"][lang],
                trad_instr["obj7"][lang],
                "",
                trad_instr["sub2"][lang],
                "",
                # CPU (singleplayer)
                trad_instr["sub3"][lang],
                trad_instr["ctrl1"][lang],
                trad_instr["ctrl2"][lang],
                trad_instr["ctrl3"][lang],
                trad_instr["ctrl4"][lang],
                trad_instr["ctrl5"][lang],
                trad_instr["ctrl6"][lang],
                "",
                # Multijugador unificado (Local y LAN)
                trad_instr["sub4"][lang],
                trad_instr["ctrl7"][lang],
                trad_instr["ctrl2"][lang],   # Rotar (aplica también aquí, reusamos clave)
                trad_instr["ctrl8"][lang],
                trad_instr["ctrl9"][lang],]
            

            ventana.blit(frames[frame_index], (0, 0))

            # Render envuelto para evitar desbordes
            y = 80
            max_width = ancho - 100
            for linea in instrucciones:
                y = render_wrapped(ventana, linea, fuente_local, Negro, 50, y, max_width)

            # Botón Volver (usa botones_registros)
            dibujar_botones(botones_registros, boton_base)


        pygame.display.update()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    menu_principal()