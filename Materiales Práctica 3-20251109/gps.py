from typing import Tuple
import osmnx as ox
import networkx as nx
import pandas as pd
import callejero as ca


from grafo_pesado import camino_minimo


def cargar_datos_iniciales() -> tuple[nx.DiGraph, pd.DataFrame]:
    """
    Carga el callejero de Madrid y el grafo de calles (procesado).

    Returns:
        (G, callejero): grafo dirigido y dataframe de callejero.
    Raises:
        ServiceNotAvailableError: si no se puede obtener el grafo de OSM.
        FileNotFoundError: si no se encuentra el fichero de direcciones.
    """

    print("cargando callejero de Madrid")
    callejero = ca.carga_callejero()

    multiG = ca.carga_grafo()
    G = ca.procesa_grafo(multiG)

    return G, callejero

def pedir_direccion_usuario(callejero, mensaje: str) -> tuple[str, float, float]:
    """
    Pide al usuario una dirección, intenta localizarla en el callejero
    y devuelve (texto_introducido, latitud, longitud).

    El formato esperado es: 'Calle de Nombre, número'
    Ejemplo: 'Calle de Alberto Aguilera, 23'
    """

    while True:
        direccion = input(mensaje).strip()
        if not direccion:
            print("la direccion no puede estar vacia")
            pass
        else:
            try: 
                lat, lon = ca.busca_direccion(direccion, callejero)
                return direccion, lat, lon
            except ca.AdressNotFoundError:
                print("La dirección no esta en la base de datos")
                print(" Intente escribir una direccion con este formato: 'Nombre calle, número' ")

def nodo_cercano(G: nx.DiGraph, lat: float, lon: float) -> int:
    """
    Devuelve el identificador del nodo del grafo G más cercano
    a las coordenadas (lat, lon).

    OSMnx espera (x, y) = (longitud, latitud).
    """
    nodo = ox.distance.nearest_nodes(G, lon, lat)

    return nodo

def peso_longitud(G: nx.DiGraph, u: object, v: object) -> float:
    """
    Función de peso basada en la longitud de la arista.

    Se usará para camino mínimo con la función camino_minimo de grafo_pesado.
    """

    datos = G[u][v]
    return datos.get("length",1.0)

if __name__ == "__main__":

    try:
        G, callejero = cargar_datos_iniciales()
    except FileNotFoundError as e:
        print(f"Error al cargar el callejero: {e}")
        exit 
    except ca.ServiceNotAvailableError:
        print("No es posible obtener el grafo de calles en este momento.")
        exit
    
    print("\nUbicación actual:")
    print("Formato: Nombre calle, número")
    dir_origen, lat_o, lon_o = pedir_direccion_usuario(callejero,"Origen -> ")


    print("\nDestino")
    print("Formato: Nombre calle, número")
    dir_destino, lat_d, lon_d = pedir_direccion_usuario(callejero, "Destino -> ")

    nodo_origen = nodo_cercano(G, lat_o, lon_o)
    nodo_destino = nodo_cercano(G, lat_d, lon_d)

    
    # Solo para ver, quietar para version final
    print("\n=== Resumen de selección ===")
    print(f"Origen : {dir_origen}")
    print(f"  Nodo origen  : {nodo_origen}")
    print(f"Destino: {dir_destino}")
    print(f"  Nodo destino : {nodo_destino}")


