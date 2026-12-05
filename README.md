# Matemática discreta en Python

Tres prácticas en Python (2.º de Ingeniería Matemática, Comillas ICAI, curso 2025-2026): aritmética modular, criptografía RSA y caminos mínimos sobre el callejero de Madrid.

| Carpeta | Práctica |
|---|---|
| [P1_aritmetica_modular](P1_aritmetica_modular) | `modular.py` implementa primalidad, factorización, MCD, inversos, potencias modulares, función de Euler, símbolo de Legendre y sistemas de congruencias. `imatlab.py` es un intérprete de comandos que los usa (ver `ejemplosComandos.txt`). |
| [P2_criptografia_RSA](P2_criptografia_RSA) | Generación de claves, cifrado con *padding* y un chat cifrado entre dos usuarios (`criptochat.py`). |
| [P3_GPS_grafos](P3_GPS_grafos) | Un GPS sobre el grafo de calles de Madrid: carga el callejero con OSMnx, cruza las direcciones oficiales y calcula rutas con Dijkstra (`gps.py`). |

Cada práctica tiene sus tests (`test_*.py` y ficheros `*Test.txt`).

## Cómo ejecutarlo

Python 3.10 o posterior.

```bash
# P1: intérprete de comandos
cd P1_aritmetica_modular
python imatlab.py

# P2: crear dos usuarios y abrir el chat cifrado entre ellos
cd P2_criptografia_RSA
python registrarusuario.py
python criptochat.py <usuario1> <usuario2>

# P3: GPS
cd P3_GPS_grafos
pip install -r requirements_gps.txt
python gps.py
```

En la P2, las claves privadas de los usuarios no se versionan: `registrarusuario.py` las genera en `Usuarios/`.

## Autores

Alonso Bernabé y Miguel Sobral.
