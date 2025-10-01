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
    patron_primo = re.compile(r'primo\((-?\d+)\)')
    patron_primos = re.compile(r'primos\((-?\d+),\s*(-?\d+)\)')
    patron_coprimo = re.compile(r'coprimos\((-?\d+),\s*(-?\d+)\)')
    patron_mcd = re.compile(r'mcd\((-?\d+),\s*(-?\d+)\)')
    patron_factorizar = re.compile(r'factorizar\((-?\d+)\)')
    patron_mcd_n = re.compile(r'mcd_n\((\[\s*(-?\d+\s*;\s*)*-?\d+\s*\])\)')  #alomejor hay que quitar el capturing group de fuera
    patron_pow = re.compile(r'pow\((-?\d+),\s*(-?\d+),\s*(-?\d+)\)')
    patron_inv = re.compile(r'inv\((-?\d+),\s*(-?\d+)\)')
    patron_euler = re.compile(r'euler\((-?\d+)\)')
    patron_legendre = re.compile(r'[Ll]egendre\((-?\d+),\s*(-?\d+)\)')
    patron_sistemas = re.compile(r'resolverSistema\(\s*((?:\[\s*-?\d+\s*(?:;\s*-?\d+\s*)*\]\s*,?\s*)+)\)')
    patron_raiz = re.compile(r'raiz\((-?\d+),\s*(-?\d+)\)')
    patron_ecCuadratica = re.compile(r'ecCuadratica\((-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\)')
    patron_bezout = re.compile(r'bezout\((-?\d+),\s*(-?\d+)\)')

    # linea = linea.rstrip()
    # primo = patron_primo.findall(linea)
    # primos = patron_primos.findall(linea)
    # coprimo = patron_coprimo.findall(linea)
    # mcd_match = patron_mcd.findall(linea)
    # factorizar_match = patron_factorizar.findall(linea)
    # mcd_n = patron_mcd_n.findall(linea)
    # pow_match = patron_pow.findall(linea)
    # inv = patron_inv.findall(linea)
    # euler_match = patron_euler.findall(linea)
    # legendre_match = patron_legendre.findall(linea)
    # sistemas_match = patron_sistemas.findall(linea)
    # raiz_match = patron_raiz.findall(linea)
    # ec_match = patron_ecCuadratica.findall(linea)
    # bezout_match = patron_bezout.findall(linea)

    # if primo:
    #     numero = int(primo[0])
    #     if es_primo(numero):
    #         fout.write("Sí")
    #     else:
    #         fout.write("No")

    patrones = {
        "primo(": re.compile(r'primo\((-?\d+)\)'),
        "primos(": re.compile(r'primos\((-?\d+),\s*(-?\d+)\)'),
        "coprimos(": re.compile(r'coprimos\((-?\d+),\s*(-?\d+)\)'),
        "mcd(": re.compile(r'mcd\((-?\d+),\s*(-?\d+)\)'),
        "factorizar(": re.compile(r'factorizar\((-?\d+)\)'),
        "mcd_n(": re.compile(r'mcd_n\((\[\s*(-?\d+\s*;\s*)*-?\d+\s*\])\)'),  #alomejor hay que quitar el capturing group de fuera
        "pow(": re.compile(r'pow\((-?\d+),\s*(-?\d+),\s*(-?\d+)\)'),
        "inv(": re.compile(r'inv\((-?\d+),\s*(-?\d+)\)'),
        "euler(": re.compile(r'euler\((-?\d+)\)'),
        "legendre(": re.compile(r'[Ll]egendre\((-?\d+),\s*(-?\d+)\)'),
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
        if es_primo(numero):
            fout.write("Si")
        else:
            fout.write("No")

    def procesar_coprimos(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        if coprimos(a, b):
            fout.write("Si")
        else:
            fout.write("No")

    def procesar_primos(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        lista = lista_primos(a, b)
        if lista:
            fout.write(", ".join(str(n) for n in lista))
        else:
            fout.write("NE")

    def procesar_mcd(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])

        fout.write(str(mcd(a, b)))


    def procesar_bezout(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        gcd, x, y = bezout(a, b)
        fout.write(f"{gcd}, {x}, {y}")
        
    def procesar_mcd_n(matches):
        numeros_str = re.findall(r'-?\d+', matches[0])  # extrae todos los enteros
        numeros = []    
        for n in numeros_str:
            numeros.append(int(n))
        fout.write(str(mcd_n(numeros)))

    # def procesar_mcd_n(matches):
    #     numeros_str = re.findall(r'-?\d+', matches[0])
    #     numeros = [int(n) for n in numeros_str]
    #     fout.write(str(mcd_n(numeros)))



    def procesar_factorizar(matches):
        a = int(matches[0])
        fact = factorizar(a)
        fout.write(", ".join([f"{p}: {e}" for p, e in fact.items()]))

    def procesar_pow(matches):
        try:
            a = int(matches[0][0])
            b = int(matches[0][1])
            c = int(matches[0][2])
            fout.write(str(potencia_mod_p(a, b, c)))
        except:
            fout.write("NE")

    def procesar_inv(matches):
        try:
            a = int(matches[0][0])
            b = int(matches[0][1])
            fout.write(str(inversa_mod_p(a, b)))
        except:
            fout.write("NE")

    def procesar_euler(matches):
        a = int(matches[0])
        fout.write(str(euler(a)))

    def procesar_legendre(matches):
        a = int(matches[0][0])
        b = int(matches[0][1])
        fout.write(str(legendre(a, b)))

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
            fout.write(f"{r} (mod {m})")
        except:
            fout.write("NE")





    funciones = {
        "primo(": procesar_primo,
        "coprimos(": procesar_coprimos,
        "primos(": procesar_primos,
        "mcd(": procesar_mcd,
        "factorizar(": procesar_factorizar,
        "mcd_n(":procesar_mcd_n,# Implementar si se necesita
        "pow(": procesar_pow,
        "inv(": procesar_inv,
        "euler(": procesar_euler,
        "legendre(": procesar_legendre,
        "resolverSistema(": procesar_sistemas,
        # "raiz(": procesar_raiz,
        # "ecCuadratica(": procesar_ecCuadratica,
        "bezout(": procesar_bezout
    }

    # ------------------------
    # Procesamiento línea por línea
    # ------------------------
    # for linea in fin:
    #     linea = linea.rstrip()
    #     for clave, patron in patrones.items():
    #         if clave in linea:  # FILTRADO rápido
    #             matches = patron.findall(linea)
    #             if matches:
    #                 funciones[clave](matches)
    #             break  # una vez procesada la línea, pasar a la siguiente
    #     fout.write("\n")

    for linea in fin:
        linea = linea.rstrip()
        procesado = False
        for clave, patron in patrones.items():
            if clave in linea:
                matches = patron.findall(linea)
                if matches:
                    funciones[clave](matches)
                    procesado = True
                break
        if not procesado:
            fout.write("Comando no reconocido")
        fout.write("\n")

if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Bienvenido al modo Interactivo, escriba el comando deseado o deje una linea vacia para salir")
        while True:
            comando = input("--> ").strip()
            if comando == "":
                break
            run_commands(comando,sys.stdout)
    elif len(sys.argv) == 3:
        with open(sys.argv[1], "r") as fin, open(sys.argv[2], "w") as fout:
            run_commands(fin, fout)