import sys
import os
import rsa


usuario1, usuario2 = sys.argv[1], sys.argv[2]

if not os.path.exists(f"Usuarios/priv_{usuario1}.txt") or not os.path.exists(f"Usuarios/pub_{usuario1}.txt") or \
    not os.path.exists(f"Usuarios/priv_{usuario2}.txt") or not os.path.exists(f"Usuarios/pub_{usuario2}.txt"):
    print("Falta algun fichero de algun usuario en la carpeta Usuarios")
    exit()

accion = "A"   
while accion != "S":
    accion = input("Quieres cifrar (C) o descifrar (D) o salir (S)? ")

    while accion != "C" and accion != "D" and accion != "S":
        print("Las unicas opciones validas son C, D o S")
        accion = input("Quieres cifrar (C) o descifrar (D) o salir (S)? ")

    if accion == "C":
        texto = input("Escribe el texto plano que quieres cifrar: ")
        with open(f"Usuarios/pub_{usuario2}.txt") as s:
            n = int(s.readline().strip())
            e = int(s.readline().strip())
            digitos_padding = int(s.readline().strip())
        
        c = rsa.cifrar_cadena_rsa(texto, n, e, digitos_padding)

        for i in c:
            print(i, end=" ")
        print()

    elif accion == "D":
        cifrado = input(f"Intoduce el texto cifrado proveniente de {usuario2}: ")
        with open(f"Usuarios/pub_{usuario1}.txt") as s:
            n = int(s.readline().strip())
            s.readline()
            digitos_padding = int(s.readline().strip())

        with open(f"Usuarios/priv_{usuario1}.txt") as f:
            d = int(f.readline().strip())

        lista_str = cifrado.split()
        lista_int = []
        for i in lista_str:
            lista_int.append(int(i))
        m = rsa.descifrar_cadena_rsa(lista_int, n, d, digitos_padding)

        print(m)