"""
grafo.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería para el análisis de grafos pesados.
"""

from typing import List, Tuple, Dict, Callable, Union
import networkx as nx
import sys
import numpy as np

import heapq #Librería para la creación de colas de prioridad

INFTY=sys.float_info.max #Distincia "infinita" entre nodos de un grafo

"""
En las siguientes funciones, las funciones de peso son funciones que reciben un grafo o digrafo y dos vértices y devuelven un real (su peso)
Por ejemplo, si las aristas del grafo contienen en sus datos un campo llamado 'valor', una posible función de peso sería:

def mi_peso(G:nx.Graph,u:object, v:object):
    return G[u][v]['valor']

y, en tal caso, para calcular Dijkstra con dicho parámetro haríamos

camino=dijkstra(G,mi_peso,origen, destino)


"""

def dijkstra(G: Union[nx.Graph, nx.DiGraph], peso: Union[Callable[[nx.Graph, object, object], float], Callable[[nx.DiGraph, object, object], float]], origen: object) -> Dict[object, object]:
    """ Calcula un Árbol de Caminos Mínimos para el grafo pesado partiendo
    del vértice "origen" usando el algoritmo de Dijkstra. Calcula únicamente
    el árbol de la componente conexa que contiene a "origen".
    
    Args:
        origen (object): vértice del grafo de origen
    Returns:
        Dict[object,object]: Devuelve un diccionario que indica, para cada vértice alcanzable
            desde "origen", qué vértice es su padre en el árbol de caminos mínimos.
    Raises:
        TypeError: Si origen no es "hashable".
    Example:
        Si G.dijksra(1)={2:1, 3:2, 4:1} entonces 1 es padre de 2 y de 4 y 2 es padre de 3.
        En particular, un camino mínimo desde 1 hasta 3 sería 1->2->3.
    """
    # Comprobamos si el origen es hasheable sino raise error
    try:
        hash(origen)
    except:
        raise TypeError
    
    # Inicializamos los padres, distancias y visitados
    padre = {}
    d = {}
    visitado = {}

    # Para cada nodo inicializamos padre a None, a no visitado y distancia a infinito
    for v in G.nodes:
        padre[v] = None
        visitado[v] = False
        d[v] = np.inf
    
    # Ponemos distancia al origen como 0 e inicializamos el heap Q con tupla (distancia, origen)
    d[origen] = 0
    Q = [(0, origen)]

    while Q:
        # Ectraemos el v con menor distancia
        _, v = heapq.heappop(Q)
        
        # Si v no ha sido visitado, ponemos v como visitado
        if visitado[v] == False:
            visitado[v] = True
            
            # Para cada nodo adyacente de v
            for x in G.neighbors(v):
                # Calculamos peso
                w_vx = peso(G, v, x)                
                
                # Calculamos distancia desde v a nodo adyacente y si es mejor actualizamos padre, distancia y heap
                if d[x] > d[v] + w_vx:
                    d[x] = d[v] + w_vx
                    padre[x] = v
                    heapq.heappush(Q, (d[x], x))
    
    return padre


def camino_minimo(G: Union[nx.Graph, nx.DiGraph], peso: Union[Callable[[nx.Graph, object, object], float], Callable[[nx.DiGraph, object, object], float]] ,origen: object, destino: object) ->  List[object]:
    """ Calcula el camino mínimo desde el vértice origen hasta el vértice
    destino utilizando el algoritmo de Dijkstra.
    
    Args:
        G (nx.Graph o nx.Digraph): grafo a grado dirigido
        peso (función): función que recibe un grafo o grafo dirigido y dos vértices del mismo y devuelve el peso de la arista que los conecta
        origen (object): vértice del grafo de origen
        destino (object): vértice del grafo de destino
    Returns:
        List[object]: Devuelve una lista con los vértices del grafo por los que pasa
            el camino más corto entre el origen y el destino. El primer elemento de
            la lista es origen y el último destino.
    Example:
        Si dijksra(G,peso,1,4)=[1,5,2,4] entonces el camino más corto en G entre 1 y 4 es 1->5->2->4.
    Raises:
        TypeError: Si origen o destino no son "hashable".
    """
    # Comprobamos si el origen y destino son hasheables y si no devolvemos error
    try:
        hash(origen)
        hash(destino)
    except:
        TypeError

    # Cogemos diccionario de padres
    padre = dijkstra(G, peso, origen)

    # Creamos lista de camino con el destinio
    camino = [destino]

    # Recorremos el diccionario con un puntero e insertamos padre al principio
    puntero = destino
    while puntero != origen:
        puntero = padre[puntero]
        camino.insert(0, puntero)

    return camino


def prim(G: nx.Graph, peso:Callable[[nx.Graph, object, object], float])-> Dict[object, object]:
    """ Calcula un Árbol Abarcador Mínimo para el grafo pesado
    usando el algoritmo de Prim.
    
    Args: None
    Returns:
        G (nx.Graph): grafo
        peso (función): función que recibe un grafo y dos vértices del grafo y devuelve el peso de la arista que los conecta
        Dict[object,object]: Devuelve un diccionario que indica, para cada vértice del
            grafo, qué vértice es su padre en el árbol abarcador mínimo.
    Raises: None
    Example:
        Si prim(G,peso)={1: None, 2:1, 3:2, 4:1} entonces en un árbol abarcador mínimo tenemos que:
            1 es una raíz (no tiene padre)
            1 es padre de 2 y de 4
            2 es padre de 3
    """    
    # Inicializamos padres, coste minimo, en Q y heap Q
    padre = {}
    coste_minimo = {}
    en_Q = {}
    Q = []

    # Para cada nodo del grafo ponemos padre None, coste minimo infinito, añadimos tupla de (coste minimo, nodo) al heap y ponmeos en Q como true
    for v in G.nodes:
        padre[v] = None
        coste_minimo[v] = np.inf
        heapq.heappush(Q, (coste_minimo[v], v))
        en_Q[v] = True

    # Elegimos el primer nodo como "origen" y ponmeos el coste minimo como 0 y lo ponmeos en el heap Q
    raiz = list(G.nodes)[0]
    coste_minimo[raiz] = 0
    heapq.heappush(Q, (0, raiz))

    while Q:
        # Cogemos v con menor coste minimo y los sacamos de Q
        _, v = heapq.heappop(Q)
        en_Q[v] = False
        
        # Para cada nodo adyacente de v y que este en Q
        for x in G.neighbors(v):
            if en_Q[x] == True: 
                # Calculamos el peso
                w_vx = peso(G, v, x)

                # Si el peso calculado es menor que el que tenemos guardado, actualizamos el coste minimo, padre y añadimos tupla al heap Q
                if w_vx < coste_minimo[x]:
                    coste_minimo[x] = w_vx
                    padre[x] = v
                    heapq.heappush(Q, (coste_minimo[x], x))

    return padre
                

def kruskal(G:nx.Graph, peso:Callable[[nx.Graph,object,object],float])-> List[Tuple[object,object]]:
    """ Calcula un Árbol Abarcador Mínimo para el grafo
    usando el algoritmo de Kruskal.
    
    Args:
        G (nx.Graph): grafo
        peso (función): función que recibe un grafo y dos vértices del grafo y devuelve el peso de la arista que los conecta
    Returns:
        List[Tuple[object,object]]: Devuelve una lista [(s1,t1),(s2,t2),...,(sn,tn)]
            de los pares de vértices del grafo que forman las aristas
            del arbol abarcador mínimo.
    Raises: None
    Example:
        En el ejemplo anterior en que prim(G,peso)={1:None, 2:1, 3:2, 4:1} podríamos tener, por ejemplo,
        kruskal(G,peso)=[(1,2),(1,4),(3,2)]
    """
    # Creamos una lista de todas las aristas y las ordenamos por peso de menor a mayor
    L = list(G.edges())
    L.sort(key=lambda edge: peso(G, edge[0], edge[1]) )

    # Creamos las componentes conexas y ponemos cada nodo como una componente conexa de ella misma
    C = {}
    for v in G.nodes():
        C[v] = {v}

    # Creamos una lista de las aristas que vamos a usar
    aristas_aam = []

    while L:
        # Cogemos la primera arista y las asignamos u y v para cada nodo de la arista
        u, v = L.pop(0)

        # Si las componentes conexas no son iguales usamos esa arista y actualizamos para que las componentex sean iguales
        if C[u] != C[v]:
            aristas_aam.append((u, v))
            C[u] = C[u] | C[v]

            # Para cada nodo de la componente conexa, actualizamos las componentes para que sean iguales
            for w in C[u]:
                C[w] = C[u]

    return aristas_aam
    