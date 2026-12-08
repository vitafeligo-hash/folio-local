"""Extrae fechas explícitas de archivos TXT y Markdown en UTF-8."""

import argparse
import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import re
import sys

MONTHS = {
    name: index
    for index, name in enumerate(
        "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
        start=1,
    )
}
MONTHS["setiembre"] = 9
DATE_PATTERN = re.compile(
    r"(?<![\w/\-])(?:"
    r"(?P<iso_year>\d{4})-(?P<iso_month>\d{2})-(?P<iso_day>\d{2})"
    r"|(?P<day>\d{1,2})(?P<sep>[/\-])(?P<month>\d{1,2})(?P=sep)(?P<year>\d{4})"
    r"|(?P<word_day>\d{1,2})\s+de\s+(?P<word_month>" + "|".join(MONTHS) +
    r")\s+de[l]?\s+(?P<word_year>\d{4}))(?![\w/\-])",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Mention:
    date: date
    source: str
    line: int
    matched: str
    excerpt: str


def parse_date(match):
    if match["iso_year"]:
        return date(int(match["iso_year"]), int(match["iso_month"]), int(match["iso_day"]))
    if match["year"]:
        return date(int(match["year"]), int(match["month"]), int(match["day"]))
    return date(
        int(match["word_year"]),
        MONTHS[match["word_month"].lower()],
        int(match["word_day"]),
    )


def scan(root):
    mentions = []
    invalid = []
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file() or path.suffix.lower() not in {".md", ".txt"}:
            continue
        source = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeError) as exc:
            raise ValueError(f"No se pudo leer {source} como texto UTF-8: {exc}") from exc
        files.append(source)
        for number, line in enumerate(lines, start=1):
            for match in DATE_PATTERN.finditer(line):
                try:
                    normalized = parse_date(match)
                except ValueError:
                    invalid.append((source, number, match[0]))
                    continue
                mentions.append(Mention(normalized, source, number, match[0], line.strip()))
    # Stable sorting preserves the original order of repeated dates on one line.
    mentions.sort(key=lambda item: (item.date, item.source, item.line))
    return mentions, invalid, len(files)


def markdown_cell(value):
    # Keep the literal text inside table cells, including pipes and HTML.
    return re.sub(r"([\\`*_{}\[\]()<>|!&#])", r"\\\1", value)


def csv_cell(value):
    # Spreadsheet apps can treat imported cells beginning with these as formulas.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r")) else value


def write_report(mentions, output, output_format):
    if output_format == "csv":
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(("fecha", "archivo", "linea", "fecha_original", "fragmento"))
        for item in mentions:
            writer.writerow((
                item.date.isoformat(), csv_cell(item.source), item.line,
                csv_cell(item.matched), csv_cell(item.excerpt),
            ))
        return
    output.write("# Cronología documental\n\n")
    if not mentions:
        output.write("No se encontraron fechas con los formatos admitidos.\n")
        return
    output.write("| Fecha | Archivo | Línea | Fecha original | Fragmento |\n")
    output.write("| --- | --- | ---: | --- | --- |\n")
    for item in mentions:
        source, matched, excerpt = map(markdown_cell, (item.source, item.matched, item.excerpt))
        output.write(f"| {item.date.isoformat()} | {source} | {item.line} | {matched} | {excerpt} |\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path, help="directorio de origen")
    parser.add_argument("--formato", choices=("md", "csv"), default="md")
    parser.add_argument("--salida", type=Path, help="archivo nuevo para el informe")
    args = parser.parse_args(argv)
    if not args.carpeta.is_dir():
        parser.error(f"la carpeta no existe: {args.carpeta}")
    if args.salida and args.salida.resolve().is_relative_to(args.carpeta.resolve()):
        parser.error("guarde el informe fuera de la carpeta analizada")
    try:
        mentions, invalid, file_count = scan(args.carpeta)
        if not file_count:
            parser.error("la carpeta no contiene archivos .md o .txt en UTF-8")
        if args.salida:
            with args.salida.open("x", encoding="utf-8-sig" if args.formato == "csv" else "utf-8", newline="") as output:
                write_report(mentions, output, args.formato)
        else:
            write_report(mentions, sys.stdout, args.formato)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for source, line, matched in invalid:
        print(f"Fecha inválida en {source}:{line}: {matched}", file=sys.stderr)
    print(f"{file_count} archivos, {len(mentions)} menciones, {len(invalid)} fechas inválidas.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
