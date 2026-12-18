#!/usr/bin/env python3
"""Exporta con kicad-visor solamente las placas que cambiaron.

Guarda una huella por placa en _placas/huellas.json. La huella resume los
archivos KiCad y modelos 3D del repositorio de la placa, la configuración y la
versión de kicad-visor: si no cambia, la placa no se vuelve a exportar. Editar
la portada, un README o "exclude" no cambia ninguna huella.

Uso, con kicad-visor instalado:

    python3 exportar.py                        exporta lo pendiente a _placas/
    python3 exportar.py --solo schematic,pcb   sin renders ni videos
    python3 exportar.py --revisar              muestra lo pendiente, sin exportar

--revisar no necesita KiCad. En GitHub Actions deja la lista en la salida
"pendientes" del paso, vacía si no hay nada que hacer.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

import kicad_visor
from kicad_visor import site
from kicad_visor.config import load, validate
from kicad_visor.discover import find_projects
from kicad_visor.tools import ToolError
from kicad_visor.util import slug

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ / "_placas"
HUELLAS = SALIDA / "huellas.json"

# Lo que puede cambiar un dibujo o un render. Documentos, gerbers y firmware no.
EXTENSIONES = (".kicad_pro", ".kicad_sch", ".kicad_pcb", ".kicad_sym", ".kicad_mod",
               ".kicad_wks", ".kicad_dru", ".step", ".stp", ".stpz", ".wrl", ".wrz")
NOMBRES = ("sym-lib-table", "fp-lib-table")

# Ajustes que no cambian el resultado de una placa.
SIN_EFECTO = ("output", "exclude", "kicad_cli", "rsvg_convert", "ffmpeg", "render_jobs")


def archivos(repositorio):
    """Los archivos de git que importan, cada uno con el hash de su contenido."""
    lista = subprocess.run(["git", "-C", str(repositorio), "ls-files", "-s", "-z"],
                           check=True, capture_output=True, text=True).stdout
    return sorted(linea for linea in lista.split("\0")
                  if linea.lower().endswith(EXTENSIONES)
                  or linea.rsplit("/", 1)[-1].rsplit("\t", 1)[-1] in NOMBRES)


def huella(proyecto, config):
    relativo = proyecto.pro.relative_to(RAIZ)
    # placas/<repositorio>/...: el repositorio entero, porque sus proyectos
    # comparten bibliotecas.
    repositorio = RAIZ / relativo.parts[0] / relativo.parts[1]
    ajustes = {k: v for k, v in asdict(config).items() if k not in SIN_EFECTO}
    todo = [kicad_visor.__version__, relativo.as_posix(), ajustes, archivos(repositorio)]
    return hashlib.sha256(json.dumps(todo, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--revisar", action="store_true", help="solo mostrar lo pendiente")
    parser.add_argument("--solo", help="qué exportar: schematic,pcb,render,turntable")
    opciones = parser.parse_args()

    config = load(RAIZ / "kicad-visor-config.py")
    config.output = str(SALIDA)
    if opciones.solo:
        config.outputs = opciones.solo.split(",")
    validate(config)

    anteriores = json.loads(HUELLAS.read_text()) if HUELLAS.exists() else {}
    proyectos = {slug(p.name): p for p in find_projects(RAIZ, config.exclude)}
    if not proyectos:
        sys.exit("no hay placas: faltan los submódulos (git submodule update --init)")
    nuevas = {nombre: huella(p, config) for nombre, p in proyectos.items()}
    pendientes = [n for n in nuevas
                  if anteriores.get(n) != nuevas[n] or not (SALIDA / n).is_dir()]
    sobran = [n for n in anteriores if n not in nuevas]
    print(f"{len(proyectos)} placas, {len(pendientes)} por exportar: "
          f"{', '.join(pendientes) or 'ninguna'}")
    if sobran:
        print(f"por sacar: {', '.join(sobran)}")

    if opciones.revisar:
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a") as salida:
                salida.write(f"pendientes={' '.join(pendientes + sobran)}\n")
        return

    SALIDA.mkdir(exist_ok=True)

    def guardar():
        HUELLAS.write_text(json.dumps(anteriores, indent=2, sort_keys=True) + "\n")

    for nombre in sobran:
        shutil.rmtree(SALIDA / nombre, ignore_errors=True)
        del anteriores[nombre]
    fallas = []
    for nombre in pendientes:
        print(f"exportando {nombre}", flush=True)
        # Sin huella mientras se exporta: si se corta, queda pendiente.
        anteriores.pop(nombre, None)
        guardar()
        shutil.rmtree(SALIDA / nombre, ignore_errors=True)
        try:
            kicad_visor.export(proyectos[nombre].pro, config)
        except ToolError as error:
            print(f"::error::{nombre}: {error}", flush=True)
            fallas.append(nombre)
            continue
        anteriores[nombre] = nuevas[nombre]
        guardar()
    guardar()
    site.write(SALIDA, config, "popusintesintesis")
    if fallas:
        sys.exit(f"fallaron: {', '.join(fallas)}")


if __name__ == "__main__":
    main()
