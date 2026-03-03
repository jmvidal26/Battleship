import random
from tableros import matrizA, printmatrizA, printmatriz
from barcos import puedecolocarsese, colocar_barcos
from utilidades import letras, numeros, atq1, atq2, atq3

def cpu():
    barcos_cpu = {
        'D': {'contador': 4, 'lon': 1},
        'S': {'contador': 3, 'lon': 2},
        'A': {'contador': 2, 'lon': 3},
        'P': {'contador': 1, 'lon': 4}
    }
    tab_ataq = matrizA()
    matzA=printmatrizA()

    totalA = 10
    barcos_keys = list(barcos_cpu.keys())
    cp='D'

    while totalA > 0:
        filas = random.randint(0, 9)
        columnas = random.randint(0, 9)
        orientacion = random.choice(['horizontal', 'vertical'])
        cpuinf = barcos_cpu[cp]
        if cpuinf['contador'] > 0 and puedecolocarsese(tab_ataq, filas, columnas, cpuinf['lon'], orientacion):
            colocar_barcos(tab_ataq, filas, columnas, cpuinf['lon'], cp, orientacion)
            if cp=='D':
                matzA[filas][columnas]='d'
            if cp=='S':
                matzA[filas][columnas]='s'
                if orientacion=='vertical':
                    matzA[filas+1][columnas]='s'
                else:
                    matzA[filas][columnas+1]='s'
            if cp=='A':
                matzA[filas][columnas]='a'
                if orientacion=='vertical':
                    matzA[filas+1][columnas]='a'
                    matzA[filas+2][columnas]='a'
                else:
                    matzA[filas][columnas+1]='a'
                    matzA[filas][columnas+2]='a'
            if cp=='P':
                matzA[filas][columnas]='p'
                if orientacion=='vertical':
                    matzA[filas+1][columnas]='p'
                    matzA[filas+2][columnas]='p'
                    matzA[filas+3][columnas]='p'
                else:
                    matzA[filas][columnas+1]='p'
                    matzA[filas][columnas+2]='p'
                    matzA[filas][columnas+3]='p'

            cpuinf['contador'] -= 1
            totalA -= 1
            if cpuinf['contador'] == 0:
                idx = barcos_keys.index(cp)
                if idx + 1 < len(barcos_keys):
                    cp = barcos_keys[idx + 1]
    return matzA

import random

def cpu_atq(xc, yc, barcos_detectados=None, ataques_previos=None):
    mat1 = atq1()
    mat2 = atq2()
    mat3= atq3()
    num = numeros()
    let = letras()

    if ataques_previos is None:
        ataques_previos = set()

    xcpu = num[xc]
    poscpu = xcpu + str(yc)

    def convertir_pos(pos):
        x = let[pos[0]]
        y = int(pos[1])
        return (x, y)

    if not barcos_detectados:
        if poscpu in mat1:
            opciones = [p for p in mat1 if p not in ataques_previos]
        elif poscpu in mat2:
            opciones = [p for p in mat2 if p not in ataques_previos]

        if not opciones:
            print("⚠️ No quedan coordenadas disponibles")
            opciones = [p for p in (mat3) if p not in ataques_previos]
            

        atq_cpu = random.choice(opciones)
        ataques_previos.add(atq_cpu)
        x, y = convertir_pos(atq_cpu)
        return (x, y, atq_cpu, ataques_previos)

    else:
        x, y = barcos_detectados
        posibles = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        posibles = [(px, py) for (px, py) in posibles if 0 <= px < 10 and 0 <= py < 10]

        # convertir posibles a strings para comparar con ataques_previos
        posibles_str = [num[px] + str(py) for (px, py) in posibles if (num[px] + str(py)) not in ataques_previos]

        if posibles_str:
            atq_cpu = random.choice(posibles_str)
            ataques_previos.add(atq_cpu)
            x, y = convertir_pos(atq_cpu)
            return (x, y, atq_cpu, ataques_previos)
        else:
            opciones = [p for p in (mat1 + mat2) if p not in ataques_previos]
            if not opciones:
                print("⚠️ No quedan coordenadas disponibles")
                return None
            atq_cpu = random.choice(opciones)
            ataques_previos.add(atq_cpu)
            x, y = convertir_pos(atq_cpu)
            return (x, y, atq_cpu, ataques_previos)