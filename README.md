# Folio Local

Folio Local recorre documentos de texto en español y reúne sus menciones de fechas en una cronología. Cada fila conserva el archivo, la línea y el fragmento original para que puedas volver a la fuente y comprobar qué dice.

Está pensado para periodistas, investigadores y equipos pequeños que trabajan con actas, expedientes o documentos convertidos a Markdown. Se ejecuta en tu equipo con Python 3.10 o superior y funciona sin conexión ni dependencias externas.

## Prueba rápida

Abre una terminal en la raíz del repositorio. En Windows, puedes cambiar `python` por `py`.

```sh
python -m folio_local examples/expediente
python -m folio_local examples/expediente --formato csv --salida cronologia.csv
```

La muestra es ficticia. La primera fecha aparece en dos fuentes y ambas menciones se conservan. Una fecha imposible aparece en la terminal para revisión.

| Fecha | Archivo | Línea | Fragmento |
| --- | --- | ---: | --- |
| 2025-02-14 | 01_registro.md | 3 | El 14 de febrero de 2025 se recibió una solicitud de préstamo. |
| 2025-02-14 | 02_entrega.txt | 2 | El formulario cita la solicitud anterior del 14-02-2025. |

## Tus documentos

Ejecuta `python -m folio_local "ruta a la carpeta" --salida cronologia.md`. Se leen archivos Markdown y TXT en UTF-8, incluso en subcarpetas. El informe se guarda fuera de la carpeta analizada y se crea con un nombre nuevo para preservar archivos existentes. Para documentos PDF, convierte primero a texto u OCR con la herramienta que uses habitualmente y verifica el texto convertido.

Se admiten fechas ISO como `2025-03-05`, fechas numéricas día/mes/año como `05/03/2025` y fechas escritas como `5 de marzo de 2025`. Cada fila representa una mención textual. La fecha puede corresponder a un hecho, a una cita de otro documento o a un plazo. Revisa el fragmento y el original antes de usar la cronología.

## Contribuciones

Son bienvenidos los reportes de formatos de fecha y los casos de extracción que falten. Incluye un ejemplo mínimo ficticio que reproduzca el problema. Para verificar cambios, ejecuta `python -m unittest discover -s tests`.

Licencia [MIT](LICENSE).
