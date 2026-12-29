# m00-slo — Fundamentos SRE

Parte de **Curso de Site Reliability Engineering** · Módulo 0

## Qué construí
_Una o dos frases con tus palabras (no copies el enunciado)._

## Entregables del módulo
un documento `SLO.md` para tu servicio de autenticación con 2 SLIs (disponibilidad del login y latencia p95), sus SLOs, ventana de 28 días, error budget en minutos y una política de error budget firmada por ti. Más un script en Python que calcule el error budget restante a partir de un CSV de requests (`timestamp,status,latency_ms`).

## Cómo verificarlo
```bash
./verify.sh      # termina con código 0 si todo está bien, en un clon limpio
```

`verify.sh` comprueba: que el script calcule correctamente el budget con un CSV de prueba que yo te daré, cuyos resultados conozco.

## Evidencia
- Commit: _enlace_
- Antes / después o resultados medidos: _tabla o enlace_
- Nota técnica: [NOTES.md](NOTES.md) · Uso de IA: [AI-LOG.md](AI-LOG.md)
