import os
import re
import rsa
from pathlib import Path
import math

def pedir_nombre() -> str:
    
    patron_prohibidos = re.compile(r'[\\/:*?"<>|]') #partron para evitar nombres con caracteres no permitidos

    while True:
        nombre = input("Nombre de ususario: ").strip() #strip para quitar espacios al inicio y al final, es por estética
        if not nombre:
            print("El nombre no puede estar vacío")
        
        elif patron_prohibidos.search(nombre): # validar con regex
            print('El nombre contiene caracteres no permitidos (\\ / : * ? " < > |), escoja otro nombre.')
        
        else:
            return nombre
    
    
def pedir_entero(texto: str, min_val=None) -> int:
    """Pide un entero al usuario, con opción a definir un valor mínimo lo cual permite reutilizar la función"""
    while True:#bucle hasta que se introduzca un entero válido
        try:
            val = int(input(texto).strip())
            if min_val is not None and val < min_val:# Si se ha definido un valor mínimo, se comprueba
                print(f"El valor debe ser >= {min_val}. Intenta otra vez.")
                raise ValueError# Lanzar excepción para que imprima el mensaje de error y vuelva al inicio del bucle 
            return val
        except ValueError:# mensaje de error
            print("Entrada no válida: introduce un número entero.") 

    

if __name__ == "__main__":

    cancelado = False
    while not cancelado:

        print("=== Registrar nuevo usuario RSA ===")

        nombre = pedir_nombre()

        # Pedimos rango de primos
        min_primo = pedir_entero("Valor mínimo (incluido) del intervalo para p1 y p2, mínimo 2: ", min_val=2)
        max_p_min = max(min_primo,4)
        max_primo = pedir_entero("Valor máximo (exluido) del intervalo para p1 y p2, mínimo 4: ", min_val=max_p_min)

        # Generar claves de RSA 
        n, e, d = rsa.generar_claves(min_primo, max_primo)

        max_code = 0x10FFFF # 1114111
        max_padding = math.floor(math.log10((n - 1) / max_code)) # Explicad en memoria
        # Si no se puede usar padding
        if max_padding < 0:
            max_padding = 0
        digitos_padding = pedir_entero(f"Número de cifras de padding para la comunicación con ese usuario max numero para n seleccionada es {max_padding}: ", min_val=0)
        # Si introduce un numero no debido
        while digitos_padding > max_padding:
            digitos_padding = pedir_entero(f"Número de cifras de padding para la comunicación con ese usuario max numero para n seleccionada es {max_padding}: ", min_val=0)

        # Se ha empleado la clase Path de pathlib para manejar rutas de ficheros
        # Path,cwd() devuelve la ruta del directorio actual, creamos una subcarpeta "Usuarios"
        # mkdir con parents=True y exist_ok=True crea la carpeta sin error si ya existe
        usuarios_dir = Path.cwd() / "Usuarios"
        usuarios_dir.mkdir(parents=True, exist_ok=True)

        # Nombres de ficheros
        pub_filename = usuarios_dir / f"pub_{nombre}.txt"
        priv_filename = usuarios_dir / f"priv_{nombre}.txt"

        # Comprobar si existen los ficheros y pregutamos para sobrescribir
        if pub_filename.exists() or priv_filename.exists():
            respuesta = input(f"Ya existen ficheros para el usuario '{nombre}'. ¿Deseas sobrescribirlos? [si/no]: ").strip().lower()
            if respuesta not in ("sí", "si", "s"):# opciones de confirmación
                print("Operación cancelada.")
                cancelado = True  # Salir del bucle principal

        # escribo en el fichero público n, e y padding
        with pub_filename.open("w", encoding="utf-8") as fpub:
            fpub.write(f"{n}\n")
            fpub.write(f"{e}\n")
            fpub.write(f"{digitos_padding}\n")

        # escribo en el fichero privado d
        with priv_filename.open("w", encoding="utf-8") as fpriv:
            fpriv.write(f"{d}\n")

    
        print("Usuario registrado correctamente.")
        print(f"Ficheros creados en: {usuarios_dir}")
        print(f"  - {pub_filename.name}")
        print(f"  - {priv_filename.name}")

        cancelado = True