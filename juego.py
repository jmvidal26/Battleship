import pygame
import random
import os
import time

from tableros import matriz, printmatriz, recorrer
from barcos import puedecolocarsese, colocar_barcos
from cpu import cpu, cpu_atq
from utilidades import obtener_casilla, obtener_casillaCPU, transparente, barcos_hundidos
from persistencia import cargar_high_score, guardar_high_score
from animaciones import animar_casilla, frames_X, frames_F
from traducciones import trad_juego, trad_barcos, cargar_idioma

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def guardar_resultado(nombre_carpeta, ganador):
    ruta_archivo = os.path.join(nombre_carpeta, "historial_sj.txt")
    try:
        with open(ruta_archivo, "a", encoding="utf-8") as f:
            tiempo_actual = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            f.write(f"{tiempo_actual}|{ganador}|finalizado\n")
    except Exception as e:
        print("Error al guardar resultado:", e)

def cargar_musica(carpeta, base, cantidad):
    return [os.path.join(BASE_DIR, carpeta, f"{base}.mp3")] + [os.path.join(BASE_DIR, carpeta, f"{base}{i}.mp3") for i in range(1, cantidad + 1)]

def juego(xc, yc, ataques_previos=None):
    nombre_carpeta = "records"
    if not os.path.exists(nombre_carpeta):
        os.makedirs(nombre_carpeta)
    
    if ataques_previos is None:
        ataques_previos = set()
    
    lang = cargar_idioma()

    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((1200, 600))
    pygame.display.set_caption("Battleship")
    clock = pygame.time.Clock()
    running = True

    # TRANSICIONES 
    transicion = []
    for i in range(9): 
        img = pygame.image.load(os.path.join(BASE_DIR, "transicion", f"{i}.png"))
        img = pygame.transform.scale(img, (1200, 600))
        transicion.append(img)
    id_frame = 0

    #UTILIDADES Y FONDO
    cara_mostrar = False
    fondo = pygame.image.load(os.path.join(BASE_DIR, "battleship", "fondo.png"))
    fondo = pygame.transform.scale(fondo, (1200, 600))

    oscurecer_fondo = pygame.image.load(os.path.join(BASE_DIR, "battleship", "util1.png"))
    oscurecer_fondo = pygame.transform.scale(oscurecer_fondo, (1200, 600))

    barra_info = pygame.image.load(os.path.join(BASE_DIR, "battleship", "util2.png"))
    barra_info = pygame.transform.scale(barra_info, (1200, 80))

    cara_fondo = pygame.image.load(os.path.join(BASE_DIR, "battleship", "util2.png"))
    cara_fondo = pygame.transform.scale(cara_fondo, (113, 113))

    cpu_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "cpu.png"))
    cpu_img = pygame.transform.scale(cpu_img, (96, 96))

    marco_base = pygame.image.load(os.path.join(BASE_DIR, "battleship", "marco.png"))
    marco_img = pygame.transform.scale(marco_base, (214, 214))
    marco_mini_img = pygame.transform.scale(marco_base, (112, 112))

    # CARA DEL CPU 
    cara_cpu = {
        "fallo": [
            pygame.transform.scale(
                pygame.image.load(os.path.join(BASE_DIR, "battleship", f"f{i}.png")), (36, 36)
            )
            for i in range(1, 7)
        ],
        "acierto": [
            pygame.transform.scale(
                pygame.image.load(os.path.join(BASE_DIR, "battleship", f"x{i}.png")), (36, 36)
            )
            for i in range(1, 4)
        ]
    }

    # CANCIONES/SONIDOS
    normal_mus = cargar_musica("battleshi/music", "m", 20)
    tension_mus = cargar_musica("battleshi/fear", "fear", 6)
    victoria_mus = cargar_musica("battleshi/victory", "victory", 4)

    derrota_snd = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleshi", "fail", "fail.mp3"))
    acierto_snd = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleshi", "acierto.mp3"))
    fallo_snd = pygame.mixer.Sound(os.path.join(BASE_DIR, "battleshi", "fallo.mp3"))

    # FUENTES
    fuente_grande = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 50)
    fuente = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 24)
    fuente_mini = pygame.font.Font(os.path.join(BASE_DIR, "battleship", "Pixel Georgia Bold.ttf"), 16)

    # FUNCIONES
    matriz_jugador = matriz()
    tablero_jugador = printmatriz()
    tablero_cpu = cpu()

    impactos_jugador = 0
    impactos_cpu = 0
    rondas = 0
    puntaje = 0
    max_puntaje = cargar_high_score()

    casilla = 32
    casilla_mini = 16

    # ANIMACIONES DE DISPARO Y FALLOS 
    impacto_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "x", "f9.png")), (32, 32)), 128)

    impacto_anim = [pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "x", f"f{i}.png")) for i in range(1, 9)] + [impacto_img]

    fallo_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "f", "f8.png")), (32, 32)), 128)

    fallo_anim = [pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "f", f"f{i}.png")) for i in range(1, 8)] + [fallo_img]

    impacto_mini_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "x", "f9.png")), (16, 16)), 128)

    fallo_mini_img = transparente(pygame.transform.scale(
        pygame.image.load(os.path.join(BASE_DIR, "battleship", "proy", "f", "f8.png")), (16, 16)), 128)
    
    #IMAGENES DE BARCOS 

    s_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "subma1.png"))
    s_img = pygame.transform.scale(s_img, (casilla*2,casilla))

    d_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "desc.png"))
    d_img = pygame.transform.scale(d_img, (casilla,casilla))

    p_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "portA.png"))
    p_img = pygame.transform.scale(p_img, (casilla*4,casilla))

    a_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "acora1.png"))
    a_img = pygame.transform.scale(a_img, (casilla*3,casilla))

    #IMAGENES DE CASILLAS/UTILIDADES DE CASILLAS
    
    casilla_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
    casilla_img = pygame.transform.scale(casilla_img, (casilla,casilla))

    casilla_mini_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
    casilla_mini_img = pygame.transform.scale(casilla_mini_img, (casilla_mini, casilla_mini))
    borde_mini = 2

    tablero_mini_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png"))
    tablero_mini_img = pygame.transform.scale(tablero_mini_img, (182, 182))

    borde = 4
    tablero_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png"))
    tablero_img = pygame.transform.scale(tablero_img, (364, 364))

    barcos = {
        'D': {'contador': 4, 'lon': 1, 'matriz': "d", 'imagen': d_img},
        'S': {'contador': 3, 'lon': 2, 'matriz': "s", 'imagen': s_img},
        'A': {'contador': 2, 'lon': 3, 'matriz': "a", 'imagen': a_img},
        'P': {'contador': 1, 'lon': 4, 'matriz': "p", 'imagen': p_img}
    }
    barco = {
    'd': {'es': 'Destructor',   'en': 'Destroyer'},
    's': {'es': 'Submarino',    'en': 'Submarine'},
    'a': {'es': 'Acorazado',    'en': 'Battleship'},
    'p': {'es': 'Portaaviones', 'en': 'Aircraft Carrier'},
    'X': {'es': 'Impacto',      'en': 'Hit'}
}

#DATOS ESENCIALES

    id_colocar = 'D'
    orientacion = 'horizontal'
    barcos_no_colocados = 10

    tablero_pos = (400, 100)
    tablero_mini_pos = (50, 100)

    tablero_tam = (364, 364)
    tablero_mini_tam = (182, 182)

    tableros_inter = False
    inicio_partida = False
    ataque_realizado=False
    turno="Jugador"
    ultimo_impacto = []
    miku=False
    easter_egg=False
    total_casillas=True

    if not inicio_partida:
        musica = random.choice(normal_mus)
    
    
    pygame.mixer.music.load(musica)
    pygame.mixer.music.play(-1)

    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse = pygame.mouse.get_pos()
                if barcos_no_colocados > 0:
                    posicion = obtener_casilla(mouse[0], mouse[1])
                    if posicion:
                        fila, columna = posicion
                        info = barcos[id_colocar]
                        if info['contador'] > 0 and puedecolocarsese(matriz_jugador, fila, columna, info['lon'], orientacion):
                            colocar_barcos(matriz_jugador, fila, columna, info['lon'], id_colocar, orientacion)
                            info['contador'] -= 1
                            barcos_no_colocados -= 1

                            for i in range(info['lon']):
                                if orientacion == 'vertical':
                                    tablero_jugador[fila + i][columna] = info['matriz']
                                else:
                                    tablero_jugador[fila][columna + i] = info['matriz']

                            if info['contador'] == 0:
                                orden_barcos = ['D','S','A','P']
                                pos_barco = orden_barcos.index(id_colocar)
                                if pos_barco + 1 < len(orden_barcos):
                                    id_colocar = orden_barcos[pos_barco + 1]

                            if barcos_no_colocados == 0:
                                continue

                elif barcos_no_colocados == 0:
                    posicion = obtener_casillaCPU(mouse[0], mouse[1])
                    
                    if posicion:
                        filas, columnas = posicion
                        
            if event.type == pygame.KEYDOWN:
                key = pygame.key.get_pressed()

                if key[pygame.K_ESCAPE]:
                    running = False
               
                elif key[pygame.K_r] and barcos_no_colocados>0:
                    orientacion = 'horizontal' if orientacion == 'vertical' else 'vertical'

                elif key[pygame.K_s]:
                    os.system("cls")
                    for filas in tablero_cpu:
                        print(filas)

                    print("matriz jugador")

                    for fila in tablero_jugador:
                        print(fila)

                elif key[pygame.K_m]:
                    pygame.mixer.music.stop()
                    if impactos_cpu >= 16:  # CPU está cerca de ganar
                        musica = random.choice(tension_mus)
                    else:
                        musica = random.choice(normal_mus)
                    pygame.mixer.music.load(musica)
                    pygame.mixer.music.play(-1)

                elif key[pygame.K_i]:
                    text_sure = fuente.render(trad_juego["tf5"][lang], True, "white")
                    screen.blit(text_sure, (350, 510))
                    pygame.display.flip()
                    pygame.time.wait(5000)
                    guardar_resultado("records", "CPU")
                    pygame.time.wait(1000)
                    pygame.display.set_mode((0, 0), pygame.FULLSCREEN)              
                    return

                if turno == "Jugador" and key[pygame.K_SPACE]:
                    if ataque_realizado:
                        turno = "CPU"

                #EASTER EGGS

                elif key[pygame.K_k] and key[pygame.K_n] and not easter_egg and barcos_no_colocados==0:
                    fondo = pygame.image.load(os.path.join(BASE_DIR, "eggs", "easter.png"))
                    fondo = pygame.transform.scale(fondo, (1200, 600))
                    easter_egg=True
                if easter_egg:
                    if key[pygame.K_r]:
                        fondo = pygame.image.load(os.path.join(BASE_DIR, "eggs", "easter2.png"))
                        fondo = pygame.transform.scale(fondo, (1200, 600))
                        
                    elif key[pygame.K_z]:
                        fondo = pygame.image.load(os.path.join(BASE_DIR, "eggs", "easter4.png"))
                        fondo = pygame.transform.scale(fondo, (1200, 600))
                        
                    elif key[pygame.K_v]:
                        fondo = pygame.image.load(os.path.join(BASE_DIR, "eggs", "easter1.png"))
                        fondo = pygame.transform.scale(fondo, (1200, 600))
                        
                    elif key[pygame.K_p]:
                        fondo = pygame.image.load(os.path.join(BASE_DIR, "eggs", "easter3.png"))
                        fondo = pygame.transform.scale(fondo, (1200, 600))

                    #EVENTO MIKU

                    elif key[pygame.K_h] and key[pygame.K_a] and key[pygame.K_t]:
                        pygame.mixer.music.stop()
                        pygame.mixer.music.load(os.path.join(BASE_DIR, "eggs", "egg.mp3"))
                        pygame.mixer.music.play(-1)
                        cpu_img = pygame.image.load(os.path.join(BASE_DIR, "eggs", "eggh.jpg"))
                        cpu_img = pygame.transform.scale(cpu_img, (96, 96))
                        miku=True
                       
                        for filas in range(10):
                            for columnas in range(10):
                                tablero_cpu[filas][columnas] = "X"
                                impactos_jugador+=1
                        
                        total_casillas = False

#ATAQUE DEL CPU
            if turno == "CPU" :
                screen.blit(transicion[id_frame],(0,0))
                pygame.display.update()

                
                resultado = cpu_atq(xc, yc, ultimo_impacto, ataques_previos)
                if resultado:
                    x, y, pos, ataques_previos = resultado 
                    if tablero_jugador[x][y] in ["a", "s", "d", "p"]:
                        tablero_jugador[x][y] = 'X'
                        impactos_cpu += 1
                        ultimo_impacto = (x, y)
                    elif tablero_jugador[x][y] in ['-']:
                        tablero_jugador[x][y] = "F"
                        ultimo_impacto = None

                pygame.display.update()

                textcpu = fuente_grande.render(trad_juego["turno_cpu"][lang], True, "white")
                screen.blit(textcpu, (400, 280))

                for _ in range(7 * len(transicion)):
                    screen.blit(transicion[id_frame], (0,0))
                    screen.blit(textcpu, (400, 280))
                    id_frame = (id_frame + 1) % len(transicion)
                    pygame.display.update()
                    clock.tick(50)
                        
                turno = "Jugador"
                ataque_realizado = False
                cara_mostrar=False

            if barcos_no_colocados == 0 and not tableros_inter:
                tablero_pos, tablero_mini_pos = tablero_mini_pos, tablero_pos
                tablero_tam, tablero_mini_tam = tablero_mini_tam, tablero_tam
                tablero_img = pygame.transform.scale(pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png")), tablero_tam)
                tablero_mini_img = pygame.transform.scale(pygame.image.load(os.path.join(BASE_DIR, "battleship", "tablero.png")), tablero_mini_tam)
                tableros_inter = True

            elif tableros_inter:
                casilla = 16
                casilla_mini = 32
                borde = 2
                borde_mini = 4
                casilla_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
                casilla_img = pygame.transform.scale(casilla_img, (casilla,casilla))
                casilla_mini_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "casilla.png"))
                casilla_mini_img = pygame.transform.scale(casilla_mini_img, (casilla_mini, casilla_mini))

                s_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "subma1.png"))
                s_img = pygame.transform.scale(s_img, (casilla*2, casilla))
                d_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "desc.png"))
                d_img = pygame.transform.scale(d_img, (casilla, casilla))
                p_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "portA.png"))
                p_img = pygame.transform.scale(p_img, (casilla*4, casilla))
                a_img = pygame.image.load(os.path.join(BASE_DIR, "battleship", "acora1.png"))
                a_img = pygame.transform.scale(a_img, (casilla*3, casilla))

                barcos['D']['imagen'] = d_img
                barcos['S']['imagen'] = s_img
                barcos['A']['imagen'] = a_img
                barcos['P']['imagen'] = p_img


    #FONDOS DIBUJADOS EN PANTALLA

            screen.fill("blue")
            screen.blit(fondo, (0,0))
            beta= transparente(oscurecer_fondo, 140)
            screen.blit(beta,(0,0))
            screen.blit(barra_info,(0,0))
            screen.blit(tablero_img, tablero_pos)
            screen.blit(cara_fondo,(907, 100))
            screen.blit(cpu_img,(916, 116))
            screen.blit(marco_mini_img,(908, 100))
            if not (cara_mostrar or inicio_partida):
                cara_act=random.choice(cara_cpu["acierto"])
                cara_mostrar=True

    #TABLERO DEL JUGADOR, NORMAL
            for fila in range(10):
                for columna in range(10):
                    screen.blit(casilla_img, (tablero_pos[0] + columna*(casilla + borde)+ borde,
                                    tablero_pos[1] + fila*(casilla + borde)+ borde))

            screen.blit(tablero_mini_img, tablero_mini_pos)

    #TABLERO DE ATAQUE  
            for filas in range(10):
                for columnas in range(10):
                    screen.blit(casilla_mini_img, (tablero_mini_pos[0] + columnas*(casilla_mini + borde_mini) + borde_mini,
                                    tablero_mini_pos[1] + filas*(casilla_mini + borde_mini)+ borde_mini))
            
    #TABLERO DEL JUGADOR, PREVISUALIZACION
            for fila in range(10):
                for columna in range(10):
                    celda = recorrer(matriz_jugador, fila, columna)
                    if celda:
                        id_celda, orient, tipo = celda
                        info = barcos[id_celda]
                        if tipo != "1":
                            continue
                        img = info['imagen']
                        img_dib = pygame.transform.rotate(img, 270) if orient == 'vertical' else img
                        screen.blit(img_dib, (tablero_pos[0] + columna*(casilla + borde)+ borde, tablero_pos[1] + fila*(casilla + borde)+ borde))

            if barcos_no_colocados > 0:
                mouse = pygame.mouse.get_pos()
                pos = obtener_casilla(mouse[0], mouse[1])
                if pos:
                    fila, columna = pos
                    info = barcos[id_colocar]
                    lon = info['lon']
                    img = info['imagen']

                    img_prev = pygame.transform.rotate(img, 270) if orientacion == 'vertical' else img

                    img_prev = transparente(img_prev, 140)

                    valido = puedecolocarsese(matriz_jugador, fila, columna, lon, orientacion)
                    if not valido:
                        img_prev = img_prev.copy()
                        img_prev.fill((255, 0, 0, 120), special_flags=pygame.BLEND_RGBA_MULT)

                    screen.blit(img_prev, (400 + columna*36 + borde, 100 + fila*36 + borde))

    #DIBUJAR ATAQUES DEL CPU EN PANTALLA
            if tableros_inter:
                for fila in range(10):
                    for columna in range(10):
                        if tablero_jugador[fila][columna] == 'X':
                            screen.blit(impacto_mini_img,(tablero_pos[0] + columna*(casilla + borde)+ borde, tablero_pos[1] + fila*(casilla + borde)+ borde))

                        elif tablero_jugador[fila][columna] == 'F':
                            screen.blit(fallo_mini_img, (tablero_pos[0] + columna*(casilla + borde)+ borde, tablero_pos[1] + fila*(casilla + borde)+ borde))
            screen.blit(marco_img,(36, 82))

    #TEXTO PARA LOS BARCOS
            if barcos_no_colocados>0:
                text_s = trad_juego["colocar_barcos"][lang].format(bar=trad_barcos[id_colocar][lang], cantidad=barcos[id_colocar]['contador'], orientacion=orientacion)
                text_i = trad_juego["controles1"][lang]
            else:
                text_s = trad_juego["colocacion_lista"][lang]
                text_i = trad_juego["controles2"][lang]

            screen.blit(fuente.render(text_s, True, ("white")), (10, 10))

            screen.blit(fuente_mini.render(text_i, True, ("white")), (10, 40))

            if barcos_no_colocados==0 and not inicio_partida:
                for fila in tablero_jugador:
                    print(fila)
                print(trad_juego["tab_cpu"][lang])
                for fila in tablero_cpu:
                    print(fila)
                inicio_partida = True

    #ATAQUES DEL JUGADOR
            mouse_pos = pygame.mouse.get_pos()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if tableros_inter and not ataque_realizado:
                    posicion = obtener_casillaCPU(mouse_pos[0], mouse_pos[1])
                    if posicion:
                        filas, columnas = posicion
                        if tablero_cpu[filas][columnas] in ['d','s','a','p']:
                            tablero_cpu[filas][columnas] = 'X' 
                            acierto_snd.play()
                            impactos_jugador += 1
                            ataque_realizado=True
                            # Verificar hundimiento
                            hundido = barcos_hundidos(tablero_cpu)

                            if hundido:
                                print(f"¡Hundiste el {hundido}!")
        
                            if not cara_mostrar:
                                cara_act=random.choice(cara_cpu["acierto"])
                                cara_mostrar=True

                        elif tablero_cpu[filas][columnas] == '-':
                            tablero_cpu[filas][columnas] = 'F'
                            fallo_snd.play()
                            ataque_realizado=True
                            if not cara_mostrar:
                                cara_act=random.choice(cara_cpu["fallo"])
                                cara_mostrar=True
                            
                        rondas += 1
            if not miku:
                screen.blit(cara_act,(946, 136))
            if impactos_cpu>=16:
                musica = random.choice(tension_mus)

    #ANIMAR ATAQUE DEL JUGADOR
        for filas in range(10):
            for columnas in range(10):
                if tablero_cpu[filas][columnas] == 'X':
                    animar_casilla(screen, filas, columnas, impacto_anim, frames_X, tablero_mini_pos, casilla_mini, borde_mini)
                    
                        
                elif tablero_cpu[filas][columnas] == 'F':
                    animar_casilla(screen, filas, columnas, fallo_anim, frames_F, tablero_mini_pos, casilla_mini, borde_mini)
                    
    #RECORDS
            if (impactos_jugador == 20 and total_casillas) or not total_casillas:
                pygame.mixer.music.stop()
                musica = random.choice(victoria_mus)
                pygame.mixer.music.load(musica)
                pygame.mixer.music.play(-1)
                puntaje = max(0, 200 - (rondas * 2))
                nuevo_record = ""
                if (puntaje > max_puntaje) and not miku:
                    max_puntaje = puntaje
                    guardar_high_score(max_puntaje)
                    nuevo_record = trad_juego["nuevo_record"][lang]
                
                text_final1 = fuente.render(trad_juego["tf1"][lang], True, "white")
                text_final2 = fuente.render(f"{trad_juego["tf2"][lang]} {puntaje} {nuevo_record}", True, "white")
                text_final3 = fuente.render(f"{trad_juego["tf3"][lang]} {max_puntaje}", True, "white")
                
                screen.blit(text_final1, (350, 480))
                screen.blit(text_final2, (350, 510))
                screen.blit(text_final3, (350, 540))

                guardar_resultado(nombre_carpeta, "Jugador")
                
                pygame.display.flip()
                pygame.time.wait(5000)
                pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                return

    #GANADOR EL CPU
            if impactos_cpu == 20:
                pygame.mixer.music.stop()
                derrota_snd.play()

                text_final4 = fuente.render(trad_juego["tf4"][lang], True, "white")

                screen.blit(text_final4, (350, 510))

                guardar_resultado(nombre_carpeta, "CPU")
                
                pygame.display.flip()
                pygame.time.wait(5000)
                pygame.display.set_mode((0, 0), pygame.FULLSCREEN)              
                return

        pygame.display.flip()

    pygame.quit()
    return
if __name__=="__main__":
    xc=random.randint(0,9)
    yc=random.randint(0,9)
    juego(xc,yc)
