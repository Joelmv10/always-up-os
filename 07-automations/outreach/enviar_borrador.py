#!/usr/bin/env python3
"""Envía un borrador de 03-operations/borradores/ respondiendo en su hilo, con correo_smtp.py (28/11/2026).

Uso:  python3 07-automations/outreach/enviar_borrador.py 03-operations/borradores/AAAA-MM-DD-club.txt [--dry-run]

Formato del borrador:
  PARA: correo@club.com
  ASUNTO ORIGINAL: asunto del primer correo del hilo, sin Re:
  ADJUNTO: 02-sales/assets/Always-Up-Team-Experience.pdf   (opcional, puede repetirse)
  (línea en blanco)
  texto tal cual se envía

- Si el hilo original no está en Enviados, lo manda como correo nuevo con ese asunto.
- Comprueba cada PDF con optimizar_pdf.py --comprobar antes de enviar.
- Apunta el envío en registro.json > "textos" y añade "ENVIADO: <fecha> <Message-ID>" al final del borrador, así nunca se envía dos veces.
"""
import datetime as dt
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import correo_smtp  # noqa: E402


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    ruta = sys.argv[1] if os.path.isabs(sys.argv[1]) else os.path.join(RAIZ, sys.argv[1])
    seco = "--dry-run" in sys.argv
    texto = open(ruta, encoding="utf-8").read()
    if "\nENVIADO: " in texto:
        print("YA ENVIADO: este borrador ya salió. No se envía otra vez.")
        return 0
    cab, _, cuerpo = texto.partition("\n\n")
    campos = {}
    adjuntos = []
    for linea in cab.splitlines():
        k, _, v = linea.partition(":")
        k, v = k.strip().upper(), v.strip()
        if k == "ADJUNTO":
            adjuntos.append(v if os.path.isabs(v) else os.path.join(RAIZ, v))
        elif k:
            campos[k] = v
    para, asunto = campos.get("PARA", ""), campos.get("ASUNTO ORIGINAL", "")
    if "@" not in para or not asunto or not cuerpo.strip():
        print("ERROR: falta PARA, ASUNTO ORIGINAL o el texto.")
        return 1
    for a in adjuntos:
        r = subprocess.run([sys.executable, os.path.join(RAIZ, "07-automations", "materiales", "optimizar_pdf.py"), "--comprobar", a],
                           capture_output=True, text=True)
        if r.returncode != 0 or not r.stdout.strip().startswith("OK"):
            print("ERROR con el adjunto %s: %s" % (a, (r.stdout + r.stderr).strip()))
            return 1
    print("PARA: %s\nASUNTO: %s\nADJUNTOS: %s\n---\n%s" % (para, asunto, [os.path.basename(a) for a in adjuntos], cuerpo.strip()))
    if seco:
        return 0
    try:
        mid = correo_smtp.responder(para, asunto, cuerpo, adjuntos=adjuntos)
    except correo_smtp.ErrorCorreo as e:
        if "sin original" not in str(e):
            print("ERROR: %s. No se reintenta." % e)
            return 1
        mid = correo_smtp.nuevo(para, asunto, cuerpo, adjuntos=adjuntos)
    hoy = dt.date.today().isoformat()
    with open(ruta, "a", encoding="utf-8") as f:
        f.write("\nENVIADO: %s %s\n" % (hoy, mid))
    reg_p = os.path.join(HERE, "registro.json")
    reg = json.load(open(reg_p, encoding="utf-8"))
    reg.setdefault("textos", []).append({"club": campos.get("CLUB", ""), "to": para, "date": hoy,
                                         "nota": "Respuesta enviada el mismo día por la sesión de bandeja (%s)" % os.path.basename(ruta)})
    with open(reg_p, "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("ENVIADO", mid)
    return 0


if __name__ == "__main__":
    sys.exit(main())
