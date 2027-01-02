# Routes of the catalogue (.scm)
# Edited by hand. `id: signals`, in the words of whoever asks: symptoms and errands the purpose does not mention.
# English first; after `;`, Spanish. The rest of `map/*.scm` is generated from here and from the declarations.

# software/design
use-freenet: publish a site on freenet, install a freenet node, a freenet website that cannot be censored, build an app on freenet with contracts and delegates, is freenet anonymous; publicar una web en freenet, instalar un nodo de freenet, una web en freenet que no se pueda censurar, construir una aplicación en freenet con contratos y delegados, es anónimo freenet
design-modules-and-apis: design an api, interface between services, split into modules, coupling, new endpoint, how should these two programs talk to each other, where do I draw the line between modules; diseñar api, interfaz entre servicios, separar en módulos, acoplamiento, contrato entre equipos, endpoint nuevo, cómo deberían hablar estos dos programas, dónde separo las partes

# software/languages
blood-language: blood language, a .blood file, write it in blood, an error of the blood compiler; lenguaje blood, un fichero .blood, escríbelo en blood, un error del compilador de blood
savia-agent-dotnet-developer: program in c#, develop in dotnet; programar en c#, desarrollar en dotnet
dotnet-webapi: asp.net api, dotnet web api, minimal api controller; api en asp.net, web api dotnet, controlador minimal api
savia-agent-java-developer: program in java, spring boot; programar en java, spring boot
savia-agent-python-developer: program in python, fastapi, django; programar en python, fastapi, django
savia-agent-typescript-developer: program in typescript, node, javascript backend; programar en typescript, node, backend javascript
savia-agent-frontend-developer: react, angular, web component; react, angular, componente web
savia-agent-terraform-developer: write terraform, create a terraform module; escribir terraform, crear módulo terraform

# software/review
review-code: review pr, pull request, review my branch, before merging, code review, feedback on this code, look at what my colleague changed, is this change good enough, second pair of eyes on my code, check it before we accept it; revisar pr, pull request, revisar rama, antes de fusionar, merge, qué opinas de este código, code review, mira lo que ha cambiado mi compañero, está bien este cambio, otro par de ojos para mi código, comprueba esto antes de aceptarlo
classify-change-risk: how risky is this change, does this pull request need a human review, risk level of a branch before merging; cómo de arriesgado es este cambio, necesita revisión humana este pull request, nivel de riesgo de una rama antes de fusionar
cloudroom-risky-changes: change the price or the limits our customers have, change the default value of a public api, what do we check before touching billing, can this change hurt customers; cambiar los precios o los límites de los clientes, cambiar el valor por defecto de una api pública, qué comprobamos antes de tocar la facturación, este cambio puede perjudicar a los clientes

# software/debugging
debug-root-cause: bug, broken, compiler errors, it does not compile, the build fails, not working, weird error, fails sometimes, crash, exception, hangs, stopped working, flaky, it closes by itself, it used to work and now it does not, only fails on some computers, it gives an error and I do not know why, the numbers come out wrong, find out why this fails; bug, falla, errores de compilación, no compila, no funciona, error raro, a veces peta, se cuelga, excepción, regresión, crash, dejó de funcionar, se cierra solo, antes iba y ahora no, solo falla en algunos ordenadores, da error y no sé por qué, los números salen mal, averigua por qué falla esto
hermes-python-debugpy: breakpoint in python, run a python program step by step, see what a variable holds halfway through, attach to a python process already running; punto de parada en python, ejecutar un programa de python paso a paso, ver cuánto vale una variable a mitad de la ejecución, conectarse a un proceso de python en marcha
hermes-node-inspect-debugger: breakpoint in node, debug server javascript step by step, node hangs, memory of a node process; punto de parada en node, depurar javascript paso a paso, node se queda colgado, memoria de un proceso de node
hermes-rest-graphql-debug: the api returns 401, the api gives a 500 error, it works in postman and not in my code, the webhook does not arrive, graphql says 200 and there is an error; la api me devuelve 401, la api da error 500, en postman funciona y en mi código no, no me llega el webhook, graphql dice 200 y hay un error

# software/maintenance
recover-a-legacy-project: recover an old program whose source code was lost, an old vb6 or delphi application nobody can build any more, the vendor of our software closed and we must keep it running, understand an old system nobody maintains before replacing it, decompile our own old .net program; recuperar un programa antiguo cuyo código fuente se perdió, una aplicación vieja en vb6 o delphi que ya nadie sabe compilar, el proveedor de nuestro programa cerró y hay que mantenerlo, entender un sistema antiguo que nadie mantiene antes de sustituirlo, decompilar nuestro propio programa .net antiguo
simplify-code: messy code, hard to read, refactor, duplicated code, clean up code, too complicated, the same code is repeated in many places, a huge file nobody wants to touch, make this easier to understand, tidy this up without changing what it does; código complicado, enrevesado, difícil de leer, refactorizar, duplicado, limpiar código, el mismo código repetido en muchos sitios, un archivo enorme que nadie quiere tocar, haz esto más fácil de entender, ordena esto sin cambiar lo que hace
migrate-and-retire: retire an endpoint, deprecate, remove old version, migrate version, upgrade framework, stop supporting the old version without breaking customers, move to the new library, switch off an old feature; retirar endpoint, deprecar, quitar versión antigua, migrar versión, actualizar framework, pasar de una versión a otra, dejar de mantener la versión antigua sin romper a nadie, pasar a la nueva librería, apagar una función vieja
keep-a-dnn-site: dnn, dotnetnuke, upgrade an old dotnetnuke website, move to dnn 10, dnn module, telerik in dnn, dnn web api action; dnn, dotnetnuke, actualizar un dotnetnuke viejo, pasar a dnn 10, módulo de dnn, quitar telerik, web hecha en dnn
llm-apps-project-graveyard: abandoned side projects, which old project should i finish, why do i never finish my projects; proyectos abandonados, proyectos que dejé a medias, qué proyecto viejo retomo, por qué no acabo nunca mis proyectos
connect-or-retire: dead code, unused code, nobody uses it, half finished features, is this still being used by anyone, can I delete this file; código muerto, nadie lo usa, sin usar, funciones a medias, qué sobra, esto lo usa alguien todavía, puedo borrar este archivo

# software/comprehension
rea-reverse-engineer-anything: decompile a program with rea, look inside a binary to explain how a feature works, compare two versions of an executable, analyse the asar of an electron app; decompilar un programa con rea, mirar dentro de un binario para explicar cómo funciona una función, comparar dos versiones de un ejecutable, analizar el asar de una aplicación electron
map-code: code map, understand the repository, summarise the architecture of this codebase, analyse this codebase, what breaks if I change, who calls this function, dependencies between files, avoid re-reading code, codegraph, graphify, acm, hcm, I just joined and need to find my way around the code, where is this handled, what depends on this, give me a tour of the project, how does this part work; mapa del código, entender el repositorio, resume la arquitectura de este código, qué se rompe si cambio, quién llama a esta función, dependencias entre archivos, no releer el código, por dónde empiezo en este proyecto, codegraph, graphify, acm, hcm, acabo de llegar y necesito orientarme en el código, dónde se hace esto, qué depende de esto, enséñame cómo está montado el proyecto, cómo funciona esta parte
repo-overview: how many lines of code, what languages does this repository use, how big is this project, largest files; cuántas líneas de código, qué lenguajes usa este repositorio, cómo de grande es este proyecto, ficheros más grandes
code-outline: list the functions of this file, classes and methods with line numbers, where is this function defined, structure of a large source file; lista las funciones de este fichero, clases y métodos con su línea, dónde se define esta función, estructura de un fichero de código grande

# software/databases
copilot-postgresql-optimization: slow postgres query, postgres index, explain analyze; consulta lenta postgres, índice postgres, explain analyze

# software/tools
bridge-anything: connect our software to a practice management system that has no api, an mcp server for our old on-premise erp, read patients and appointments from the practice's desktop software, a bridge to legacy software with no api through its database; conectar nuestro software a un programa de gestión de la consulta sin api, un servidor mcp para nuestro erp antiguo instalado en la oficina, leer pacientes y citas del programa de escritorio de la consulta, un puente a un programa antiguo sin api a través de su base de datos
# software/mobile
nsh-build-apps: native shell, nsh app, one app for ios, android and the desktop in rust or tsx; native shell, app con nsh, una sola app para ios, android y escritorio en rust o tsx

# testing/design
test-first: tdd, write tests, tests before code, cover with tests, unit test, add tests for this, missing tests, make sure this keeps working when I change it; tdd, escribir tests, pruebas antes del código, cubrir con tests, test unitario, añade pruebas para esto, faltan pruebas, que esto siga funcionando cuando lo cambie

# testing/performance
measure-performance: slow, takes too long, optimise, latency, high memory use, high cpu, speed up, people complain that they have to wait, screens take ages to open, it was fast and now it is slow; va lento, tarda mucho, lentísima, optimizar, latencia, consume mucha memoria, cpu alta, mejorar el rendimiento, la gente se queja de la espera, las pantallas tardan en abrirse, antes iba rápido y ahora va lento

# testing/regression
triage-and-prevent-regressions: it broke again, regression, which commit broke it, regression suite, bug triage, flaky suite, the same bug came back, sometimes passes and sometimes fails without changes, too many bug reports to sort, did the last release break anything; ha vuelto a fallar, regresión, qué commit lo rompió, plan de regresión, clasificar bugs, ha vuelto el mismo error, unas veces pasa y otras falla sin cambiar nada, demasiados avisos de errores que ordenar, rompió algo la última versión

# testing/exploratory
find-failures-by-diversity: odd cases, edge cases, try combinations, what if the user types something absurd, try strange inputs, break it on purpose; casos raros, pruebas exploratorias, edge cases, probar combinaciones, y si el usuario escribe algo absurdo, probar entradas raras, intenta romperlo
exploratory-explore-software: exploratory testing, test charter, explore the app; pruebas exploratorias, carta de exploración

# testing/accessibility
savia-command-a11y-audit: screen reader users cannot use it, colour contrast, blind users, keyboard only, accessibility audit; quien usa lector de pantalla no puede usarla, contraste de colores, personas ciegas, solo con teclado, auditoría de accesibilidad

# testing/verification
audit-tests-with-mutants: tests do not catch bugs, test quality, misleading coverage, mutation testing, tests are green but bugs still get through, are my tests any good; los tests no detectan errores, calidad de las pruebas, cobertura engañosa, mutation testing, las pruebas salen en verde pero se cuelan errores, sirven de algo mis pruebas
finish-with-evidence: is it done, check it works, prove it works, validate before delivery, how do I know it is really finished, prove that what you delivered works, did you actually check it; está terminado, comprobar que funciona, dar por hecho, demuestra que va, validar antes de entregar, cómo sé que está terminado de verdad, demuéstrame que lo entregado funciona, lo has comprobado de verdad

# delivery/discovery
test-a-prototype-with-people: try the prototype with real users, test the mock-up of the appliance, people try the first model, usability session; probar el prototipo con gente, que prueben el primer modelo, prueba de usabilidad
clarify-before-building: not sure what I want, help me think the idea through, ask me questions, unclear requirements, my partners and I imagine different things, grill me on the requirements, help me make this idea concrete; no tengo claro, no sé qué quiero, ayúdame a pensar la idea, hazme preguntas, requisitos confusos, mis socios y yo imaginamos cosas distintas, pregúntame hasta que quede claro, ayúdame a concretar esta idea
discover-product: talk to users, validate an idea, what customers need, user research, product opportunity, would anybody pay for this, what do my customers complain about, themes in survey answers; hablar con usuarios, validar una idea, qué necesita el cliente, investigación de usuarios, oportunidad de producto, pagaría alguien por esto, de qué se quejan mis clientes, temas en las respuestas de una encuesta
savia-skill-product-discovery: jobs to be done, prd; jobs to be done, prd

# delivery/specification
specify-and-plan: plan for a feature, specification, write a spec, plan development, split into steps, acceptance criteria, agree on exactly what must be delivered, turn this into a list of steps, write down the requirements for the supplier, split this epic into stories, the scope changed halfway through; plan para una funcionalidad, especificación, spec, planificar el desarrollo, dividir en pasos, criterios de aceptación, acordar qué hay que entregar exactamente, convierte esto en una lista de pasos, escribe los requisitos para el proveedor, divide esta épica en historias, ha cambiado el alcance a mitad
review-specifications: review a spec, spec has gaps, ambiguous requirements, is this spec ready, refinement, two people read this document and understand different things, does this requirement leave anything out; revisar especificación, la spec tiene huecos, requisitos ambiguos, está lista la spec, refinamiento, dos personas leen este documento y entienden cosas distintas, falta algo en este requisito
choose-specification-standard: which spec method, sdd, spec kit or openspec, bmad, specification standard; qué método de specs, sdd, spec kit o openspec, bmad, estándar de especificación
run-software-lifecycle: sdlc, life cycle, team development process, project phases, tdlc; sdlc, ciclo de vida, proceso de desarrollo del equipo, fases del proyecto, tdlc

# delivery/planning
project-controls-schedule-recovery-planner: recover the delay, speed up the works, acceleration with the subcontractor, we are six weeks behind on site; recuperar el retraso de la obra, acelerar los trabajos, acuerdo de aceleración con la subcontrata
savia-command-backlog-prioritize: too much to do and no idea where to start, which task goes first, order the pending work by value; demasiado que hacer y no sé por dónde empezar, qué tarea va primero, ordenar lo pendiente por valor
savia-command-sprint-status: how is the sprint going, sprint status, burndown; cómo va el sprint, estado del sprint, burndown
savia-command-sprint-plan: plan the sprint, sprint planning; planificar el sprint, sprint planning
savia-command-sprint-review: sprint demo, sprint review; demo del sprint, sprint review
savia-command-sprint-retro: retrospective, team retro, what went well and what did not, team look back; retrospectiva, retro del equipo, qué ha ido bien y qué no, repaso del equipo
savia-skill-pbi-decomposition: break down a story, split pbi into tasks, estimate tasks, split this big job so several people can start; descomponer historia, dividir pbi en tareas, estimar tareas, divide este trabajo grande para que varias personas empiecen
savia-skill-azure-devops-queries: query azure devops, wiql, work items; consultar azure devops, wiql, work items
count-working-days: working days between two dates, what date is ten business days from now; días laborables entre dos fechas, qué día es dentro de diez días laborables

# delivery/tracking
savia-skill-time-tracking-report: hours by person and project, timesheet report, hours sheet for the client; parte de horas, horas por persona y proyecto, hoja de horas para el cliente
savia-command-kpi-dashboard: a screen with the important numbers, dashboard of indicators; una pantalla con los números importantes, cuadro de mando
savia-skill-weekly-report: weekly report, week summary; informe semanal, resumen de la semana
savia-skill-executive-reporting: report for management, executive report, the director wants to know how we are doing, summary for the board; informe para dirección, informe ejecutivo, la dirección quiere saber cómo vamos, resumen para el consejo
measure-an-engineering-team: is my development team slow, which metrics should a CTO look at, the board wants to know whether engineering is productive, does AI make our developers faster, how do we know whether we deliver well, metrics without spying on people; mi equipo de desarrollo es lento, qué métricas mira un cto, el consejo quiere saber si ingeniería es productiva, la IA acelera a nuestros desarrolladores, cómo sabemos si entregamos bien, métricas sin espiar a nadie
compute-delivery-metrics: deployment frequency from a csv, compute lead time and failure rate from this list of deployments; frecuencia de despliegue desde un csv, calcula el plazo y la tasa de fallos de esta lista de despliegues
hermes-meeting-action-items: get the tasks out of this meeting, minutes with who does what, what did we agree in the meeting, turn the transcript into decisions and owners; saca las tareas de esta reunión, acta con quién hace qué, qué acordamos en la reunión, pasa la transcripción a decisiones y responsables
hermes-document-to-action-items: deadlines and tasks in this document, what do I have to do according to this letter, turn this report into tasks; qué plazos y tareas hay en este documento, qué tengo que hacer según esta carta, pasa este informe a tareas

# delivery/portfolio
savia-skill-capacity-planning: team capacity, available hours, team holidays, how many people do we need to finish on time, will we make the date; capacidad del equipo, horas disponibles, vacaciones del equipo, cuánta gente hace falta para acabar a tiempo, llegamos a la fecha
savia-command-risk-log: risk register, project risks, what could go wrong with this project, how bad are our risks; registro de riesgos, riesgos del proyecto, qué puede salir mal en este proyecto, cómo de graves son nuestros riesgos

# delivery/decisions
ask-for-a-decision: I need my boss to decide, ask for approval, present options to management, the boss has to approve this, get a yes or a no from the committee; necesito que decida el jefe, pedir aprobación, plantear opciones a dirección, el jefe tiene que aprobar esto, conseguir un sí o un no del comité
savia-command-adr-create: record an architecture decision, adr, leave in writing why we chose this technology; registrar decisión de arquitectura, adr, dejar por escrito por qué elegimos esta tecnología
decide-with-reviewable-evidence: hard decision, document why we decided, compare alternatives, nobody dares to choose between two options, pros and cons of each supplier; decisión difícil, documentar por qué decidimos, comparar alternativas, nadie se atreve a elegir entre dos opciones, ventajas e inconvenientes de cada proveedor

# agents/harness
prepare-a-repository-for-agents: is this repository ready for coding agents, agent readiness, unattended pull requests; repositorio preparado para agentes, pull requests sin vigilancia
evolve-harness: adapt the harness to a new goal, self-improving agent, evolve the harness, the goal has changed, reconfigure the agent, make the assistant improve itself, too many skills active; adaptar el harness a un objetivo nuevo, agente que se mejora solo, evolucionar el harness, ha cambiado el objetivo, reconfigurar el agente, que el asistente mejore solo, demasiadas skills activas
design-agent-harness: build a harness, agent loop, agent architecture; construir un harness, bucle de agente, arquitectura de un agente
keep-agent-runs-going: my agent died halfway and started all over again, resume an agent after a crash without repeating actions, avoid paying or sending twice when the agent is interrupted, go on with the same conversation from another device; mi agente se cayó a medias y empezó de cero, retomar un agente tras un corte sin repetir acciones, que no pague ni envíe dos veces si se interrumpe, seguir la misma conversación desde otro dispositivo
mini-harness: agent with ollama, light harness, local model as an agent, spend fewer tokens, provider agnostic agent; agente con ollama, harness ligero, modelo local como agente, gastar menos tokens, agente sin depender de proveedor
savia2: basic harness for claude code, install a harness, download a harness, my cli has no harness, ready-made harness for codex, bare cli, remember between sessions in the terminal; harness básico, instalar un harness, bajar un harness, mi cli no tiene harness, harness listo para codex, cli sin harness, que recuerde entre sesiones en la terminal

# agents/skills
write-capabilities: create a skill, write a capability, turn a process into a skill, make a skill from what we just did, let the assistant repeat this procedure by itself; crear una skill, escribir una capability, convertir un proceso en skill, haz una skill con lo que acabamos de hacer, que el asistente repita este procedimiento solo
learn-a-missing-capability: learn to use a program nobody has a skill for, learn unknown software by itself, there is no skill for this so work one out; aprende a manejar este programa nuevo, no hay ninguna skill para esto, averigua tú cómo se usa
check-what-was-learned: which claims of this draft skill are proven, is this draft skill ready to propose; qué está probado de este borrador de skill
turn-a-consultation-into-a-capability: the subscription runs out and the same problem will come back, do it locally next time, keep what the big model solved, stop paying twice for the same answer, depend less on the provider; se acaba la suscripción y el problema volverá, que lo resuelva en local la próxima vez, quedarme con lo que resolvió el modelo grande, no pagar dos veces por lo mismo, depender menos del proveedor
adopt-external-skill: install a skill from the internet, can I trust this skill, third party skill, is it safe to use this skill someone published, check a server before installing it; instalar una skill de internet, me fío de esta skill, skill de terceros, es seguro usar esta skill que alguien publicó, revisa un servidor antes de instalarlo
isolate-third-party-tool: try a plugin safely, install someone else's agent, sandbox for a tool; probar un plugin sin riesgo, instalar un agente ajeno, sandbox para una herramienta
route-capabilities: which skill to use, what should I load, choose the right skill, route skills, skill index; qué skill uso, qué debo cargar, elegir la habilidad adecuada, enrutar skills, índice de capacidades

# agents/context
manage-context: window fills up, context is full, forgets what I said, compact, uses too many tokens, after a while the assistant gets confused, it loses the thread; se llena la ventana, contexto lleno, olvida lo que le dije, compactar, gasta muchos tokens, al cabo de un rato el asistente se lía, pierde el hilo
hand-off-and-resume: continue tomorrow, continue in another session, handoff, resume work, where did we leave off, I will continue tomorrow and do not want to explain everything again, pass this on to a colleague; seguir mañana, continuar en otra sesión, traspaso, retomar el trabajo, dónde lo dejamos, mañana sigo y no quiero explicarlo todo otra vez, pásale esto a un compañero
savia-command-context-load: load the context of the last session at the start, load context; cargar contexto al empezar, cargar el contexto de la última sesión
prune-instructions: huge claude.md, too many rules, very long prompt, ignores instructions, my instructions are so long that it skips some; claude.md enorme, demasiadas reglas, prompt muy largo, ignora las instrucciones, mis instrucciones son tan largas que se salta algunas
detect-missing-criterion: everyone does it differently, reviewers disagree, a rule is missing; cada uno lo hace distinto, revisores no coinciden, falta una norma

# agents/memory
learn-from-work: repeats the same mistake, lessons learned, do not let it happen again, continuous learning, it makes the same mistake again and again; repite el mismo error, lecciones aprendidas, que no vuelva a pasar, conservar lo aprendido, comete el mismo fallo una y otra vez
build-agent-memory: memory for my agent, engram, persistent memory architecture, memory recall, memory store, it forgets what we talked about yesterday, remember what we decided; memoria para mi agente, arquitectura de memoria, recuperación de memoria, montar una memoria, se le olvida lo que hablamos ayer, recuerda lo que decidimos
memory-with-approval: remember between sessions, do not forget this, save a memory; recordar entre sesiones, memoria persistente, engram, que no se olvide, guardar un recuerdo
savia-command-memory-save: save a decision in savia memory; guardar decisión en memoria de savia

# agents/orchestration
orchestrate-agents: split work between agents, subagents, parallelise, several agents at once, have several helpers working on this together, share the job between assistants; repartir trabajo entre agentes, subagentes, paralelizar, varios agentes a la vez, que varios ayudantes trabajen en esto a la vez, repartir la tarea entre asistentes
work-in-loop: work on its own, all night, iterate until it passes, ralph, autonomous loop, unattended, leave it working while I sleep, keep going until it is done, do not stop until it passes, keep an eye on it and speak only if it changes; que trabaje solo, toda la noche, iterar hasta que pase, ralph, bucle autónomo, sin supervisión, déjalo trabajando mientras duermo, sigue hasta que esté hecho, no pares hasta que funcione, vigílalo y avisa solo si cambia
delegate-to-another-harness: second opinion, use codex from claude, split between providers, ask another model, have another ai check this, send this to copilot, i ran out of quota use my other subscription, meta-orchestrate several harnesses; segunda opinión, usar codex desde claude, repartir entre proveedores, preguntar a otro modelo, que otra ia lo revise, mándaselo a copilot, me he quedado sin cuota usa mi otra suscripción, metaorquestar varios arneses
hermes-agent-merge-conflict-arbiter: merge conflict between two branches, two agents changed the same thing, which of the two changes stays; conflicto al fusionar dos ramas, dos agentes han tocado lo mismo, con cuál de los dos cambios me quedo

# agents/governance
execution-contract: which permissions for the agent, limit what it can do, authorise autonomous work, how far can I let it act on its own; qué permisos doy al agente, limitar lo que puede hacer, autorizar trabajo autónomo, hasta dónde le dejo actuar solo
gate-outside-the-model: stop the agent from deleting, guardrails, security hooks, block dangerous actions, make sure it can never delete anything, forbid some commands; impedir que el agente borre, guardarraíles, hooks de seguridad, bloquear acciones peligrosas, que no pueda borrar nada nunca, prohibir algunos comandos
build-execution-kernel: agent kernel, agent operating system, control plane for agents, agent governance; kernel agéntico, sistema operativo de agentes, plano de control de agentes, gobernanza de agentes, núcleo de ejecución

# agents/evaluation
evaluate-agents: measure whether the agent improves, evals, test a prompt, compare two versions of a skill, has my assistant got better or worse, compare two prompts; medir si el agente mejora, evals, probar un prompt, comparar dos versiones de una skill, ha mejorado o empeorado mi asistente, comparar dos prompts
measure-sycophancy: always agrees with me, flattering, yes man, sycophancy, it says my idea is great whatever I say; me da siempre la razón, adulador, pelota, sycophancy, dice que mi idea es genial diga lo que diga
calibrate-and-defer: how much should I trust it, is it sure, when not to decide yet; cuánto fiarme, está seguro, cuándo no decidir todavía

# agents/observability
trace-agents: agent telemetry, trace an agent, opentelemetry genai, which tool did it call, cost per run, agent audit trail, what did the bot do and what did it look up, why did the assistant answer that, how much did each answer cost; telemetría de agentes, trazar un agente, trazabilidad del agente, qué herramienta llamó, coste por ejecución, open telemetry, qué hizo el bot y qué consultó, por qué contestó eso el asistente, cuánto costó cada respuesta

# agents/savia
savia-skill-savia-school: classroom, school project; aula, proyecto escolar
savia-context-core: work as savia, savia; trabajar como savia, savia

# ai/training
train-models: fine tuning, fine-tune a model, lora, prepare a dataset, train on my data, distil, make the model write like us, teach it with our examples; fine tuning, ajustar un modelo, lora, preparar dataset, entrenar con mis datos, destilar, que el modelo escriba como nosotros, enséñale con nuestros ejemplos

# ai/inference
serve-models: inference gateway, serve a model, vllm, litellm, self-hosted llm, model proxy, model fallback, have the model at home without sending anything outside, run it on our own machine; gateway de inferencia, servir un modelo, pasarela de modelos, modelo en mi servidor, desplegar un llm, tener el modelo en casa sin enviar nada fuera, ejecutarlo en nuestra propia máquina

# ai/retrieval
build-rag: chat with my documents, ask my pdfs, ai search over documents, embeddings, vector database, a chat that answers with our manuals, let employees ask about company rules; chat con mis documentos, preguntar a mis pdfs, buscador con ia, embeddings, base vectorial, un chat que conteste con nuestros manuales, que la plantilla pregunte por las normas de la empresa
evaluate-knowledge-retrieval: rag gives bad results, returns irrelevant things, does not find the document, improve retrieval, the internal search returns documents that have nothing to do with it; rag da malos resultados, devuelve cosas irrelevantes, no encuentra el documento, mejorar la recuperación, el buscador interno devuelve documentos que no vienen a cuento

# ai/evaluation
compare-and-validate-models: which model is better, compare models, benchmark, choose an llm, validate a model, which artificial intelligence suits this task, cheapest model that is good enough; qué modelo es mejor, comparar modelos, benchmark, elegir llm, validar modelo, qué inteligencia artificial conviene para esta tarea, el modelo más barato que sirva

# ai/applications
microsoft-foundry: azure foundry, agent on azure; azure foundry, agente en azure
deploy-ai-at-a-customer: the pilot worked and nobody uses it, take this proof of concept into production, first week at a client who wants AI, they want an agent for the whole company, how do I hand the system over to their team, roll out an assistant in a department, the demo went well and now what; el piloto funcionó y nadie lo usa, pasar esta prueba de concepto a producción, primera semana en un cliente que quiere IA, quieren un agente para toda la empresa, cómo traspaso el sistema a su equipo, implantar un asistente en un departamento, la demo gustó y ahora qué
copilotkit-copilotkit: put a chat with an agent inside my react app, an assistant that fills in the forms of my application, let the agent draw buttons and cards; meter un chat con un agente en mi aplicación de react, un asistente que rellene los formularios de mi aplicación, que el agente muestre botones y tarjetas
copilotkit-setup-slack-channel: I want my agent to answer in slack, make a slack bot for my agent; quiero que mi agente conteste en slack, hacer un bot de slack para mi agente
copilotkit-channels: I want my agent to answer in teams; quiero que mi agente conteste en teams

# data/analysis
savia-skill-tabular-intelligence: predict from a table, tabular data, classify rows; predecir con una tabla, datos tabulares, clasificar filas
k-dense-exploratory-data-analysis: explore a csv, analyse data, what is in this data, a spreadsheet with thousands of rows and I want to see what is going on, find patterns in my sales; explorar un csv, analizar datos, qué hay en estos datos, una hoja con miles de filas y quiero ver qué pasa, encontrar patrones en mis ventas
k-dense-statistical-analysis: which statistical test, significance, regression, statistics; qué test estadístico, significancia, regresión, estadística
query-table: total by month from a csv, join two csv files, sql over a spreadsheet export, average per group; total por mes de un csv, unir dos csv, sql sobre una exportación, media por grupo
profile-table: what is in this csv, empty cells and duplicates in a dataset, column types; qué hay en este csv, celdas vacías y duplicados, tipos de las columnas
compare-json: differences between two json files, what changed in this configuration; diferencias entre dos json, qué ha cambiado en esta configuración
use-spanish-official-statistics: how many unemployed are there in Spain, unemployment rate of the EPA, inflation in Spain this month, official population of a municipality, data of the INE; cuántos parados hay en España, tasa de paro de la EPA, cuánto ha subido el IPC, población oficial de un municipio, datos del INE, estadística oficial
read-ine-data: read a json downloaded from the INE api, what changed in an INE series; leer el json de la api del INE, qué ha cambiado en una serie del INE

# data/engineering
match-records: who is repeated in this list, find duplicate customers in a csv, join two lists without a common id, same person with a typo in the name; quién está repetido en esta lista, buscar clientes duplicados en un csv, cruzar dos listas sin un identificador común, la misma persona con una errata en el nombre
compare-references: are these two references the same, reconcile codes between two systems, the zeros of the code matter, each supplier writes its references differently, AB-0017 and AB17; son la misma referencia, conciliar códigos entre dos sistemas, los ceros del código cuentan, cada proveedor escribe sus referencias a su manera
merge-duplicate-records: merge duplicate customers, one record per patient, which address do I keep, join the customer files of two companies; unificar clientes duplicados, una sola ficha por paciente, con qué dirección me quedo, juntar los clientes de dos empresas
datahub-cli: query our datahub catalog from the terminal, who owns this table in datahub, lineage of a dataset in datahub, change metadata with the datahub cli; consultar nuestro catálogo de datahub desde la terminal, quién es el dueño de esta tabla en datahub, linaje de un dataset en datahub, cambiar metadatos con la cli de datahub

# operations/kubernetes
operate-kubernetes: pod does not start, crashloopbackoff, upgrade cluster, eks, aks, gke, networkpolicy, the container restarts all the time; pod no arranca, crashloopbackoff, actualizar clúster, eks, aks, gke, networkpolicy, el contenedor se reinicia continuamente

# operations/infrastructure
review-infrastructure-change: terraform plan, terraform wants to delete, infrastructure change, drift, bicep, the script is going to destroy servers, is it right to apply this; terraform plan, terraform va a borrar, cambio de infraestructura, deriva, bicep, el script va a destruir servidores, está bien aplicar esto

# operations/delivery
savia-command-pipeline-run: deploy to production, run the pipeline, put this version live; desplegar en producción, lanzar el pipeline, subir esta versión a producción
savia-command-pipeline-create: every change should go to production by itself, automatic deployment, continuous integration pipeline; que cada cambio llegue solo a producción, despliegue automático, integración continua
experiential-ci-runners-migration: github actions costs us too much, our own runners on aws; github actions nos sale carísimo, runners propios en aws

# operations/observability
observability-driven-development: odd, observe before changing, traces in development, measure whether it helped; odd, observar antes de cambiar, trazas en desarrollo, medir si sirvió
instrument-and-operate: alerts, metrics, monitor, logs, slo, on call, production dashboard, opentelemetry, find out about failures before users do, warn me when the disk is full; alertas, métricas, monitorizar, logs, slo, guardia, dashboard de producción, enterarme de los fallos antes que los usuarios, avísame cuando se llene el disco
group-log-lines: what errors are in this log, most repeated messages in a log file, summarise a huge log; qué errores hay en este log, mensajes más repetidos de un registro, resumir un log enorme

# operations/reliability
recover-service: backups, restore backup, disaster, database deleted, continuity plan, I deleted something important, is there a copy, the server died; copias de seguridad, restaurar backup, desastre, se borró la base de datos, plan de continuidad, he borrado algo importante, hay alguna copia, se ha muerto el servidor

# operations/incidents
respond-and-learn-from-incidents: production is down, outage, incident, postmortem, root cause of the outage, incident timeline, the site is down and customers are calling, nobody can log in, write a report on yesterday's outage; se ha caído producción, caída del servicio, gestionar una incidencia, postmortem, informe del incidente, la web está caída y llaman los clientes, nadie puede entrar, informe de la caída de ayer

# operations/networking
diagnose-network: does not connect, dns, expired certificate, vpn, connection timeout, name does not resolve, ipv6, it works from the office but not from home, I cannot reach the page; no conecta, dns, certificado caducado, vpn, timeout de conexión, no resuelve el nombre, ipv6, funciona desde la oficina pero no desde casa, no llego a la página

# operations/automation
n8n-workflow-patterns: n8n flow, n8n automation; flujo en n8n, automatización n8n
hermes-watchers: tell me when they publish something new, watch the new issues of this repository, alert me to what is new in an api; avísame cuando publiquen algo nuevo, vigila las incidencias nuevas de este repositorio, avísame de lo nuevo de una api

# cloud/google
google-cloud-run-basics: deploy to cloud run, container on google cloud; desplegar en cloud run, contenedor en google cloud

# security/forensics
examine-a-document-for-tampering: is this invoice fake, the PDF has been edited, they changed the bank account on the invoice, false payslip, photoshopped certificate; documento falsificado, han modificado el pdf, nómina falsa, certificado retocado

# security/application
review-security: is it secure, vulnerability, sql injection, xss, security review of the api, security audit, how could somebody get into my website, can one user see the data of another, one customer can see the data of another; es seguro, vulnerabilidad, inyección sql, xss, revisar seguridad de la api, auditoría de seguridad, por dónde podrían colarse en mi web, puede un usuario ver los datos de otro, un cliente puede ver los datos de otro
defense-threat-modeling: threat model, stride, how would they attack us; modelar amenazas, stride, cómo nos atacarían
cybersecurity-analyzing-email-headers-for-phishing-investigation: suspicious email, phishing, email headers, is it a scam, a strange message asks me to change an account number, is this message from my bank real; correo sospechoso, phishing, cabeceras del correo, es una estafa, un mensaje raro me pide cambiar un número de cuenta, es de verdad este mensaje de mi banco
sentry-skill-scanner: scan a skill, malicious skill; escanear una skill, skill maliciosa
scan-secrets: did I leave a password in the code, find leaked api keys, check for credentials before publishing; me he dejado una contraseña en el código, buscar claves filtradas, mirar si hay credenciales antes de publicar

# security/identity
hodios-recover-hacked-account: they have taken over my account; me han robado la cuenta, me han hackeado
hodios-protect-relative-from-scams: my father was nearly swindled by phone; casi estafan a mi padre por teléfono
control-cloud-identity: who has access, aws permissions, iam, rotate keys, employee leaves with access, oidc, someone left the company and may still get in, who can see this; quién tiene acceso, permisos en aws, iam, rotar claves, se va un empleado con accesos, oidc, alguien dejó la empresa y quizá aún puede entrar, quién puede ver esto
restore-an-account-safely: someone calls saying they forgot their password, an employee lost the phone with the authenticator, reset the second factor of a manager, how do we check that the caller is who they say; llama alguien diciendo que ha olvidado la contraseña, un empleado ha perdido el móvil del autenticador, resetear el segundo factor de un directivo, cómo comprobamos que quien llama es quien dice

# security/detection
defense-incident-triage: we have been hacked, security incident, compromised account, suspicious activity, somebody has got into my account, our files are encrypted and they ask for money, an employee clicked on a bad link; nos han hackeado, incidente de seguridad, cuenta comprometida, actividad sospechosa, alguien ha entrado en mi cuenta, nos han cifrado los archivos y piden dinero, un empleado pinchó en un enlace malo
detect-agent-run-intrusions: is an ai attacker inside our network, an intrusion run by ai agents, somebody is trying every password and endpoint at machine speed, tell a scanner from an ai attacker, plant decoys for attackers, honey accounts; nos está atacando una ia, una intrusión hecha por agentes de ia, alguien prueba todas las contraseñas y rutas a velocidad de máquina, distinguir un escáner de un atacante con ia, poner señuelos para atacantes, cuentas trampa
propose-a-waf-rule-from-logs: write a waf rule from our access logs, bots probing our site for .env and wp-login, stop this attack in cloudflare without blocking customers, aws waf rule against this scraping, credential stuffing against our website, rate limit or waf rule for this traffic; escribir una regla de waf a partir de los registros de acceso, bots sondeando nuestro sitio en busca de .env y wp-login, parar este ataque en cloudflare sin bloquear a los clientes, regla de aws waf contra este raspado, relleno de credenciales contra el login de nuestro sitio, límite de peticiones o regla de waf para este tráfico
replay-a-waf-rule: how many legitimate visitors would this waf rule block, replay a firewall rule against last week's traffic, false positives of a waf rule before applying it; a cuántos visitantes legítimos bloquearía esta regla del waf, reproducir una regla del cortafuegos sobre el tráfico de la semana pasada, falsos positivos de una regla de waf antes de aplicarla
cloudroom-malware-scan: my computer has a virus, windows open by themselves, somebody got into my computer, I installed something strange; mi ordenador tiene un virus, se abren ventanas solas, alguien se ha metido en mi ordenador, he instalado algo raro

# security/supply-chain
defense-dependency-audit: vulnerable dependencies, library with a cve, npm audit; dependencias vulnerables, librería con cve, npm audit
hermes-oss-forensics: has this repository been compromised, a strange commit has appeared, somebody rewrote the history; han comprometido este repositorio, ha aparecido un commit raro, alguien ha reescrito el historial

# security/cryptography
defense-secrets-audit: key pushed to the repo, leaked secret, token in git, I published a password by mistake, the key is written in the code; clave subida al repo, secreto filtrado, token en git, he publicado una contraseña por error, la clave está escrita en el código

# security/governance
comply-with-the-spanish-security-framework: comply with the ENS, Spain's national security framework, a public body asks us for the ENS certification, bring our system into line with the ENS; adecuación al ENS, cumplir el Esquema Nacional de Seguridad, certificación de conformidad con el ENS, nos piden el ENS para un contrato público
select-ens-measures: which ENS measures apply to our system, ENS category of a system, declaration of applicability; qué medidas del ENS aplican, categoría BÁSICA MEDIA o ALTA del sistema, declaración de aplicabilidad, medidas y refuerzos del anexo II

# knowledge/research
research-with-sources: research a topic, find reliable information, report with sources, state of the art, I was told something and want to check it, what is known about this; investigar un tema, buscar información fiable, informe con fuentes, estado del arte, me han contado algo y quiero comprobarlo, qué se sabe de esto
source-independence: several sources say the same, is this news true, confirm a claim, two reports give different figures, everybody copies the same number; varias fuentes dicen lo mismo, es verdad esta noticia, confirmar una afirmación, dos informes dan cifras distintas, todos copian el mismo dato
certify-what-is-unknown: not enough data, I do not know, what is still unknown; no hay datos suficientes, no lo sé, qué falta por saber
investigate-with-open-sources: is this video real and where was it filmed, find out what is behind a company with public records, follow what is happening in a conflict from public sources, locate where a photo was taken; es real este vídeo y dónde se grabó, averiguar qué hay detrás de una empresa con registros públicos, seguir lo que pasa en un conflicto con fuentes públicas, localizar dónde se hizo una foto
hermes-rss-feeds: latest posts of this blog, does this site have a feed, latest versions of a repository; últimas entradas de este blog, tiene rss esta web, últimas versiones de un repositorio

# knowledge/bases
serve-knowledge-domes: search my notes and documents by meaning without the cloud, let my agents search my notes, share one memory between several agents, install savia vaults, keep confidential notes away from cloud models; buscar en mis notas y documentos por significado sin la nube, que mis agentes busquen en mis notas, compartir una memoria entre varios agentes, instalar savia vaults, que lo confidencial no llegue a modelos de nube
build-knowledge-dome: organise notes, second brain, knowledge base, digital brain, personal wiki, obsidian, document what we know, I have notes everywhere and never find anything, put all I know in one place; organizar notas, segundo cerebro, base de conocimiento, digital brain, wiki personal, obsidian, documentar lo que sabemos, tengo apuntes por todas partes y nunca encuentro nada, juntar lo que sé en un solo sitio
withdraw-a-source: delete a document from the knowledge base, right to be forgotten, retracted document; borrar un documento de la base, derecho al olvido, documento retractado
obsidian-markdown: obsidian note; nota de obsidian
obsidian-defuddle: clean text of a web page, read an article without ads or menus; el texto limpio de esta página, leer un artículo sin publicidad ni menús
obsidian-wiki-setup: set up in obsidian a wiki kept by an agent, start a second brain in obsidian from scratch; montar en obsidian una wiki que mantenga un agente, empezar un segundo cerebro en obsidian desde cero
obsidian-wiki-ingest: put this article in my vault, add these pdf to my wiki; mete este artículo en mi bóveda, añade estos pdf a mi wiki
obsidian-wiki-query: what do I have written down about this, look it up in my notes, use my own notes against my plan; qué tengo apuntado sobre esto, búscalo en mis notas, usa mis propias notas contra mi plan
obsidian-wiki-capture: save this conversation in my notes, write down what we have found out; guarda esta conversación en mis notas, apunta lo que hemos descubierto
obsidian-wiki-dedup: I have repeated notes, two notes about the same thing, join duplicate notes; tengo notas repetidas, dos notas de lo mismo, junta las notas duplicadas
obsidian-cross-linker: link my notes to each other, loose notes without links; enlaza mis notas entre sí, notas sueltas sin enlaces
obsidian-wiki-lint: broken links in my vault, check what state my notes are in, notes that contradict each other; enlaces rotos en mi bóveda, revisa en qué estado están mis notas, notas que se contradicen
obsidian-wiki-digest: what have I learned this week, summary of this month's notes; qué he aprendido esta semana, resumen de las notas de este mes
obsidian-wiki-synthesize: ideas that keep coming up together in my notes and nobody has joined; ideas que aparecen juntas en mis notas y nadie ha unido
obsidian-wiki-playbook-review: bring our procedures up to date with what happened this week, what should we stop doing; pon al día nuestros procedimientos con lo que ha pasado esta semana, qué deberíamos dejar de hacer
obsidian-wiki-context-pack: give another agent only the part of my notes that it needs; pásale a otro agente solo lo que necesita de mis notas
obsidian-wiki-history-ingest: put into my wiki what I talked about with other agents, import my chats with claude or codex; mete en mi wiki lo que hablé con otros agentes, importa mis conversaciones con claude o codex
obsidian-session-search: in which session did I fix that, find the chat where we talked about this; en qué sesión arreglé aquello, encuentra la conversación donde hablamos de esto
obsidian-vault-skill-factory: turn this recording into a skill, make a skill out of my notes; convierte esta grabación en una skill, haz una skill con mis notas
obsidian-graph-colorize: colours in the obsidian graph; colores en el grafo de obsidian
obsidian-layout-adjustment: change how obsidian looks; cambiar el aspecto de obsidian

# knowledge/ontology
design-ontology: shared vocabulary, taxonomy, model concepts, knowledge graph, domain glossary, every department uses a different word for the same thing; vocabulario común, taxonomía, modelar conceptos, grafo de conocimiento, glosario del dominio, cada departamento usa una palabra distinta para lo mismo
check-ontology: my ontology does not load, what is wrong with this turtle file, validate owl, check a skos thesaurus, my shacl shapes approve everything; la ontología no carga, qué está mal en este turtle, validar owl, revisar un tesauro skos, mis formas shacl lo aprueban todo
read-ontology: what does this ontology say, classes and properties of an owl file, compare two versions of an ontology, what changed in the vocabulary; qué dice esta ontología, clases y propiedades de un owl, comparar dos versiones de una ontología, qué ha cambiado en el vocabulario
draw-ontology: draw the ontology, class diagram of an owl file, show the model to someone who does not read turtle, let the expert correct the model; dibujar la ontología, diagrama de clases de un owl, enseñar el modelo a quien no lee turtle, que la experta corrija el modelo
convert-rdf-xml-to-turtle: rdf xml to turtle, owl file from protégé to ttl, the git diff of an owl file is unreadable; pasar rdf xml a turtle, el owl de protégé a ttl, el diff de un owl no se entiende

# knowledge/heritage
publish-digital-heritage: digitise an archive, manuscripts, museum, historical collection, old photographs of the village to show online; digitalizar archivo, manuscritos, museo, colección histórica, fotos antiguas del pueblo para enseñarlas en internet
document-a-language: record the last speakers of a language, make a dictionary with the elders of the village, transcribe and translate field recordings, my grandparents' language is being lost; grabar a los últimos hablantes de una lengua, hacer un diccionario con los mayores del pueblo, transcribir y traducir grabaciones de campo, se está perdiendo la lengua de mis abuelos

# content/writing
write-with-voice: sounds like ai, in my style, rewrite text, blog post, article, improve writing, letter, this message sounds cold, less stiff, it looks written by a machine, rewrite it as I would say it; suena a ia, con mi estilo, reescribir texto, post, artículo, mejorar redacción, carta, este mensaje suena frío, menos acartonado, se nota que lo escribió una máquina, reescríbelo como lo diría yo
prepare-book-metadata: which categories do I choose for my book on Amazon, nobody finds my book, keywords for my novel, do I need an isbn for the ebook, data sheet of a book for bookshops; qué categorías elijo para mi libro en amazon, nadie encuentra mi libro, palabras clave para mi novela, necesito isbn para el ebook, ficha de un libro para las librerías

# content/presentations
analytic-pyramid-principle: explain the analysis to the board, present findings to people who are not technical, conclusion first, tell management what the data say; explicar los resultados a dirección, presentar el análisis a quien no es técnico, la conclusión primero
make-presentations: slides, powerpoint, pptx, deck, present to the board, talk, ten minutes to convince the committee, slides for my thesis defence; diapositivas, powerpoint, pptx, slides, exponer ante la junta, ponencia, diez minutos para convencer al comité, transparencias para defender mi tesis

# content/diagrams
draw-diagrams: diagram, draw the architecture, flowchart, sequence, mermaid, system sketch, explain it with boxes and arrows, a picture of the steps, who talks to whom; diagrama, dibujar arquitectura, flujo, secuencia, mermaid, esquema del sistema, explícalo con cajas y flechas, un dibujo de los pasos, quién habla con quién

# content/images
create-vector-graphics: icon, svg, vector, logo, vector illustration, a simple drawing that does not get blurry when enlarged; icono, svg, vectorial, logotipo, ilustración vectorial, un dibujo sencillo que no se vea borroso al ampliarlo
cli-anything-gimp: retouch a photo, crop image, edit image; retocar foto, recortar imagen, editar imagen
comfyui-core: generate images locally, comfyui, stable diffusion; generar imágenes en local, comfyui, stable diffusion
commission-an-illustration: hire someone to draw the cover, how much does an illustration cost, what rights do I buy with a drawing, the illustrator does not understand what we want; contratar a alguien que dibuje la portada, cuánto cuesta una ilustración, qué derechos compro con un dibujo, el ilustrador no entiende lo que queremos, encargar un mural
hermes-draw-your-font: turn my handwriting into a font, a font with my own letters; convierte mi letra en una tipografía, una fuente con mi propia letra
hermes-pixel-art: a photo as pixel art, make it look like a game boy game; una foto en pixel art, que parezca un juego de game boy

# content/audio
create-podcast: podcast, notebooklm, audio of this document, voice over, audio summary, listen to this report while I drive, turn this text into a conversation; podcast, notebooklm, audio de este documento, locución, resumen en audio, escuchar este informe mientras conduzco, convierte este texto en una conversación
cli-anything-audacity: remove noise, edit audio, cut audio, normalise volume, recording with echo, there is a hum in the recording, the voice is too low; quitar ruido, editar audio, cortar audio, normalizar volumen, grabación con eco, hay un zumbido en la grabación, la voz se oye muy baja
cli-anything-musescore: sheet music, music notation; partitura, notación musical
owoevan-dev-music-production: compose music, melody, soundtrack; componer música, melodía, banda sonora

# content/video
record-the-screen-with-obs: record my screen and sound with OBS, begin and end an OBS recording, mark this moment of the recording; graba mi pantalla y el sonido con OBS, empieza y para la grabación de OBS, marca este momento de la grabación
make-notes-from-a-recording: take notes from a screen recording with local models, video notes without uploading anything, summarise a recorded session offline; saca notas de una grabación con modelos locales, notas de vídeo sin subir nada, resume una sesión grabada sin internet
build-a-recording-timeline: timeline of what was said and shown in a recording, merge the transcript and the text of the frames minute by minute, check the quotes of my notes against the recording; cronología de lo que se dijo y se vio en una grabación, junta la transcripción y el texto de los fotogramas minuto a minuto, comprueba las citas de mis notas contra la grabación
llm-apps-capture-video: record a demo of a visual change for a pull request, show reviewers what changed on the screen, screen recording of a new feature; grabar una demo para la pr, enseñar en vídeo lo que cambia en la pantalla, grabar la pantalla de una función nueva
llm-apps-capture-screenshot: before and after screenshots, compare two versions of a screen in a pull request, highlight what changed in a capture; capturas de antes y después, comparar dos versiones de una pantalla en la pr, señalar en una captura lo que ha cambiado
kajisho5-ffmpeg-skill: cut a video, join videos, convert video, compress video, burn subtitles, extract audio, join clips and add captions, remove the beginning of the video; cortar vídeo, unir vídeos, convertir vídeo, comprimir vídeo, subtítulos en el vídeo, extraer audio, junta clips y pon rótulos, quita el principio del vídeo
cli-anything-obs-studio: obs scenes, set up streaming, record screen with obs; escenas de obs, configurar directo, grabar pantalla con obs
storytold-effectcraft: animate a title in effectcraft, motion graphics with effectcraft, export a composition to lottie; animar un título en effectcraft, gráficos en movimiento con effectcraft, exportar una composición a lottie
break-down-a-script-to-act-it: I have an audition on Friday and two pages, how do I play this scene, my character is angry the whole time, learn a monologue, record a self-tape; tengo un casting el viernes y dos páginas, cómo interpreto esta escena, mi personaje está enfadado todo el rato, aprenderme un monólogo, grabar un self-tape

# design/interface
heydamir-unslop: my app looks made by ai, take the ai look off this screen, purple gradients and glows everywhere, the dashboard looks vibecoded, make my landing page look designed; mi app parece hecha con ia, quítale el aspecto de ia a esta pantalla, degradados morados y brillos por todas partes, el panel parece hecho con ia, que mi landing parezca diseñada
write-a-design-md: design.md, the agents change our colours and fonts, one file with our colours, type and spacing for the ai; design.md, los agentes nos cambian los colores y las fuentes, un fichero con nuestros colores, tipografía y espaciado para la ia
nsh-design-guides: design a screen in native shell, the design guide of nsh; diseñar una pantalla en native shell, la guía de diseño de nsh
design-interface: landing page, improve the screen, confusing button, web design, ux, nice looking app, layout, people get lost filling in the form, the page looks crowded, what is wrong with this screen; landing, mejorar la pantalla, botón confuso, diseño web, ux, app bonita, maquetar, la gente se pierde rellenando el formulario, la página está recargada, qué falla en esta pantalla
jakubkrehel-better-interface: review my whole interface and tell me what to fix first, my app looks amateur; revisa toda mi interfaz y dime qué arreglo primero, mi aplicación parece de aficionado
jakubkrehel-viewport-audit: my website looks bad on a phone, it breaks on a tablet, check the app at every screen size; mi web se ve mal en el móvil, se descuadra en la tableta, revisa la aplicación en todos los tamaños de pantalla
jakubkrehel-better-writing: nobody understands our error messages, what should this button say, what do I put on an empty screen; nadie entiende nuestros mensajes de error, qué pongo en este botón, qué texto va en una pantalla vacía
jakubkrehel-better-accessibility: use my website with the keyboard alone, the screen reader does not read my form; usar mi web solo con el teclado, el lector de pantalla no lee mi formulario
jakubkrehel-interface-review: has this change spoiled how the screen looks, what did we break in the interface; este cambio ha estropeado la pantalla, qué hemos roto en la interfaz
jakubkrehel-build-design: turn this figma into code, build this screen exactly like the picture; pasa este figma a código, haz esta pantalla igual que en la imagen
jakubkrehel-explain-interface: how did they make the effect on that website, how is this page built; cómo han hecho el efecto de esa web, cómo está hecha esta página
jakubkrehel-state-machine: see all the states of a component at once, how it looks while loading, empty or with an error; ver todos los estados de un componente, cómo queda cargando, vacío o con un error

# design/3d
blender-core: blender, 3d scene, render, 3d modelling, 3d animation, make a ball bounce realistically, animate an object; blender, escena 3d, renderizar, modelar en 3d, animación 3d, que una pelota rebote de forma realista, animar un objeto
solidcraft-modeling: model a part in solidcraft, an enclosure, a bracket or a flange with solidcraft, solidcraft through mcp; modelar una pieza en solidcraft, una caja, un soporte o una brida con solidcraft

# design/games
gamedev-unity-csharp-scripting: unity game, unity script; juego en unity, script de unity
gamedev-godot-gdscript: godot game, gdscript; juego en godot, gdscript
sprite-forge-generate2dsprite: draw the sprites, sprite sheet for a character, pixel art for my game; dibujar los sprites, hoja de sprites de un personaje, pixel art para mi juego
gamedev-prototype-fast: make a video game, game prototype; hacer un videojuego, prototipo de juego

# design/desktop
drive-desktop-programs: drive a desktop program, automate an application, export from the program, computer use, from the command line; manejar un programa de escritorio, automatizar una aplicación, exportar desde el programa, por línea de órdenes
cli-anything-libreoffice: convert document to pdf, odt document, ods sheet; convertir documento a pdf, documento odt, hoja ods

# design/maps
cli-anything-qgis: map, geographic layers, gis, coordinates; mapa, capas geográficas, sig, coordenadas
bim-point-cloud-processing: clean a point cloud, join several laser scans; limpiar una nube de puntos, unir varios escaneos láser
bim-shared-coordinates: the models do not line up, the model is far from the origin; los modelos no coinciden al federarlos, el modelo está lejos del origen, coordenadas compartidas
bim-gis-bim: place the building on the map, coordinates of the project; situar el edificio en el mapa, georreferenciar un modelo

# business/management
run-a-business: running out of money, business plan, strategy, company goals, cash, profitability, partners, I sell a lot but there is no money left, will the company last three months; no llegamos a fin de mes, plan de negocio, estrategia, objetivos de la empresa, caja, rentabilidad, socios, vendo mucho pero no queda dinero, aguantará la empresa tres meses

# business/finance
savia-skill-finance-cash-flow-analyst: cash flow, treasury, forecast collections; flujo de caja, tesorería, previsión de cobros
anthropics-dcf-model: value a company, discounted cash flow, dcf, is this company worth what they ask; valorar una empresa, descuento de flujos, dcf, vale esta empresa lo que piden
work-out-a-loan: how much is the monthly payment of a mortgage, is the APR of this loan right, shorten the term or lower the instalment, early repayment of a mortgage; cuánto es la cuota de la hipoteca, está bien calculada la TAE, reducir plazo o cuota, amortización anticipada
value-cash-flows: what did my fund really earn with my contributions, xirr of dated payments, irr and npv of a project; cuánto ha rentado de verdad mi fondo con aportaciones, TIR de pagos con fecha, VAN de un proyecto

# business/accounting
keep-accounts: journal entry, close the month, chart of accounts, reconcile bank, balance sheet, invoice received, the bank and my books do not match, where do I record this invoice; asiento contable, cerrar el mes, pgc, conciliar banco, balance, factura recibida, el banco y mis cuentas no coinciden, dónde apunto esta factura
anthropics-audit-xls: check formulas, excel with errors, financial model in excel; revisar fórmulas, excel con errores, modelo financiero en excel
anthropics-variance-analysis: budget variance, why did we spend more, why did sales fall, which channel or segment drags revenue down; desviación de presupuesto, por qué gastamos más, por qué han bajado las ventas, qué canal arrastra los ingresos

# business/audit
trace-related-party-payments: payments to companies of the director, the supplier belongs to his brother-in-law, follow the money through the accounts, shell company, conflict of interest in purchases; pagos a empresas del administrador, el proveedor es del cuñado, seguir el dinero, sociedad pantalla
audit-with-evidence: audit, internal controls, sampling, finding, iso, audit a supplier, an inspector is coming, they will check our paperwork; auditoría, controles internos, muestreo, hallazgo, iso, auditar un proveedor, viene un inspector, van a revisar nuestros papeles

# business/sales
savia-skill-sales-proposal-writer: sales proposal, offer for a client, answer a request for proposal; propuesta comercial, oferta para un cliente, responder a un pliego
savia-skill-sales-pipeline-analyst: sales funnel, sales opportunities; embudo de ventas, oportunidades comerciales

# business/marketing
coreyhaines-cro: visitors leave before buying, more people should sign up; las visitas se van sin comprar, que se apunte más gente
coreyhaines-video: corporate video script, promo video; guion de vídeo corporativo, vídeo promocional
coreyhaines-pricing: what price should I set, fees, pricing plans, how much do I charge for my services; qué precio pongo, tarifas, planes de precios, cuánto cobro por mis servicios
coreyhaines-seo-audit: rank on google, seo, not showing in search engines, people cannot find me when they search; posicionamiento en google, seo, no aparezco en buscadores, no me encuentran cuando buscan
compare-page-signals: did the redesign break our seo, organic traffic fell after the migration, check noindex and canonical tags before publishing the site, compare the seo of two versions of a web page; el rediseño nos ha roto el seo, ha caído el tráfico de google después de la migración, comprobar noindex y canónicas antes de publicar la web, comparar el seo de dos versiones de una web
coreyhaines-emails: email campaign, newsletter, email sequence, nobody opens the emails I send to customers; campaña de correo, newsletter, secuencia de emails, nadie abre los correos que envío a los clientes
coreyhaines-social: social media posts, instagram, linkedin; publicaciones en redes, instagram, linkedin
coreyhaines-ads: ads, paid campaign, google ads; anuncios, campaña de pago, google ads

# business/startups
startup-pitch-deck: investor pitch, raise funding, I need money from investors; pitch para inversores, buscar inversión, necesito dinero de inversores

# business/supply-chain
estimate-field-supplies: supplies for the camp, provisions for ten days, lorry loads for the relief operation, days of supply; suministros del campamento, víveres para diez días, viajes de camión para la ayuda
trace-supply-chain: traceability, recall a batch, where does the product come from, logistics, a bad batch went out and we must know which shops got it; trazabilidad, retirar un lote, de dónde viene el producto, logística, salió un lote malo y hay que saber a qué tiendas llegó

# business/payments
stripe-best-practices: charge by card, stripe, payment gateway; cobrar con tarjeta, stripe, pasarela de pago

# law/litigation
write-an-expert-report: expert witness report, the court has appointed me as an expert, expert opinion for the trial, reply to the other side's expert; informe pericial, me han nombrado perito, dictamen para el juicio, contestar al perito contrario
go-to-court-in-spain-without-a-lawyer: an unpaid invoice I want to claim in court, claim a small debt in court, can I go to court without a lawyer, do I have the right to a court-appointed lawyer, I received an order for payment from the court; una factura impagada que quiero reclamar en el juzgado, reclamar una deuda pequeña en el juzgado, puedo ir a juicio sin abogado, tengo derecho a un abogado de oficio, me ha llegado un monitorio del juzgado

# law/general
spanish-law-clinica-juridica-intake: a new client at the legal clinic, the university law clinic takes a case; un cliente nuevo en la clínica jurídica, la clínica jurídica de la facultad recibe un caso
check-law-in-force: which law, is it still in force, is it legal, official gazette, applicable regulation, legal deadline, how long do I have to appeal, am I allowed to do this; qué ley, sigue vigente, es legal, boe, artículo, normativa aplicable, plazo legal, cuánto tiempo tengo para recurrir, puedo hacer esto legalmente
count-a-legal-deadline-in-spain: I was notified and have ten working days to reply, when does the time to appeal run out, count the working days of a court deadline, is the time to appeal suspended in summer; me notificaron y tengo diez días hábiles para contestar, cuándo vence el plazo para recurrir, contar los días hábiles de un plazo judicial, se suspende en verano el plazo de recurso
write-to-a-client-about-their-case: tell my client that we lost, explain to a client what they can do, the client does not understand my letters, write the engagement letter, tell a client the risks of going to court; decirle a mi cliente que hemos perdido, explicar a un cliente qué puede hacer, el cliente no entiende mis cartas, redactar la hoja de encargo, contar a un cliente los riesgos de ir a juicio

# law/contracts
spanish-law-mercantil-revision: review a supplier contract, clauses, commercial contract; revisar contrato con proveedor, cláusulas, contrato mercantil
savia-skill-legal-document-drafter: draft a contract, contract template; redactar contrato, modelo de contrato, burofax

# law/labour
spanish-law-laboral-revision-despido: I was fired in Spain, dismissal letter, severance, unfair dismissal, I was kicked out of my job, they make me work Sundays without pay; me han despedido, carta de despido, finiquito, despido improcedente, me han echado del trabajo, me hacen trabajar domingos sin cobrar
savia-skill-labour-conflict-resolver: conflict between colleagues, argument in the team, mediation, two people on the team are not speaking; conflicto entre compañeros, discusión en el equipo, mediación, dos personas del equipo no se hablan
savia-skill-labour-convention-analyzer: collective agreement, overtime, holidays by agreement; convenio colectivo, horas extra, vacaciones según convenio
claim-unemployment-or-sick-pay-in-spain: apply for the unemployment benefit after losing my job, how long does the unemployment benefit last, sick pay while on medical leave, the employment office turned down my unemployment claim; pedir la prestación por desempleo después de perder el trabajo, cuánto dura el paro, cuánto paga la seguridad social estando de baja médica, el SEPE me ha denegado el paro

# law/privacy
spanish-law-proteccion-datos-brecha: data leak, personal data breach, notify the data protection authority, we sent the customer list to the wrong person, patient data got out; fuga de datos, brecha de datos personales, avisar a la aepd, hemos enviado la lista de clientes a quien no era, se han filtrado datos de pacientes
spanish-law-privacidad-eipd: impact assessment, data protection, gdpr, is this all right for people's privacy; evaluación de impacto, protección de datos, rgpd, esto respeta la privacidad de la gente

# law/ai
apply-eu-ai-act: ai act, ai regulation, high-risk system, is my chatbot legal, must we tell people they are talking to a machine; ai act, reglamento de ia, sistema de alto riesgo, es legal mi chatbot, hay que avisar de que hablan con una máquina

# law/property
spanish-law-inmobiliario-arrendamiento: rental contract in Spain, landlord, tenant, deposit, eviction, the owner wants me out of the flat, they do not return my deposit; alquiler, casero, inquilino, fianza, desahucio, el dueño quiere echarme del piso, no me devuelven la fianza
spanish-law-inmobiliario-compraventa: buy a house in Spain, deposit contract, mortgage, notary, I want to buy a flat and they ask for a down payment; comprar una casa, arras, hipoteca, notaría, quiero comprar un piso y me piden una señal

# law/family
spanish-law-familia-convenio: divorce, custody, custody agreement, we are separating and have a child; divorcio, custodia, convenio regulador, nos separamos y tenemos un hijo

# law/notarial
settle-an-inheritance-in-spain: a relative died without a will and we do not know who the heirs are, renounce an inheritance that has more debts than assets, the six months to pay the inheritance tax, the certificate of last wills; ha muerto un familiar sin testamento y no sabemos quiénes son los herederos, renunciar a una herencia que tiene más deudas que bienes, los seis meses para pagar el impuesto de sucesiones, el certificado de últimas voluntades

# law/consumer
spanish-law-consumo-condiciones-generales: claim against a company, refund, unfair clause, the product is faulty and they will not refund me; reclamar a una empresa, devolución, cláusula abusiva, el producto está defectuoso y no me devuelven el dinero

# law/intellectual
spanish-law-propiedad-intelectual-busqueda-marca: register a trademark, registered name, patent, somebody uses the name of my shop; registrar marca, nombre registrado, patente, alguien usa el nombre de mi negocio

# law/tax
openaccountants-es-income-tax: spanish income tax return, irpf, how much do I owe the tax office; declaración de la renta, irpf, cuánto le debo a hacienda
openaccountants-es-vat-return: spanish vat, quarterly vat, modelo 303; iva, modelo 303, iva trimestral
openaccountants-es-autonomous-worker: self-employed in Spain, register as self-employed; soy autónomo, cuota de autónomos, darme de alta
openaccountants-spain-payroll: spanish payroll, social security, net salary; nómina, seguridad social, sueldo neto

# law/compliance
notify-a-cyber-incident-in-spain: whom do we notify after a cyberattack in Spain, notify the CCN-CERT, notify INCIBE, deadline to report a cyber incident, report a major ICT incident under DORA; a quién notificamos un ciberincidente, notificar al CCN-CERT, notificar a INCIBE-CERT, plazo para notificar un incidente de ciberseguridad

# people/hiring
hodios-ask-for-raise: ask for a pay rise; pedir un aumento de sueldo
hodios-plan-job-search: I am looking for work; busco trabajo, organizar la búsqueda de empleo
hr-job-description: job offer, job description, I need someone for the front desk; oferta de empleo, descripción de puesto, necesito a alguien para la recepción

# people/management
manage-people: interview, hire, performance review, give feedback, onboarding, demotivated team, someone on my team is burnt out and wants to leave, how do I tell him he is doing badly; entrevista, contratar, evaluación de desempeño, dar feedback, incorporación, equipo desmotivado, alguien de mi equipo está quemado y quiere irse, cómo le digo que lo hace mal

# people/operations
hr-compensation-benefits: salaries, salary band, benefits; sueldos, banda salarial, beneficios

# people/psychology
apply-evidence-based-psychology: procrastination, habit, motivation, hard to focus, study better, public speaking, bias, I leave everything to the last minute, I cannot start studying, I go blank in front of an audience; procrastinar, hábito, motivación, me cuesta concentrarme, estudiar mejor, hablar en público, sesgo, lo dejo todo para el final, no arranco a estudiar, me quedo en blanco delante del público
declared-attention: too many notifications, interruptions, disconnect, my phone does not let me concentrate; demasiadas notificaciones, interrupciones, desconexión, el móvil no me deja concentrarme

# education/design
prepare-teaching-material: lesson plan, prepare a class, course, exercises for students, workshop, explain to children, I teach tomorrow and have nothing ready, a game so children learn; unidad didáctica, preparar clase, curso, ejercicios para alumnos, taller, explicar a niños, mañana doy clase y no tengo nada, un juego para que aprendan los niños

# education/assessment
hodios-design-branching-scenario: scenario-based assessment, realistic decisions with consequences, practical test of what they would do, branching case; evaluar con un caso práctico, decisiones con consecuencias, escenario ramificado
education-retrieval-practice-generator: review questions, prepare an exam, self-assessment, flashcards, so that students do not forget what we saw; preguntas de repaso, preparar examen, autoevaluación, flashcards, que el alumnado no olvide lo que vimos
education-criterion-referenced-rubric-generator: rubric, grading criteria, grade assignments, mark a group project fairly; rúbrica, criterios de evaluación, corregir trabajos, poner nota a un trabajo en grupo con justicia

# education/platforms
integrate-digital-learning: moodle, scorm, course platform, lti, h5p, accessible course, students take the test at home online; moodle, scorm, plataforma de cursos, lti, h5p, curso accesible, que hagan el examen desde casa por internet
evaluate-educational-technology: should our school buy this app, choose an app for my class, is this learning platform worth it, does this AI tutor really teach, renew the licence of the platform; compramos esta aplicación para el colegio, elegir una app para mi clase, merece la pena esta plataforma, este tutor con ia enseña de verdad, renovar la licencia de la plataforma educativa
improve-a-school: results at my school are falling, priorities for the school year as a head, what do we do after the inspection, the staff are tired of new projects; los resultados de mi centro bajan, prioridades del curso como directora, qué hacemos después de la inspección, el claustro está cansado de proyectos nuevos, plan de mejora del instituto

# science/mathematics
optimise-with-a-solver: make the shift rota fair, best route for the vans, deliveries within their time slots, timetable for the school, who does which job, load the pallets, best production plan, there is no way to fit everybody in; cuadrar los turnos, mejor ruta de reparto, entregas en su franja, horario del instituto, repartir tareas, cargar los palés, plan de producción óptimo, no hay forma de encajar a todos
solve-mathematics: equation, prove, theorem, integral, maths problem, optimisation, probability, walk me through this exercise step by step, prove this inequality; ecuación, demostrar, teorema, integral, problema de matemáticas, optimización, probabilidad, explícame este ejercicio paso a paso, demuestra esta desigualdad

# science/method
preregister-experiments: design an experiment, hypothesis, sample size, is it significant, could this result be chance, how many patients does the study need; diseñar un experimento, hipótesis, tamaño de muestra, es significativo, puede ser casualidad este resultado, cuántos pacientes necesita el estudio

# science/literature
analytic-evidence-appraisal: does this treatment work, how good is the evidence, what do the studies say; funciona este tratamiento, qué calidad tiene la evidencia, qué dicen los estudios
deepmind-pubmed-database: medical papers, pubmed, studies on a disease; artículos médicos, pubmed, estudios sobre una enfermedad
deepmind-literature-search-arxiv: papers, arxiv, scientific papers; papers, arxiv, artículos científicos
k-dense-literature-review: literature review, systematic review; revisión bibliográfica, revisión sistemática

# science/biology
k-dense-scanpy: single cell, scrna; célula única, single cell, scrna
deepmind-alphafold-database-fetch-and-analyze: protein structure, folding, alphafold; estructura de una proteína, plegamiento, alphafold

# science/chemistry
deepmind-pubchem-database: chemical compound, molecule, chemical properties; compuesto químico, molécula, propiedades químicas

# science/earth
model-water-and-crops: water my garden, vegetable garden, irrigation, crop, drought, evapotranspiration, my tomatoes are drying out, how often do I water in summer; regar, huerta, riego, cultivo, sequía, evapotranspiración, se me secan los tomates, cada cuánto riego en verano

# engineering/industrial
airsup-factory: how many machines does my line need, where is the bottleneck of the factory, simulate a production line, show me the plant in 3d; cuántas máquinas necesita mi línea, dónde está el cuello de botella de la fábrica, simular una línea de producción, enséñame la planta en 3d
troubleshoot-a-process-unit: the column has lost purity, product off specification, the tower floods, high pressure drop, the mass balance does not close; la columna ha perdido pureza, producto fuera de especificación, la torre se inunda, no cierra el balance
write-a-maintenance-procedure: maintenance procedure for a pump, hold points and signatures, work instruction with torque values, check the maintenance records, a signature is missing in the records; procedimiento de mantenimiento de una bomba, puntos de espera, revisar los registros, falta una firma
plc-develop: program a conveyor belt, write a program for a siemens plc, automate a machine; programar un autómata, programar una cinta transportadora, programa para un plc siemens, automatizar una máquina, diagrama de contactos
plc-debug: the machine stops and the plc gives no error, an output of the plc does not switch on; la máquina se para y el autómata no da error, una salida del plc no se activa, el temporizador no termina

# engineering/electronics
design-electronic-circuit: circuit, schematic, pcb, sensor, resistor, board, arduino, a little light that turns on when the door opens; circuito, esquema electrónico, pcb, sensor, resistencia, placa, arduino, una lucecita que se encienda al abrir la puerta
kistack-kicad-schematic: kicad; kicad

# engineering/embedded
build-reproducible-firmware: firmware, compile for a microcontroller, zephyr; firmware, compilar para microcontrolador, zephyr
verify-fpga: fpga, verilog, vhdl; fpga, verilog, vhdl
esp32-build-and-sdkconfig: esp32, esp-idf; esp32, esp-idf
set-up-a-wireless-device: customers cannot connect the device to their wifi, the gadget does not pair with the phone, bluetooth or wifi for my product, the sensor's battery lasts two days, how does the device get the wifi password, it loses the connection when I walk away; los clientes no consiguen conectar el aparato a su wifi, el cacharro no se empareja con el móvil, bluetooth o wifi para mi producto, la batería del sensor dura dos días, cómo recibe el aparato la clave del wifi, pierde la conexión al alejarme

# engineering/electrical
design-electrical-installation: breaker trips, electrical panel, socket, spark, rewiring, car charger, the lights go out when I plug in the oven, the kitchen sockets do not work; salta el diferencial, cuadro eléctrico, enchufe, chispazo, automático, reforma eléctrica, cargador del coche, se va la luz al enchufar el horno, no funcionan los enchufes de la cocina

# engineering/energy
simulate-grid-and-solar: solar panels, roof, self-consumption, how much would it produce, battery, load flow, pay less for electricity using the sun; placas solares, tejado, autoconsumo, cuánto produciría, batería, flujo de cargas, pagar menos electricidad con el sol
measure-energy-savings: energy savings, electricity bill, carbon footprint, emissions, efficiency; ahorro de energía, factura de la luz, huella de carbono, emisiones, eficiencia
redata-api: data of red eléctrica, how much electricity spain used yesterday, how much of it was renewable; datos de red eléctrica, cuánta luz se gastó ayer en españa, cuánta electricidad fue renovable, api de ree

# engineering/mechanical
design-a-handheld-product: handle that does not hurt the hand, grip of a tool, ergonomic handle, shape of an appliance; mango que no haga daño, empuñadura, asa ergonómica
diagnose-brake-and-wheel-vibration: the steering wheel shakes when braking, the pedal pulses, the car vibrates at 110, warped discs, brake judder; tiembla el volante al frenar, el pedal late, el coche vibra a 110, discos alabeados
estimate-brake-heating: how hot does the disc get, repeated stops, brakes going down a mountain pass, brake thermal load; cuánto se calienta el disco, frenadas seguidas, frenos bajando un puerto
cli-anything-freecad: part to print, 3d printing, cad, drawing of a part, a bracket for a shelf, replacement part for an appliance; pieza para imprimir, impresión 3d, cad, plano de una pieza, un soporte para una balda, pieza de recambio para un electrodoméstico

# engineering/robotics
program-robots: robot, ros2, robotic arm, node does not receive messages, mujoco simulation, drone, the arm overshoots and shakes, the robot does not reach the point; robot, ros2, brazo robótico, no recibe los mensajes, simulación mujoco, dron, el brazo se pasa y tiembla, el robot no llega al punto

# engineering/simulation
acquire-signals-and-telemetry: read sensors, opc ua, modbus, plant data, telemetry, mqtt, see the greenhouse temperature from my phone; leer sensores, opc ua, modbus, datos de planta, telemetría, mqtt, ver la temperatura del invernadero desde el teléfono

# life/emergencies
first-aid: fainted, unconscious, not waking up, not breathing, choking, heavy bleeding, wound, burn, heart attack, stroke, seizure, poisoning, hit on the head, severe allergy, drowned, electrocuted, his face droops and he speaks oddly, the baby swallowed something, she fell and does not answer, burnt with an iron, chest pain and sweating, chest pain down the arm, slurred speech and a weak arm, stung and the throat is swelling, lips swelling after eating, took too many pills, overdose, drank bleach, bleeding that does not stop, turning blue, hit by a car, broken bone, heat stroke, a diabetic who is confused and sweating, snake bite, carbon monoxide; desmayo, desmayado, no despierta, no respira, atragantamiento, sangra mucho, herida, quemadura, infarto, ictus, convulsión, intoxicación, golpe en la cabeza, alergia grave, veneno, ahogado, electrocutado, tiene la cara caída y habla raro, el bebé se ha tragado algo, se ha caído y no contesta, se ha quemado con la plancha, le duele mucho el pecho, dolor en el pecho y suda, el dolor baja por el brazo, tiene la cara torcida y no habla bien, no puede mover un brazo, le ha picado una avispa y se hincha, se le cierra la garganta, se le hinchan los labios, ha tomado demasiadas pastillas, sobredosis, ha bebido lejía, no para de sangrar, se está poniendo azul, le ha atropellado un coche, se ha roto un hueso, golpe de calor, es diabético y está confuso, le ha mordido una serpiente, monóxido de carbono
prepare-and-survive: emergency bag, 72 hour kit, blackout, flood, earthquake, fire, lost in the mountains, drinking water, evacuate, storm, days without water or power, the river is about to overflow; mochila de emergencia, kit de 72 horas, apagón, inundación, terremoto, incendio, perdido en el monte, agua potable, evacuar, tormenta, días sin agua ni luz, el río se va a desbordar

# life/home
hodios-diagnose-plant-problem: my plant has yellow leaves; mi planta tiene las hojas amarillas
hodios-moving-house-track: we are moving house; nos mudamos de casa, organizar la mudanza
hodios-childproof-home: make the house safe for a baby; hacer la casa segura para un bebé
hodios-check-used-device: buy a second-hand phone; comprar un móvil de segunda mano
home-assistant-best-practices: home automation, home lights, home assistant, smart home; domótica, luces de casa, home assistant, casa inteligente
find-cheap-power-hours: when is electricity cheapest, what time do I run the washing machine, price of electricity by the hour, when do I charge the car; a qué hora está más barata la luz, a qué hora pongo la lavadora, precio de la luz por horas, cuándo cargo el coche eléctrico

# software/documentation
check-markdown-links: broken links in the docs, dead links in markdown, does any link in the readme fail; enlaces rotos en la documentación, enlaces muertos en markdown, falla algún enlace del readme

# testing/automation
summarise-test-results: which tests failed, read a junit or trx file, summary of the test run; qué pruebas han fallado, leer un junit o trx, resumen de la ejecución de pruebas

# engineering/electrical — the trades, in the words of whoever has the problem
work-the-trades: the boiler makes a noise and gives no heat, no hot water, the radiators are cold, the breaker keeps tripping, there is no power in half the house, a socket is burnt, it smells of gas, a tap drips, the sink is blocked, the toilet will not fill, the air conditioning does not cool, how much do I quote for this job, the fault came back after I fixed it; la caldera hace un ruido raro y no calienta, no sale agua caliente, los radiadores están fríos, salta el diferencial, se ha ido la luz en media casa, un enchufe chamuscado, huele a gas, gotea un grifo, el fregadero está atascado, la cisterna no llena, el aire no enfría, cuánto presupuesto por este trabajo, el aviso se repite
repair-household-appliances: the washing machine will not drain, the fridge is not cold, the dishwasher shows a fault, the dryer does not dry, the microwave does not heat, an appliance under guarantee; la lavadora no desagua, la nevera no enfría, el lavavajillas marca una avería, la secadora no seca, el microondas no calienta, un electrodoméstico en garantía
keep-machines-running: the machine has stopped, it vibrates and is noisy, it leaks oil, the line is down, preventive maintenance plan, lockout tagout, the same breakdown every month, hydraulics lose pressure; la máquina se ha parado, vibra y hace ruido, pierde aceite, la línea está parada, plan de mantenimiento preventivo, bloqueo y etiquetado, la misma avería cada mes, el circuito hidráulico pierde presión
machine-and-fabricate-metal: what feed and speed for this material, the part is out of tolerance, porosity in the weld, which filler for stainless, read this drawing, cut and bend list, g-code for this part; qué avance y velocidad para este material, la pieza no entra en tolerancia, porosidad en la soldadura, qué material de aporte para inoxidable, leer este plano, lista de corte y plegado, código g para esta pieza

# health/research
compute-attack-rates: which dish made them ill, attack rate by food, relative risk of those who ate it, two by two table; qué plato les sentó mal, tasa de ataque, riesgo relativo de quien lo comió

# health/services
investigate-an-outbreak: twenty people ill after the wedding meal, cluster of cases at school, food poisoning at work, outbreak investigation, line list; veinte personas enfermas tras el banquete, brote en el colegio, intoxicación en el comedor

# health — care and first contact
handover-prehospital-patient: hand over the patient to the hospital, the patient arrives unconscious, pre-alert the hospital, ATMIST, accident with several casualties, triage at the scene, ambulance report; pasar el parte al hospital, el paciente llega inconsciente, prealerta al hospital, accidente con varios heridos, triaje en la escena, informe de la ambulancia
support-midwifery-care: she is in labour and there is no obstetrician, the waters broke, the baby will not latch, bleeding after the birth, birth plan, antenatal visit, postnatal check; está de parto y no hay obstetra, ha roto aguas, el bebé no se coge al pecho, sangra después del parto, plan de parto, consulta del embarazo, revisión posparto
care-for-a-dependent-person: my mother does not recognise me, she wanders at night, I cannot remember which pills I gave, she refuses to shower, the carer needs a break, a care rota for my father; mi madre no me reconoce, se levanta de noche, no sé qué pastillas le he dado, no se quiere duchar, necesito descansar de cuidar, un cuadrante para cuidar a mi padre
adapt-daily-activities: he cannot shower alone, she keeps falling at home, adapt the bathroom, a grab rail or a seat, get dressed without help, live alone safely; no puede ducharse solo, se cae en casa, adaptar el baño, un asidero o una silla, vestirse sin ayuda, vivir solo con seguridad
support-eye-care: he sees blurred, the new glasses give me a headache, something went into my eye, do I need glasses, contact lenses irritate; ve borroso, las gafas nuevas me dan dolor de cabeza, me ha entrado algo en el ojo, necesito gafas, las lentillas me molestan
support-speech-therapy: he does not talk yet, she stutters, he does not answer when called, lost words after a stroke, a board to communicate; no habla todavía, se traba al hablar, no responde cuando le llaman, ha perdido palabras tras un ictus, un tablero para comunicarse

# education and public service
protect-student-wellbeing: a student has handed in nothing for weeks, he has been odd for days, they say he is being bullied, she misses a lot of school, a pupil told me something worrying; un alumno no entrega nada desde hace semanas, lleva días raro, dicen que le acosan, falta mucho a clase, un alumno me ha contado algo preocupante
plan-early-childhood: what do I do today with the little ones, he cries every morning at the door, he does not speak yet at three, settling-in period, an activity for two-year-olds; qué hago hoy con los peques, llora cada mañana en la entrada, no habla aún con tres años, periodo de adaptación, una actividad para niños de dos años
teach-languages: what do I do in monday's class, they will not speak, how do I correct their writing, prepare them for the exam, a speaking activity; qué hago en la clase del lunes, no hablan nada, cómo les corrijo lo escrito, prepararles el examen, una actividad de conversación
run-a-public-procedure: they are asking me for submissions, the deadline runs out, how do I notify the decision, a freedom of information reply, the file is incomplete; me piden alegaciones, se acaba el plazo, cómo notifico la resolución, una respuesta de transparencia, el expediente está incompleto
run-a-police-procedure: take a witness statement, how do I seize a phone, what goes in the report, chain of custody, the camera footage; tomar declaración a un testigo, cómo recojo el móvil, qué pongo en el atestado, cadena de custodia, las imágenes de la cámara

# business and trade, as people ask for it
clear-goods-through-customs: customs paperwork to ship goods abroad, they are holding my shipment at customs, which HS code, which Incoterm do we agree, export licence, certificate of origin; papeleo de aduanas para enviar mercancía fuera, me retienen el envío en la aduana, qué partida arancelaria, qué incoterm acordamos, licencia de exportación, certificado de origen
run-a-kitchen-shift: dinner for eighty people, what do I prep the day before, how many in the kitchen tonight, par levels for the week, opening a restaurant; cena para ochenta personas, qué dejo preparado la víspera, cuánta gente pongo esta noche, stock para la semana, abrir un restaurante
keep-the-place-clean: how long does it take to clean this, what do I charge for the cleaning, how do I get this stain out, can I mix these products, a cleaning rota for the office; cuánto se tarda en limpiar esto, qué cobro por la limpieza, con qué quito esta mancha, puedo mezclar estos productos, un cuadrante de limpieza para la oficina
serve-customers-at-a-counter: a customer is shouting, he wants his money back, they have filed a complaint, how do I handle an angry client; un cliente está gritando, quiere que le devuelva el dinero, me han puesto una hoja de reclamaciones, cómo trato a un cliente enfadado
sell-and-serve-at-the-counter: fill the quiet hours, tell clients the price goes up, people do not turn up to their appointment, what price do I set, how do I lay out the shop, bookings for the salon, stock for a small shop; se me van las citas sin avisar, llenar las horas flojas, avisar a los clientes de que suben los precios, qué precio pongo, cómo coloco la tienda, reservas de la peluquería, stock para una tienda pequeña
advise-on-money: how do I split the household budget, where do I put my savings, how much do I need to retire, is this investment risky, pay the mortgage or invest; cómo reparto el presupuesto familiar, dónde meto mis ahorros, cuánto necesito para jubilarme, es arriesgada esta inversión, amortizo hipoteca o invierto
run-a-financial-institution-check: an alert has come up on a customer, who is the beneficial owner, odd movements in the account, sanctions screening, do I report this; ha saltado una alerta de un cliente, quién es el titular real, movimientos raros en la cuenta, cribado de sanciones, lo comunico o no
organise-an-office: my inbox is overflowing, I cannot find the files, the travel expenses do not add up, process these invoices, prepare the board pack; tengo la bandeja desbordada, no encuentro los archivos, los gastos del viaje no cuadran, tramitar estas facturas, preparar la documentación del consejo
work-in-markets: how do I test this strategy, how much do I risk per trade, value at risk, read the order book; cómo pruebo esta estrategia, cuánto arriesgo por operación, valor en riesgo, leer el libro de órdenes

# law and civil life
prepare-a-notarial-act: what papers do they ask for at the notary, how do I accept the inheritance, I need a power of attorney, the deed of the flat, a land registry extract; qué papeles me piden en la notaría, cómo acepto la herencia, necesito un poder, la escritura del piso, una nota simple
mediate-a-dispute: we cannot agree, my neighbours and I, two employees who do not speak, settle before going to court; no nos ponemos de acuerdo, mis vecinos y yo, dos empleados que no se hablan, llegar a un acuerdo antes del juicio
draft-reasoned-decision: I have to give reasons for a decision, draft a resolution, answer each of the submissions, a disciplinary decision; tengo que motivar una decisión, redactar una resolución, contestar a cada alegación, una resolución disciplinaria

# life, craft and creation
plan-a-sea-passage: how do I plan the passage, sailing to another port, when is there tide to get in, a passage plan, the bridge watch; cómo preparo la travesía, salir en velero a otro puerto, cuándo hay marea para entrar, un plan de travesía, la guardia de puente
care-for-animals: my dog barks at everything, the cat will not eat, he bites the children, grooming a dog, what do I tell the owner on discharge; mi perro ladra a todo, el gato no come, muerde a los niños, peluquería canina, qué le digo al dueño al alta
craft-and-make-by-hand: how much do I charge for this piece, which material do I buy, a cut list for this furniture, a sewing pattern, how do I sell my crafts; cuánto cobro por esta pieza, qué material compro, una lista de corte para este mueble, un patrón de costura, cómo vendo lo que hago
prepare-a-ceremony: I have to officiate a wedding, what do I say at the funeral, prepare the sermon, a volunteer rota for the parish; tengo que oficiar una boda, qué digo en el funeral, preparar la homilía, un cuadrante de voluntarios para la parroquia
train-the-body: I want to start training, how much weight do I add, when can I play again after the injury, a strength programme; quiero empezar a entrenar, cuánto peso subo, cuándo vuelvo a jugar tras la lesión, un programa de fuerza
make-and-produce-music: the mix sounds bad, how do I arrange this for strings, write out the score, who gets paid for this song; me suena mal la mezcla, cómo lo arreglo para cuerda, escribir la partitura, quién cobra por esta canción
write-fiction-worlds: my novel sounds like a template, the plot contradicts itself, how do I invent this world, keep continuity across chapters; mi novela suena a plantilla, se me contradice la trama, cómo invento este mundo, mantener la continuidad entre capítulos
design-a-visual-identity: I need a logo, which typeface do I use, they are asking me for the brand files, is this mark any good; necesito un logo, qué tipografía uso, me piden los archivos de la marca, está bien esta marca
plan-a-game: it gets boring after a while, the game is unbalanced, where do I start the game, a design document; se hace aburrido al rato, el juego está desequilibrado, por dónde empiezo el juego, un documento de diseño
run-a-newsroom-investigation: someone leaked me documents, how do I verify this, can I publish this, protect a source, request public records; me han filtrado unos documentos, cómo verifico esto, puedo publicar esto, proteger una fuente, pedir información pública

# everyday sums and checks
assess-transit-connection: will I make the connection, is there time to change trains, how late can I leave to catch the bus, is the gap between the two trains enough; me da tiempo a hacer el transbordo, llego a coger el tren, a qué hora tengo que salir para no perder el bus, es suficiente el margen entre los dos trenes
validate-transit-feed: the bus company sent its timetables, a bus stop is missing in the timetable, which buses run on the holiday; la empresa de autobuses ha mandado sus horarios, falta una parada en el horario del autobús, qué autobuses circulan el festivo
check-epub-accessibility: is this e-book all right, the epub does not open, can a blind person read this book, validate an epub file before selling it; está bien hecho este libro electrónico, el epub no se abre, puede leer este libro una persona ciega, validar un epub antes de venderlo
plan-bar-cuts: how many steel bars do I buy, get the pieces out of six metre tubes, battens for the pergola, waste as little profile as possible; cuántas barras de hierro compro, sacar las piezas de tubos de seis metros, listones para la pérgola, desperdiciar el mínimo perfil
cost-a-recipe: what does this dish cost me, food cost of the menu, the supplier has raised prices, how many portions come out of this; cuánto me cuesta este plato, escandallo de la carta, el proveedor ha subido los precios, cuántas raciones salen con esto
reconcile-room-inventory: do I have rooms for the long weekend, have we sold more rooms than we have, a cancellation came in twice; me quedan habitaciones para el puente, hemos vendido más habitaciones de las que hay, una cancelación ha entrado dos veces
reconstruct-procurement-history: how much more did the works end up costing the town hall, who won the tender and what changed afterwards, extensions of a public contract; cuánto más costó al final la obra del ayuntamiento, quién ganó el concurso y qué cambió después, prórrogas de un contrato público
validate-eforms-notice: the official journal rejects our tender notice, errors in the ted notice; el diario oficial nos rechaza el anuncio de licitación, errores en el anuncio del ted
validate-open-data-metadata: upload data to the open data portal, the portal rejects our dataset record; subir datos al portal de datos abiertos, el portal nos rechaza la ficha del conjunto de datos
check-data-contract-change: can I drop a column of the shared table, which reports break if this column disappears, the other team changed the columns and our nightly load broke; puedo quitar una columna de la tabla compartida, qué informes se rompen si desaparece esta columna, el otro equipo cambió las columnas y se rompió nuestra carga nocturna
check-localization-coverage: some screens come out in english, a text was left untranslated, the plural reads wrong in polish; algunas pantallas salen en inglés, se quedó un texto sin traducir, el plural sale mal en polaco
civic-planificador-de-arbolado: where should we plant trees, which neighbourhood has no shade; dónde plantamos árboles, qué barrio no tiene sombra

# from ideas to people
test-an-idea: play devil's advocate, attack this idea, is this worth doing, are you sure about that, what am I not seeing, talk me out of it; haz de abogado del diablo, ataca esta idea, merece la pena hacerlo, estás seguro de eso, qué no estoy viendo, convénceme de que no
walk-through-a-change: explain this pull request to me, I have to approve code I did not write, what did the agent change, take me through the diff; explícame esta pull request, tengo que aprobar código que no he escrito, qué ha cambiado el agente, llévame por el diff
write-agent-instructions: write the claude.md, set up agents.md, the agent keeps making the same mistakes in this repo, the instructions file is out of date; escribe el claude.md, prepara el agents.md, el agente repite los mismos errores en este repositorio, el fichero de instrucciones está desfasado
distill-documents: summarise this report, what was decided in the meeting, the key points of these forty pages, minutes from the transcript; resúmeme este informe, qué se decidió en la reunión, lo importante de estas cuarenta páginas, acta a partir de la transcripción
extract-data-with-its-source: take the dates and amounts out of these contracts, list who signed each of these letters and when, extract fields from invoices and reports with the passage they came from, which page of the contract does this amount come from, leave the field empty if the document does not say it, turn a folder of reports into a spreadsheet; sacar fechas e importes de estos contratos, apuntar quién firma cada carta y en qué fecha, extraer campos de facturas e informes con el pasaje del que salen, de qué página del contrato sale este importe, dejar el campo vacío si el documento no lo dice, pasar una carpeta de informes a una hoja de cálculo
check-quotes: are the quotes in my report literal, does the source really say that sentence, check the quotations against the original text, the model made up a quotation, was a word changed in this quotation; son literales las citas de mi informe, la fuente dice de verdad esa frase, comprobar las citas textuales con el original, el modelo se ha inventado una cita textual, han cambiado una palabra de esta cita textual
audit-continuous-integration: the ci pipeline takes forty minutes, github actions minutes are used up, nobody waits for the ci checks any more; el pipeline de ci tarda cuarenta minutos, se nos acaban los minutos de github actions, ya nadie espera a las comprobaciones de ci
stand-in-for-external-services: test the payment gateway without charging anyone, simulate the webhook, tests without the provider's keys, test an application with agents without spending tokens, a fake model for the tests; probar la pasarela de pago sin cobrar a nadie, simular el webhook, pruebas sin las claves del proveedor, probar una aplicación con agentes sin gastar tokens, un modelo de mentira para las pruebas
resolve-time-window: which dates is last quarter exactly, from which date to which date is last week; qué fechas son exactamente el trimestre pasado, de qué fecha a qué fecha va la semana pasada

# delivery/collaboration
read-an-ics-calendar: what is on this calendar file this week, expand the recurring events of an ics export, list the meetings of an iCalendar file; qué hay en este calendario esta semana, expande las reuniones periódicas de un ics, lista las reuniones de un fichero iCalendar
savia-command-savia-send: send a message to a colleague, direct message to someone on the team; mandar un mensaje a un compañero, mensaje directo a alguien del equipo
# public/defence
sustain-a-field-exercise: supplies for 600 soldiers, convoy with rest halts, march table, brief the commander on supplies, logistics of the field exercise; víveres para el batallón, convoy con altos, cuadro de marcha, exponer al mando la logística del ejercicio
plan-an-operation: write an operation order, prepare a staff exercise, compare courses of action, wargame a plan before carrying it out, organise the evacuation of three villages with volunteers; escribir una orden de operaciones, preparar un ejercicio de plana mayor, comparar líneas de acción, jugar un plan antes de ejecutarlo, organizar la evacuación de tres pueblos con voluntarios
cloudroom-setup-help: guide me one step at a time to set it up, I get lost with these instructions, help me configure it and tell me what is left; guíame de uno en uno para configurarlo, me pierdo con estas instrucciones, ayúdame a instalarlo y dime qué queda
hermes-himalaya: read my mail that is not gmail, imap from the terminal, look at the mailbox of my own domain; léeme el correo que no es de gmail, correo imap desde la terminal, mirar el buzón de mi dominio

# public/safety
warn-the-public: tell the neighbours there is danger, notice about contaminated water, letter to worried parents about meningitis, evacuation message, recall notice, public health alert; avisar a la población, aviso de agua contaminada, carta a los padres por un caso de meningitis, mensaje de evacuación
plan-a-flood-evacuation: which streets flood, how many people live in the flood zone, evacuation plan for the town, where does the shelter go, when do we order people out, map of exposed residents; qué calles se inundan, cuánta gente vive en zona inundable, plan de evacuación del pueblo, dónde ponemos el albergue
run-a-tabletop-exercise: tabletop exercise, test the emergency plan round a table, scenario and injects, practise the response without moving anyone; ejercicio de mesa, probar el plan de emergencia hablando, simulacro sobre el papel
# transport/road
cost-a-vehicle-per-km: what does each kilometre of my taxi cost, cost per km of the van, is it worth driving empty; cuánto me cuesta el kilómetro del taxi, coste por km de la furgoneta, kilómetros en vacío
# trades/building
calculate-room-lighting: how many lights does this room need, lux for the office, lumens for the workshop, spotlights in the ceiling; cuántas luces necesita la habitación, lux del despacho, lúmenes para el taller, focos en el techo
# primary/food
reformulate-a-food-product: less salt in the ham without spoiling it, cut sugar in the recipe, replace an additive, low sodium sausage, clean label; menos sal en el jamón sin que se estropee, quitar azúcar, sustituir un aditivo, embutido bajo en sodio
label-a-food-product: food label and allergens, may contain, put reduced salt on the label, back label of a jar; etiquetado de alimentos, declarar alérgenos, puede contener trazas, etiqueta de un tarro de salsa
calculate-nutrition-label: nutrition facts per 100 g from the recipe, nutrition declaration, sulphites in the product; tabla nutricional por 100 g, calcular la información nutricional, valores nutricionales de mi receta
analyse-crime-patterns: thefts are going up in our shops, where do bicycles get stolen most, at what time are cars broken into, the same house has been burgled twice; suben los robos en nuestras tiendas, dónde roban más bicicletas, a qué hora abren los coches, han robado dos veces en la misma casa, mapa de delitos del municipio
estimate-when-events-happened: we found it broken in the morning and do not know when it happened, thefts discovered after the weekend; lo encontramos roto por la mañana y no sabemos cuándo fue, robos que se descubren después del fin de semana
lay-tiles: tile the bathroom floor, where do I start tiling, tiles are coming up in the middle, which adhesive for large tiles, thin strip left at the wall, waterproof a shower before tiling; alicatar el baño, por dónde empiezo a poner las baldosas, se levanta el suelo por el centro, qué cemento cola para baldosa grande, me queda una tira estrecha en la pared, impermeabilizar una ducha antes de alicatar, solar la terraza
calculate-tiles: how many tiles do I need, how many boxes of tiles, will I be left with a small cut; cuántas baldosas necesito, cuántas cajas de azulejos, me quedará un corte pequeño, cuánta borada compro
diagnose-damp-and-cracks: there is mould in the corner of the bedroom, a crack has appeared in the wall, is this crack dangerous, the wall is wet at the bottom, white powder on the wall, water stain on the ceiling, paint keeps peeling; ha salido moho en la esquina del dormitorio, ha aparecido una grieta en la pared, es peligrosa esta grieta, la pared está húmeda por abajo, polvo blanco en la pared, mancha de agua en el techo, la pintura se desconcha
check-condensation: windows are wet in the morning, is it condensation or a leak, does opening the window dry the house; las ventanas amanecen mojadas, es condensación o una fuga, abrir la ventana seca la casa, a qué humedad sale moho
bim-quantity-takeoff: quantities from the model, bill of quantities from Revit, how many cubic metres of concrete does the model have; mediciones del modelo, sacar mediciones de un ifc, cuántos metros cúbicos de hormigón hay en el modelo, estado de mediciones desde revit
bim-cost-estimation: budget the building from the model, 5d; presupuesto de obra desde el modelo, 5d, enlazar mediciones con precios
bim-clash-detection: pipes go through the beams, clashes between structure and services; las tuberías atraviesan las vigas, choques entre estructura e instalaciones, interferencias en el ifc
bim-ids-validation: check the ifc against what the client asked for, does the model carry the data required; comprobar que el ifc cumple lo que pide el cliente, validar un ifc contra los requisitos, le faltan datos al modelo
bim-4d-scheduling: simulate the construction sequence, link the schedule to the model; simular la secuencia de la obra, enlazar la planificación con el modelo, planificación 4d
bim-as-built-verification: what was built does not match the drawings, as-built model; lo construido no coincide con los planos, modelo as built, comprobar la obra con escáner
bim-site-logistics: where do I put the crane, layout of the construction site; dónde pongo la grúa, implantación de obra, acopios y accesos de la obra
bim-cobie-handover: hand over the building data to maintenance, cobie spreadsheet; entregar los datos del edificio a mantenimiento, documentación de fin de obra para explotación, cobie
bim-space-management: who occupies each room, area of each department; quién ocupa cada sala, superficie de cada departamento, inventario de espacios del edificio
bim-scan-to-bim: model an existing building from a scan; modelar un edificio existente desde un escaneado, levantamiento de un edificio antiguo en bim
bim-mep-calculations: check the ventilation and heating loads of the building; comprobar cargas térmicas y ventilación del edificio, dimensionar conductos con el modelo
bim-area-calculation: gross and net area of a building; superficie construida y útil, cuadro de superficies de un edificio
bim-naming-convention: how do I name the project files, iso 19650 file name; cómo nombro los archivos del proyecto, nombre de archivo iso 19650
bim-green-certification: leed or breeam certificate for a building; certificado leed o breeam de un edificio, edificio sostenible certificado

# cloud/cost
savia-skill-cost-management: the cloud bill went up, project costs by month, budget against spend; la factura de la nube ha subido, costes del proyecto por mes, presupuesto y gasto

# life/travel
hodios-choose-destination: where shall we go on holiday; adónde vamos de vacaciones, elegir destino
hodios-plan-multi-city-route: trip through several cities, itinerary; viaje por varias ciudades, itinerario, organizar el viaje
hodios-plan-trip-budget: how much will the trip cost; cuánto costará el viaje, presupuesto de las vacaciones
hermes-maps: which pharmacies are nearby, how long does it take from here to there, distance between two addresses, restaurants near the hotel; qué farmacias hay cerca, cuánto se tarda de aquí a allí, distancia entre dos direcciones, restaurantes cerca del hotel

# life/money
deal-with-a-bank-in-spain: a card payment I did not make, abusive account fees, complain to the bank's customer service, complaint to the Banco de España, early repayment fee of my mortgage; un cargo que no reconozco en la tarjeta, comisiones abusivas en la cuenta, reclamar al servicio de atención al cliente, reclamación al Banco de España, comisión por amortizar la hipoteca
pay-in-another-currency: the card terminal abroad offers to charge in euros, dynamic currency conversion, how much will arrive of a transfer abroad, currency charges of my card; el datáfono del extranjero ofrece cobrar en euros, conversión dinámica de divisa, cuánto llegará de una transferencia internacional, comisión de cambio de divisa de la tarjeta
price-a-currency-conversion: how much did the exchange rate cost me, mark-up over the ECB rate, check the currency charges of my card statement; cuánto me ha costado el tipo de cambio, recargo sobre el tipo del BCE, revisar las comisiones de cambio de divisa del extracto
hodios-budget-for-holidays-and-gifts: pay for Christmas without debt; pagar la Navidad sin endeudarse, presupuesto de regalos
hodios-cut-monthly-costs: we spend too much each month; gastamos demasiado cada mes, recortar gastos de casa
hodios-negotiate-with-creditor: I cannot pay the loan; no puedo pagar el préstamo, negociar la deuda con el banco
hodios-compare-rent-vs-buy: rent or buy a flat; alquilar o comprar piso
hodios-compare-mortgage-options: which mortgage suits us; qué hipoteca nos conviene
hodios-explain-payslip: I do not understand my payslip; no entiendo mi nómina
hermes-product-price-monitor: tell me when the price drops, watch this flight, let me know when it is back in stock; avísame cuando baje de precio, vigila este vuelo, dime cuándo vuelve a haber existencias

# life/family
hodios-handle-picky-eating: my child will not eat vegetables; mi hijo no come verdura, es muy delicado con la comida
hodios-handle-sibling-conflict: the children fight all day; los hermanos se pelean todo el día
hodios-choose-childcare: nursery or childminder; guardería o canguro
hodios-plan-puppy-socialisation: we have a new puppy; tenemos un cachorro nuevo
hodios-plan-rainy-day-activities: what do we do with the children when it rains; qué hacemos con los niños si llueve

# life/organisation
hodios-beat-procrastination: I keep putting it off; no hago más que aplazarlo, procrastinar
hodios-set-boundary: say no without a quarrel; decir que no sin discutir, poner límites
hodios-difficult-conversation-track: a conversation I have been avoiding; una conversación que llevo tiempo evitando
hodios-make-life-decision: a decision that changes my life; una decisión importante en mi vida
hermes-weekly-review-planning: plan my week, what was left over from last week, weekly review; planifica mi semana, qué me quedó pendiente la semana pasada, revisión semanal
hermes-apple-reminders: put a reminder on my iphone, reminders of the mac; ponme un recordatorio en el iphone, recordatorios del mac
hermes-apple-notes: write it down in the notes app of my mac; apúntalo en las notas del mac
deal-with-the-administration-in-spain: the town hall sent me an official notification, the office asks me to correct my application, the administration never answered my application, appeal a decision of a public office; el ayuntamiento me ha mandado una notificación, me requieren que subsane la solicitud, la administración no ha resuelto mi solicitud, recurso de alzada o de reposición contra una resolución

# education/learning
spanish-law-estudiante-derecho-oposiciones: I am preparing for the exams to become a judge or a notary in Spain, a topic of the oposiciones; preparo oposiciones a judicatura o a notarías, un tema de las oposiciones
hodios-prepare-driving-theory-test: theory test for the driving licence; examen teórico de conducir, sacarse el carné
hodios-prepare-oral-exam: oral exam; preparar un examen oral
supervise-a-thesis: my phd student is not writing, give feedback on a dissertation chapter, prepare a student for the viva, first meeting with a thesis student, a master's student is behind; mi doctorando no escribe, comentar un capítulo de tesis, preparar a un alumno para la defensa, primera reunión con una tesista, un alumno de tfm va retrasado, cómo dirijo un tfg
hermes-memento-flashcards: ask me my cards every day, study cards that know when to ask me again; pregúntame las tarjetas cada día, tarjetas de estudio que sepan cuándo volver a preguntarme

# education/languages
transcribe-in-ipa: write how this word is pronounced with phonetic symbols, transcribe this recording phonetically, phonetic symbols for my students, difference between slashes and brackets; escribe cómo se pronuncia con símbolos fonéticos, transcribe esta grabación en fonética, símbolos fonéticos para mis alumnos, diferencia entre barras y corchetes
transcribe-spanish-to-ipa: split Spanish words into syllables with stress, pronunciation of a Spanish text in symbols; separar palabras en sílabas con su acento, pasa este texto a transcripción fonética, cómo se transcribe esta frase en afi

# trades/maintenance
rescue-data-from-a-failing-drive: my hard drive makes noises, the usb stick asks to be formatted, the external disk does not open, I dropped the disk with the photos, the memory card cannot be read, the computer does not see the drive; mi disco duro hace ruidos, el pendrive me pide formatear, el disco externo no se abre, se me cayó el disco con las fotos, la tarjeta de memoria no se lee, el ordenador no ve el disco, recuperar las fotos de un disco roto

# transport/air
plan-a-drone-flight: can I fly my drone here, fly a drone over a town, photos of a wedding with a drone, permission to fly a drone, checklist before taking off, inspect a roof with a drone; puedo volar mi dron aquí, volar un dron en un pueblo, fotos de una boda con dron, permiso para volar un dron, lista antes de despegar, revisar un tejado con dron
plan-a-drone-survey: how high do I fly to get 2 cm per pixel, how many photos and batteries to map a field; a qué altura vuelo para 2 cm por píxel, cuántas fotos y baterías para mapear una finca

# hospitality/personal
design-a-warm-up: warm up before a match, exercises before running, how do I warm up my team, stretch before or after training, my players keep getting injured; calentar antes de un partido, ejercicios antes de correr, cómo caliento con mi equipo, estirar antes o después de entrenar, mis jugadores se lesionan mucho

# hospitality/events
write-down-a-choreography: write the steps of a dance so that others learn it, draw the formations of the dancers, school show with a dance and I forget the steps; escribir los pasos de un baile para que otros lo aprendan, dibujar las posiciones de los bailarines, baile de fin de curso y se me olvidan los pasos, apuntar una coreografía

# public/administration
listen-to-a-community: ask the neighbours before building the square, nobody comes to the meetings, a consultation with residents that is not a farce, go door to door asking, the neighbours are angry about the works; preguntar a los vecinos antes de hacer la plaza, nadie viene a las reuniones, una consulta a los vecinos que no sea un paripé, ir puerta a puerta preguntando, los vecinos están enfadados por las obras

# public/social
write-a-support-plan: plan with a woman who has just lost her home, help a disabled man live on his own, individual plan for a resident, goals with a family in social services; plan con una mujer que acaba de perder su casa, ayudar a un hombre con discapacidad a vivir solo, plan individual de un residente, objetivos con una familia de servicios sociales, programa individual de atención

# people/teams
work-across-cultures: meeting with a Japanese delegation, my colleague from abroad took it badly, negotiate with people from another country, they said yes and did nothing, protocol for a foreign visit; reunión con una delegación japonesa, un compañero extranjero se lo tomó a mal, negociar con gente de otro país, dijeron que sí y no hicieron nada, protocolo para una visita extranjera

# health/clinical
write-an-operative-note: write up the operation I have just finished, dictate the surgery report, what goes in the theatre note; redactar la operación que acabo de terminar, dictar el informe de la cirugía, qué lleva la hoja de quirófano

# engineering/civil
bim-earthworks: cut and fill, how much earth do I have to move; desmonte y terraplén, movimiento de tierras, cuánta tierra tengo que mover
bim-alignment-corridor: design the axis of a road, longitudinal profile; trazado de una carretera, eje en planta y perfil longitudinal, clotoide
bim-civil3d: civil 3d surfaces and corridors; superficies y obras lineales en civil 3d
bim-revit-modeling: start a project in Revit, model a building in Revit; empezar un proyecto en revit, modelar un edificio en revit
bim-revit-model-health: the Revit file is slow, too many warnings in Revit; el archivo de revit va lentísimo, demasiados avisos en revit, limpiar un modelo de revit
bim-revit-api: write an add-in for Revit, automate Revit with c#; hacer un complemento para revit, automatizar revit con c#
bim-tekla-structures: detail a steel structure in Tekla; detallar una estructura metálica en tekla

# content/documents
hermes-microsoft-office: make me a word document, an excel with formulas, fill in this word template, accept the changes in the document, change this excel; hazme un documento de word, un excel con fórmulas, rellena esta plantilla de word, acepta los cambios del documento, cambia este excel
hermes-pdf: make me a pdf, join these pdf, split a pdf, fill in this pdf form, put a password on a pdf, watermark; hazme un pdf, junta estos pdf, parte este pdf, rellena este formulario en pdf, ponle contraseña al pdf, marca de agua

# data/visualization
experiential-charts: make a chart with these data, bar chart, line chart, plot how it has gone; hazme una gráfica con estos datos, gráfico de barras, gráfico de líneas, dibuja cómo ha evolucionado
hermes-live-dashboard: a board that updates by itself, a page with how everything is going; un panel que se actualice solo, una página con cómo va todo
