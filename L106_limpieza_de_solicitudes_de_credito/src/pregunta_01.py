import os

import pandas as pd


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    # La primera columna del archivo es un índice viejo: se usa como índice y se descarta.
    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";", index_col=0)
    df = df.reset_index(drop=True)

    # Texto: minúsculas, guiones y guiones bajos como espacios, sin espacios sobrantes.
    text_columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]
    for column in text_columns:
        df[column] = (
            df[column]
            .str.lower()
            .str.replace(r"[-_]", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    # Fechas: vienen como DD/MM/AAAA o como AAAA/MM/DD.
    dates = df["fecha_de_beneficio"].astype(str).str.strip()
    parsed = pd.to_datetime(dates, format="%d/%m/%Y", errors="coerce")
    parsed = parsed.fillna(pd.to_datetime(dates, format="%Y/%m/%d", errors="coerce"))
    df["fecha_de_beneficio"] = parsed.dt.strftime("%Y-%m-%d")

    # Monto: se quitan "$", comas y espacios, y se convierte a entero.
    df["monto_del_credito"] = (
        df["monto_del_credito"]
        .astype(str)
        .str.replace(r"[$,\s]", "", regex=True)
        .astype(float)
        .astype(int)
    )
    df["estrato"] = df["estrato"].astype(int)
    df["comuna_ciudadano"] = df["comuna_ciudadano"].astype("Int64")

    # Registros incompletos (sin contar comuna_ciudadano) y duplicados.
    columns_required = [c for c in df.columns if c != "comuna_ciudadano"]
    df = df.dropna(subset=columns_required)
    df = df.drop_duplicates()

    df = df[
        [
            "sexo",
            "tipo_de_emprendimiento",
            "idea_negocio",
            "barrio",
            "estrato",
            "comuna_ciudadano",
            "fecha_de_beneficio",
            "monto_del_credito",
            "línea_credito",
        ]
    ]

    os.makedirs("submission", exist_ok=True)
    df.to_csv(
        "submission/solicitudes_de_credito.csv", sep=";", index=False, encoding="utf-8"
    )
