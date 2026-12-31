#!/usr/bin/env python3
"""Works out the category of a system under Spain's Esquema Nacional de Seguridad (ENS) and the
measures of its annex II that the system must apply, with their reinforcements, without a model.

Usage: select-ens-measures FILE... [--system C=LEVEL,I=LEVEL,...] [--names | --csv]

Each line of FILE names one information or one service and its level in each dimension it affects:
    information case-files: C=MEDIO I=MEDIO T=BAJO A=MEDIO
    service online-office: I=MEDIO A=MEDIO D=BAJO
Dimensions: C confidentiality, I integrity, T traceability, A authenticity, D availability.
Levels: BAJO, MEDIO, ALTO (or low, medium, high). A dimension left out is not affected.
Lines that start with # are ignored. --system gives the levels of the whole system instead.

It prints the level of the system in each dimension and which item sets it, the category, and the
measures asked for, family by family: "3" applies, "1+R1" applies with reinforcement R1,
"5+[R2|R3]" with one of R2 or R3, and "4(BAJO)" is decided by the level of the dimensions it
depends on instead of the category: the highest of them, which meets the others too. --names prints one measure per line with its official name, the draft of the
Declaración de Aplicabilidad; --csv prints the same as CSV.

Source: annexes I and II of Real Decreto 311/2022 (BOE-A-2022-7191), as in force on
31 December 2026. It reads its arguments and prints; it writes nothing and uses no network.
"""
import csv
import sys
import unicodedata

DIMS = "CITAD"
LEVEL = {"bajo": 1, "low": 1, "medio": 2, "medium": 2, "alto": 3, "high": 3}
NOT_AFFECTED = {"-", "no", "none", "na", "n.a.", "n/a", "ninguno"}
LEVEL_NAME = {1: "BAJO", 2: "MEDIO", 3: "ALTO"}
CATEGORY = {1: "BASICA", 2: "MEDIA", 3: "ALTA"}
KINDS = {"information": "information", "info": "information", "informacion": "information",
         "service": "service", "servicio": "service"}

# Annex II, section 2.4: measure, official name, what decides it ("cat" for the category or the
# dimensions it names), and what is asked at BAJO/BASICA, MEDIO/MEDIA and ALTO/ALTA.
# "a" applies, "-" not required, "+R1" applies with reinforcement R1, "[R1|R2]" one of them.
TABLE = [
    ("org.1", "Política de seguridad", "cat", "a", "a", "a"),
    ("org.2", "Normativa de seguridad", "cat", "a", "a", "a"),
    ("org.3", "Procedimientos de seguridad", "cat", "a", "a", "a"),
    ("org.4", "Proceso de autorización", "cat", "a", "a", "a"),
    ("op.pl.1", "Análisis de riesgos", "cat", "a", "+R1", "+R2"),
    ("op.pl.2", "Arquitectura de Seguridad", "cat", "a", "+R1", "+R1+R2+R3"),
    ("op.pl.3", "Adquisición de nuevos componentes", "cat", "a", "a", "a"),
    ("op.pl.4", "Dimensionamiento/gestión de la capacidad", "D", "a", "+R1", "+R1"),
    ("op.pl.5", "Componentes certificados", "cat", "-", "a", "a"),
    ("op.acc.1", "Identificación", "TA", "a", "+R1", "+R1"),
    ("op.acc.2", "Requisitos de acceso", "CITA", "a", "a", "+R1"),
    ("op.acc.3", "Segregación de funciones y tareas", "CITA", "-", "a", "+R1"),
    ("op.acc.4", "Proceso de gestión de derechos de acceso", "CITA", "a", "a", "a"),
    ("op.acc.5", "Mecanismo de autenticación (usuarios externos)", "CITA",
     "+[R1|R2|R3|R4]", "+[R2|R3|R4]+R5", "+[R2|R3|R4]+R5"),
    ("op.acc.6", "Mecanismo de autenticación (usuarios de la organización)", "CITA",
     "+[R1|R2|R3|R4]+R8+R9", "+[R1|R2|R3|R4]+R5+R8+R9", "+[R1|R2|R3|R4]+R5+R6+R7+R8+R9"),
    ("op.exp.1", "Inventario de activos", "cat", "a", "a", "a"),
    ("op.exp.2", "Configuración de seguridad", "cat", "a", "a", "a"),
    ("op.exp.3", "Gestión de la configuración de seguridad", "cat", "a", "+R1", "+R1+R2+R3"),
    ("op.exp.4", "Mantenimiento y actualizaciones de seguridad", "cat", "a", "+R1", "+R1+R2"),
    ("op.exp.5", "Gestión de cambios", "cat", "-", "a", "+R1"),
    ("op.exp.6", "Protección frente a código dañino", "cat", "a", "+R1+R2", "+R1+R2+R3+R4"),
    ("op.exp.7", "Gestión de incidentes", "cat", "a", "+R1+R2", "+R1+R2+R3"),
    ("op.exp.8", "Registro de la actividad", "T", "a", "+R1+R2+R3+R4", "+R1+R2+R3+R4+R5"),
    ("op.exp.9", "Registro de la gestión de incidentes", "cat", "a", "a", "a"),
    ("op.exp.10", "Protección de claves criptográficas", "cat", "a", "+R1", "+R1"),
    ("op.ext.1", "Contratación y acuerdos de nivel de servicio", "cat", "-", "a", "a"),
    ("op.ext.2", "Gestión diaria", "cat", "-", "a", "a"),
    ("op.ext.3", "Protección de la cadena de suministro", "cat", "-", "-", "a"),
    ("op.ext.4", "Interconexión de sistemas", "cat", "-", "a", "+R1"),
    ("op.nub.1", "Protección de servicios en la nube", "cat", "a", "+R1", "+R1+R2"),
    ("op.cont.1", "Análisis de impacto", "D", "-", "a", "a"),
    ("op.cont.2", "Plan de continuidad", "D", "-", "-", "a"),
    ("op.cont.3", "Pruebas periódicas", "D", "-", "-", "a"),
    ("op.cont.4", "Medios alternativos", "D", "-", "-", "a"),
    ("op.mon.1", "Detección de intrusión", "cat", "a", "+R1", "+R1+R2"),
    ("op.mon.2", "Sistema de métricas", "cat", "a", "+R1+R2", "+R1+R2"),
    ("op.mon.3", "Vigilancia", "cat", "a", "+R1+R2", "+R1+R2+R3+R4+R5+R6"),
    ("mp.if.1", "Áreas separadas y con control de acceso", "cat", "a", "a", "a"),
    ("mp.if.2", "Identificación de las personas", "cat", "a", "a", "a"),
    ("mp.if.3", "Acondicionamiento de los locales", "cat", "a", "a", "a"),
    ("mp.if.4", "Energía eléctrica", "D", "a", "+R1", "+R1"),
    ("mp.if.5", "Protección frente a incendios", "D", "a", "a", "a"),
    ("mp.if.6", "Protección frente a inundaciones", "D", "-", "a", "a"),
    ("mp.if.7", "Registro de entrada y salida de equipamiento", "cat", "a", "a", "a"),
    ("mp.per.1", "Caracterización del puesto de trabajo", "cat", "-", "a", "a"),
    ("mp.per.2", "Deberes y obligaciones", "cat", "a", "+R1", "+R1"),
    ("mp.per.3", "Concienciación", "cat", "a", "a", "a"),
    ("mp.per.4", "Formación", "cat", "a", "a", "a"),
    ("mp.eq.1", "Puesto de trabajo despejado", "cat", "a", "+R1", "+R1"),
    ("mp.eq.2", "Bloqueo de puesto de trabajo", "A", "-", "a", "+R1"),
    ("mp.eq.3", "Protección de dispositivos portátiles", "cat", "a", "a", "+R1+R2"),
    ("mp.eq.4", "Otros dispositivos conectados a la red", "C", "a", "+R1", "+R1"),
    ("mp.com.1", "Perímetro seguro", "cat", "a", "a", "a"),
    ("mp.com.2", "Protección de la confidencialidad", "C", "a", "+R1", "+R1+R2+R3"),
    ("mp.com.3", "Protección de la integridad y de la autenticidad", "IA", "a", "+R1+R2", "+R1+R2+R3+R4"),
    ("mp.com.4", "Separación de flujos de información en la red", "cat", "-", "+[R1|R2|R3]", "+[R2|R3]+R4"),
    ("mp.si.1", "Marcado de soportes", "C", "-", "a", "a"),
    ("mp.si.2", "Criptografía", "CI", "-", "a", "+R1+R2"),
    ("mp.si.3", "Custodia", "cat", "a", "a", "a"),
    ("mp.si.4", "Transporte", "cat", "a", "a", "a"),
    ("mp.si.5", "Borrado y destrucción", "C", "a", "+R1", "+R1"),
    ("mp.sw.1", "Desarrollo de aplicaciones", "cat", "-", "+R1+R2+R3+R4", "+R1+R2+R3+R4"),
    ("mp.sw.2", "Aceptación y puesta en servicio", "cat", "a", "+R1", "+R1"),
    ("mp.info.1", "Datos personales", "cat", "a", "a", "a"),
    ("mp.info.2", "Calificación de la información", "C", "-", "a", "a"),
    ("mp.info.3", "Firma electrónica", "IA", "a", "+R1+R2+R3", "+R1+R2+R3+R4"),
    ("mp.info.4", "Sellos de tiempo", "T", "-", "-", "a"),
    ("mp.info.5", "Limpieza de documentos", "C", "a", "a", "a"),
    ("mp.info.6", "Copias de seguridad", "D", "a", "+R1", "+R1+R2"),
    ("mp.s.1", "Protección del correo electrónico", "cat", "a", "a", "a"),
    ("mp.s.2", "Protección de servicios y aplicaciones web", "cat", "+[R1|R2]", "+[R1|R2]", "+R2+R3"),
    ("mp.s.3", "Protección de la navegación web", "cat", "a", "a", "+R1"),
    ("mp.s.4", "Protección frente a denegación de servicio", "D", "-", "a", "+R1"),
]


def fail(message):
    print("select-ens-measures: " + message, file=sys.stderr)
    sys.exit(1)


def plain(word):
    word = unicodedata.normalize("NFKD", word.strip().lower())
    return "".join(c for c in word if not unicodedata.combining(c))


def assignments(tokens, where):
    levels = {}
    for token in tokens:
        for part in token.replace(";", ",").split(","):
            if not part:
                continue
            if "=" not in part:
                fail(f"{where}: '{part}' is not DIMENSION=LEVEL")
            dim, value = (p.strip() for p in part.split("=", 1))
            dim = dim.upper()
            if dim not in DIMS or len(dim) != 1:
                fail(f"{where}: unknown dimension '{dim}' (use C, I, T, A or D)")
            value = plain(value)
            if value in NOT_AFFECTED:
                continue
            if value not in LEVEL:
                fail(f"{where}: unknown level '{value}' for {dim} (use BAJO, MEDIO or ALTO)")
            levels[dim] = LEVEL[value]
    return levels


def read(path):
    items = []
    try:
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as error:
        fail(f"cannot read {path}: {error.strerror}")
    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        where = f"{path}:{number}"
        if ":" in line.split("=")[0]:
            head, _, tail = line.partition(":")
            tokens = tail.split()
        else:
            words = line.split()
            first = next((i for i, w in enumerate(words) if "=" in w), len(words))
            head, tokens = " ".join(words[:first]), words[first:]
        words = head.split()
        kind = KINDS.get(plain(words[0])) if words else None
        name = " ".join(words[1:] if kind else words) or f"line {number}"
        items.append((kind or "item", name, assignments(tokens, where)))
    return items


def asked(cell):
    if cell == "-":
        return None
    return "" if cell == "a" else cell


def select(levels):
    category = max(levels.values())
    rows = []
    for mid, name, by, *cells in TABLE:
        if by == "cat":
            level, basis = category, "category " + CATEGORY[category]
        else:
            named = [levels[d] for d in by if d in levels]
            if not named:
                rows.append((mid, name, " ".join(by) + " not affected", None, None))
                continue
            level = max(named)
            basis = " ".join(by) + " " + LEVEL_NAME[level]
        rows.append((mid, name, basis, level, asked(cells[level - 1])))
    return category, rows


def family(mid):
    return mid.rsplit(".", 1)[0]


def main(argv):
    names = "--names" in argv
    as_csv = "--csv" in argv
    if names and as_csv:
        fail("choose --names or --csv, not both")
    items, paths, given = [], [], None
    args = [a for a in argv if a not in ("--names", "--csv")]
    while args:
        arg = args.pop(0)
        if arg == "--system":
            if not args:
                fail("--system needs C=LEVEL,I=LEVEL,...")
            given = assignments([args.pop(0)], "--system")
            items.append(("system", "as given", given))
        elif arg.startswith("--"):
            fail(f"unknown option {arg}")
        else:
            paths.append(arg)
    for path in paths:
        items.extend(read(path))
    if not items:
        fail("give a file with the information and services, or --system C=LEVEL,...")
    levels, origin = {}, {}
    for kind, name, its in items:
        for dim, level in its.items():
            if level > levels.get(dim, 0):
                levels[dim], origin[dim] = level, [name]
            elif level == levels[dim] and name not in origin[dim]:
                origin[dim].append(name)
    if not levels:
        fail("no dimension has a level, so the system has no category: value its information and services first (annex I)")
    category, rows = select(levels)

    if as_csv:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["measure", "name", "decided_by", "requirement"])
        for mid, name, basis, level, need in rows:
            out.writerow([mid, name, basis, "not required" if need is None else ("applies " + need).strip()])
        return 0

    present = [d for d in DIMS if d in levels]
    print("Levels: " + ", ".join(f"{d} {LEVEL_NAME[levels[d]]} ({', '.join(origin[d][:2])}{'...' if len(origin[d]) > 2 else ''})" for d in present)
          + (f"; not affected: {' '.join(d for d in DIMS if d not in levels)}" if len(present) < 5 else "") + ".")
    top = [d for d in present if levels[d] == category]
    joined = top[0] if len(top) == 1 else ", ".join(top[:-1]) + " and " + top[-1]
    print(f"Category {CATEGORY[category]}: {joined} reach{'es' if len(top) == 1 else ''} {LEVEL_NAME[category]}"
          + ("" if category == 3 else f" and nothing reaches {LEVEL_NAME[category + 1]}") + ".")
    required = [r for r in rows if r[4] is not None]
    print(f"Annex II asks for {len(required)} of its {len(TABLE)} measures. A level in brackets is that of the dimensions"
          " the measure depends on, which decides it instead of the category.")
    if names:
        for mid, name, basis, level, need in rows:
            if need is not None:
                print(f"  {mid} {name}: applies{' ' + need if need else ''} ({basis})")
        skipped = [f"{mid} ({basis})" for mid, name, basis, level, need in rows if need is None]
    else:
        line, current = [], None
        for mid, name, basis, level, need in rows:
            if need is None:
                continue
            if family(mid) != current:
                if line:
                    print("  " + " ".join(line))
                current, line = family(mid), [family(mid)]
            mark = "" if basis.startswith("category") else "(" + LEVEL_NAME[level] + ")"
            line.append(mid.rsplit(".", 1)[1] + need + mark)
        print("  " + " ".join(line))
        skipped = [mid for mid, name, basis, level, need in rows if need is None]
    if skipped:
        print("Not required: " + " ".join(skipped) + ".")
    conformity = ("a self-assessment and a declaration of conformity" if category == 1
                  else "a certification audit")
    print(f"Next: {conformity} (art. 38); an audit at least every two years and after substantial changes (art. 31);"
          " the category reviewed every year (annex I). The security officer signs this list as the Declaración de"
          " Aplicabilidad and justifies there any compensating measure (art. 28).")
    print("Source: annexes I and II of Real Decreto 311/2022 as in force on 31 December 2026; check a specific compliance profile of the CCN (art. 30).")
    return 0


if __name__ == "__main__":
    if any(a in ("-h", "--help") for a in sys.argv[1:]):
        print(__doc__.strip())
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
