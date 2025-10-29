"""
modular.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería para la realización de cálculos y resolución de problemas de aritmética modular.
"""

from typing import Tuple, List, Dict
import math

class IncompatibleEquationError(Exception):
    pass



def es_primo(n:int)->bool:
    """ Reciba un entero n y devuelva verdadero si es un número primo y falso en caso contrario

    Args:
        n (int): Entero
    
    Returns:
        true si el entero es un número primo.
        false en caso contrario.

    Raises: None
    
    Examples:
        es_primo(5)=True
        es_primo(4)=False
    """
    if n <= 1: # 0 y 1 no son primos
        return False
    if n <= 3: # 2 y 3 si
        return True
    if n % 2 == 0 or n % 3 == 0: # Si es divisible entre 2 o 3 no es primo
        return False
    
    # Lista de primos pequeños para acelerar
    lista = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37] 
    for num in lista:
        if n == num: # Si es alguno de ellos es primo
            return True
        if n % num == 0:
            return False # Si es divisible entre alguno de ellos no es primo
        
    # Usamos el hecho de que todo primo tiene la forma de 6k +- 1
    i = 41
    w = 2
    while i * i <= n: # Llegamos hasta sqrt(n), pero usamos esto porque es menos costoso
        if n % i == 0:
            return False
        i += w
        w = 6 - w
    return True
      

def lista_primos(a,b)-> List[int]:
    """ Recibe dos enteros a y b y devuelva la lista de números primos en el intervalo [a, b)

    Args:
        a (int): Elemento inicial del intervalo (incluido)
        b (int): Elemento final del intervalo (no incluido)
    
    Returns:
        List[int]: lista ordenada de primos mayores o iguales que a y menores que b.

    Raises: None
    
    Examples:
        lista_primos(1,11)=[2,3,5,7]
    """
    # Aseguramos empezar desde al menos 2, primer primo
    a = max(2, a)

    # Si b es 2 0 menor devolvemos [] porque <=1 no es primo y si a es mayor que b tambien porque el intervalo no es valido   
    if b <= 2 or a >= b:
        return []
    
    # creamos la lista desde 0 a b sin incluir b, cada indice es el nmero respectivo
    lista = [1] * b
    lista[0] = lista[1] = 0 # 0 y 1 ya sabemos que no son primos
    
    # Aplicamos criba
    for i in range(2, int(b**0.5) + 1): # Recorremos numeros hasta sqrt(b)
        if lista[i] == 1:
            for j in range(i*i, b, i): # Si es primo, cambiamos todos los multiplos de ese primo de la lista a Falso
                lista[j] = 0
    
    # Dvolovemos los primos desde a hasta b sin incluir b
    resultado = []
    for i in range(a, b):
        if lista[i] == 1:
            resultado.append(i)
    
    return resultado

    # Aseguramos empezar desde al menos 2, primer primo
    a = max(2, a)

    # Si b es 2 o menor devolvemos [] porque <=1 no es primo y si a es mayor que b tambien porque el intervalo no es valido
    if b <= 2 or a >= b:
        return []

    # Calculamos los primos base hasta la raíz cuadrada de b con una criba normal
    limite = int(b**0.5) + 1
    es_primo_base = [True] * limite
    es_primo_base[0] = es_primo_base[1] = False # 0 y 1 ya sabemos que no son primos
    
    # Aplicamos criba normal hasta sqrt(b)
    for i in range(2, int(limite**0.5) + 1):
        if es_primo_base[i]:
            for j in range(i*i, limite, i): # Marcamos los múltiplos de i como no primos
                es_primo_base[j] = False

    # Obtenemos la lista de primos que usaremos para marcar en el intervalo [a,b)
    primos_base = []
    for i in range(2, limite):
        if es_primo_base[i]:
            primos_base.append(i)

    # Inicializamos el rango [a,b) como posibles primos
    inter = [True] * (b - a)

    # Marcamos los múltiplos de los primos dentro del rango [a,b)
    for p in primos_base:
        # Calculamos el primer múltiplo de p dentro del rango [a,b)
        inicio = max(p*p, ((a + p - 1)//p) * p)
        for j in range(inicio, b, p):
            inter[j - a] = False

    # Devolvemos los números que han quedado como True, es decir, los primos
    resultado = []
    for i in range(b - a):
        if inter[i]:
            resultado.append(a + i)
    
    return resultado


def factorizar(n:int)->Dict[int,int]:
    """ Recibe  un entero n y devuelve un diccionario cuyas claves son los primos que dividen a n y sus valores los
    correspondientes exponentes en la descomposición en producto de factores primos de n.
    Args:
        n (int): Entero que se desea factorizar.
    
    Returns:
        Dict[int,int]: Diccionario en el que las claves son primos positivos p_i que dividen a n y, para cada p_i,
            su valor asociado es el máximo exponente e_i tal que p_i^(e_i) divide a n. Si n=0, devuelve un diccionario vacío.

    Raises: None

    Examples:
        factorizar(12)={2: 2, 3: 1}
        factorizar(0)={}
    """
    if n == 0:
        return {}
    
    factores = {}
    temp = abs(n) # Trabajamos con positivos, y con una copia para no alterar el original
    
    # Probamos factores desde 2 a sqrt(n)
    p = 2
    while p * p <= temp:
        while temp % p == 0: # Mientras p divida a n sin resto, añadimos 1 al valor de la clave
            factores[p] = factores.get(p, 0) + 1 # Si no existe esa clave la crea y pone el valor como 0 y despues suma 1
            temp //= p
        if p == 2:
            p = 3 # Despues de 2, vamos al siguiente primo que es 3
        else:
            p += 2 # Despues de 3 vamos solo a impares
            
    # Ultimo factor primo
    if temp > 1:
        factores[temp] = factores.get(temp, 0) + 1
    
    return factores


def mcd(a:int,b:int)->int:    
    """ Calcula el máximo común divisor de dos enteros a y b.
    Args:
        a (int): Primer entero.
        b (int): Segundo entero.
    
    Returns:
        int: devuelve el máximo común divisor de a y b

    Raises: None

    Examples:
        mcd(10,15)=5
    """
    while b: # Cuando b == 0 sale del bucle
        a, b = b, a % b # Algoritmo de Euclides pero voy intercambiado a y b de sitio para la comparacion 
    return abs(a)


def bezout(n:int, m:int) -> Tuple[int,int,int]:
    """ Calcula el máximo común divisor d de dos enteros a y b junto con dos enteros x e y tales que
            d=ax+by

    Args:
        a (int): Primer entero.
        b (int): Segundo entero.
    
    Returns: (d,x,y)
        d (int): Máximo común divisor.
        x (int): Coeficiente de a.
        y (int): Coeficiente de b.

    Raises: None

    Examples:
        bezout(6,10)=(2,2,-1)
    """
    # Creamos la base de los dos numeros
    x0, y0, x1, y1 = 1, 0, 0, 1
    # Algoritmo extendido de Euclides
    while m:
        numero_de_divisiones = n // m # Cociente de la dvision
        n, m = m, n % m # Actualizamos el resto
        # Actualizamos CL a partir de la base
        x0, x1 = x1, x0-numero_de_divisiones*x1 
        y0, y1 = y1, y0-numero_de_divisiones*y1
    return n, x0, y0


def mcd_n(numlist:List[int])->int:
    """ Dados una lista de enteros, devuelve el máximo divisor común a todos ellos.
    Args:
        nList (List[int]): Lista de enteros.        
    
    Returns:
        int: devuelve el máximo entero que divide a todos los enteros de la lista.

    Raises: None

    Examples:
        mcd([4,10,14])=2
    """
    # Empezamos calculando los dos primeros, nos quedamos con la respuesta y calculamos con el siguiente y asi sucesivamente
    a = numlist[0]
    for b in numlist[1:]:
        while b:
            a, b = b, a % b
    return abs(a)


def bezout_n(nlist:List[int])->Tuple[int,List[int]]:
    """ Dada una lista de enteros [a_1,...,a_n], devuelve el máximo divisor común d a todos ellos y una
    lista de coeficientes [x_1,...,x_n] tal que
        d=a_1*x_1+...a_n*x_n

    Args:
        nList (List[int]): Lista de enteros.        
    
    Returns: (d,X)
        d (int): Máximo entero que divide a todos los enteros de la lista.
        X (List[int]): Lista de coeficientes [x_1,...,x_n].

    Raises: None

    Examples
        bezout_n([4,10,14])=(2,[-2,1,0])
    """
    #Opcional
    pass


def coprimos(n:int,m:int)->bool:
    """ Determina si dos enteros son coprimos.
    Args:
        a (int): Primer entero.
        b (int): Segundo entero.
    
    Returns:
        bool: Verdadero si son coprimos y falso si no.

    Raises: None

    Examples:
        coprimos(14,20)=False
        coprimos(14,15)=True
    """
    while m: # No se llama a mcd porque tardaria mas
        n, m = m, n % m
    return abs(n) == 1


def potencia_mod_p(base:int, exp:int, p:int) -> int:
    """ Calcula potencias módulo p.

    Args:
        base (int): Base de la potencia.
        exp (int): Exponente al que se eleva la base.
        p (int): Módulo.
    
    Returns:
        int: Resto de dividir base^exp módulo p.

    Raises:
        ZeroDivisionError: Si el módulo es 0 o si la base y el exponente
        son ambos 0 al mismo tiempo.

    Examples:
        potencia_mod_p(2,3,7)=1
    """
    if p == 0 or (base == 0 and exp == 0): # Si midulo 0 o es 0^0 (no se puede calcular) devuelve un error
        raise ZeroDivisionError
    if p == 1: # Todo numero es 0 mod 1
        return 0
    if exp == 0: # a^0 = 1, entonces como el mod no es 1, el resultado es siempre 1 mod p
        return 1
    if p < 0: # Por si el modulo es negativo
        p = abs(p)
    if exp == 1: # Calculamos el resto de la base con mod p
        return base % p
    if exp < 0: # Si el expnente es negativo, llamamos a la inversa y actualizamos el exponente [2^(-3) = (2^(-1))^3]
        base = inversa_mod_p(base, p)
        exp = -exp
    # Usamos recursividad
    if exp % 2 == 0: # Si el exponente es par
        half = potencia_mod_p(base, exp//2, p)
        return (half * half) % p
    else: # Si es impar
        return (base * potencia_mod_p(base, exp-1, p)) % p
    
    
def inversa_mod_p(n:int,p:int)->int:
    """ Calcula la inversa de un número n módulo p.

    Args:
        n (int): Número que se desea invertir
        p (int): Módulo.
    
    Returns:
        int: Entero x entre 0 y p-1 tal que n*x es congruente con 1 módulo p.

    Raises:
        ZeroDivisionError: Si el módulo es 0 o si n no es invertible módulo p.
    
    Examples:
        inversa_mod_p(2,7)=4
    """
    if p == 0:
        raise ZeroDivisionError
    
    if p < 0: # Por si el modulo es negativo
        p = abs(p)

    n = n % p # Hago los numeros mas pequeños para tener una operacion mas sencilla o por si n es negativo
    modulo = p
    if not coprimos(n, p): # Si no son coprimos, no son invertibles
        raise ZeroDivisionError
    
    if n == 1: # Caso trivial
        return 1

    # Algoritmo extendido de Euclides, lo mismo que con Bezout pero solo no importa la primera CL
    x0, x1 = 1, 0
    while p:
        numero_de_divisiones = n // p
        n, p = p, n % p
        x0, x1 = x1, x0-numero_de_divisiones*x1

    return x0 % modulo


def euler(n:int)->int:
    """ Calcula la función phi de Euler de un entero positivo n, es decir, cuenta cúantos enteros positivos
    menores que n son coprimos con n.

    Args:
        n (int): Número entero positivo.
    
    Returns:
        int: Función phi de Euler de n.

    Raises: None

    Examples:
        euler(7)=6
        euler(15)=8
    """ 
    if n == 1: # Caso trivial
        return 1 
    # Factorizamos en primos
    factores_primos = factorizar(n) 
    # Para cada factor primo
    # Usamos las probiedades de si phi(ab) = phi(a)phi(b) si son comprimo, que lo son porque son los dos primos
    resultado = 1 
    for p, i in factores_primos.items():
        resultado *= (p-1)*p**(i-1)  # Usamos la probiedad, si p es primo, phi(p^k) = (p-1)p^(k-1)
    
    return resultado


def legendre(n:int,p:int)->int:
    """ Dado un entero n y un número primo p, calcula el símbolo de Legendre de n módulo p.

    Args:
        n (int): Número entero.
        p (int): Número primo.
    
    Returns:
        int: Símbolo de Legendre de Euler de n módulo p:
            0 si es múltiplo de p
            1 si es un cuadrado perfecto (distinto de 0), módulo p
            -1 en caso contrario.

    Raises:
        ZeroDivisionError: Si el módulo p es 0.

    Examples:
        legendre(2,5)=-1
        legendre(2,7)=1
        legendre(10,5)=0
    """
    if p == 0:
        raise ZeroDivisionError
    x = n % p
    if x == 0:
        return 0
    # caso especial de p primo par, no usamos criterio de Euler
    if p == 2:
        if n % 2 == 0:
            return 0
        return 1
    # Para p primo impar usamos criterio de Euler
    exp = (p-1)//2 # siemre funciona porque p es primo impar
    congruencia = potencia_mod_p(n, exp, p)
    if congruencia == 1:
        return 1
    return -1


def resolver_sistema_congruencias(alist:List[int],blist:List[int],plist:List[int])->Tuple[int,int]:
    """ Dadas tres listas de números enteros [a_1,...,a_n], [b_1,...,b_n] y [p_1,...,p_n], resuelve el sistema de congruencias
    
    a_i * x = b_i (mod p_i)   i=1,...,n
    
    devolviendo un entero r y un módulo m tales que las soluciones del sistema corresponden a todos los enteros
    x congruentes con r módulo m.

    Args:
        alist (List[int]): Lista de coeficientes de la variable x, [a_1,...,a_n].
        blist (List[int]): Lista de términos independientes [b_1,...,b_n].
        plist (List[int]): Lista de módulos [p_1,...,p_n]
    
    Returns: (r,m)
        r (int): Entero entre 0 y m-1.
        m (int): Entero positivo, módulo de la solución.

    Raises:
        IncompatibleEquationError: Si no es posible resolver el sistema.

    Examples:
        resolverSistema([2;3;5])=(4,5)
        resolverSistema([2;4;6])=(2,3)
        resolverSistema([1;1;3],[4;7;11])=(10,33)        
    """
    # Pongo aix = bi (pi) de la forma x = ni (pi), donde ni = (ai^(-1))bi
    congruencias = []
    for i in range(len(alist)):
        a, b, p = alist[i], blist[i], plist[i]
        # Normalizamos los signos para corregir el error
        if p < 0:
            p = abs(p)
        a = a % p
        b = b % p

        g = mcd(a,p)
        # Comprobamos si es posible resolver el sistema para cada congruencia
        if b % g != 0:
            raise IncompatibleEquationError
        # Si es posible, simplificamos
        a, b, p = a//g, b//g, p//g
        inversa = inversa_mod_p(a, p)
        n = (inversa * b) % p # ni % p
        congruencias.append((n, p))

    # Calculamos el modulo M = p1*...*pn
    m = 1
    for _, t in congruencias:
        m *= t
    
    # Como sabemos que los modulos son coprimos usamos la formula, x = a1N1x1 + ... + anNnxn (M)
    resultado = 0
    for s, t in congruencias:
        N = m // t
        x = inversa_mod_p(N, t) # xi = inv(Ni, pi)
        coeficiente = s * (N) * x
        resultado += coeficiente
    
    return resultado % m, m
        

def raiz_mod_p(n:int,p:int)->int:
    """ Encuentra, si existe, una raíz cuadrada para un entero n módulo un número primo p.

    Args:
        n (int): Entero del que se desea hallar la raíz.
        p (int): Módulo. Se asume que es un número primo.
    
    Returns:
        int: Entero x entre 0 y p-1 tal que x^2 = n (mod p).

    Raises:
        IncompatibleEquationError: Si no es posible hallar dicha raíz.

    Examples:
        raiz_mod_p(2,7)=3
    """
    #Opcional
    pass


def ecuacion_cuadratica(a:int,b:int,c:int,p:int)->Tuple[int,int]:
    """ Halla, si es posible, las dos posibles soluciones de la ecuación cuadrática ax^2+bx+c=0 (mod p).
    Devuelve una tupla con las dos raíces (distintas o una misma raíz repetida en caso de ser doble).

    Args:
        a (int): Coeficiente de x^2.
        b (int): Coeficiente de x.
        c (int): Término independiente.
        p (int): Módulo. Se asume que es un número primo.
    
    Returns: (x1,x2)
        x1 (int): Primera solución. Entero entre 0 y p-1.
        x2 (int): Segunda solución. Entero entre 0 y p-1.

    Raises:
        IncompatibleEquationError: Si no es posible resolver la ecuación.

    Examples:
        ecuacion_cuadratica(4,1,3,11)
        ecuacion_cuadratica(4,1,5,11)=(3, 5)
        ecuacion_cuadratica(1,2,1,11)=(10,10)
    """
    #Opcional
    pass