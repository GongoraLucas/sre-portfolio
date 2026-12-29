#!/usr/bin/env python3
"""
slo_budget.py — Calculadora de SLO y error budget (Módulo 0).

Uso:
    python m00-slo/slo_budget.py m00-slo/datos/requests_muestra.csv --slo 0.995 --umbral-ms 300

Reemplaza cada `raise NotImplementedError(...)` por tu implementación.
Corre `python harness.py check` después de cada función.
"""
from __future__ import annotations

import argparse
import csv  # noqa: F401  (lo necesitarás en leer_requests)
import math  # noqa: F401  (lo necesitarás en percentil)
import sys

COLUMNAS = ["timestamp", "status", "latency_ms"]


def leer_requests(ruta: str) -> list[dict]:
    """Lee el CSV y devuelve [{"timestamp": str, "status": int, "latency_ms": float}, ...].

    Lanza ValueError con "línea N" si el encabezado o una fila son inválidos.
    Pista: enumerate(lector, start=2) te da el número de línea real.
    """
    raise NotImplementedError("TODO: leer_requests")


def es_buena(status: int) -> bool:
    """True para 100–499, False para 500–599, ValueError para lo demás."""
    raise NotImplementedError("TODO: es_buena")


def disponibilidad(requests: list[dict]) -> float:
    """Proporción de requests buenas (0 a 1). ValueError si la lista está vacía."""
    raise NotImplementedError("TODO: disponibilidad")


def percentil(valores: list[float], p: float) -> float:
    """Percentil p por el método del rango más cercano. No modifica `valores`."""
    raise NotImplementedError("TODO: percentil")


def latencia_cumple(requests: list[dict], umbral_ms: float, p: float = 95) -> bool:
    """True si el percentil p de latency_ms es <= umbral_ms."""
    raise NotImplementedError("TODO: latencia_cumple")


def presupuesto_minutos(slo: float, dias: int = 28) -> float:
    """Minutos de error budget en la ventana. 0.995 en 28 días -> 201.6."""
    raise NotImplementedError("TODO: presupuesto_minutos")


def presupuesto_restante(requests: list[dict], slo: float) -> dict:
    """Devuelve {"total", "malas", "permitidas", "consumido_pct", "restante_pct"}."""
    raise NotImplementedError("TODO: presupuesto_restante")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calcula SLO y error budget desde un CSV de requests.")
    parser.add_argument("csv", help="ruta al CSV timestamp,status,latency_ms")
    parser.add_argument("--slo", type=float, default=0.995, help="objetivo de disponibilidad (0-1)")
    parser.add_argument("--umbral-ms", type=float, default=300, help="umbral de latencia p95 en ms")
    parser.add_argument("--dias", type=int, default=28, help="ventana del SLO en días")
    args = parser.parse_args(argv)

    # TODO:
    # 1. Lee el CSV y calcula disponibilidad, presupuesto restante y p95.
    # 2. Imprime "Disponibilidad: 99.60 %" y "Error budget restante: 20.00 %" (dos decimales).
    # 3. Devuelve 0, 1 o 2 según el reto. Archivo inexistente o inválido -> mensaje en stderr y 2.
    raise NotImplementedError(f"TODO: main ({args.csv})")


if __name__ == "__main__":
    sys.exit(main())
