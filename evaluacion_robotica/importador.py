"""Lee las salidas de eval_policy y eval_policy_all sin ejecutar modelos."""

import json
from hashlib import sha256

from .proporciones import mcnemar_exacto


def cargar(ruta):
    datos = ruta.read_bytes()
    obj = json.loads(datos)
    if not isinstance(obj, dict):
        raise ValueError("Se esperaba un objeto JSON")
    episodios = obj.get("per_episode")
    tareas = obj.get("per_task")
    if bool(episodios) == bool(tareas) or not isinstance(episodios or tareas, list):
        raise ValueError("Indica una única lista no vacía per_episode o per_task")
    casos = {}
    for fila in episodios or tareas:
        if not isinstance(fila, dict):
            raise ValueError("Registro inválido")
        if episodios:
            clave = fila["seed"]
            if type(clave) is not int or clave < 0:
                raise ValueError(
                    "Cada episodio requiere una semilla entera no negativa"
                )
            valores = [fila["success"]]
        else:
            grupo, tarea = fila["task_group"], fila["task_id"]
            if (
                not isinstance(grupo, str)
                or not grupo.strip()
                or type(tarea) not in (int, str)
            ):
                raise ValueError("Identificador de tarea inválido")
            clave = (grupo, str(tarea))
            valores = fila["metrics"]["successes"]
        if clave in casos:
            raise ValueError("Semilla o tarea repetida")
        if (
            not isinstance(valores, list)
            or not valores
            or any(type(v) is not bool for v in valores)
        ):
            raise ValueError("Cada resultado debe ser true o false")
        casos[clave] = valores
    return casos, bool(episodios), sha256(datos).hexdigest()


def comparar(a, b):
    x, por_semilla, h1 = cargar(a)
    y, otro, h2 = cargar(b)
    if (
        por_semilla != otro
        or x.keys() != y.keys()
        or any(len(x[k]) != len(y[k]) for k in x)
    ):
        raise ValueError("Formatos, semillas, tareas o tamaños incompatibles")
    n = sum(map(len, x.values()))
    aciertos = [sum(sum(v) for v in grupo.values()) for grupo in (x, y)]
    lineas = [
        "# LeRobot · Comparación de dos evaluaciones",
        "",
        f"A · {aciertos[0]}/{n} éxitos",
        "",
        f"B · {aciertos[1]}/{n} éxitos",
        "",
        f"Diferencia B − A de {100 * (aciertos[1] - aciertos[0]) / n:+.2f} puntos porcentuales.",
        "",
    ]
    if por_semilla:
        solo_a = sum(x[k][0] and not y[k][0] for k in x)
        solo_b = sum(y[k][0] and not x[k][0] for k in x)
        lineas.extend(
            [
                f"Victorias exclusivas de A y B por semilla · {solo_a} y {solo_b}.",
                f"McNemar bilateral exacto p = {mcnemar_exacto(solo_a, solo_b):.5g}.",
                "Válido únicamente si cada semilla reproduce la misma escena para ambas políticas y los pares son independientes.",
            ]
        )
    else:
        lineas.extend(
            [
                "Resumen descriptivo sin semillas. No se calcula significación por posición de la fila.",
                "",
                "| Grupo y tarea | A | B |",
                "|---|---:|---:|",
            ]
        )
        for k in sorted(x):
            nombre = " / ".join(k).replace("|", " ").replace("\n", " ")
            lineas.append(
                f"| {nombre} | {sum(x[k])}/{len(x[k])} | {sum(y[k])}/{len(y[k])} |"
            )
    return "\n".join(lineas + ["", f"A · SHA-256 `{h1}`", "", f"B · SHA-256 `{h2}`"])
