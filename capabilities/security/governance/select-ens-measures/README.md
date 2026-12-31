# Select the measures of Spain's National Security Framework

Works out the category of a system under Spain's National Security Framework (Esquema Nacional de Seguridad, ENS) from the level of each information and service in each dimension, and lists the measures of annex II it must apply with their reinforcements, without a model. Use it to draft the Declaración de Aplicabilidad, to check one, or to see what changes if a level changes (ENS, RD 311/2022, categoría BÁSICA, MEDIA o ALTA, medidas de seguridad).

```bash
python3 tool.py FILE... [--system C=LEVEL,I=LEVEL,...] [--names | --csv]
```

Each line of the file names one information or one service and its level in each dimension it affects; a dimension left out is not affected. The [sample](sample/) is an invented town hall:

```text
# Case management of a town hall: each information and service, and its level in the dimensions it affects
information case-files: C=MEDIO I=MEDIO T=BAJO A=MEDIO
information register-of-residents: C=MEDIO I=MEDIO
service online-office: I=BAJO T=BAJO A=MEDIO D=BAJO
service payment-of-fees: I=MEDIO T=MEDIO A=MEDIO D=BAJO
```

`python3 ../tool.py town-hall.txt` prints:

```text
Levels: C MEDIO (case-files, register-of-residents), I MEDIO (case-files, register-of-residents...), T MEDIO (payment-of-fees), A MEDIO (case-files, online-office...), D BAJO (online-office, payment-of-fees).
Category MEDIA: C, I, T and A reach MEDIO and nothing reaches ALTO.
Annex II asks for 65 of its 73 measures. A level in brackets is that of the dimensions the measure depends on, which decides it instead of the category.
  org 1 2 3 4
  op.pl 1+R1 2+R1 3 4(BAJO) 5
  op.acc 1+R1(MEDIO) 2(MEDIO) 3(MEDIO) 4(MEDIO) 5+[R2|R3|R4]+R5(MEDIO) 6+[R1|R2|R3|R4]+R5+R8+R9(MEDIO)
  op.exp 1 2 3+R1 4+R1 5 6+R1+R2 7+R1+R2 8+R1+R2+R3+R4(MEDIO) 9 10+R1
  op.ext 1 2 4
  op.nub 1+R1
  op.mon 1+R1 2+R1+R2 3+R1+R2
  mp.if 1 2 3 4(BAJO) 5(BAJO) 7
  mp.per 1 2+R1 3 4
  mp.eq 1+R1 2(MEDIO) 3 4+R1(MEDIO)
  mp.com 1 2+R1(MEDIO) 3+R1+R2(MEDIO) 4+[R1|R2|R3]
  mp.si 1(MEDIO) 2(MEDIO) 3 4 5+R1(MEDIO)
  mp.sw 1+R1+R2+R3+R4 2+R1
  mp.info 1 2(MEDIO) 3+R1+R2+R3(MEDIO) 5(MEDIO) 6(BAJO)
  mp.s 1 2+[R1|R2] 3
Not required: op.ext.3 op.cont.1 op.cont.2 op.cont.3 op.cont.4 mp.if.6 mp.info.4 mp.s.4.
Next: a certification audit (art. 38); an audit at least every two years and after substantial changes (art. 31); the category reviewed every year (annex I). The security officer signs this list as the Declaración de Aplicabilidad and justifies there any compensating measure (art. 28).
Source: annexes I and II of Real Decreto 311/2022 as in force on 31 December 2026; check a specific compliance profile of the CCN (art. 30).
```

`--names` prints one measure per line with its official name and what decides it: the draft of the Declaración de Aplicabilidad. `--csv` prints the same for a spreadsheet. `--system C=ALTO,I=MEDIO,T=MEDIO,A=MEDIO,D=BAJO` takes the levels of the whole system when they are already known.

## How it decides

- The level of the system in a dimension is the highest among its information and services (annex I, 3). The category is ALTA if a dimension reaches ALTO, MEDIA if one reaches MEDIO and none is higher, BÁSICA otherwise (annex I, 4).
- A measure marked by category in annex II follows the category. A measure marked by dimensions follows their level instead, and the category does not raise it (annex I, 4.2): a MEDIA system with availability at BAJO does not need a continuity plan. When a measure names several dimensions, the tool takes the highest of their levels, since what it asks there also meets what it asks at the lower ones.
- A dimension with no level is not affected, and the measures that depend only on it are not required.

## What it does not do

- It does not value the information and services. That valuation, and its change, belongs to whoever is responsible for each of them (art. 41); the tool only follows it.
- A specific compliance profile approved by the CCN (art. 30) replaces this table for the entities it covers. Look for one first.
- The list is the minimum. The security officer may add measures, replace one with a compensating measure justified in the Declaración de Aplicabilidad, and signs it (art. 28).
- The method around it, from roles to conformity and audits, is `comply-with-the-spanish-security-framework`.

Source: [Real Decreto 311/2022, consolidated text](https://www.boe.es/buscar/act.php?id=BOE-A-2022-7191), annexes I and II, read on 31 December 2026.
