# Plan Detallado de Mejoras — Purple Dinosaur Mascot Horror (Roblox Studio)

## 1. Diagnóstico de Problemas Detectados en Playtest
A partir de la captura del playtest (`PlaytestClient_1`) y la inspección de instancias, los problemas exactos que rompían el miedo fueron:

| Problema observado | Causa técnica exacta | Solución definitiva |
|---|---|---|
| **Se veía demasiado pequeño (~6 studs)** | `DinoHorrorAI` buscaba `NumberValue` (`BodyHeightScale`) que no existen en avatares generados con `generate_avatar`. | Escalar el modelo directamente en `Edit` con **`model:ScaleTo(2.15)`** (~12.8 studs de altura — un monstruo imponente que dobla en altura al jugador) y ajustar `HipHeight` + colisiones. |
| **Se deslizaba en A-Pose sin correr ni animarse** | Escribir `joint.Transform` en `PreSimulation` sin un `AnimationTrack` activo sobre `AnimationConstraint` en un NPC controlado por el servidor se sobreescribía o quedaba rígido. | Generar **animaciones R15+ reales y fluidas con `generate_animation`** (Idle inquietante, Caminata pesada cojeando, Carrera agresiva depredadora, Zarpazo feroz, Saludo congelado de mascota y Retroceso/Aturdimiento) y reproducirlas nativamente con **`Humanoid.Animator:LoadAnimation()`** + sobreponer `Neck` twitch de 45° y `FaceControls.JawDrop`! |
| **Sin sensación de peligro al huir** | El jugador caminaba a velocidad plana, sin cámara inmersiva de terror, sin sprint/estamina y sin feedback de proximidad. | Añadir **Sprint del jugador (`LeftShift`) con barra de Estamina**, **modo Primera Persona de terror (`[V]` alterna 1ª/3ª persona)** con linterna siguiendo la cámara + balanceo al caminar, **sacudida de cámara por cada pisada pesada del monstruo**, **viñeta pulsante de latido/terror al acercarse**, y **cámara bloqueada + estática en jumpscare**. |
| **Tentáculos rígidos y delgados** | Cilindros delgados con pocos segmentos rectos. | **6 tentáculos gruesos y viscosos de 10 segmentos** suavizados con curva orgánica, con puntas afiladas, movimiento serpenteante rápido y brillo húmedo saliendo desde el fondo de la garganta al abrirse la mandíbula. |
| **Escenario demasiado vacío** | Solo un salón con pilares vacíos y una tarima. | Ambientar el **Salón Abandonado de Cumpleaños de la Mascota**: mesas volcadas, carteles rasgados `"HAPPY BIRTHDAY!"`, luces fluorescentes parpadeantes con zumbido, manchas oscuras en el suelo, señalización de salida bloqueada, y humo/niebla a ras del suelo. |
| **Silencio / falta de terror sonoro** | Sin sonidos cargados ni cues reactivos. | Integrar pistas de audio con **Audio API / Sound** (pisadas graves retumbantes sincronizadas con la cámara, latido del corazón que acelera según distancia, crujido de cuello/mandíbula, chillido de aturdimiento y estruendo de jumpscare). |

---

## 2. Arquitectura y Pasos de Ejecución

### Fase 1 — Escala Gigante y Preparación del Rig (`Workspace.PurpleDinoMascot`)
1. Detener el playtest actual para editar limpio en `Edit`.
2. Eliminar la estatua duplicada para evitar confusión visual.
3. Aplicar `PurpleDinoMascot:ScaleTo(2.15)` (~12.8 studs de altura) y apoyar los pies exactamente a ras del suelo del escenario (`Y = 1.5`).
4. Asegurar `Humanoid.HipHeight` proporcional, `AutoRotate = true`, `WalkSpeed` ajustado a la escala gigante (Patrulla `10`, Gateo `13`, Persecución `23.5` — más rápido que caminar del jugador, ligeramente más lento que el sprint del jugador para crear tensión real!).
5. Añadir **brillo sutil amarillo-verdoso inquietante en las pupilas/ojos** (dos pequeños puntos emisivos muy tenues que apenas delatan su mirada en la oscuridad total!) y un foco dramático de escenario.

### Fase 2 — Generación de Animaciones R15+ Reales (`generate_animation`)
Generar con `generate_animation` (una por una, esperando cada resultado y guardando sus `publishedAssetId` reales):
1. **`Idle_Uncanny`**: *"a heavy monster stands in place breathing deeply with hunched shoulders, slowly swaying side to side and occasionally jerking its head sharply to the side"*
2. **`Patrol_Walk`**: *"a heavy lumbering zombie monster walks forward slowly with a noticeable limp, arms hanging low and limp at its sides"*
3. **`Chase_Sprint`**: *"a terrifying monster sprints aggressively forward leaning heavily forward, arms reaching out wildly in front to grab someone"*
4. **`Attack_ClawSwipe`**: *"a ferocious monster winds up its right arm high overhead and slashes hard diagonally across the front with wide claws"*
5. **`Friendly_Statue`**: *"a mascot character stands in place waving cheerfully with the right hand raised high while the left hand rests on the hip"*
6. **`Stun_Recoil`**: *"a monster reels backward in pain, raising its left hand to cover its face and eyes while flailing its right arm wildly"*

*(Para `Crawl`, `TentacleGrab` y `DevourJumpscare`, combinamos las animaciones R15+ generadas con capas de `FaceControls.JawDrop`, `Neck` twitch a 45°/52°, desplazamiento de `HipHeight` en conductos y los 6 tentáculos físicos de 10 segmentos).*

### Fase 3 — Rediseño Atmosférico del Salón de Terror (`Workspace.HorrorArena`)
1. Añadir **luces fluorescentes parpadeantes** en el techo (script de parpadeo irregular en servidor).
2. Construir utilería de terror de salón infantil abandonado:
   - Mesas de cumpleaños volcadas con manteles morados/verdes rasgados.
   - Banderines y cartel deteriorado `"WELCOME KIDS! PLAYTIME STAGE"` sobre el escenario.
   - Cajas apiladas, barriles metálicos y puertas de salida tapiadas con tablas de madera.
   - Niebla baja (`ParticleEmitter`) arrastrándose por el suelo.
3. Ajustar `Lighting` y `Atmosphere` para contraste dramático: oscuridad opresiva donde **la linterna y los focos parpadeantes revelan la silueta gigante del dinosaurio**.

### Fase 4 — Motor de IA, Combate, 6 Tentáculos Orgánicos y Animador Nativo
1. Actualizar `ReplicatedStorage.DinoHorrorConfig` con **todos los `rbxassetid://...` reales** generados en la Fase 2.
2. Actualizar `ServerScriptService.DinoHorrorAI`:
   - Reproducir los `AnimationTrack` reales en `Humanoid.Animator` con transiciones suaves (`FadeTime = 0.15..0.25`) y velocidad escalada al tamaño gigante (`AdjustSpeed`).
   - Mejorar los **6 tentáculos orgánicos (10 segmentos cada uno)** con interpolación curva suave, grosor realista acorde a la escala 2.15x, y partículas de baba oscura.
   - Emitir eventos de **pisada pesada (`FootstepImpact`)** sincronizados con la caminata/carrera para sacudir la cámara de jugadores cercanos.
   - Mantener todas las mecánicas: `Idle` + twitch 45°, `Patrol`, `FriendlyStatue` (se congela saludando -> quiebre de cuello al acercarse o apartar la mirada), `Chase`, `Crawl` (en el conducto oeste), `ClawSwipe`, `TentacleGrab` (inmoviliza y arrastra), `DevourJumpscare` (cámara bloqueada, sacudida, tentáculos alrededor de la lente, corte a negro) y `StunRecoil` con linterna.

### Fase 5 — Experiencia de Terror en Cliente (`StarterPlayerScripts.DinoHorrorClient`)
1. **Primera Persona inmersiva opcional (`[V]` alterna 1ª/3ª persona)**, arrancando en **Primera Persona** para máximo terror, con **balanceo de cámara al caminar/correr** y **linterna alineada al ángulo de cámara**.
2. **Sistema de Sprint (`LeftShift`) + Barra de Estamina** (velocidad normal `14`, sprint `25` durante ~5 segundos con recuperación progresiva -> te obliga a gestionar tu energía y usar la linterna para aturdirlo).
3. **Tensión por proximidad:**
   - Viñeta oscura/carmesí que pulsa al ritmo de un **latido acelerado** conforme el dinosaurio gigante se acerca (< 45 studs).
   - **Temblor de cámara en cada pisada pesada** cuando está corriendo cerca de ti.
   - **Overlay facial `FaceControls` + `Neck` twitch 45°/52°** aplicado sobre las animaciones reales.
4. **HUD limpio y discreto** con barra de Estamina y accesos rápidos de prueba (`[V]` Cámara, `[Shift]` Correr, `[1]` Linterna, `[F/T/C/J/R/P]` pruebas).

### Fase 6 — Verificación Visual en Edit y Playtest
1. Capturar el escenario y el dinosaurio gigante (12.8 studs) en `Edit` con `screen_capture`.
2. Iniciar `Play` (`start_stop_play`), verificar que el dinosaurio **corre animándose con soltura (cero A-Pose)**, que la estamina/primera persona/linterna funcionan y que **no hay errores en consola (`get_console_output`)**.
