import os

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    # 1. Leer cada canal, quitar filas idénticas y unirlos.
    frames = []
    for channel in ["letter", "web"]:
        data = pd.read_csv(f"data/historical_requests_{channel}.csv.gz")
        data = data.drop_duplicates()
        data["channel"] = channel
        frames.append(data)
    df = pd.concat(frames, ignore_index=True)

    df["in_date"] = pd.to_datetime(df["in_date"])
    df["out_date"] = pd.to_datetime(df["out_date"])
    df["answered"] = df["out_date"].notna()

    # 2. Días calendario y días hábiles (lunes a viernes, después de la entrada y
    #    hasta la respuesta incluida). busday_count cuenta en [inicio, fin), por eso
    #    se suma un día a ambas fechas.
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days
    answered = df[df["answered"]]
    one_day = np.timedelta64(1, "D")
    start = answered["in_date"].values.astype("datetime64[D]") + one_day
    end = answered["out_date"].values.astype("datetime64[D]") + one_day
    df.loc[df["answered"], "business_days"] = np.busday_count(start, end)

    # Una pendiente no cumple el plazo (NaN <= 15 da False).
    df["on_time"] = df["business_days"] <= 15
    df["year"] = df["in_date"].dt.year

    # 3. Resumen por canal.
    channel_summary = df.groupby("channel").agg(
        requests=("channel", "size"),
        answered=("answered", "sum"),
        median_business_days=("business_days", "median"),
        on_time_rate=("on_time", "mean"),
    )
    channel_summary["pending"] = (
        channel_summary["requests"] - channel_summary["answered"]
    )
    channel_summary = channel_summary.reset_index()[
        [
            "channel",
            "requests",
            "answered",
            "pending",
            "median_business_days",
            "on_time_rate",
        ]
    ]

    # 4. Resumen por año y canal.
    yearly_summary = df.groupby(["year", "channel"]).agg(
        requests=("channel", "size"),
        answered=("answered", "sum"),
        on_time_rate=("on_time", "mean"),
    )
    yearly_summary["pending"] = yearly_summary["requests"] - yearly_summary["answered"]
    yearly_summary = yearly_summary.reset_index()[
        ["year", "channel", "requests", "pending", "on_time_rate"]
    ]

    # 5. Resumen por día de entrada (los dos canales juntos), de lunes a domingo.
    week = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    entry_day_summary = (
        df.groupby("day_name")
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median"),
        )
        .reindex(week)
        .reset_index()
    )

    channel_summary = channel_summary.round(4)
    yearly_summary = yearly_summary.round(4)
    entry_day_summary = entry_day_summary.round(4)

    os.makedirs("submission", exist_ok=True)
    channel_summary.to_csv("submission/channel_summary.csv", index=False)
    yearly_summary.to_csv("submission/yearly_summary.csv", index=False)
    entry_day_summary.to_csv("submission/entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
