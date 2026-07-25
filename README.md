# Plantilla base: Adaption Labs

Plantilla lista para usar de [Adaption Labs](https://adaptionlabs.ai) — una
plataforma para transformar ("adaptar") datasets con IA y evaluar su calidad,
via SDK de Python o app web. Cloná este repo y empezá a construir tu propio
proyecto sobre esta base, sin importar de qué se trate.

Incluye scripts de Python reales y funcionales que cubren el flujo completo:
subir un dataset, estimar su costo antes de gastar créditos, correr la
adaptación, esperar el resultado, bajarlo y evaluar su calidad.

## Que es Adaption Labs

Adaption Labs ofrece dos productos:

- **Adaptive Data** (con SDK/API — lo que cubre esta plantilla): sube un
  dataset (CSV, JSON, JSONL, o desde Hugging Face/Kaggle), definí qué columnas
  son el prompt/contexto/completion, y el pipeline genera un dataset nuevo
  adaptado a tu tarea (pares prompt/completion para fine-tuning supervisado,
  o pares chosen/rejected para DPO).
- **AutoScientist**: entrenamiento y comparación de modelos a partir de un
  dataset ya procesado por Adaptive Data. Por ahora solo está disponible desde
  la app web (adaptionlabs.ai), no tiene SDK/API.

Ver `wiki/entidades/` en el vault de este proyecto para el detalle completo de
cada producto.

## Instalacion

```bash
git clone <URL-DE-ESTE-REPO>
cd yais-adaptationlabs
pip install -r requirements.txt
```

Conseguí tu API key en https://adaptionlabs.ai/app/settings?tab=api_keys,
copiá `.env.example` a `.env`, y completá tu key ahí:

```bash
cp .env.example .env
# editá .env y pegá tu API key real
```

`.env` ya está en `.gitignore` — tu key nunca se sube a git.

## Flujo de trabajo

```bash
python scripts/00_verificar_conexion.py
python scripts/01_estimar_costo.py ejemplos/generacion_desde_contexto.csv
python scripts/02_correr_adaptacion.py <dataset_id>
python scripts/03_esperar_y_bajar.py <dataset_id>
python scripts/04_evaluar_calidad.py <dataset_id>
```

- **00**: confirma que tu API key funciona.
- **01**: sube un CSV y pide una **estimación** de créditos y tiempo — no
  gasta nada ni inicia el job. Hacé esto siempre antes de correr algo real.
- **02**: corre la adaptación de verdad (esto sí consume créditos).
- **03**: espera a que termine y descarga el resultado.
- **04**: consulta las métricas de calidad que genera automáticamente Adaption Labs.

Editá el `COLUMN_MAPPING` dentro de `01_estimar_costo.py` y
`02_correr_adaptacion.py` para que coincida con las columnas de tu propio
dataset. En `ejemplos/` hay dos CSVs de muestra que ilustran los dos patrones
posibles — ver la sección de buenas prácticas más abajo y
`wiki/arquitectura/patrones-de-column-mapping.md` para el detalle.

## Buenas practicas (leer antes de gastar creditos)

- **Siempre estimá primero.** `run(..., estimate=True)` te da el costo en
  créditos y el tiempo estimado sin gastar nada. No hay razón para correr un
  job real sin haber visto la estimación antes.
- **Cuidado al pedirle que evalúe/mejore una `completion` ya existente.**
  Si tu `column_mapping` incluye una columna `completion` y le pedís al
  pipeline que la evalúe o mejore, tiende a producir respuestas de estilo
  conversacional/chatbot que ignoran la tarea real y el contenido original.
  Si lo que necesitás es **generar contenido nuevo**, omití `completion` y
  usá solo `context` + `universal_prompt` (o `prompt`) — esto funciona de
  forma mucho más confiable. Ver `ejemplos/generacion_desde_contexto.csv`
  (patrón recomendado) vs. `ejemplos/evaluacion_completion_existente.csv`
  (patrón que hay que usar con cautela).
- **Verificá los datos descargados/generados antes de confiar en ellos.**
  No asumas que un dataset subido o un resultado descargado tiene el
  contenido que esperás — abrilo y revisá una muestra de filas.
- **`training_type='preference_pairs'` no acepta pares chosen/rejected como
  entrada.** Genera esos pares como *salida* a partir de los mismos inputs de
  `prompt`/`completion`/`context` — no se los pases ya armados.
- **Las recetas de calidad no cuestan créditos extra.** Verificado cotizando
  el mismo dataset con y sin ellas: `deduplication`, `prompt_rephrase`,
  `reasoning_traces` y `hallucination_mitigation` dan exactamente el mismo
  costo que la corrida base. No hay razón para dejarlas apagadas por ahorro.
  Lo único que multiplica el costo es `language_expansion` (los créditos se
  facturan sobre las filas de **salida**, y expandir a N idiomas multiplica
  esas filas).
- **Contá las filas que volvieron.** El pipeline puede devolver bastantes
  menos filas de las que subiste, reportando `succeeded` y sin ningún error.
  Comparar el conteo de entrada contra el de salida es un chequeo obligatorio,
  no opcional.
- **Cuidado con `wait_for_completion()` en imports de Hugging Face/Kaggle.**
  La API tiene un estado `awaiting_input` que **no está declarado en los tipos
  del SDK** (que solo listan `pending|running|succeeded|failed`).
  `wait_for_completion()` no lo trata como terminal, así que se queda esperando
  hasta el timeout sobre un dataset que ya terminó de importar. Chequeá
  `get_status()` antes de esperar — ver `scripts/03_esperar_y_bajar.py`.
- **`publish()` existe en el SDK pero hoy devuelve HTTP 501** (no
  implementado del lado del servidor). Por ahora, para publicar un dataset
  adaptado a Hugging Face o Kaggle hacelo manualmente desde el archivo
  descargado.
- **AutoScientist no está en el SDK de Python**, pero sí existe como recurso
  en la API REST (`GET /api/v1/autoscientist`). Su flujo documentado de 7 pasos
  es de la app web, y requiere un dataset ya procesado por Adaptive Data.
- **La URL base real es `https://api.prod.adaptionlabs.ai`.** Algunos ejemplos
  de la documentación usan `api.adaptionlabs.ai`, que devuelve 503. Si vas a
  llamar la API REST directo (sin SDK), usá la primera con
  `Authorization: Bearer <tu-api-key>`.

Para más detalle y referencia completa del SDK, ver el vault de este proyecto
(`yais-adaptationlabs-obsidian/`), especialmente
`wiki/arquitectura/sdk-referencia.md` y `wiki/operacion/buenas-practicas.md`.

## Prompt inicial para un agente de IA

Si estás arrancando un proyecto nuevo sobre esta plantilla y querés que un
agente de IA (Claude Code, etc.) te ayude a integrarlo, copiá y pegá esto
como primer mensaje:

```
Estoy usando la plantilla "yais-adaptationlabs" para integrar Adaption Labs
(adaptionlabs.ai) a mi proyecto. El repo ya tiene:

- scripts/cliente.py: helper para inicializar el cliente autenticado
- scripts/00_verificar_conexion.py a 04_evaluar_calidad.py: flujo completo
  (verificar conexion, estimar costo, correr adaptacion, bajar resultado,
  evaluar calidad)
- ejemplos/: datasets de muestra con los dos patrones de column_mapping
  (generacion de contenido nuevo vs. evaluacion de completion existente)
- README.md: guia de instalacion y buenas practicas
- yais-adaptationlabs-obsidian/: vault con referencia completa del SDK y
  patrones de uso (leelo antes de escribir codigo nuevo)

Mi proyecto es: [DESCRIBÍ TU PROYECTO ACÁ - de qué se trata, qué dataset(s)
tenés o querés generar, y qué objetivo buscás con Adaption Labs: generar
datos sinteticos, adaptar un dataset existente para fine-tuning, generar
pares de preferencia para DPO, evaluar la calidad de un dataset, etc.]

Antes de escribir código:
1. Leé el README.md de este repo y el vault en yais-adaptationlabs-obsidian/
   (empezá por index.md) para entender el SDK y las buenas prácticas.
2. Revisá scripts/cliente.py y los scripts numerados 00-04 como referencia
   de como usar el SDK correctamente.
3. Ayudame a definir el column_mapping correcto para mi caso (¿necesito
   generar contenido nuevo o evaluar contenido existente? ¿instruction_dataset
   o preference_pairs?).
4. Siempre corré con estimate=True antes de proponerme correr un job real.

Empezá por confirmarme que entendiste el flujo y preguntame lo que necesites
sobre mi dataset antes de tocar código.
```

## Estructura del repo

```
yais-adaptationlabs/
├── .env.example              # plantilla de configuracion (API key)
├── requirements.txt
├── scripts/
│   ├── cliente.py             # helper: inicializa el cliente autenticado
│   ├── 00_verificar_conexion.py
│   ├── 01_estimar_costo.py
│   ├── 02_correr_adaptacion.py
│   ├── 03_esperar_y_bajar.py
│   └── 04_evaluar_calidad.py
└── ejemplos/
    ├── generacion_desde_contexto.csv       # patron recomendado
    └── evaluacion_completion_existente.csv # patron a usar con cautela
```
