"""Genera ViceDealerships.asi en español a partir del original.
Uso: python traducir.py <original.asi> <salida.asi>   (requiere: pefile capstone keystone-engine)
Agrega una seccion ".es" con los textos y redirige a ella los punteros (aleman e ingles)."""
import sys, struct, hashlib, pefile, capstone, keystone
from capstone.x86 import X86_OP_MEM, X86_REG_RIP
src, dst = sys.argv[1:3]
data = bytearray(open(src, 'rb').read())
assert hashlib.sha256(data).hexdigest() == "940bec3746db2e671efeb1cb68d04bd7c7c7d0d3122e462bf5e42e51e87c0454", "El .asi no es la version esperada (v1.5.0)"
pe = pefile.PE(data=bytes(data))
CTRL = "Registra el auto en Pay 'n' Spray (no incluido) o no aparecerá en Scooter Bros"
# español: textos originales (aleman, ingles) que reemplaza
T = [
 ("Concesionario", "Autohaus", "Dealership"),
 ("¡No tienes suficiente dinero en BuckMe! Necesitas: $", "Nicht genug Geld auf dem BuckMe-Konto! Benoetigt: $", "Not enough funds in BuckMe account! Required: $"),
 ("%s quedó marcado en el mapa.", "%s dauerhaft auf der Karte markiert!"),
 ("¡Estacionamiento #%zu guardado! Se asignará al próximo concesionario.", "Parkplatz #%zu gespeichert! Wird dem naechsten Autohaus zugeordnet."),
 ("¡%s (menú) guardado! Puedes editar la lista en el INI.", "%s (Menue-Ort) gespeichert! Liste in INI anpassbar."),
 ("¡%s guardado (auto: %s)!", "%s gespeichert (Auto: %s)!"),
 ("%s guardado (sin auto al lado; puedes ponerlo en el INI).", "%s gespeichert (kein Auto daneben erkannt - in INI eintragbar)."),
 ("Nuevo concesionario descubierto: %s", "Neues Autohaus entdeckt: %s"),
 ("Presiona [E] -> Comprar %s ($%d)", "Druecke [E] -> %s kaufen ($%d)", "Press [E] -> Buy %s ($%d)"),
 ("Presiona [E] para abrir el catálogo", "Druecke [E] um den Haendler-Katalog zu oeffnen", "Press [E] to open the Dealership Catalog"),
 ("Presiona [E] para abrir el concesionario", "Druecke [E] um das Autohaus-Menue zu oeffnen", "Press [E] to open the Dealership Menu"),
 ("¿Comprar %s %s?", "%s %s kaufen?", "Buy %s %s?"),
 ("¿Comprar %s?", "%s kaufen?", "Buy %s?"),
 ("Vel. máx.", "Vmax", "Top Speed"),
 ("Acel.", "Beschl.", "Accel."),
 ("Manejo", "Handling"),
 (CTRL, "Hinweis: Im Pay 'n' Spray anmelden (nicht inkl.) - sonst kein Scooter Bros Eintrag!", "Note: Register at Pay 'n' Spray (not included) - or it won't show in Scooter Bros!"),
 ("[E / ENTER]  COMPRAR", "[E / ENTER]  KAUFEN", "[E / ENTER]  BUY"),
 ("[ESC]  CANCELAR", "[ESC]  ABBRECHEN", "[ESC]  CANCEL"),
 ("CONCESIONARIO: ", "AUTOHAUS: ", "DEALERSHIP: "),
 ("CATÁLOGO DE AUTOS (VISTA PREVIA / [F6])", "AUTOHAUS-KATALOG (VORSCHAU / [F6])", "DEALERSHIP CATALOG (PREVIEW / [F6])"),
 ("Todos", "Alle", "All"),
 ("< %s | Filtro: %s (%d) >", "< %s | Filter: %s (%d) >"),
 ("< Categoría: %s (%d vehículos) >", "< Kategorie: %s (%d Fahrzeuge) >", "< Category: %s (%d vehicles) >"),
 ("[Izq./Der.]", "[Links/Rechts]", "[Left/Right]"),
 ("No hay vehículos en esta selección.", "Keine Fahrzeuge in dieser Auswahl.", "No vehicles in this selection."),
 ("Elige un vehículo y presiona [ENTER] para comprar.", "Waehle ein Fahrzeug aus und druecke [ENTER] zum Kaufen.", "Select a vehicle and press [ENTER] to buy."),
 ("[Arriba/Abajo] Elegir  |  [ENTER] Comprar  |  [ESC] Cerrar", "[Hoch/Runter] Waehlen  |  [ENTER] Kaufen  |  [ESC] Schliessen", "[Up/Down] Select  |  [ENTER] Buy  |  [ESC] Close",
  "[Hoch/Runter] Waehlen   |   [ENTER] Kaufen   |   [ESC] Schliessen", "[Up/Down] Select   |   [ENTER] Buy   |   [ESC] Close"),
 ("CONCESIONARIO", "AUTOHAUS", "DEALERSHIP"),
 ("COMPRAR", "KAUFEN", "BUY"),
 ("CANCELAR", "ABBRECHEN", "CANCEL"),
 ("VEHÍCULO COMPRADO", "FAHRZEUG GEKAUFT", "VEHICLE PURCHASED"),
 ("Te espera en el estacionamiento  -  ¡Regístralo en Pay 'n' Spray!", "Steht am Parkplatz bereit  -  Im Pay 'n' Spray anmelden!", "Ready at the parking lot  -  Register at Pay 'n' Spray!"),
 ("# ViceDealerships - Carteles (STAND), menús (MENU_SPOT), estacionamientos (SPAWN) e iconos del mapa (DEALER_BLIP)\n", "# ViceDealerships - Schilder (STAND), Menue-Orte (MENU_SPOT), Parkplaetze (SPAWN) & Karten-Icons (DEALER_BLIP)\n"),
 ("# STAND|Nombre|x|y|z|radio|spawnX|spawnY|spawnZ|rumbo|Modelo|PrecioOpcional\n", "# STAND|Name|x|y|z|radius|spawnX|spawnY|spawnZ|heading|ModellName|OptionalerPreis\n"),
 ("# MENU_SPOT|Nombre|x|y|z|radio|spawnX|spawnY|spawnZ|rumbo|Filtro (ALL o p. ej. Cars hyper,Cars sports o emerus,thrax)\n", "# MENU_SPOT|Name|x|y|z|radius|spawnX|spawnY|spawnZ|heading|Filter (ALL oder z.B. Cars hyper,Cars sports oder emerus,thrax)\n"),
 ("# DEALER_BLIP|Nombre|x|y|z|Descubierto (1=visible, 0=se revela al visitarlo)\n", "# DEALER_BLIP|Name|x|y|z|Entdeckt (1=sichtbar, 0=erst nach Besuch aufgedeckt)\n"),
]
# textos con longitud fija en el codigo: mismo tamaño en bytes
FIXED = [
 ("Agencia N.", "Autohaus #"), ("Menú de venta #", "Autohaus-Menue #"), ("Cartel de venta #", "Autohaus-Schild #"), ("-Cartel", "-Schild"),
 ("Entrega en el lugar", "Direkt-Auslieferung"), (" comprado(-$", " gekauft (-$"), (" comprado: (-$", " purchased (-$"),
 ("No se pudo crear el/la: ", "Fehler beim Spawnen von "), ("Error al crear: ", "Failed to spawn "),
 (" (vuelve a intentar). ", " (siehe ViceHook.log)."), (" (intenta otra vez).", " (see ViceHook.log)."),
 ("! Ve a Pay 'n' Spray.", None)][:-1]
# categorias: son claves internas (filtros del INI y precios); se traducen solo al mostrarlas
CAT = {"All":"Todos","Alle":"Todos","Sonstige":"Otros","Ambulance":"Ambulancias","Bicycles-scooters-mobility":"Bicis y scooters","Boats fishing":"Barcos de pesca","Boats misc":"Barcos varios","Boats sail":"Veleros","Boats small":"Barcos pequeños","Boats speed":"Lanchas rápidas","Boats sports":"Lanchas deportivas","Boats swamp":"Hidrodeslizadores","Boats tour":"Barcos turísticos","Boats util-transport":"Barcos de carga","Boats yachts":"Yates",
"Bus":"Autobuses","Buses":"Autobuses","Cars classic":"Autos clásicos","Cars compact":"Autos compactos","Cars convertible":"Convertibles","Cars coupe":"Cupés","Cars custom":"Autos personalizados","Cars electric":"Autos eléctricos","Cars hyper":"Hiperdeportivos","Cars luxury":"Autos de lujo","Cars muscle":"Muscle cars","Cars off-road":"Todoterreno","Cars pickup":"Camionetas pickup","Cars sedan":"Sedanes","Cars sport":"Deportivos","Cars sport-classic":"Deportivos clásicos","Cars super":"Superdeportivos","Cars suv":"SUV","Coastguard":"Guardia costera","Construction":"Construcción","Farm":"Agrícolas","Fire":"Bomberos","Flyers":"Aeronaves","Industrial":"Industriales","Military":"Militares","Motorbikes":"Motos","Police":"Policía","Quads":"Cuatrimotos","Security":"Seguridad","Trailers":"Remolques","Trains":"Trenes","Trucks":"Camiones","Utility":"Utilitarios","Vans":"Furgonetas"}

def off(rva): return pe.get_offset_from_rva(rva)
def cstr(rva):
    o = off(rva); return bytes(data[o:data.index(0, o)])
text = pe.sections[0]
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64); md.detail = True; md.skipdata = True
leas, calls = {}, []
for i in md.disasm(bytes(data[text.PointerToRawData:text.PointerToRawData+text.Misc_VirtualSize]), text.VirtualAddress):
    if i.id and i.mnemonic == 'lea' and i.operands[1].type == X86_OP_MEM and i.operands[1].mem.base == X86_REG_RIP:
        t = i.address + i.size + i.operands[1].mem.disp
        if 0x20000 <= t < 0x2d4ee: leas.setdefault(cstr(t), []).append((i.address, i.size, i.disp_offset))
    if i.id and i.mnemonic == 'call': calls.append((i.address, i.op_str))

hdr = pe.OPTIONAL_HEADER.SizeOfImage            # RVA de la seccion nueva
blob = bytearray()
def put(s):
    r = hdr + len(blob); blob.extend(s.encode() + b'\0'); return r
n = 0
def redirect(addr, size, doff, rva):
    struct.pack_into('<i', data, off(addr) + doff, rva - (addr + size))
for es, *olds in T:
    r = put(es)
    for o in olds:
        assert o.encode() in leas, o
        # mismos especificadores printf, en el mismo orden
        import re; f = lambda s: re.findall(r'%[a-z]+', s)
        assert f(es) == f(o), (es, o)
        for a in leas[o.encode()]: redirect(*a, r); n += 1
# ")! Register..." se agrega con longitud explicita (mov r8d, 0x1d justo antes del lea)
es = ")! ¡Regístralo en Pay 'n' Spray!"; r = put(es)
for o in (")! Im Pay 'n' Spray anmelden!", ")! Register at Pay 'n' Spray!"):
    (a,) = leas[o.encode()]; m = off(a[0]) - 6
    assert data[m:m+6] == b'\x41\xb8\x1d\0\0\0'
    struct.pack_into('<I', data, m+2, len(es.encode())); redirect(*a, r); n += 1
for es, o in FIXED:
    e, b = es.encode(), o.encode() + b'\0'
    assert len(e) == len(b) - 1, (es, len(e), len(b)-1)
    assert data.count(b) == 1, o
    p = data.index(b); data[p:p+len(e)] = e

# --- categorias: gancho en las 4 llamadas a snprintf que las muestran
def h(b):
    x = 0
    for c in b: x = (x * 33 + c) & 0xffffffff
    return x
known = [c for c in CAT if data.count(b'\0'+c.encode()+b'\0')]
print("categorias sin uso:", set(CAT) - set(known))
ent = [(h(c.encode()), put(v)) for c, v in CAT.items()]
assert len({e[0] for e in ent}) == len(ent)
while len(blob) % 16: blob.append(0)
tab = hdr + len(blob)
for k, r in ent: blob += struct.pack('<II', k, r)
blob += bytes(8)
while len(blob) % 16: blob.append(0)
stub = hdr + len(blob)
PRINTF = 0x11820
asm = f"""
 test r9, r9; je done
 mov r10, r9; xor eax, eax
l1: movzx r11d, byte ptr [r10]; test r11d, r11d; je l2
 imul eax, eax, 33; add eax, r11d; inc r10; jmp l1
l2: lea r10, [rip + TAB]
here:
l3: mov r11d, dword ptr [r10 + 4]; test r11d, r11d; je done
 cmp dword ptr [r10], eax; je hit
 add r10, 8; jmp l3
hit: lea r9, [rip + BASE]
here2: add r9, r11
done: jmp {PRINTF}
"""
ks = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_64)
code = bytearray(ks.asm(asm.replace('TAB','0x11111111').replace('BASE','0x22222222'), stub)[0])
for mark, tgt in ((b'\x11'*4, tab), (b'\x22'*4, 0)):
    assert code.count(mark) == 1; p = code.index(mark)
    struct.pack_into('<i', code, p, tgt - (stub + p + 4))
blob += code
for site in (0x15b15, 0x15b53, 0x1967a, 0x196b6):
    assert (site, hex(PRINTF)) in calls
    struct.pack_into('<i', data, off(site) + 1, stub - (site + 5))

# --- crear el auto con VISE (VISE::_CREATE_VEHICLE) y no con el ViceHook.dll que este cargado:
# el de Kerosene (mods/ViceHook.dll 0.3.5) rechaza las llamadas de plugins de VISE ("outside a script fiber").
# Mismos pasos que el puente de VISE 0.9.0: cargar el modelo, pedir el auto, buscarlo.
HOST, WAIT, SPAWN = 0x32c20, 0x1a450, 0x1a4e0
def inv(h, *args):  # struct de 0x130 bytes en rsp+0x20: tamano, n args, n resultados, args +0x10, resultados +0x110
    t = "lea rdi, [rsp + 0x20]; xor eax, eax; mov ecx, 0x26; cld; rep stosq; mov dword ptr [rsp + 0x20], 0x130; mov dword ptr [rsp + 0x24], %d\n" % len(args)
    for i, a in enumerate(args):
        t += f"mov rax, {a}; mov qword ptr [rsp + {0x30 + 8*i}], rax\n"
    return t + f"mov rax, qword ptr [rip + HOST]; mov rcx, qword ptr [rax + 8]; movabs rdx, {h:#x}; lea r8, [rsp + 0x20]; call qword ptr [rax + 0x40]\n"
wait = f"xor ecx, ecx; call {WAIT}\n"
asm2 = ("push rbx; push rsi; push rdi; push r12; push r13; push r14; push r15; sub rsp, 0x150\n"
 "mov rbx, rcx; mov r13, r9; mov rsi, qword ptr [rdx]; mov r15d, dword ptr [rdx + 8]; movd r12d, xmm2\n"
 "test r13, r13; je s0; mov qword ptr [r13], 0; mov qword ptr [r13 + 8], 0\ns0: test rbx, rbx; je fail\n"
 "mov rax, qword ptr [rip + HOST]; test rax, rax; je fail; cmp qword ptr [rax + 0x40], 0; je fail\n"
 "xor r14d, r14d\n"
 "m1: " + inv(0x622a2e49ed7c4747, "rbx") +                       # HAS_MODEL_LOADED
 "cmp eax, 6; je create; test eax, eax; jne m2; cmp qword ptr [rsp + 0x130], 0; jne create\n"
 "m2: test r14d, r14d; jne m3\n" + inv(0x9db903cf05d701c5, "rbx") +  # REQUEST_MODEL
 "m3: " + wait + "inc r14d; cmp r14d, 200; jl m1; jmp fail\n"
 "create: xor r14d, r14d\n"
 "c1: " + inv(0x5649534543525631, "rbx", "rsi", "r15", "r12") +   # VISE::_CREATE_VEHICLE -> 1 pedido, 0 aun no, <0 rechazado
 "test eax, eax; jne fail; mov eax, dword ptr [rsp + 0x130]; test eax, eax; jg find0; js fail\n" + wait +
 "inc r14d; cmp r14d, 30; jl c1; jmp fail\n"
 "find0: xor r14d, r14d\n"
 "f1: " + wait + inv(0xc9bae7e4ad0ba2fc, "rsi", "r15", "0x41400000", "rbx", "0x47") +  # vehiculo mas cercano de ese modelo, 12 m
 "test eax, eax; jne f2; mov rax, qword ptr [rsp + 0x130]; mov rcx, qword ptr [rsp + 0x138]; mov rdx, rax; or rdx, rcx; jne found\n"
 "f2: inc r14d; cmp r14d, 60; jl f1\n"
 "fail: xor eax, eax; jmp out\n"
 "found: test r13, r13; je ok; mov qword ptr [r13], rax; mov qword ptr [r13 + 8], rcx\nok: mov eax, 1\n"
 "out: add rsp, 0x150; pop r15; pop r14; pop r13; pop r12; pop rdi; pop rsi; pop rbx; ret\n")
while len(blob) % 16: blob.append(0)
spawn = hdr + len(blob)
code = bytearray(ks.asm(asm2.replace('HOST', '0x33333333'), spawn)[0])
marks = [i for i in range(len(code) - 3) if code[i:i+4] == b'\x33'*4]
assert len(marks) == 5, marks
for p in marks:
    end = p + 4
    struct.pack_into('<i', code, p, HOST - (spawn + end))
blob += code
# datos de desenrollado (.pdata): 7 push + sub rsp, 0x150
assert code[:18] == bytes.fromhex('53565741544155415641574881ec50010000'), code[:18].hex()
while len(blob) % 4: blob.append(0)
unw = hdr + len(blob)
codes = [(18, 0x01), None, (11, 0xF0), (9, 0xE0), (7, 0xD0), (5, 0xC0), (3, 0x70), (2, 0x60), (1, 0x30)]
blob += bytes([1, 18, 9, 0])
for c in codes: blob += struct.pack('<H', 0x150 // 8) if c is None else bytes(c)
blob += bytes(2)
exc = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]; e = off(exc.VirtualAddress) + exc.Size
assert not any(data[e:e+12]) and exc.VirtualAddress + exc.Size + 12 <= pe.sections[3].VirtualAddress + pe.sections[3].SizeOfRawData
struct.pack_into('<III', data, e, spawn, spawn + len(code), unw)
struct.pack_into('<I', data, exc.get_file_offset() + 4, exc.Size + 12)
ps = pe.sections[3]; assert ps.Name.startswith(b'.pdata')
struct.pack_into('<I', data, ps.get_file_offset() + 8, max(ps.Misc_VirtualSize, exc.Size + 12))
struct.pack_into('<Bi', data, off(SPAWN), 0xE9, spawn - (SPAWN + 5))
print(f"spawnVehicle -> {spawn:#x} ({len(code)} bytes)")

# --- nueva seccion
vs = len(blob); raw = (vs + 0x1ff) & ~0x1ff
p = pe.sections[-1].get_file_offset() + 40; assert not any(data[p:p+40])
struct.pack_into('<8sIIIIIIHHI', data, p, b'.es', vs, hdr, raw, len(data), 0, 0, 0, 0, 0x60000020)
pe_off = pe.DOS_HEADER.e_lfanew
struct.pack_into('<H', data, pe_off + 6, len(pe.sections) + 1)
struct.pack_into('<I', data, pe.OPTIONAL_HEADER.get_file_offset() + 56, (hdr + vs + 0xfff) & ~0xfff)
data += blob + bytes(raw - vs)
open(dst, 'wb').write(data)
print(f"{n} referencias redirigidas, seccion .es de {vs} bytes, gancho en {stub:#x}")
