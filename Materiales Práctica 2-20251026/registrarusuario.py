import os
import re
import rsa
from pathlib import Path

def pedir_nombre() -> str:

    patron_prohibidos = re.compile(r'[\\/:*?"<>|]')

    while True:
        nombre = input("Nombre de ususario: ").strip()
        if not nombre:
            print("El nombre no puede estar vacío")
        
        if patron_prohibidos.search(nombre): # validar con regex
            print('El nombre contiene caracteres no permitidos (\\ / : * ? " < > |), escoja otro nombre.')

        return nombre
    
# def min_primo():
#     while True:
#         try:
#             p_min = int(input("Valor mínimo (incluido) del intervalo para p1 y p2, mínimo 2"))
#             if p_min < 2:
#                 raise ValueError
#             return p_min
#         except ValueError:
#             print("introduce un numero entero")

# def max_primo(p_min):
#     while True:
#         try:
#             p_max = int(input("Valor mínimo (incluido) del intervalo para p1 y p2, mínimo 4"))
#             if p_max < 4 or p_max < p_min:
#                 raise ValueError
#             return p_max
#         except ValueError:
#             print("introduce un numero entero")
    
def pedir_entero(texto: str, min_val=None) -> int:
    while True:
        try:
            val = int(input(texto).strip())
            if min_val is not None and val < min_val:
                print(f"El valor debe ser >= {min_val}. Intenta otra vez.")
                raise ValueError
            return val
        except ValueError:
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
        digitos_padding = pedir_entero("Número de cifras de padding para la comunicación con ese usuario: ", min_val=0)

        n, e, d = rsa.generar_claves(min_primo, max_primo)

        usuarios_dir = Path.cwd() / "Usuarios"
        usuarios_dir.mkdir(parents=True, exist_ok=True)

        pub_filename = usuarios_dir / f"pub {nombre}.txt"
        priv_filename = usuarios_dir / f"priv {nombre}.txt"

        if pub_filename.exists() or priv_filename.exists():
            respuesta = input(f"Ya existen ficheros para el usuario '{nombre}'. ¿Deseas sobrescribirlos? [si/no]: ").strip().lower()
            if respuesta not in ("sí", "si", "Si", "s","SI","Sí"):
                print("Operación cancelada.")
                cancelado = True

        with pub_filename.open("w", encoding="utf-8") as fpub:
            fpub.write(f"{n}\n")
            fpub.write(f"{e}\n")
            fpub.write(f"{digitos_padding}\n")

        with priv_filename.open("w", encoding="utf-8") as fpriv:
            fpriv.write(f"{d}\n")


        print("Usuario registrado correctamente.")
        print(f"Ficheros creados en: {usuarios_dir}")
        print(f"  - {pub_filename.name}")
        print(f"  - {priv_filename.name}")

        cancelado = True


