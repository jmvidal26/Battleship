from traducciones import trad_name, cargar_idioma

def pedir_nombres(name1, name2):
    import pygame
    import sys
    screen = pygame.display.get_surface()
    lang = cargar_idioma()
    font_input = pygame.font.Font(None, 48)
    clock = pygame.time.Clock()
    
    nombres = ["", ""]
    indice = 0  # 0 para Jugador 1, 1 para Jugador 2
    introduciendo = True

    while introduciendo:
        screen.fill((30, 30, 30))  # Fondo oscuro
        
        # Textos de guía
        pregunta = font_input.render(f"{trad_name['nombres'][lang]} {indice + 1}:", True, (255, 255, 255))
        nombre_surface = font_input.render(nombres[indice] + "|", True, (255, 255, 0))
        instruccion = font_input.render(trad_name['confirmar'][lang], True, (150, 150, 150))

        # Dibujar en pantalla
        screen.blit(pregunta, (100, 200))
        screen.blit(nombre_surface, (100, 260))
        screen.blit(instruccion, (100, 400))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if nombres[indice].strip() != "": # Evitar nombres vacíos
                        if indice == 0:
                            indice = 1
                        else:
                            introduciendo = False
                elif event.key == pygame.K_BACKSPACE:
                    nombres[indice] = nombres[indice][:-1]
                else:
                    # Limitar la longitud del nombre a 12 caracteres
                    if len(nombres[indice]) < 12:
                        nombres[indice] += event.unicode

        pygame.display.flip()
        clock.tick(30)
    
    return nombres[0], nombres[1]