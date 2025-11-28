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

def gms_a_decimal(cadena: str) -> float:
    """
    Funcion que dada una cadena en formato GMS (Grados, Minutos, Segundos), pasa esa cadena a decimal.

    Args:
        Cadena: En formato GMS
    Return:
        Float: Decimal resulatdo de hacer la conversion
    """
    # Patron para encontrar cada componente de la longitud y latitud
    patron = r'(\d+)°(\d+)\'(\d+(?:\.\d+)?)\'\'\s*([NSEW])'
    # Asignamos para cada componente de la logitud y latitud
    grados, minutos, segundos, orient = re.findall(patron, cadena)[0]

    # Pasamos cada componente a float
    grados = float(grados)
    minutos = float(minutos)
    segundos = float(segundos)

    # Aplicamos la formula para pasar a decimal
    decimal = grados + minutos / 60 + segundos / 3600

    # Si la orientacion es South o West, ponemos los decimales a negativos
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
    # Nombre del fichero para descargar
    fichero = "DireccionesVigentes_20251108.csv"

    # Probamos leer el fichero y pasarlo a DataFrame si no podemos devolvemos un error
    try:
        df = pd.read_csv(fichero, encoding="latin1", sep=";")
    except FileNotFoundError:
        raise FileNotFoundError(f"El fichero '{fichero}' no existe en el directorio actual.")

    # Columnas de interes que queremos
    columnas = ["VIA_CLASE", "VIA_PAR", "VIA_NOMBRE", "NUMERO", "LATITUD", "LONGITUD"]

    # Creamos un nuevo DataFrame con las columnas de interes
    df = df[columnas].copy()

    # Para los valores de VIA_PAR que son NaN los ponemos como "" para poder compararlos mas tarde
    df["VIA_PAR"] = df["VIA_PAR"].fillna("")

    # Para cada valor de LATITUD y LONGITUD aplicamos el cambio de gms a decimal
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
    # Separamos el numero con el nombre de la calle y paramos el numero a int
    calle, numero = direccion.split(", ")
    numero = int(numero)

    # Este es el pattern para encontrar y separar la clase, par y nombre
    pattern = r"([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)( de| del| de la| de los| de las)?([A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9\-\s]+)"

    # Resultado del search con el patron en el nombre de la calle
    match = re.search(pattern, calle)

    # Creamos el diccionario para quitar accentos
    quitar_acentos = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U", "Ü": "U"}
    # Crea una tabla de transiciones para cambiar cada letra que queramos de la cadena de caracteres
    tabla = str.maketrans(quitar_acentos)

    # El primer grupo encontrado es la clase
    clase = match.group(1).upper()
    # En el segundo grupo hay veces que no hay PAR
    if match.group(2) is None:
        # Si no existe ponemos el par como ""
        par = ""
    else:
        # Si existe el grupo dos del patron le quitamos los espacios al principio y al final por como hicimos el patron
        par = match.group(2).strip().upper()
    # El nombre es el tercer grupo del patron y le quitamos los espacios 
    nombre = match.group(3).strip().upper().translate(tabla)

    # A todo esto lo ponemos en mayusculas como esta en el DataFrame

    # Filtramso el DataFrame para llegar a la fila con el nombre, clase y par querido
    fila = callejero.loc[(callejero["VIA_CLASE"] == clase) & (callejero["VIA_PAR"] == par) & (callejero["VIA_NOMBRE"] == nombre) & (callejero["NUMERO"] == numero)]
    
    # Si la fila esta vacia es porque la calle no existe
    if fila.empty:
        # Creamos una lista de las clases unicas
        clases = callejero["VIA_CLASE"].unique().tolist()
        # Encuentra la clase mas aproximada y el score de 0 a 100, 100 muy parecido a una que existe en la lista de clases
        clase_aprox, score_clase = process.extractOne(clase, clases)

        # Si no existe par, hacemos que no se rompa el codigo poniendo el score como 100
        if par == "":
            par_aprox = ""
            score_par = 100
        # Si hay pero mal escrito
        else:
            # Creamos una lista de los pares unicos
            pares = callejero["VIA_PAR"].unique().tolist()
            # Encuentra el par mas aproximadao y el score de 0 a 100
            par_aprox, score_par = process.extractOne(par, pares)

        # Creamos una lista de los nombres unicos
        nombres = callejero["VIA_NOMBRE"].unique().tolist()
        # Encuentra el nombre mas aproximadao y el score de 0 a 100
        nombre_aprox, score_nombre = process.extractOne(nombre, nombres)

        # Si alguno de los scores es menor de 80, no hay ninguno tan aproximado devolvemos un error de que no existe la calle
        if score_clase < 80 or score_par < 80 or score_nombre < 80:
            raise AdressNotFoundError
        
        # Intentamos con los nuevos nombres que si existen
        fila = callejero.loc[(callejero["VIA_CLASE"] == clase_aprox) & (callejero["VIA_PAR"] == par_aprox) & (callejero["VIA_NOMBRE"] == nombre_aprox) & (callejero["NUMERO"] == numero)]

        # Si aun asi la fila esta vacia devolvemos el error
        if fila.empty:
            raise AdressNotFoundError
        
        # Por eso ponemos el NaN de los PAR como "" para poder filtrar
        # Si el nombre, clase o par existen el mas parecido sigue siendo el mismo y el score es 100
    
    # Sacamos la longitud y la latitud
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
    # Nombre del fichero ue queremos
    fichero = "madrid.graphml"
    
    # Buscamos a ver si existe el fichero ya, si existe intentamos cargarlo y sino devolvemos un error
    if os.path.exists(fichero):
        try:
            return ox.load_graphml(fichero)
        except:
            raise ServiceNotAvailableError
    
    # Si no existe, lo cargamos de OSM, con los parametros dichos en la preactica, si no podemso devolvemos un error
    try:
        G = ox.graph_from_place("Madrid, Spain", network_type="drive")
    except:
        raise ServiceNotAvailableError
    
    # Guardamos el grafo con el nombre de fichero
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
    # Convertimos el multidigrafo a un digrafo
    G = ox.convert.to_digraph(multidigrafo)
    # Creamos una lista de loops del digrafo
    loops = list(nx.selfloop_edges(G))

    # Para cada arista dentro de la lista, quitamos esa arista del digrafo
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