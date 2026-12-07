"""Lógica del presupuesto estudiantil basada en una matriz (semanas x categorías)."""
import io
import numpy as np
import pandas as pd

CATEGORIAS = ["Arriendo", "Comida", "Transporte", "Copias/Materiales", "Salud", "Otros"]
SEMANAS = 8



def crear_matriz():
    """Matriz de ceros: filas = semanas, columnas = categorías."""
    return np.zeros((SEMANAS, len(CATEGORIAS)))


def registrar_gasto(matriz, semana, categoria, monto):
    """Suma un gasto a la celda [semana, categoría]. Valida los datos."""
    if categoria not in CATEGORIAS:
        raise ValueError("Categoría no válida.")
    if not 1 <= semana <= SEMANAS:
        raise ValueError(f"La semana debe estar entre 1 y {SEMANAS}.")
    if monto <= 0:
        raise ValueError("El monto debe ser mayor que cero.")
    matriz[semana - 1, CATEGORIAS.index(categoria)] += monto
    return matriz


def total_por_categoria(matriz):
    return matriz.sum(axis=0)


def total_por_semana(matriz):
    return matriz.sum(axis=1)


def semana_mayor_gasto(matriz):
    """Devuelve (número de semana, monto). Si no hay gastos, (None, 0)."""
    totales = total_por_semana(matriz)
    if totales.max() == 0:
        return None, 0.0
    return int(totales.argmax()) + 1, float(totales.max())


def categoria_mayor_gasto(matriz):
    totales = total_por_categoria(matriz)
    if totales.max() == 0:
        return None, 0.0
    return CATEGORIAS[int(totales.argmax())], float(totales.max())


def estado_presupuesto(matriz, presupuesto):
    """Gastado, saldo y porcentaje usado."""
    gastado = float(matriz.sum())
    saldo = presupuesto - gastado
    porcentaje = (gastado / presupuesto * 100) if presupuesto > 0 else 0.0
    return gastado, saldo, porcentaje


def proyeccion(matriz, presupuesto, semana_actual):
    """Proyecta el gasto del mes según el promedio semanal hasta la semana actual."""
    gastado_hasta_hoy = float(matriz[:semana_actual].sum())
    promedio = gastado_hasta_hoy / semana_actual
    proyectado = promedio * SEMANAS
    alcanza = proyectado <= presupuesto
    saldo_final = presupuesto - proyectado
    semanas_alcanza = (presupuesto / promedio) if promedio > 0 else float("inf")
    return {
        "promedio_semanal": promedio,
        "gasto_proyectado": proyectado,
        "alcanza": alcanza,
        "saldo_final": saldo_final,
        "semanas_alcanza": semanas_alcanza,
    }


def a_dataframe(matriz):
    return pd.DataFrame(
        matriz,
        index=[f"Semana {i}" for i in range(1, SEMANAS + 1)],
        columns=CATEGORIAS,
    )


def a_csv(matriz):
    return a_dataframe(matriz).to_csv()


def desde_csv(texto):
    """Reconstruye la matriz desde un CSV exportado por la app."""
    df = pd.read_csv(io.StringIO(texto), index_col=0)
    if df.shape != (SEMANAS, len(CATEGORIAS)):
        raise ValueError("El archivo no tiene el formato esperado.")
    return df.to_numpy(dtype=float)


if __name__ == "__main__":
    
    m = crear_matriz()
    registrar_gasto(m, 1, "Arriendo", 80)
    registrar_gasto(m, 1, "Comida", 25)
    registrar_gasto(m, 2, "Transporte", 10)
    registrar_gasto(m, 2, "Comida", 30)
    print(a_dataframe(m))
    print("Semana mayor gasto:", semana_mayor_gasto(m))
    print("Estado:", estado_presupuesto(m, 200))
    print("Proyección:", proyeccion(m, 200, 2))
