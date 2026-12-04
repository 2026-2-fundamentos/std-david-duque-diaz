import re

import pandas as pd


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    with open("data/clusters_report.txt", encoding="utf-8") as file:
        lines = file.readlines()

    # Los datos empiezan después de la línea de guiones que cierra el encabezado.
    start = next(i for i, line in enumerate(lines) if line.startswith("---")) + 1

    # Una línea que empieza con "número  número  número %" abre un clúster nuevo;
    # las demás líneas no vacías continúan las palabras clave del clúster actual.
    first_line = re.compile(r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s*(.*)$")

    clusters = []
    for line in lines[start:]:
        match = first_line.match(line)
        if match:
            number, count, percent, words = match.groups()
            clusters.append(
                {
                    "cluster": int(number),
                    "cantidad_de_palabras_clave": int(count),
                    "porcentaje_de_palabras_clave": float(percent.replace(",", ".")),
                    "principales_palabras_clave": words,
                }
            )
        elif line.strip():
            clusters[-1]["principales_palabras_clave"] += " " + line.strip()

    for cluster in clusters:
        text = re.sub(r"\s+", " ", cluster["principales_palabras_clave"])
        text = text.strip().rstrip(".")
        words = [word.strip() for word in text.split(",")]
        cluster["principales_palabras_clave"] = ", ".join(words)

    return pd.DataFrame(clusters)
