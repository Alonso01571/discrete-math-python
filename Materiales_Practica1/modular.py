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
    if n <= 1:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5)+1, 2):
        if n % i == 0:
            return False
    return True

    # # Usamos el metodo de Criba Erastóstenes.
    # # Creamos una lista de bools (True) de longitud n.d
    # # Marcamos como no primos los múltiplos de cada número primo que encontramos.
    # # Al final, los números que no fueron marcados son primos.
    # if n <= 1:
    #     return False
    # if n == 2 or n == 3:
    #     return True
    # lista = [True] * (n + 1) # Cada indice i representa el indice i, n+1 para incluir el indice n
    # lista[0] = lista[1] = False
    # for i in range(2, int(n**0.5) + 1):
    #     if lista[i] == True:
    #         for j in range(i**2, n+1, i): # Recorremos la lista desde i^2 hasta n+1 en pasos de i
    #             lista[j] = False
    # return lista[n]
    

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
    """ Devuelve todos los primos en [a,b) usando criba de Eratóstenes segmentada """
    
    primos = [] # Vemos despues como hacerlo mas eficiente
    for i in range(a, b):
        if es_primo(i):
            primos.append(i)
    return primos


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
    n = abs(n)
    factorizacion = {}
    primos = lista_primos(2, int(n**0.5)+1)
    for i in primos:
        if n%i == 0:
            exponente = 0
            while n%i == 0:
                n //= i
                exponente += 1
            factorizacion[i] = exponente
        if n == 1:
            return factorizacion
    if n > 1:
        factorizacion[n] = 1
    return factorizacion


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
    # if b > a:  #probar
    #     a, b = b, a

    while b: # cuando b == 0 sale del bucle
        a, b = b, a % b #Algoritmo de Euclides pero voy intercambiado a y b de sitio para la comparacion 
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
    x0, y0, x1, y1 = 1, 0, 0, 1
    while m:
        numero_de_divisiones = n // m
        n, m = m, n % m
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
    if p == 0 or (base == 0 and exp == 0):
        raise ZeroDivisionError
    if p == 1:
        return 0
    if exp == 0:
        return 1
    if exp == 1:
        return base % p
    if exp % 2 == 0:
        half = potencia_mod_p(base, exp//2, p)
        return (half * half) % p
    else:
        return (base * potencia_mod_p(base, exp-1, p)) % p

    # """Calcula (a**d) % n de forma eficiente usando exponenciación binaria."""
    # result = 1
    # a = a % n
    # while d > 0:
    #     if d % 2 == 1:
    #         result = (result * a) % n
    #     a = (a * a) % n
    #     d //= 2
    # return result
    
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
    n = n % p #hago los numeros mas pequeños para tener una operacion mas sencilla
    modulo = p
    if coprimos(n, p) != 1: # si no son coprimos
        raise ZeroDivisionError(f"{n} no tiene inversa módulo {p}")
    
    if n == 1: # Caso trivial
        return 1

    # Algoritmo extendido de Euclides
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
    if n == 1:
        return 1
    factores_primos = factorizar(n)
    resultado = 1
    for p, i in factores_primos.items():
        resultado *= (p-1)*p**(i-1)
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
    if p == 2: # caso especial de p primo par, no usamos criterio de Euler
        if n % 2 == 0:
            return 0
        return 1
    # para p primo par usamos criterio de Euler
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
    congruencias = []
    for i in range(len(alist)):
        a, b, p = alist[i], blist[i], plist[i]
        g = mcd(a,p)
        if b % g != 0:
            raise IncompatibleEquationError
        a, b, p = a//g, b//g, p//g
        inversa = inversa_mod_p(a, p)
        n = (inversa * b) % p
        congruencias.append((n, p))

    m = 1
    for _, t in congruencias:
        m *= t
    
    resultado = 0
    for s, t in congruencias:
        N = m // t
        x = inversa_mod_p(N, t)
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