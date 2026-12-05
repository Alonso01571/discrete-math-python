from typing import Tuple
import osmnx as ox
import networkx as nx
import pandas as pd
from callejero import *
import math
from grafo_pesado import camino_minimo
import matplotlib.pyplot as plt
import numpy as np



# SECCIÓN 1 — Carga de datos iniciales

def cargar_datos_iniciales() -> tuple[nx.DiGraph, pd.DataFrame]:
    """
    Carga el callejero de Madrid y el grafo de calles (procesado).

    Returns:
        (G, callejero): grafo dirigido y dataframe de callejero.
    Raises:
        ServiceNotAvailableError: si no se puede obtener el grafo de OSM.
        FileNotFoundError: si no se encuentra el fichero de direcciones.
    """
    # Cargamso el DataFrame de callejero
    print("cargando callejero de Madrid")
    callejero = carga_callejero()

    # Cargamos el grafo de OSM y lo procesamos para quitarle los loops
    multiG = carga_grafo()
    G = procesa_grafo(multiG)

    # Devolvemos ambos, el df y el grafo de OSM
    return G, callejero

# SECCIÓN 2 — Entradas del usuario (direcciones) y procesamiento

def pedir_direccion_usuario(callejero, mensaje: str) -> tuple[str, float, float]:
    """
    Pide al usuario una dirección, intenta localizarla en el callejero
    y devuelve (texto_introducido, latitud, longitud).

    El formato esperado es: 'Calle de Nombre, número'
    Ejemplo: 'Calle de Alberto Aguilera, 23'

    Args:
        callejero: DataFrame con el callejero de Madrid.
        mensaje: texto a mostrar al pedir la dirección.
    Returns:
        (direccion, latitud, longitud) o (None, None, None) si la entrada es vacía.
    Raises:
        AdressNotFoundError: si la dirección no se encuentra en el callejero.
        ValueError: si la dirección tiene un formato incorrecto.
    """
    while True:
        # Pedimos la direccion hasta que el formato sea el correcto
        direccion = input(mensaje)
        # Si no pone ninguna direccion devolvemos una tupla de None para la seccion de parar si no escribe ninguna direccion
        if not direccion:
            return None, None, None
        # Si escribe una direccion
        else:
            # Probamos buscar la longitud y latitud de esa calle y si no existe esa calle, devolvemos un mensaje y volvemos a pedir la direccion
            try: 
                lat, lon = busca_direccion(direccion, callejero)
                return direccion, lat, lon
            except (AdressNotFoundError, ValueError):
                print("La dirección no esta en la base de datos")
                print(" Intente escribir una direccion con este formato: 'Nombre calle, número' ")


def nodo_cercano(G: nx.DiGraph, lat: float, lon: float) -> int:
    """
    Devuelve el identificador del nodo del grafo G más cercano
    a las coordenadas (lat, lon).

    Args:
        G (nx.DiGraph): Grafo de calles.
        lat (float): Latitud de la ubicación.
        lon (float): Longitud de la ubicación.
    Returns:
        int: ID del nodo más cercano.
    Raises:
        Exception: si no se puede encontrar un nodo cercano, OSmnx lanza una excepción.

    """
    nodo = ox.distance.nearest_nodes(G, lon, lat)

    return nodo

# SECCIÓN 3 — Selección de modo y funciones de peso

def elegir_modo():
    """
    Interfaz de usuario para seleccionear el modo de calculo de la ruta

    Opciones:
    1) Ruta más corta 
    2) Ruta más rápida 
    3) Ruta más rápida optimizando semáforos

    Returns:
        function: función de peso seleccionada
    Raises:
        None
    """
    # Imprimimos para que el usuario vea las opciones
    print("\n=== Seleccione modo de ruta ===")
    print("1) Ruta más corta (metros)")
    print("2) Ruta más rápida (según velocidad de la vía)")
    print("3) Ruta más rápida optimizando semáforos (tiempo esperado)")
    eligiendo = True
    # Mientras se sigua eligiendo
    while eligiendo == True:
        # Usuario elige un modo y si no es uno correcto se vuelve a pedir y pasa un mensaje
        modo = input("Introduce 1, 2 o 3: ").strip()
        if modo in ("1", "2", "3"):
            modo_n = int(modo)
            eligiendo = False
        else:
            print("Opción no válida.\n")

    # Para cada opcion le asigna una funcion de peso para usar mas tarde
    if modo_n == 1:
        peso = peso_longitud
    elif modo_n == 2:
        peso = peso_tiempo
    else:
        peso = peso_tiempo_con_semaforos

    return peso


def haversine(lat1: np.float64, lon1:np.float64, lat2:np.float64, lon2:np.float64) -> np.float64:
    """
    Metodo para pasar un par de coordenadas de latitud y longitud a distancia en metros

    Args:
        lat1: pimera latitude
        lon1: primera longitude
        lat2: segunda latitude
        lon2: segunda longitude
    Returns:
        float: distancia en metros
    """
    # Calculamos la diferencia entre as latitudes y longitudes
    dLat = (lat2 - lat1) * np.pi / 180.0
    dLon = (lon2 - lon1) * np.pi / 180.0
 
    # Convertimos a radianes
    lat1 = (lat1) * np.pi / 180.0
    lat2 = (lat2) * np.pi / 180.0
 
    # Aplicamos la formula
    a = (pow(np.sin(dLat / 2), 2) + pow(np.sin(dLon / 2), 2) * np.cos(lat1) * np.cos(lat2))
    rad = 6371
    c = 2 * np.arcsin(np.sqrt(a))

    # Devolvemos la distancia en m
    return (rad * c) * 1000
    

def peso_longitud(G: nx.DiGraph, u: object, v: object) -> float:
    """
    Función de peso basada en la longitud de la arista.

    Args:
        G (nx.DiGraph): Grafo de calles.
        u (object): Nodo origen.
        v (object): Nodo destino.
    Returns:
        float: Longitud de la arista u→v en metros.
    Raises:
        None
    """
    # Cogemos diccionario que describe la arista
    datos = datos_arista(G, u, v)

    # Si no hay longitud calculamos con haversine
    return datos.get("length", haversine(G.nodes[u]["y"], G.nodes[u]["x"], G.nodes[v]["y"], G.nodes[v]["x"]))

    
def peso_tiempo(G, u, v):
    """ 
    Funcion de peso basada en el tiempo estimado de recorrido de la arista u→v.
    
    Args:
        G (nx.DiGraph): Grafo de calles.
        u (object): Nodo origen.
        v (object): Nodo destino.
    Returns:
        float: Tiempo estimado en segundos.
    Raises:
        None
    """
    datos = datos_arista(G, u, v)

    # Si no hay longitud calculamos con haversine
    L = datos.get("length", G.nodes[u]["y"], G.nodes[u]["x"], G.nodes[v]["y"], G.nodes[v]["x"])

    vmax = obtener_velocidad_maxima(datos)
    v_ms = vmax * (1000 / 3600)

    return L / v_ms

def peso_tiempo_con_semaforos(G, u, v):
    """
    Igual que peso_tiempo, pero añadiendo un retraso esperado por semáforos.

    Args:
        G (nx.DiGraph): Grafo de calles.
        u (object): Nodo origen.
        v (object): Nodo destino.
    Returns:
        float: Tiempo estimado en segundos.
    Raises:
        None
    """
    datos = datos_arista(G, u, v)

    # Si no hay longitud calculamos con haversine
    L = datos.get("length", G.nodes[u]["y"], G.nodes[u]["x"], G.nodes[v]["y"], G.nodes[v]["x"])
    vmax = obtener_velocidad_maxima(datos)
    v_ms = vmax * (1000 / 3600)

    tiempo_base = L / v_ms # Hasta aquí igual que peso_tiempo

    sucesores = list(G.successors(v))
    retraso = 0
    if len(sucesores) >=2: # Si hay al menos dos salidas desde el nodo destino, hay semáforo
        p = 0.8
        retraso = p * 30 # tiempo esperado por cruce

    return tiempo_base + retraso


def obtener_velocidad_maxima(datos):
    """
    Obtiene la velocidad maxima en km/h de una arista

    Args:
        datos (dict): diccionario de atributos de la arista.
    Returns:
        int: velocidad máxima en km/h.
    Raises:
        None
    """
    maxspeed = datos.get("maxspeed", None)

    if maxspeed is None: # Si no hay dato de velocidad, asignamos segun tipo de via
        tipo_via = datos.get("highway", None)
        return int(MAX_SPEEDS[tipo_via])

    if type(maxspeed) == list: # Si hay varios valores, cogemos el menor
        return min([int(i) for i in maxspeed])
    
    return maxspeed

# SECCIÓN 4 — Cálculo de ángulos y giros

def ang_norte(G, u, v):
    """Calcula el ángulo entre la arista u→v y el norte geográfico.
    
    Args:
        G (nx.DiGraph): Grafo de calles.
        u (object): Nodo origen.
        v (object): Nodo destino.
    Returns:
        float: Ángulo en grados.
    Raises:
        None
        """
    x1, y1 = G.nodes[u]["x"], G.nodes[u]["y"] # posiciones de ambos nodos
    x2, y2 = G.nodes[v]["x"], G.nodes[v]["y"]

    ang = math.degrees(math.atan2(x2-x1, y2-y1)) # calculo el angulo entre la arista y el norte geografico
    if ang < 0: 
        ang += 360
    return ang


def tipo_giro(b1, b2):
    """
    Calcula el tipo de giro entre dos ángulos dados.
    
    Args:
        b1 (float): ángulo inicial en grados.
        b2 (float): ángulo final en grados.
    Returns:
        str: tipo de giro ("Gira a la derecha", "Gira a la izquierda", "Continúa recto").
    Raises:
        None
    """
    
    giro = b2 - b1 #calculo el giro necesario

    if giro > 180: # normalizo el giro al rango [-180,180]
        giro -= 360
    if giro < -180:
        giro += 360

    # logica para determinar el tipo de giro
    if giro > 30:
        return "Gira a la derecha"
    elif giro < -30:
        return "Gira a la izquierda"
    else:
        return "Continúa recto"
    
# SECCIÓN Intermedia — Lectura de aristas

def datos_arista(G, u, v):
    """
    Devuelve el diccionario de atributos de la arista u→v.
    Args:
        G (nx.DiGraph): Grafo de calles.
        u (object): Nodo origen.
        v (object): Nodo destino.  
    Returns:
        dict: Diccionario de atributos de la arista.
    Raises:
        None
    
    """
    if 0 in dict(G[u][v]).keys(): 
        return dict(G[u][v])[0]
    else:
        return dict(G[u][v])
    
# SECCIÓN 5 — Generación de instrucciones paso a paso

def generar_instrucciones(G, camino):
    """
    Genera una lista de instrucciones paso a paso para el camino dado.
    Se consideran tramos normales, rotondas y cruces multiples. 
    Args:
        G (nx.DiGraph): Grafo de calles.
        camino (list): Lista de nodos que forman el camino. 
    Returns:
        list: Lista de instrucciones en formato texto, ejemplo: Gira a la derecha en Calle X.
    Raises:
        None
    """
    instrucciones = []
    i = 0 
    AN_prev = None
    nombre_calle = None
    dist_acum = 0 # Variable para acumular la distancia cuando se recorre la misma calle


    while i < len(camino) - 1: 
        u = camino[i]
        v = camino[i+1]
        datos = datos_arista(G, u, v)

        # CASO 1: ROTONDA
        # Sin este apartado las intrucciones repetirian giros innecesarios y daria indicaciones incorrectas

        if datos.get("junction") in ["roundabout", "circular"]:# Comprobamos si viene una rotonda
            salida = 1
            j = i + 1


            # Imprimimos la distancia acumulada antes del cambio de calle simepre que sea necesario
            if dist_acum > 0 and nombre_calle is not None:
                instrucciones.append(f"Sigue por {nombre_calle} durante {dist_acum:.0f} m.")
                dist_acum = 0

            # Avanzamos dentro de la rotonda hasta que salimos de esta
            while j < len(camino) - 1: # Compruebo desde el siguiente nodo hasta maximo el fin del camino
                u2 = camino[j]
                v2 = camino[j+1]    
                datos2 = datos_arista(G, u2, v2)

                if datos2.get("junction") in ["roundabout", "circular"]:
                    salida += 1
                    j += 1
                else: # Si no estoy en la rotonda salgo del bucle
                    break

            # guardamos el nombre de la salida
            nombre_salida = datos2.get("name", "vía sin nombre")

            instrucciones.append(f"Entra en la rotonda y toma la {salida}ª salida hacia {nombre_salida}.")

            i = j
        else:
            # CASO 2: TRAMO NORMAL

            nombre_calle_actual = datos.get("name", "vía sin nombre")
            dist_actual = datos.get("length", 0)
            AN_new = ang_norte(G, u, v)

            # Caso de primer tramo:
            if i == 0:
                instrucciones.append(f"Comienza en {nombre_calle_actual} y sigue durante {dist_actual:.0f} m.")# Primer mensaje
                AN_prev = AN_new
                nombre_calle = nombre_calle_actual
                dist_acum = dist_actual
                i += 1
            else:

                # Si seguimos por la misma calle acumulamos distancia
                if nombre_calle_actual == nombre_calle:
                    dist_acum += dist_actual
                    # instrucciones.append(f"Continúa por {nombre_calle} otros {dist_siguiente:.0f} m.")                    
                    i += 1
                else:   
                    # Si cambiamos de calle, indicamos el tipo de giro
                    if dist_acum > 0:
                        instrucciones.append(f"Sigue por {nombre_calle} durante {dist_acum:.0f} m.")

                    sucesores = list(G.successors(u))
                    if len(sucesores) >= 3:
                        # calculamos ángulo de cada salida
                        angulos = []
                        for s in sucesores:
                            AN_s = ang_norte(G, u, s)
                            angulos.append((AN_s, s))

                        # ordenar por ángulo
                        angulos.sort(key=lambda x: x[0], reverse=True)

                        # encuentro la salida, contando en sentido antihorario
                        salida_real = 1
                        for ang, nodo_destino in angulos:
                            if nodo_destino == v:
                                break
                            salida_real += 1

                        instrucciones.append(f"Toma la {salida_real}ª salida hacia {nombre_calle_actual}.")
                    else:
                        giro = tipo_giro(AN_prev, AN_new)
                        if len(giro.split()) == 2:
                            instrucciones.append(f"{giro} por {nombre_calle_actual} ")
                        else: 
                            instrucciones.append(f"{giro} y continúa por {nombre_calle_actual} ")
                    AN_prev = AN_new
                    nombre_calle = nombre_calle_actual
                    dist_acum = dist_actual
                    i += 1
    # Imprimimos la distancia acumulada si es necesario
    if dist_acum > 0:
        instrucciones.append(f"Sigue por {nombre_calle} durante {dist_acum:.0f} m.")

    # Mensaje final
    instrucciones.append("Has llegado a tu destino.")

    return instrucciones

# SECCIÓN 6 — Trazado de la ruta sobre el grafo

def dibujar_ruta(G, camino):
    """
    Dibuja la ruta sobre el grafo G usando matplotlib.

    Args:
        G (nx.DiGraph): Grafo de calles.
        camino (list): Lista de nodos que forman el camino.
    Returns: 
        None
    Raises:
        None
    """
    # Crear posiciones geográficas, para que no sean aleatorias
    pos = {n: (G.nodes[n]["x"], G.nodes[n]["y"]) for n in G.nodes}

    print("Dibujando ruta sobre el grafo...")

    plt.figure(figsize=(12, 12))

    # Dibujar grafo base
    nx.draw(G, pos=pos, node_size=1, width=0.2, edge_color="gray", arrows=False, alpha=0.6)

    # Añadir las aristas de la ruta
    edges_ruta = list(zip(camino[:-1], camino[1:]))

    # Dibujar la ruta resaltada
    nx.draw_networkx_edges(G, pos, edgelist=edges_ruta, width=3, edge_color="blue")

    # Poner el nodo origen (verde) y destino (rojo)
    nx.draw_networkx_nodes(G, pos, nodelist=[camino[0]], node_color="green", node_size=80)
    nx.draw_networkx_nodes(G, pos, nodelist=[camino[-1]], node_color="red", node_size=80)

    plt.title("Ruta calculada sobre el grafo de Madrid")
    plt.axis("equal")
    plt.show()


if __name__ == "__main__":

    try:
        G, callejero = cargar_datos_iniciales()
    except FileNotFoundError as e:
        print(f"Error al cargar el callejero: {e}")
        exit 
    except ServiceNotAvailableError:
        print("No es posible obtener el grafo de calles en este momento.")
        exit

    while True:

        print("\nUbicación actual:")
        print("Formato: Nombre calle, número")
        # Pedimos la dirección de origen
        dir_origen, lat_o, lon_o = pedir_direccion_usuario(callejero,"Origen -> ")


        print("\nDestino")
        print("Formato: Nombre calle, número")
        # Pedimos la dirección de destino
        dir_destino, lat_d, lon_d = pedir_direccion_usuario(callejero, "Destino -> ")
        if dir_destino == None:
            print("Destino vacío. Terminando programa...")
            break

        # Obtenemos los nodos más cercanos a las coordenadas dadas
        nodo_origen = nodo_cercano(G, lat_o, lon_o)
        nodo_destino = nodo_cercano(G, lat_d, lon_d)

        # Pedimos el modo de cálculo
        peso = elegir_modo()

        # Calculamos el camino mínimo
        camino = camino_minimo(G, peso, nodo_origen, nodo_destino)

        print("\nCamino encontrado:")
        print(camino)

        # Generamos las instrucciones
        instrucciones = generar_instrucciones(G, camino)

        print("\nINSTRUCCIONES")
        for instr in instrucciones:
            print("•", instr)

        # Dibujamos la ruta sobre el grafo
        dibujar_ruta(G, camino)