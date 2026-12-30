"""Parche en español + arreglo de compra para ViceDealerships (mod original de Quiq_Ovel).
Busca el ViceDealerships.asi y el ViceDealerships_stands.ini originales debajo de la carpeta
indicada, guarda una copia (.original) y los deja en español. No incluye archivos del autor."""
import hashlib, os, re, subprocess, sys

ORIGINAL = "940bec3746db2e671efeb1cb68d04bd7c7c7d0d3122e462bf5e42e51e87c0454"
AQUI = os.path.dirname(os.path.abspath(__file__))
raiz = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, ".."))

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

def buscar(nombre):
    for d, _, fs in os.walk(raiz):
        if nombre in fs:
            return os.path.join(d, nombre)
    return None

asi = buscar("ViceDealerships.asi")
if asi is None:
    sys.exit("[ERROR] No encontre ViceDealerships.asi en " + raiz +
             "\nDescomprime el mod original y este parche en la misma carpeta.")
copia = asi + ".original"
if sha(asi) == ORIGINAL:
    if not os.path.exists(copia):
        open(copia, "wb").write(open(asi, "rb").read())
elif os.path.exists(copia) and sha(copia) == ORIGINAL:
    print("[*] El plugin ya estaba parcheado; se vuelve a generar desde la copia original.")
else:
    sys.exit("[ERROR] Este ViceDealerships.asi no es la version para la que se hizo el parche.\n"
             "No se modifico nada. Descarga la version indicada en el LEEME.")
tmp = asi + ".nuevo"
r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, "traducir.py"), copia, tmp])
if r.returncode != 0 or not os.path.exists(tmp):
    sys.exit("[ERROR] No se pudo generar el plugin en español. No se modifico nada.")
os.replace(tmp, asi)
print("[OK] Plugin en español:", asi)

ini = buscar("ViceDealerships_stands.ini")
if ini is None:
    print("[*] No hay ViceDealerships_stands.ini: el plugin crea uno al iniciar.")
else:
    texto = open(ini, encoding="utf-8-sig").read()
    if not os.path.exists(ini + ".original"):
        open(ini + ".original", "w", encoding="utf-8").write(texto)
    lineas = [l for l in texto.splitlines() if not l.startswith("#")]
    cab = ["# ViceDealerships - Carteles (STAND), menús (MENU_SPOT), estacionamientos (SPAWN) e iconos del mapa (DEALER_BLIP)",
           "# STAND|Nombre|x|y|z|radio|spawnX|spawnY|spawnZ|rumbo|Modelo|PrecioOpcional",
           "# MENU_SPOT|Nombre|x|y|z|radio|spawnX|spawnY|spawnZ|rumbo|Filtro (ALL o p. ej. Cars hyper,Cars sports o emerus,thrax)",
           "# DEALER_BLIP|Nombre|x|y|z|Descubierto (1=visible, 0=se revela al visitarlo)"]
    def nombre(l):
        partes = l.split("|")
        if len(partes) > 1:
            n = partes[1]
            n = re.sub(r"^Autohaus-Menue #(\d+)$", r"Catálogo #\1", n)
            n = re.sub(r"^Autohaus-Schild #(\d+)$", r"Cartel #\1", n)
            n = re.sub(r"^(.+)-Schild$", r"Cartel \1", n)
            n = re.sub(r"^Autohaus #(\d+)$", r"Concesionario #\1", n)
            partes[1] = n
        return "|".join(partes)
    open(ini, "w", encoding="utf-8-sig", newline="\r\n").write("\n".join(cab + [nombre(l) for l in lineas]) + "\n")
    print("[OK] Nombres de concesionarios y carteles en español:", ini)
print("\nListo. Ahora ejecuta el INSTALL.bat del mod original para copiarlo a tu VODKA.")
