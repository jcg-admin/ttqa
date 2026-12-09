# Preparación de capacidades lingüísticas — WP06

Autoridad: `linguistic_capabilities_plan.md` (WP06-L01–L11).

| Capacidad | Evidencia de WP04 | Disposición |
|---|---|---|
| RLA-ES | `linguistic_resources.json`; `supplement/rla_source_observations.json` | Caracterizar extraer.c; reproducir C17/GNU89; adaptar copia solo con TDD y justificación |
| Hunspell | Tres parejas, 66,663/59,093/58,263 entradas; análisis y raíces; generación vacía en caso observado | Caracterizar generación y afijos; no modificar originales |
| ICU | Control histórico y control ASan/UBSan | Investigar normalización, regiones, límites y equivalencias según necesidad |
| eSpeak | 275 archivos identificados, voces, CLI fonética | Investigar contratos, ABI y recursos; comprobar datos reales antes de implementar |
| PocketSphinx | 11 archivos, diccionario inglés | No asumir español de México ni reconocimiento nativo cualificado |
| Pyphen | Separación genérica es; no es_MX específico | No declarar cualificación regional |

Los resultados están bajo `evidence/engineering/wp04/`. No se introdujo código C
nuevo ni se redistribuyeron binarios del sistema. Las fuentes RLA-ES y los
recursos Hunspell originales siguen preservados. La revisión de licencias para
redistribución de adaptaciones sigue abierta. WP06 exige brecha demostrada,
contrato, TDD y pruebas de integración antes de promover una implementación.
