def obtener_casilla(x, y):
    inicix = 400
    iniciy = 100
    dx = x - inicix
    dy = y - iniciy
    if dx < 0 or dy < 0:
        return None
    columna = dx // 36
    fila = dy // 36
    if 0 <= fila < 10 and 0 <= columna < 10:
        return fila, columna
    return None

def obtener_casillaCPU(x, y):
    inicx = 400
    inicy = 100
    dix = x - inicx
    diy = y - inicy
    if dix < 0 or diy < 0:
        return None
    columnas = dix // 36
    filas = diy // 36
    if 0 <= filas < 10 and 0 <= columnas < 10:
        return filas, columnas
    return None

def transparente(img, alpha):
    copia = img.copy()
    copia.set_alpha(alpha)
    return copia

def letras():
    return{"a":0,"b":1,"c":2,"d":3,"e":4,"f":5,"g":6,"h":7,"i":8,"j":9}

def numeros():
    return{0:"a",1:"b",2:"c",3:"d",4:"e",5: "f",6:"g",7:"h",8:"i",9:"j"}

def atq1():
    return ["a0","a2","a4","a6","a8",
    "b1","b3","b5","b7","b9",
    "c0","c2","c4","c6","c8",
    "d1","d3","d5","d7","d9",
    "e0","e2","e4","e6","e8",
    "f1","f3","f5","f7","f9",
    "g0","g2","g4","g6","g8",
    "h1","h3","h5","h7","h9",
    "i0","i2","i4","i6","i8",
    "j1","j3","j5","j7","j9"]

def atq2():
    return ["a1","a3","a5","a7","a9",
    "b0","b2","b4","b6","b8",
    "c1","c3","c5","c7","c9",
    "d0","d2","d4","d6","d8",
    "e1","e3","e5","e7","e9",
    "f0","f2","f4","f6","f8",
    "g1","g3","g5","g7","g9",
    "h0","h2","h4","h6","h8",
    "i1","i3","i5","i7","i9",
    "j0","j2","j4","j6","j8"]

def atq3():
    return ["a1","a3","a5","a7","a9",
    "b0","b2","b4","b6","b8",
    "c1","c3","c5","c7","c9",
    "d0","d2","d4","d6","d8",
    "e1","e3","e5","e7","e9",
    "f0","f2","f4","f6","f8",
    "g1","g3","g5","g7","g9",
    "h0","h2","h4","h6","h8",
    "i1","i3","i5","i7","i9",
    "j0","j2","j4","j6","j8",
    "a0","a2","a4","a6","a8",
    "b1","b3","b5","b7","b9",
    "c0","c2","c4","c6","c8",
    "d1","d3","d5","d7","d9",
    "e0","e2","e4","e6","e8",
    "f1","f3","f5","f7","f9",
    "g0","g2","g4","g6","g8",
    "h1","h3","h5","h7","h9",
    "i0","i2","i4","i6","i8",
    "j1","j3","j5","j7","j9"]

def barcos_hundidos(tablero_cpu):
    """
    Verifica si algún barco está completamente hundido (todos sus casilleros son 'X').
    Retorna el nombre del barco hundido si lo hay, None si no.
    """
    barcos_por_longitud = {
        1: 'Destructor',
        2: 'Submarino',
        3: 'Acorazado',
        4: 'Portaaviones'
    }

    visitado = [[False]*10 for _ in range(10)]

    def dfs(i, j):
        coords = []
        pila = [(i, j)]
        while pila:
            x, y = pila.pop()
            if 0 <= x < 10 and 0 <= y < 10 and not visitado[x][y] and tablero_cpu[x][y] == 'X':
                visitado[x][y] = True
                coords.append((x, y))
                for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 10 and 0 <= ny < 10:
                        pila.append((nx, ny))
        return coords

    for i in range(10):
        for j in range(10):
            if tablero_cpu[i][j] == 'X' and not visitado[i][j]:
                coords = dfs(i, j)
                longitud = len(coords)
                if longitud in barcos_por_longitud:
                    return barcos_por_longitud[longitud]

    return None  # ningún barco hundido