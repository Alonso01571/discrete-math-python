"""
callejero.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería con herramientas y clases auxiliares necesarias para la representación de un callejero en un grafo.

Complétese esta descripción según las funcionalidades agregadas por el grupo.
"""

import osmnx as ox
import networkx as nx
import pandas as pd
import re
from fuzzywuzzy import process
import os
import matplotlib.pyplot as plt

from typing import Tuple

STREET_FILE_NAME="direcciones.csv"

PLACE_NAME = "Madrid, Spain"
MAP_FILE_NAME="madrid.graphml"

MAX_SPEEDS={'living_street': '20',
 'residential': '30',
 'primary_link': '40',
 'unclassified': '40',
 'secondary_link': '40',
 'trunk_link': '40',
 'secondary': '50',
 'tertiary': '50',
 'primary': '50',
 'trunk': '50',
 'tertiary_link':'50',
 'busway': '50',
 'motorway_link': '70',
 'motorway': '100'}


class ServiceNotAvailableError(Exception):
    "Excepción que indica que la navegación no está disponible en este momento"
    pass


class AdressNotFoundError(Exception):
    "Excepción que indica que una dirección buscada no existe en la base de datos"
    pass


############## Parte 2 ##############

def gms_a_decimal(cadena):
    patron = r'(\d+)°(\d+)\'(\d+(?:\.\d+)?)\'\'\s*([NSEW])'
    grados, minutos, segundos, orient = re.findall(patron, cadena)[0]

    grados = float(grados)
    minutos = float(minutos)
    segundos = float(segundos)

    decimal = grados + minutos / 60 + segundos / 3600

    if orient in ['S', 'W']:
        decimal = -decimal
    return decimal

def carga_callejero() -> pd.DataFrame:
    """Carga el callejero de Madrid, convierte las coordenadas a decimal
    y devuelve un DataFrame procesado.

    Returns:
        DataFrame: dataframe con las columnas procesadas.
    Raises:
        FileNotFoundError: si el fichero CSV no existe.
    """

    fichero = "DireccionesVigentes_20251108.csv"

    try:
        df = pd.read_csv(fichero, encoding="latin1", sep=";")
    except FileNotFoundError:
        raise FileNotFoundError(f"El fichero '{fichero}' no existe en el directorio actual.")

    columnas = ["VIA_CLASE", "VIA_PAR", "VIA_NOMBRE", "NUMERO", "LATITUD", "LONGITUD"]

    df = df[columnas].copy()

    df["VIA_PAR"] = df["VIA_PAR"].fillna("")

    df["LATITUD"]  = df["LATITUD"].apply(gms_a_decimal)
    df["LONGITUD"] = df["LONGITUD"].apply(gms_a_decimal)

    return df


def busca_direccion(direccion:str, callejero:pd.DataFrame) -> Tuple[float,float]:
    """ Función que busca una dirección, dada en el formato
        calle, numero
    en el DataFrame callejero de Madrid y devuelve el par (latitud, longitud) en grados de la
    hubicación geográfica de dicha dirección
    
    Args:
        direccion (str): Nombre completo de la calle con número, en formato "Calle, num"
        callejero (DataFrame): DataFrame con la información de las calles
    Returns:
        Tuple[float,float]: Par de float (latitud,longitud) de la dirección buscada, expresados en grados
    Raises:
        AdressNotFoundError: Si la dirección no existe en la base de datos
    Example:
        busca_direccion("Calle de Alberto Aguilera, 23", data)=(40.42998055555555,3.7112583333333333)
        busca_direccion("Calle de Alberto Aguilera, 25", data)=(40.43013055555555,3.7126916666666667)
    """

    calle, numero = direccion.split(", ")
    numero = int(numero)

    pattern = r"([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)( de| del| de la| de los| de las)?([A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\-\s]+)"

    match = re.search(pattern, calle)

    quitar_acentos = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U"}
    tabla = str.maketrans(quitar_acentos)

    clase = match.group(1).upper()
    if match.group(2) is None:
        par = ""
    else:
        par = match.group(2).strip().upper()
    nombre = match.group(3).strip().upper().translate(tabla)

    fila = callejero.loc[(callejero["VIA_CLASE"] == clase) & (callejero["VIA_PAR"] == par) & (callejero["VIA_NOMBRE"] == nombre) & (callejero["NUMERO"] == numero)]
    
    if fila.empty:
        clases = callejero["VIA_CLASE"].unique().tolist()
        clase_aprox, score_clase = process.extractOne(clase, clases)

        if par == "":
            par_aprox = ""
            score_par = 100
        else:
            pares = callejero["VIA_PAR"].unique().tolist()
            par_aprox, score_par = process.extractOne(par, pares)

        nombres = callejero["VIA_NOMBRE"].unique().tolist()
        nombre_aprox, score_nombre = process.extractOne(nombre, nombres)

        if score_clase < 80 or score_par < 80 or score_nombre < 80:
            raise AdressNotFoundError
        
        fila = callejero.loc[(callejero["VIA_CLASE"] == clase_aprox) & (callejero["VIA_PAR"] == par_aprox) & (callejero["VIA_NOMBRE"] == nombre_aprox) & (callejero["NUMERO"] == numero)]

        if fila.empty:
            raise AdressNotFoundError
    
    latitud = fila["LATITUD"].iloc[0]
    longitud = fila["LONGITUD"].iloc[0]

    return latitud, longitud



# ############## Parte 4 ##############


def carga_grafo() -> nx.MultiDiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args: None
    Returns:
        nx.MultiDiGraph: Quiver de las calles de Madrid.
    Raises:
        ServiceNotAvailableError: Si no es posible recuperar el grafo de OpenStreetMap.
    """
    fichero = "madrid.graphml"

    if os.path.exists(fichero):
        try:
            return ox.load_graphml(fichero)
        except:
            raise ServiceNotAvailableError
        
    try:
        G = ox.graph_from_place("Madrid, Spain", network_type="drive")
    except:
        raise ServiceNotAvailableError
    
    ox.save_graphml(G, fichero)
    return G


def procesa_grafo(multidigrafo:nx.MultiDiGraph) -> nx.DiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args:
        multidigrafo: multidigrafo de las calles de Madrid obtenido de OpenStreetMap.
    Returns:
        nx.DiGraph: Grafo dirigido y sin bucles asociado al multidigrafo dado.
    Raises: None
    """
    G = ox.convert.to_digraph(multidigrafo)
    loops = list(nx.selfloop_edges(G))
    if loops:
        G.remove_edges_from(loops)
    return G


def dibujar_grafo(G):
    # Crear posiciones geográficas
    pos = {n: (G.nodes[n]["x"], G.nodes[n]["y"]) for n in G.nodes}

    print("Dibujando grafo procesado...")
    plt.figure(figsize=(12, 12))
    
    nx.draw(G, pos=pos, node_size=1, width=0.2, edge_color="gray", arrows=True)

    plt.title("Grafo dirigido de las calles de Madrid (procesado)")
    plt.show()
    

if __name__ == "__main__":
    G = carga_grafo()
    G = procesa_grafo(G)
    # ox.plot_graph(G, node_size=0, edge_linewidth=0.5)
    dibujar_grafo(G)



# conda create -n gps python=3.12
# conda activate gps
# pip install -r requirements_gps.txt