# f1-replay

Reproductor de carreras de Fórmula 1 "como si fueran en directo", construido en Python a partir de datos históricos abiertos.

La idea: leer los datos de una carrera pasada y emitirlos de forma progresiva con un reloj simulado (play, pausa, velocidad x1/x5/x20, saltos en el tiempo). El motor no debería saber si los eventos vienen de un replay o de una fuente en directo, de modo que más adelante se pueda conectar a una sesión real cambiando solo la fuente de datos.

> Proyecto personal de aprendizaje. No está afiliado a Formula 1 ni a sus empresas. Los datos pertenecen a sus respectivos propietarios.

## Estado del proyecto

| Hito | Descripción | Estado |
|------|-------------|--------|
| 1 | Obtener, guardar y entender los datos | En curso |
| 2 | Motor de replay (reloj simulado y flujo de eventos) | Pendiente |
| 3 | Estado de la carrera (clasificación, gaps, neumáticos) | Pendiente |
| 4 | Interfaz (dashboard en tiempo real) | Pendiente |
| 5 | Detección de eventos / estrategia / "qué habría pasado si" | Pendiente |

Este README documenta hasta el **hito 1**.

## Hito 1: datos

**Objetivo:** que un solo comando descargue todos los datos de una sesión y los deje guardados en local, y que un notebook sea capaz de cargarlos y dibujar la posición de un piloto vuelta a vuelta.

### Fuente de datos

Se usa la API [OpenF1](https://openf1.org). Sus datos históricos (desde 2023) son gratuitos y no requieren autenticación. El streaming en tiempo real es de pago, y precisamente por eso este proyecto reproduce carreras pasadas en lugar de conectarse al directo.

Endpoints que se descargan para cada sesión (todos filtrables por `session_key`):

| Endpoint | Contenido |
|----------|-----------|
| `sessions` | Datos de la sesión (circuito, fecha, tipo) |
| `drivers` | Pilotos, equipos y números |
| `laps` | Tiempos por vuelta y sector |
| `position` | Posición de cada piloto a lo largo del tiempo |
| `intervals` | Gaps con el líder y con el coche de delante |
| `stints` | Neumáticos usados y su edad |
| `pit` | Paradas en boxes |
| `race_control` | Banderas, safety car, penalizaciones |
| `weather` | Temperatura, lluvia, viento |

Opcionales, más pesados (se dejan para más adelante): `car_data` (telemetría) y `location` (coordenadas para el mapa).

## Estructura del proyecto

```
f1-replay/
├── pyproject.toml          # dependencias
├── README.md
├── .gitignore              # ignora data/ y .venv/
├── data/
│   ├── raw/                # lo descargado tal cual, sin tocar
│   └── processed/          # datos limpios y alineados (Parquet)
├── notebooks/
│   └── 01_exploracion.ipynb
├── src/
│   └── f1replay/
│       ├── __init__.py
│       ├── config.py       # rutas, año/GP por defecto, URL base
│       ├── ingest/
│       │   ├── __init__.py
│       │   └── openf1.py   # cliente que descarga y guarda en raw/
│       ├── storage.py      # lectura/escritura de ficheros
│       └── models.py       # dataclasses (Lap, Position, ...)
├── scripts/
│   └── download_session.py # punto de entrada
└── tests/
    └── test_ingest.py
```

### Decisiones de diseño

- **`raw/` separado de `processed/`.** Lo descargado se guarda siempre sin modificar. Lo limpio se genera a partir de ahí, así que si se corrige un error de limpieza no hace falta volver a descargar.
- **Paquete en `src/f1replay/`.** Los hitos posteriores importan desde aquí en vez de copiar código.
- **`ingest/` aislado.** Todo lo que habla con la red vive en un único sitio. Cambiar de fuente (por ejemplo a FastF1 o a una de pago en directo) solo afecta a esta carpeta.
- **`notebooks/` solo para explorar.** La lógica que resulte útil se mueve a `src/`.
- **`models.py` desde el principio.** Definir qué es una vuelta, una posición o un evento obliga a pensar en la forma de los datos, de la que dependerá el motor de replay.

## Instalación

Requisitos: Python 3.10 o superior.

```bash
git clone <url-del-repositorio>
cd f1-replay

python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate

pip install -e .
```

Dependencias previstas para este hito: `requests` (o `httpx`), `pandas`, `pyarrow` (para Parquet), `jupyter` y `pytest`.

## Uso

Descargar todos los datos de una sesión:

```bash
python scripts/download_session.py --year 2024 --gp Monza
```

Esto deja en `data/raw/` un fichero JSON por endpoint y en `data/processed/` los datos limpios en Parquet. Si los ficheros ya existen, no se vuelven a pedir a la API.

Después, abre `notebooks/01_exploracion.ipynb` para cargar los datos y explorarlos.

### Buenas prácticas con la API

- **Caché:** nunca se repite una petición cuyo resultado ya está en disco.
- **Pausas:** se espera un instante entre llamadas para respetar los límites de la API y reaccionar con espera si responde con HTTP 429.
- **Filtros ajustados:** se filtra siempre por `session_key` (y por rango de fechas si hace falta) en lugar de descargar tablas enteras.

## Criterio de hito terminado

El hito 1 se considera cerrado cuando:

1. `python scripts/download_session.py --year 2024 --gp Monza` deja en `data/` todos los ficheros de esa carrera.
2. Un notebook los carga y dibuja la posición de un piloto vuelta a vuelta.
3. Existe al menos un test que comprueba que el cliente guarda y reutiliza la caché correctamente.

## Próximos pasos

El **hito 2** consistirá en construir el motor de replay: un reloj simulado con control de velocidad y un componente que, dado un instante T, emita los eventos ocurridos hasta ese momento como un flujo ordenado en el tiempo.
