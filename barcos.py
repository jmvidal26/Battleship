from tableros import recorrer

def puedecolocarsese(tab, fila, columna, lon, orientacion):
    if orientacion == 'vertical':
        if fila + lon > 10:
            return False
        for i in range(lon):
            if recorrer(tab, fila + i, columna):
                return False
    else:
        if columna + lon > 10:
            return False
        for i in range(lon):
            if recorrer(tab, fila, columna + i):
                return False
    return True

def colocar_barcos(tab, fila, columna, lon, BarcoT, orientacion):
    if orientacion == 'vertical':
        for i in range(lon):
            if i == 0:
                tab[fila + i][columna] = (BarcoT, orientacion, "1")
            else:
                tab[fila + i][columna] = (BarcoT, orientacion, "2")
    else:
        for i in range(lon):
            if i == 0:
                tab[fila][columna + i] = (BarcoT, orientacion, "1")
            else:
                tab[fila][columna + i] = (BarcoT, orientacion, "2")
