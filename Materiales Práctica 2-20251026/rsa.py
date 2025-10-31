"""
rsa.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería para la realización de cifrado y descifrado usando el algoritmo RSA.
"""
import modular
from typing import Tuple,List

import random


def generar_claves(min_primo:int,max_primo:int)-> Tuple[int,int,int]:
    """Toma dos primos entre min_primo (incluido) y max_primo (excluido) y devuelve
    n,e,d
    donde (n,e) es la clave pública y d la clave privada para RSA

    Args:
        min_primo (int): Límite inferior para los primo p1 y p2 usados en la clave
        max_primo (int): Límite superior para los primo p1 y p2 usados en la clave
    
    Returns:
        n (int): Módulo para RSA, formado por el producto de dos primos p1 y p2 tales que
            min_primo<=p1, p2 < max_primo
        e (int): Exponente de la clave pública para RSA con módulo n=p1*p2
        d (int): Exponente de la clave privada para RSA con módulo n

    Raises:
        ValueError: Si no es posible encontrar una pareja de primos distintos p1,p2 entre min_primo y max_primo
    """
    # Inicializamos una lista
    lista = []
    # Recorremos los numeros del rango
    for i in range(min_primo, max_primo):
        if modular.es_primo(i):
            lista.append(i) # Si es primo añadimos a lista
            # Solo necesitamos 2
            if len(lista) == 2:
                break

    # Si no existen dos numerosprimos en el rango dado
    if len(lista) < 2:
        raise ValueError

    # Asignamos
    p, q = lista[0], lista[1]

    # calcular el módulo n
    n = p*q

    #calcular phi(n)
    phi = (p-1)*(q-1)

    # Se ha escogido el primer coprimo con phi(n), para disminuir el tiempo de cálculo
    # Considerando que no es necesario que e sea muy grande
    for p_e in range(3,phi):
        if modular.coprimos(p_e, phi) == True:
            e = p_e
            break

    # Otra forma posible que añade mucho tiempo de cálculo
    # posibles_e = []
    # for p_e in range(3,phi):
    #     if modular.coprimos(p_e, phi) == True:
    #         posibles_e.append(p_e)
    # e = random.choice(posibles_e)

    # calculo d
    d = modular.inversa_mod_p(e,phi)

    return (n,e,d)


def aplicar_padding(m:int,digitos_padding:int)->int:
    """Dado un mensaje y un número de dígitos de padding, añade
    digitos_padding cifras aleatorias a la derecha del mensaje
    
    Args:
        m (int): Mensaje sin padding
        digitos_padding (int): Número no negativo de cifras de padding
    
    Returns:
        int: entero formado por los dígitos de m seguidos de digitos_padding cifras aleatorias.

    Raises: None

    Example:
        aplicar_padding(24,2)=2419
        aplicar_padding(24,2)=2403
        aplicar_padding(24,3)=24718
        aplicar_padding(24,3)=24845
        aplicar_padding(24,0)=24
    """
    # Si no hay padding, devuelver m
    if digitos_padding == 0:
        return m

    m_str = str(m)
    # Añadoçir digitos de padding al final en forma de string
    for _ in range(digitos_padding):
        digito_str = str(random.randint(0,9))
        m_str += digito_str

    return int(m_str)


def eliminar_padding(m:int,digitos_padding:int)->int:
    """Dado un mensaje con padding de digitos_padding cifras al
    final del mismo, elimina dichas cifras aleatorias y devuelve
    el resto de cifras del mensaje

    Args:
        m (int): Mensaje con padding
        digitos_padding (int): Número no negativo de cifras de padding
    
    Returns:
        int: entero resultante de eliminar las últimas digitos_padding cifras de m.

    Raises: None
    
    Example:
        eliminar_padding(2454,1)=245
        eliminar_padding(2454,2)=24
        eliminar_padding(2454,3)=2
        eliminar_padding(2432,2)=24
        eliminar_padding(2432,0)=2432
    """
    if digitos_padding == 0:
        return m
    
    m_str = str(m)

    # Si el padding es mayor o igual que la longitud del mensaje, devuelver 0 (False) ya que no tiene sentido
    if len(m_str) <= digitos_padding:
        return 0

    # Eliminar los últimos digitos de padding 
    return int(m_str[:-digitos_padding])


def cifrar_rsa(m:int,n:int,e:int,digitos_padding:int)->int:
    """Dado un mensaje m entero, un módulo y exponente que formen parte
    de una clave pública de RSA, con m<n*10^{-digitos_padding}, y un número
    de dígitos de padding, aplica el padding al mensaje y lo cifra
    usando RSA con módulo n y exponente e.
    
    Args:
        m (int): Mensaje original claro (sin padding)
        n (int): Módulo de la clave pública de RSA
        e (int): Exponente de la clave pública de RSA
        digitos_padding (int): Número no negativo de cifras de padding
    
    Returns:
        int: entero resultante de agregar el padding a m y aplicar RSA.

    Raises: None
    """
    # Aplicar padding
    m_padding = aplicar_padding(m, digitos_padding)
    # Cifrar con RSA
    c = modular.potencia_mod_p(m_padding, e, n)

    return c


def descifrar_rsa(c:int,n:int,d:int,digitos_padding:int)->int:
    """Dado un cifrado c entero que haya sido cifrado con RSA usando
    digitos_padding cifras de padding al final del mensaje y el 
    módulo y exponente privado, n y d que formen la clave privada de RSA cuya pareja se
    utilizó para cifrar c, descifra c y elimina el padding, devolviendo
    el mensaje original.

    Args:
        c (int): Mensaje original claro (sin padding)
        n (int): Módulo de la clave pública de RSA usado para cifrar
        d (int): Exponente de la clave privada de RSA cuya pareja se utilizó para cifrar c
        digitos_padding (int): Número no negativo de cifras de padding usados para cifrar c
    
    Returns:
        int: entero resultante de descifrar c usando RSA con módulo m y exponente e y después eliminar el padding al resultado.

    Raises: None
    """
    # Desciframos el mensaje
    m_padding = modular.potencia_mod_p(c, d, n)
    # Eliminamos el padding
    m = eliminar_padding(m_padding, digitos_padding)

    return m


def codificar_cadena(s:str)->List[int]:
    """Convierte una cadena de caracteres a la lista de
    enteros que representa el valor unicode cada uno de sus caracteres.

    Args:
        s (str): cadena en texto plano

    Returns:
        int: lista de enteros que representan el código unicode de cada carácter de la cadena s.

    Raises: None.

    Example:
        codificar_cadena("¡Hola mundo!")=[161, 72, 111, 108, 97, 32, 109, 117, 110, 100, 111, 33]
    """
    code = []
    for i in s:
        code.append(ord(i))
    return code


def decodificar_cadena(m:List[int])->str:
    """Convierte una lista de enteros que representen caracteres unicode
    en la cadena que representan.
    
    Args:
        m (List[int]): lisa de enteros que representan los códigos unicode de una cadena de caracteres.
    
    Returns:
        str: cadena que representan

    Raises:
        ValueError: Si alguno de los enteros no representa un caracter unicode válido.
    
    Example:
        decodificar_cadena([161, 72, 111, 108, 97, 32, 109, 117, 110, 100, 111, 33])="¡Hola mundo!"
    """
    decode = ""
    for i in m:
        try:
            decode += chr(i)
        except ValueError: # Si alguno de los enteros no representa un caracter unicode válido
            # En caso de error, imprimir mensaje de error y lanzar excepción
            raise ValueError(f"{i} código Unicode inválido.")

    return decode

def cifrar_cadena_rsa(s:str,n:int,e:int,digitos_padding:int)->List[int]:
    """Cifra carácter a carácter una cadena de caracteres usando RSA con clave púbica (n,e)
    y digitos_padding cifras de padding al final del mensaje y devuelve la lista de enteros
    que representan el mensaje cifrado correspondiente.
    Args:
        s (str): texto claro
        n (int): módulo para RSA
        e (int): clave pública para RSA
        digitos_padding (int): número no negativo de dígitos de padding que deben usarse para el cifrado del mensaje.
    
    Returns:
        List[int]: lista de enteros que representa el mensaje cifrado con RSA para la clave dada.

    Raises: None
    """
    # Convertir cadena a lista de códigos unicode
    lista_codigos = codificar_cadena(s)

    lista_cifrada = []
    # Cifrar cada código unicode con RSA y padding
    for m in lista_codigos:
        c = cifrar_rsa(m, n, e, digitos_padding)
        lista_cifrada.append(c)

    return lista_cifrada


def descifrar_cadena_rsa(cList:List[int],n:int,d:int,digitos_padding:int)->str:
    """Dado un mensaje cifrado con RSA usando la clave pública cuya clave privada asociada es (n,d)
    y digitos_padding cifras de padding al final del mensaje, devuelve la cadena orignal.
    Args:
        cList (List[int]): lisa de enteros que representan el mensaje cifrado
        n (int): módulo para RSA
        d (int): clave privada para RSA
        digitos_padding (int): número no negativo de dígitos de padding usados para el cifrado de cList.
    
    Returns:
        str: cadena que representa el texto claro correspondiente al mensaje cifrado cList.

    Raises:
        ValueError: Si, tras decodificar, alguno de los enteros del mensaje no representa un caracter unicode válido.    
    """
    lista_descifrada = []
    for c in cList:
        # Descifrar cada entero con RSA y elimina padding
        m = descifrar_rsa(c, n, d, digitos_padding)
        lista_descifrada.append(m)

    # Convertir lista de códigos unicode a cadena de caracteres
    try:
        texto = decodificar_cadena(lista_descifrada)
    except: # Si, tras decodificar, alguno de los enteros del mensaje no representa un caracter unicode válido
        raise ValueError

    return texto


def romper_clave(n:int,e:int)->int:
    """A partir de una clave pública válida (n,e), recupera la clave privada d tal que
    de = 1 (mod phi(n)).
    
    Args:
        n (int): módulo para RSA
        e (int): clave pública para RSA
    
    Returns:
        int: clave privada d

    Raises:
        ValueError: Si no existe ninguna clave privada d compatible con la clave pública (n,e).
    """
    # calcular phi sin conocer p y q
    phi = modular.euler(n)
    # calcular d a partir de e y phi(n)
    try:
        d = modular.inversa_mod_p(e, phi)
    except ZeroDivisionError:
        # Si no existe ninguna clave privada d compatible con la clave pública (n,e)
        raise ValueError

    return d


def ataque_texto_elegido(cList:List[int],n:int,e:int)->str:
    """Ejecuta un ataque de texto claro elegido sobre un mensaje que ha sido cifrado
    con RSA plano sin usar padding a partir de su clave pública.

    Args:
        cList (List[int]): lisa de enteros que representan el mensaje cifrado
        n (int): módulo para RSA
        e (int): clave pública para RSA
    
    Returns:
        str: texto plano descifrado para el mensaje cifrado cList

    Raises:
        ValueError: Si el mensaje no se corresponde con ningún texto plano que haya sido codificado con RSA sin padding.
    """
    # Máximo unicode válido
    max_unicode = 0x10FFFF  # 1114111
    max_comprobacion = min(max_unicode, n - 1) # Comprobamos solamente hasta < n porque RSA los reduce módulo n

    # Creamos un diccionario donde cada clave es un valor ascii (1-255) y calada valor es la clave cifrada con n y e dados
    valores = {}
    for i in range(1, max_comprobacion + 1):
        valores[i] = cifrar_rsa(i, n, e, 0)

    # Invertimos el diccionario para que la clave sea el valor y el valor la clave
    valores_invertido = {}
    for clave, valor in valores.items():
        valores_invertido[valor] = clave

    # Inicializamos el texto descifrado vacio
    # Recorremos la lista cifrada elemento a elemento y cogemos el valor de cada numero cifrado del diccionario invertido
    texto = ""
    for c in range(len(cList)):
        try:
            cList[c] = valores_invertido[cList[c]]
            # Para cada nuevo valor descifrado, lo pasamos a caracter y lo concatenamos a texto
            texto += chr(cList[c])
        except:
            # Si el mensaje no se corresponde con ningún texto plano que haya sido codificado con RSA sin padding
            raise ValueError

    return texto

    # Otra forma de hacerlo con fuerza bruta pero tarda mas, funciona con padding

    # d = romper_clave(n, e)
    # texto = descifrar_cadena_rsa(cList, n, d, diggitos_padding)

    # return texto