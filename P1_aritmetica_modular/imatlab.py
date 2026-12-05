"""
imatlab.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Sistema interactivo IMAT-LAB de resolución de ecuaciones en aritmética modular.

Interfaz de acceso interactivo o por lotes a la librería modular.py. Si este script se ejecuta sin par´ametros,
lanzar´a la interfaz de usuario para el modo interactivo.
"""

from typing import TextIO
from modular import*
import sys
import re



def run_commands(fin:TextIO,fout:TextIO): #salida predeterminada por terminal 
    """ Recibe un manejador fin de un fichero de texto ya abierto para lectura y otro de un fichero de salida
    ya abierto para escritura y ejecuta línea por línea los comandos proporcionados por fin, escribiendo los resultados en fout.
    Si fin y fout no corresponden con la entrada y salida esáandar, esta función ejecuta el modo de procesamiento
    por lotes de IMAT-LAB para la entrada fin, guardando el resultado en el fichero fout.

    Args:
        fin (TextIO): Fichero de entrada. Manejador de un fichero de texto ya abierto para lectura.
        fout (TextIO): Fichero de salida. Manejador de un fichero de texto ya abierto para escritura.
    
    Returns: None
    
    Raises: None
    
    Examples:
        run_commands(sys.stdin,sys.stdout) lanza el modo interactivo y ejecuta línea por línea los comandos que
            el usuario lanza desde la entrada estándar.
    """


    # diccionario con los patrones de expresiones regulares para filtrar las cadenas 
    patrones = {
        "primo(": re.compile(r'primo\((-?\d+)\)'),
        "primos(": re.compile(r'primos\((-?\d+),\s*(-?\d+)\)'),
        "coprimos(": re.compile(r'coprimos\((-?\d+),\s*(-?\d+)\)'),
        "mcd(": re.compile(r'mcd\((-?\d+(?:,\s*-?\d+)*)\)'),
        "factorizar(": re.compile(r'factorizar\((-?\d+)\)'),
        "pow(": re.compile(r'pow\((-?\d+),\s*(-?\d+),\s*(-?\d+)\)'),
        "inv(": re.compile(r'inv\((-?\d+),\s*(-?\d+)\)'),
        "euler(": re.compile(r'euler\((-?\d+)\)'),
        "legendre(": re.compile(r'legendre\((-?\d+),\s*(-?\d+)\)'),
        "resolverSistema(":re.compile(r'resolverSistema\(\s*((?:\[\s*-?\d+\s*(?:;\s*-?\d+\s*)*\]\s*,?\s*)+)\)'),
        "raiz(": re.compile(r'raiz\((-?\d+),\s*(-?\d+)\)'),
        "ecCuadratica(": re.compile(r'ecCuadratica\((-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\)'),
        "bezout(": re.compile(r'bezout\((-?\d+),\s*(-?\d+)\)')
    }

    
    # ------------------------
    # Funciones de procesamiento
    # ------------------------

    def procesar_primo(matches):
        numero = int(matches[0])
        if es_primo(numero): # Reviso si es primo y escribo si o no
            fout.write("Sí")
        else:
            fout.write("No")

    def procesar_coprimos(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        if coprimos(a, b): #Reviso si son comrpimos y escribo si o no
            fout.write("Sí")
        else:
            fout.write("No")

    def procesar_primos(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        lista = lista_primos(a, b) #obtengo la lista de primios entre a y b, si no hay escribo NE (No Existe)
        if lista:
            fout.write(", ".join(str(n) for n in lista))
        else:
            fout.write("NE")

    def procesar_mcd(matches):
        contenido = matches[0]
        numeros_str = re.findall(r'-?\d+', contenido)
        numeros = []
        for n in numeros_str:
            numeros.append(int(n))  # convertir a entero uno por uno

        if len(numeros) == 1:
            fout.write(f"{numeros[0]}")
        elif len(numeros) == 2:
            a = numeros[0]
            b = numeros[1]
            fout.write(str(mcd(a, b)))
        else:
            fout.write(str(mcd_n(numeros)))


    def procesar_bezout(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        gcd, x, y = bezout(a, b) #devuelvo un resultado entero de ax + by y el MCD
        fout.write(f"{gcd}, {x}, {y}")
        

    def procesar_factorizar(matches):
        a = int(matches[0])
        fact = factorizar(a)
        if fact == {}:#Si no se puede fatorizar
            fout.write("0") #  escribo esto para que coincida con el test
        else:
            if type(fact) != dict:
                fout.write(str(fact))
            else:
                fout.write(", ".join([f"{p}: {e}" for p, e in fact.items()])) #devuelvo el primo y las veces que esta contenido


    def procesar_pow(matches):
        try:
            a = int(matches[0][0])
            b = int(matches[0][1])
            c = int(matches[0][2])
            fout.write(str(potencia_mod_p(a, b, c)))
        except:
            fout.write("NE") #Si hay un error escribo NE

    def procesar_inv(matches):
        try:
            a = int(matches[0][0])
            b = int(matches[0][1])
            fout.write(str(inversa_mod_p(a, b)))
        except: #Si hay un error escribo NE
            fout.write("NE")

    def procesar_euler(matches):
        a = int(matches[0])
        fout.write(str(euler(a))) # escribo el resultado de phi de Euler para el numero

    def procesar_legendre(matches):
        try:
            a = int(matches[0][0])
            b = int(matches[0][1])
            fout.write(str(legendre(a, b))) # Escrubi el símbolo de Legendre
        except: # SI hay un error escribo NE
            fout.write("NE")

    def procesar_sistemas(matches):
        inside = matches[0]
        try:
            tres_ls = re.findall(r'\[([^\]]+)\]', inside)
            alist, blist, plist = [], [], []
            for t in tres_ls:
                a_str, b_str, p_str = [s.strip() for s in t.split(";")]
                alist.append(int(a_str))
                blist.append(int(b_str))
                plist.append(int(p_str))
            r, m = resolver_sistema_congruencias(alist, blist, plist)
            fout.write(f"{r} (mod {m})") #Escribo la solucion del sistema
        except:
            fout.write("NE") # Si hay error escribo NE




    #Diccionario que asocia cada comando con su función de procesamiento
    funciones = {
        "primo(": procesar_primo,
        "coprimos(": procesar_coprimos,
        "primos(": procesar_primos,
        "mcd(": procesar_mcd,
        "factorizar(": procesar_factorizar,
        "pow(": procesar_pow,
        "inv(": procesar_inv,
        "euler(": procesar_euler,
        "legendre(": procesar_legendre,
        "resolverSistema(": procesar_sistemas,
        "bezout(": procesar_bezout
    }


    for linea in fin:#recorro todas las lineas de la entrada
        linea = linea.rstrip() #importante quitar el salto de linea
        procesado = False
        for clave, patron in patrones.items(): 
            if clave in linea and linea[:len(clave)]== clave:#filtro incial para evitar el uso de todas las expresiones regulares
                matches = patron.findall(linea) #aplico regex
                if matches:
                    funciones[clave](matches)
                    procesado = True
                break
        #Aviso en caso de que no se encuentre el comando
        if not procesado:
            fout.write("NOP")
        fout.write("\n")

if __name__ == "__main__":
    if len(sys.argv) == 1:#si no hay argumentos -> modo interactivo
        print("Bienvenido al modo Interactivo, escriba el comando deseado o deje una linea vacia para salir")
        while True:
            comando = input("--> ").strip()
            if comando == "":
                break
            run_commands([comando],sys.stdout)
    elif len(sys.argv) == 3: #tcojo los argumentos para ponerlos de entrada y salida
        with open(sys.argv[1], "r") as fin, open(sys.argv[2], "w") as fout:
            run_commands(fin, fout)