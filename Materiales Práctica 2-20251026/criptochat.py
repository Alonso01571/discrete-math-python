import sys
import os
import rsa


# Con la libreria sys usamos .argv para asignar usuario 1 y 2 a los argumentos que pase el usuario por pantalla
usuario1, usuario2 = sys.argv[1], sys.argv[2]

# Si no existe uno de los usuarios devolvemos un mensaje y salimos de la ejecucion
if not os.path.exists(f"Usuarios/priv_{usuario1}.txt") or not os.path.exists(f"Usuarios/pub_{usuario1}.txt") or \
    not os.path.exists(f"Usuarios/priv_{usuario2}.txt") or not os.path.exists(f"Usuarios/pub_{usuario2}.txt"):
    print("Falta algun fichero de algun usuario en la carpeta Usuarios")
    exit()

# Entramos en el while
accion = "A"   
while accion != "S": # Mientras no quiera salir(S)
    accion = input("Quieres cifrar (C) o descifrar (D) o salir (S)? ") # Pedimos que quiere hacer

    # Si elige algo no aceptado seguimos pidiendo hasta que nos de algo valido
    while accion != "C" and accion != "D" and accion != "S":
        print("Las unicas opciones validas son C, D o S")
        accion = input("Quieres cifrar (C) o descifrar (D) o salir (S)? ")

    # Si decide cifrar a usuario2
    if accion == "C":
        texto = input("Escribe el texto plano que quieres cifrar: ") # Texto que quiere cifrar
        # Cogemos n, e y los digitos de padding del fichero publico de usario2 ya que sera el que tiene la clave publica de usuario2 que usarmeos para cifrar
        with open(f"Usuarios/pub_{usuario2}.txt") as s:
            n = int(s.readline().strip())
            e = int(s.readline().strip())
            digitos_padding = int(s.readline().strip())
        
        # Ciframos el texto
        c = rsa.cifrar_cadena_rsa(texto, n, e, digitos_padding)

        # Imprimimos de forma entero, espacio para cada letra, asi no es una lista
        for i in c:
            print(i, end=" ")
        print()

    # Si elige Descifrar algo que le manda usuario2
    elif accion == "D":
        cifrado = input(f"Intoduce el texto cifrado proveniente de {usuario2}: ") # Numeros que le manda usuario2 de la forma entero, espacio, ...
        # Cogemos clave publica de usuario1 que es la que ha usado usuario2 para cifrar el mensaje que nos ha mandado
        with open(f"Usuarios/pub_{usuario1}.txt") as s:
            n = int(s.readline().strip())
            s.readline() # No necesitamos e
            digitos_padding = int(s.readline().strip())

        # Cogemos nuestra clave privada
        with open(f"Usuarios/priv_{usuario1}.txt") as f:
            d = int(f.readline().strip())

        # Pasamos el cifrado a una lista para pasarla por la funcion descifrar_cadena_rsa
        lista_str = cifrado.split()
        lista_int = []
        for i in lista_str:
            lista_int.append(int(i))

        # Desciframos el mensaje    
        m = rsa.descifrar_cadena_rsa(lista_int, n, d, digitos_padding)

        # Imprimimos por pantalla el mensaje descifrado
        print(m)