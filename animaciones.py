import pygame
frames_X = {}
frames_F = {}
frame_J={}
frame_JF={}

def animar_casilla(screen, fila, columna, sprites, frames_dict, pos_ataque, cel, auxmin, fps=26):

    clock = pygame.time.Clock()
    key = (fila, columna)
    
    if key not in frames_dict:
        frames_dict[key] = 0

    frame = frames_dict[key]

    if frame < len(sprites):
        screen.blit(sprites[frame], (
            pos_ataque[0] + columna*(cel + auxmin) + auxmin,
            pos_ataque[1] + fila*(cel + auxmin) + auxmin
        ))
        pygame.display.update()
        frames_dict[key] += 1
        clock.tick(fps)
    else: 
        screen.blit(sprites[-1], (
            pos_ataque[0] + columna*(cel + auxmin) + auxmin,
            pos_ataque[1] + fila*(cel + auxmin) + auxmin
        ))
    