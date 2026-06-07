# Convertidor Markdown

Web app local que convierte documentos (PDF, Word, Excel, HTML, imágenes y más) a Markdown usando [MarkItDown](https://github.com/microsoft/markitdown) de Microsoft.

## Requisitos

- Python 3.10+
- pip

## Instalación

```bash
# 1. Clonar o descargar el proyecto
cd Convertidor-Markdown

# 2. Crear entorno virtual (recomendado)
python -m venv .venv
source .venv/bin/activate        # macOS/Linux
# .venv\Scripts\activate         # Windows

# 3. Instalar dependencias
pip install -r requirements.txt
```

## Uso

```bash
# Arrancar con valores por defecto (puerto 8000, carpeta ./output)
python main.py

# Puerto personalizado
PORT=9000 python main.py

# Carpeta de salida personalizada
OUTPUT_DIR=/tmp/mis-markdown python main.py

# Ambas opciones
OUTPUT_DIR=~/Documentos/md PORT=8080 python main.py
```

Abre el navegador en **http://localhost:8000**

## Variables de entorno

| Variable | Default | Descripción |
|---|---|---|
| `OUTPUT_DIR` | `./output` | Carpeta donde se guardan los `.md` generados |
| `PORT` | `8000` | Puerto del servidor HTTP |

## Formatos soportados

| Formato | Extensión |
|---|---|
| PDF | `.pdf` |
| Word | `.docx`, `.doc` |
| PowerPoint | `.pptx`, `.ppt` |
| Excel | `.xlsx`, `.xls` |
| HTML | `.html`, `.htm` |
| CSV | `.csv` |
| Texto plano | `.txt` |
| RTF | `.rtf` |
| EPUB | `.epub` |
| Imágenes | `.jpg`, `.jpeg`, `.png`, `.gif` |
| Audio | `.mp3`, `.wav` |
| Video | `.mp4` |
| JSON | `.json` |
| XML | `.xml` |
| YAML | `.yaml`, `.yml` |
| ZIP | `.zip` |

## Frontmatter YAML automático

Cada archivo convertido incluye metadatos automáticos al inicio:

```yaml
---
title: nombre-del-archivo
source_file: documento-original.pdf
date: 2024-01-15
original_format: PDF
---
```

---

## API — ejemplos de curl

### Convertir un archivo

```bash
curl -X POST http://localhost:8000/convert \
  -F "file=@/ruta/al/archivo.pdf" \
  | jq .
```

Respuesta:

```json
{
  "filename": "archivo.md",
  "saved_path": "./output/archivo.md",
  "markdown": "---\ntitle: archivo\n..."
}
```

### Convertir una carpeta completa (batch)

```bash
curl -X POST http://localhost:8000/convert-batch \
  -F "folder_path=/ruta/a/carpeta" \
  | jq .
```

Respuesta:

```json
{
  "total": 3,
  "results": [
    {
      "source": "/ruta/a/carpeta/doc1.pdf",
      "saved_path": "./output/doc1.md",
      "filename": "doc1.md",
      "success": true,
      "markdown": "---\ntitle: doc1\n..."
    },
    ...
  ]
}
```

### Descargar un .md ya convertido

```bash
curl -O http://localhost:8000/download/archivo.md
```

---

## Integración con n8n

### Nodo HTTP Request — Convertir archivo

Configura un nodo **HTTP Request** en n8n:

| Campo | Valor |
|---|---|
| Method | `POST` |
| URL | `http://localhost:8000/convert` |
| Body Content Type | `Form-Data` |
| Body Parameter | `file` → Binary data (del nodo anterior) |

El campo `markdown` de la respuesta JSON contiene el texto convertido listo para usar en el flujo.

### Nodo HTTP Request — Batch

| Campo | Valor |
|---|---|
| Method | `POST` |
| URL | `http://localhost:8000/convert-batch` |
| Body Content Type | `Form-Data` |
| Body Parameter | `folder_path` → `/ruta/absoluta/a/carpeta` |

Itera los resultados con un nodo **Split In Batches** o **Item Lists**.

### Nodo HTTP Request — Descargar .md

| Campo | Valor |
|---|---|
| Method | `GET` |
| URL | `http://localhost:8000/download/{{$json.filename}}` |
| Response Format | `File` |

---

## Estructura del proyecto

```
Convertidor-Markdown/
├── main.py           # Backend FastAPI
├── requirements.txt
├── README.md
├── output/           # Archivos .md generados (auto-creada)
└── static/
    └── index.html    # Frontend HTML/JS puro
```
