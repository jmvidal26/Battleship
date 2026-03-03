def matriz():
    matriz=[[None] * 10 for i in range(10)]
    return matriz

def matrizA():
    matrizA=[[None] * 10 for i in range(10)]
    return matrizA

def printmatriz():
    mat=[["-"] * 10 for i in range(10)]
    return mat

def printmatrizA():
    matA=[["-"] * 10 for i in range(10)]
    return matA

def recorrer(tab, fila, columna):
    return tab[fila][columna]
