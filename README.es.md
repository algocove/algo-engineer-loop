[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [Español](README.es.md) · [Français](README.fr.md)

# Algorithm Engineer Loop

**Tu asistente general de ingeniería de algoritmos: de un problema real a una solución verificable.**

## Qué ofrece

Un Skill y un conjunto de herramientas para que un agente de IA organice requisitos, inspeccione implementaciones existentes, diagnostique datos, ejecute experimentos mediante adaptadores y verifique resultados. No es un chatbot independiente ni una plataforma de entrenamiento completa. Incluye 21 definiciones de tareas y herramientas ejecutables de análisis y validación; los entrenadores, generadores sintéticos y adaptadores de despliegue proceden de tu proyecto.

## Rutas de tareas

| Área | Tareas |
|---|---|
| Visión | Detección, clasificación, segmentación, seguimiento, pose, OCR |
| Números y señales | Regresión de barras de salud, regresión, predicción, eventos temporales |
| Búsqueda y decisión | Recuperación, anomalías, recomendación y ranking |
| Lenguaje y audio | NLP, RAG, eventos de audio, transcripción |
| Integración | Multimodalidad, compresión, síntesis, despliegue |

Definir 21 rutas no significa incluir 21 entrenadores listos para usar.

## Investigación controlada

Inspirado en autoresearch, Google Research RRSI y AI Scientist. Fija el evaluador, los datos y el presupuesto; reduce progresivamente el número de cambios permitidos; compara semillas emparejadas, variación, regresiones por grupo y coste. Registra decisiones keep/discard y exige una revisión externa vinculada al candidato.

`research_gate.py` revisa evidencias. No inicia entrenamientos, ejecuta revisores LLM, controla tiempos de procesos ni restaura código automáticamente. El umbral de ruido es una heurística, no una garantía de significación estadística.

## Cobertura completa

Duplica los ejemplos reales únicos de desarrollo en cada ronda de ampliación hasta cubrir el conjunto declarado. Las copias sintéticas o aumentadas no cuentan como ejemplos reales nuevos. Los casos sin resolver siguen pendientes. Conservar un candidato no equivale a aceptar la entrega: siguen siendo necesarios la revisión completa, el test congelado y las comprobaciones de calidad, rendimiento y despliegue.

## Inicio rápido

```bash
git clone https://github.com/comfortableasd/algo-engineer-loop.git
cd algo-engineer-loop
python -m unittest discover -s tests -v
python scripts/demo_optimization.py --output-dir work/optimization-demo
python scripts/demo_research.py --output-dir work/research-demo
```

Las demostraciones utilizan datos construidos, no resultados de modelos reales. No sobrescriben directorios; elige uno nuevo al repetirlas. Pide al agente que lea SKILL.md e indica problema, datos, código existente y límites de calidad, latencia y presupuesto. Para instalar el Skill, copia el repositorio completo. Las herramientas básicas no necesitan GPU ni clave API.

## Herramientas disponibles

Cobertura total, selección equilibrada por grupos, comparación de un único factor, diferencias entre datos reales y sintéticos, selección de umbrales de rechazo, validación multiobjetivo, regresiones por grupo, selección de experimentos y estado reanudable. Verificar archivos y hashes no demuestra que las etiquetas sean correctas.

[SKILL.md](SKILL.md) · [Research](docs/research-foundations.md) · [Contracts](contracts/research.md) · [Tasks](workflows/task-catalog.md)

![Illustrative analysis; constructed fixtures](assets/optimization-reports.png)

Los manuales detallados están en inglés y chino; el README inglés es la referencia del resumen. Todavía no se ha elegido una licencia. Hacer público el repositorio no concede por sí solo una licencia de código abierto. No incluyas credenciales, datos privados ni pesos en Git.
