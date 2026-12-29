"""
Pruebas de validación del Módulo 0.

- TestVisible*: léelas cuando quieras; describen el contrato básico.
- TestOculto*: casos borde. Por honor, no las leas antes de tu primer intento
  completo. El harness nunca pega su código en el prompt del mentor.

Ejecución: python harness.py check   (o ./m00-slo/verify.sh)
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
SOLUCION = Path(os.environ.get("HARNESS_SOLUCION", RAIZ / "m00-slo" / "slo_budget.py"))
MUESTRA = AQUI / "datos" / "requests_muestra.csv"


def _cargar():
    if not SOLUCION.exists():
        raise FileNotFoundError(f"No existe {SOLUCION}. Corre: python harness.py status")
    spec = importlib.util.spec_from_file_location("slo_budget_estudiante", SOLUCION)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


sol = _cargar()


def _csv_temporal(contenido: str) -> str:
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="")
    f.write(contenido)
    f.close()
    return f.name


def _req(status, lat=100.0):
    return {"timestamp": "2026-11-01T00:00:00Z", "status": status, "latency_ms": float(lat)}


class TestVisibleBasico(unittest.TestCase):
    def test_es_buena_clases_http(self):
        self.assertTrue(sol.es_buena(200))
        self.assertTrue(sol.es_buena(302))
        self.assertTrue(sol.es_buena(401), "Un 4xx es culpa del cliente: cuenta como buena")
        self.assertFalse(sol.es_buena(503))

    def test_presupuesto_minutos_995_28_dias(self):
        self.assertAlmostEqual(sol.presupuesto_minutos(0.995), 201.6, places=2)

    def test_presupuesto_minutos_999_30_dias(self):
        self.assertAlmostEqual(sol.presupuesto_minutos(0.999, dias=30), 43.2, places=2)

    def test_disponibilidad_simple(self):
        reqs = [_req(200), _req(200), _req(500), _req(404)]
        self.assertAlmostEqual(sol.disponibilidad(reqs), 0.75)

    def test_percentil_rango_mas_cercano(self):
        self.assertEqual(sol.percentil([10, 20, 30, 40, 50], 95), 50)
        self.assertEqual(sol.percentil([10, 20, 30, 40, 50], 50), 30)
        self.assertEqual(sol.percentil([7], 99), 7)

    def test_lee_csv_de_muestra(self):
        reqs = sol.leer_requests(str(MUESTRA))
        self.assertEqual(len(reqs), 1000)
        self.assertIsInstance(reqs[0]["status"], int)
        self.assertIsInstance(reqs[0]["latency_ms"], float)

    def test_presupuesto_restante_muestra(self):
        reqs = sol.leer_requests(str(MUESTRA))
        b = sol.presupuesto_restante(reqs, 0.995)
        self.assertEqual(b["total"], 1000)
        self.assertEqual(b["malas"], 4)
        self.assertAlmostEqual(b["permitidas"], 5.0, places=6)
        self.assertAlmostEqual(b["consumido_pct"], 80.0, places=2)
        self.assertAlmostEqual(b["restante_pct"], 20.0, places=2)


class TestOcultoCasosBorde(unittest.TestCase):
    def test_disponibilidad_vacia_lanza_valueerror(self):
        with self.assertRaises(ValueError):
            sol.disponibilidad([])

    def test_status_fuera_de_rango(self):
        for status in (0, 99, 600, 999):
            with self.assertRaises(ValueError, msg=f"status {status} no es HTTP válido"):
                sol.es_buena(status)

    def test_percentil_no_modifica_la_lista(self):
        valores = [50, 10, 40, 20, 30]
        sol.percentil(valores, 90)
        self.assertEqual(valores, [50, 10, 40, 20, 30], "percentil() no debe ordenar la lista original")

    def test_percentil_validaciones(self):
        with self.assertRaises(ValueError):
            sol.percentil([], 95)
        for p in (0, -5, 101):
            with self.assertRaises(ValueError, msg=f"p={p} está fuera de (0, 100]"):
                sol.percentil([1, 2, 3], p)

    def test_slo_invalido(self):
        for slo in (0, 1, 1.5, -0.1):
            with self.assertRaises(ValueError, msg=f"slo={slo} no es un objetivo válido"):
                sol.presupuesto_minutos(slo)
        with self.assertRaises(ValueError):
            sol.presupuesto_restante([_req(200)], 1.0)

    def test_budget_agotado_da_restante_negativo(self):
        reqs = [_req(500)] * 10 + [_req(200)] * 990
        b = sol.presupuesto_restante(reqs, 0.995)
        self.assertAlmostEqual(b["consumido_pct"], 200.0, places=2)
        self.assertAlmostEqual(b["restante_pct"], -100.0, places=2)

    def test_latencia_muestra(self):
        reqs = sol.leer_requests(str(MUESTRA))
        lat = [r["latency_ms"] for r in reqs]
        self.assertEqual(sol.percentil(lat, 95), 310)
        self.assertFalse(sol.latencia_cumple(reqs, 300))
        self.assertTrue(sol.latencia_cumple(reqs, 310))

    def test_fila_invalida_indica_linea(self):
        ruta = _csv_temporal("timestamp,status,latency_ms\n2026-11-01T00:00:00Z,200,90\n"
                             "2026-11-01T00:00:30Z,abc,90\n")
        try:
            with self.assertRaises(ValueError) as ctx:
                sol.leer_requests(ruta)
            self.assertRegex(str(ctx.exception).lower(), r"l[ií]nea\s*3",
                             "El mensaje debe decir en qué línea está el error")
        finally:
            os.unlink(ruta)

    def test_latencia_negativa_y_columnas(self):
        for fila in ("2026-11-01T00:00:00Z,200,-5", "2026-11-01T00:00:00Z,200", "a,200,5,extra"):
            ruta = _csv_temporal("timestamp,status,latency_ms\n" + fila + "\n")
            try:
                with self.assertRaises(ValueError, msg=f"fila inválida aceptada: {fila}"):
                    sol.leer_requests(ruta)
            finally:
                os.unlink(ruta)

    def test_encabezado_incorrecto(self):
        ruta = _csv_temporal("fecha,codigo,ms\n2026-11-01T00:00:00Z,200,5\n")
        try:
            with self.assertRaises(ValueError):
                sol.leer_requests(ruta)
        finally:
            os.unlink(ruta)

    def test_lineas_en_blanco_se_ignoran(self):
        ruta = _csv_temporal("timestamp,status,latency_ms\n\n2026-11-01T00:00:00Z,200,5\n\n")
        try:
            self.assertEqual(len(sol.leer_requests(ruta)), 1)
        finally:
            os.unlink(ruta)


class TestOcultoCLI(unittest.TestCase):
    def _correr(self, *args):
        return subprocess.run([sys.executable, str(SOLUCION), *args], capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=30)

    def test_cli_muestra_sale_con_0(self):
        r = self._correr(str(MUESTRA), "--slo", "0.995", "--umbral-ms", "300")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("99.60", r.stdout)
        self.assertIn("20.00", r.stdout)

    def test_cli_budget_agotado_sale_con_1(self):
        r = self._correr(str(MUESTRA), "--slo", "0.999")
        self.assertNotIn("Traceback", r.stderr, "Un budget agotado no es un error del programa")
        self.assertEqual(r.returncode, 1, "Con SLO 99.9 % el budget de la muestra está agotado")
        self.assertIn("-300.00", r.stdout, "Muestra el restante negativo: es tu deuda de confiabilidad")

    def test_cli_archivo_inexistente_sale_con_2_sin_traceback(self):
        r = self._correr("no_existe.csv")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr, "Captura el error y muestra un mensaje claro")
        self.assertTrue(r.stderr.strip(), "Explica el problema en stderr")


if __name__ == "__main__":
    unittest.main()
