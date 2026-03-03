import pygame, sys

pygame.init()

ventana = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

imagen = pygame.image.load("Imagenes/Logo.png")
pygame.mixer.music.load("Musica/videoplayback.mp3")

rect_logo = imagen.get_rect(center=ventana.get_rect().center)


def intro():
    pygame.mixer.music.play()
    ventana.fill((0, 0, 0)); pygame.display.update()
    pygame.time.delay(1000)

    fade(True)   # Fade in
    pygame.time.delay(2000)
    fade(False)  # Fade out

    pygame.mixer.music.fadeout(2000)


def fade(entrando=True):
    rango = range(0, 256, 5) if entrando else range(255, -1, -5)
    for alpha in rango:
        imagen.set_alpha(alpha)
        ventana.fill((0, 0, 0))
        ventana.blit(imagen, rect_logo)
        pygame.display.update()
        pygame.time.delay(50)


