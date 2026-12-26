# Diseño de Terror: Captura, Devoración y Jumpscares Letales (Purple Dino Mascot)

> [!IMPORTANT]
> **Por qué un jumpscare da miedo de verdad (y por qué el actual aún se siente "corto"):**
> El terror extremo no es solo acercar un modelo a la cámara — es la **pérdida súbita de control + contraste entre silencio/estática y violencia orgánica + ritmo cinematográfico (Anticipación → Pánico → Clímax → Corte Brutal)** donde el jugador **siente el peso, la cercanía y el aliento** del monstruo antes de que todo se vaya a negro.

---

## 1. Coreografía Frame-by-Frame del "Devour Jumpscare" Principal (`3.4 s`)

En lugar de un movimiento plano que sacude la cámara al azar, dividir la muerte en **5 actos exactos** sincronizados con cámara, luz, mandíbula (`FaceControls`), manos y tentáculos:

```mermaid
flowchart LR
    A["Acto 1: Impacto y Giro Forzado\n0.00s - 0.35s"] --> B["Acto 2: Levantamiento y Desesperación\n0.35s - 1.10s"]
    B --> C["Acto 3: Dislocación de Mandíbula\n1.10s - 1.85s"]
    C --> D["Acto 4: Erupción de Tentáculos + Arrastre\n1.85s - 2.65s"]
    D --> E["Acto 5: Mordida Letal + Corte VHS\n2.65s - 3.40s"]
```

### Acto 1 — Impacto y Giro Forzado (`0.00s – 0.35s`)
- **Animación del monstruo:** Se frena en seco y sus dos manos gigantes con garras golpean los hombros del jugador.
- **Cámara:** Si estabas huyendo de espaldas, la cámara **gira bruscamente 180° en `0.18s`** (`TweenService` con `Enum.EasingStyle.Back`) para obligarte a mirarlo de frente mientras tu linterna se cae de la mano y rueda por el suelo iluminándolo **desde abajo** (iluminación *under-lighting* = 10× más aterradora).
- **Audio / VFX:** Golpe sordo grave + zumbido agudo de tinnitus (`AudioPitchShift` / `AudioEqualizer` silenciando el resto del mapa).

### Acto 2 — Levantamiento y Sacudida Asfixiante (`0.35s – 1.10s`)
- **Animación del monstruo:** Te levanta **3.5 studs del suelo** hasta ponerte a la altura de sus ojos amarillentos inmóviles (pierdes el contacto con el piso -> sensación de indefensión total).
- **Cámara:** `FieldOfView` se estrecha de `70` a **`52`** (efecto túnel/claustrofobia), con balanceo pesado de péndulo (como si te colgara de los hombros) + dos sacudidas violentas izquierda/derecha acompañadas de **crujido de tela húmeda y plástico viejo**.
- **Detalle inquietante ("Uncanny Valley"):** Durante `0.4s` el dinosaurio **se queda completamente congelado mirándote sin parpadear** con una sonrisa congelada de mascota feliz mientras su cabeza se inclina `38°` de golpe (*crack*). Ese micro-silencio antes de abrir la boca multiplica el pánico.

### Acto 3 — Dislocación de Mandíbula (`1.10s – 1.85s`)
- **Animación facial (`FaceControls` + hueso/overlay de mandíbula):**
  - La mandíbula baja **en dos tirones antinaturales** (no suave): primero `0.45`, pausa de `0.08s`, y luego **CRACK** brutal hasta `1.0` (120°+ visual) mientras los ojos se dilatan/fijan (`EyesLookDown = 0`, `EyesWide = 1`).
- **Iluminación dramática:** Se enciende una **luz roja/violeta tenue DENTRO de la garganta** (`PointLight` oscuro `RGB(115, 10, 38)`) que recorta en contraluz cada hilera de dientes afilados y el humo negro escapando hacia la cámara.
- **VFX en pantalla:** Gotas de saliva oscura / condensación manchan ligeramente la lente (UI transparente con gotas escurriendo).

### Acto 4 — Erupción de Tentáculos y Arrastre al Vacío (`1.85s – 2.65s`)
- **Animación de los 6 tentáculos:**
  - En lugar de salir rectos como tubos, los 6 tentáculos **rodean los 4 bordes exactos del viewport** (2 arriba-izquierda/derecha, 2 a los costados, 2 abajo) en forma de jaula orgánica que se cierra hacia el centro de la pantalla.
  - Se añaden **anillos/ventosas húmedas** y un leve movimiento serpenteante de alta frecuencia.
- **Cámara:** `FOV` se dispara de golpe de `52` a **`98`** (efecto *dolly zoom / vértigo*) mientras la cámara es **succionada directo hacia el interior negro de la boca** pasando entre los dientes!

### Acto 5 — Mordida Letal y Corte VHS / Señal Perdida (`2.65s – 3.40s`)
- **Clímax (`2.65s`):** La mandíbula se cierra violentamente en `0.08s` (`JawDrop: 1.0 → 0.0`) con una silueta negra de dientes superiores e inferiores cerrándose sobre la pantalla (**2 frames de silueta pura con flash rojo oscuro**).
- **Corte instantáneo (`2.73s`):**
  - Todo sonido ambiente se corta de golpe a **silencio absoluto por `0.15s`** → luego **estática VHS + crujido húmedo grave** + pantalla negra con ruido granulado animado (`ImageLabel` cambiando de offset cada frame), mensaje distorsionado de cinta antigua (`REC ● 00:00:00 — PLAYTIME ENDED`) y opción de respawn.

---

## 2. Cuatro Variantes de Muerte (Para que el jugador NUNCA se acostumbre)

| Variante | Cuándo se activa | Coreografía terrorífica |
|---|---|---|
| **1. "El Abrazo de Mascota" (Clásica Devour)** | Captura frontal en persecución | Te levanta del suelo, inclina la cabeza 38° con una risita distorsionada de caja musical, disloca la mandíbula y los tentáculos te meten en su boca. |
| **2. "Arrastre de Tentáculo" (Mid-Range Snare)** | Cuando te atrapa con `TentacleGrab` desde 15–28 studs | Un tentáculo te envuelve el tobillo/cintura, te tumba al piso (cámara a `1.5 studs` del suelo mirando hacia arriba!) y te **arrastra de espaldas por el concreto** mientras él camina lentamente hacia ti con la boca abierta goteando baba hasta devorarte. |
| **3. "Emboscada de Estatua" (Friendly Statue Kill)** | Si ignoras o pasas demasiado cerca en `FriendlyStatue` | Sigue con la mano levantada saludando *como si nada* mientras te agarra del cuello con la otra mano, te acerca su cara sonriente congelada a 1 stud y **su cabeza gira 90° con crujido** antes de morder. |
| **4. "Asfixia en el Conducto" (Vent Kill)** | Si te alcanza dentro de `LOW VENT - CRAWL ZONE` | Te atrapa en el túnel estrecho iluminado solo por la luz roja de emergencia; bloquea la salida con su cabeza gigante llenando todo el conducto y los tentáculos llenan el túnel hasta apagarse la luz roja. |

---

## 3. Mejoras Visuales Específicas en Roblox Studio (Alto Impacto)

### A. La Linterna Caída (Efecto Cine de Terror)
- Al momento exacto de la captura (`0.0s`), clonar la `Flashlight` del jugador como una pieza física con `SpotLight` encendido, lanzarla al suelo a `4 studs` delante del monstruo con un pequeño giro (`AssemblyAngularVelocity`) apuntando **hacia arriba al rostro del dinosaurio**.
- **Resultado:** La escena queda casi negra excepto el haz tembloroso desde abajo recortando sus dientes, costuras y ojos saltones. ¡El miedo sube 10x sin gastar rendimiento!

### B. Animaciones R15+ Específicas para Muerte (generadas con `generate_animation`)
En lugar de reutilizar `ClawSwipe` durante el jumpscare, generar **3 clips dedicados**:
1. **`Kill_GrabLift`**: *"a giant monster reaches forward with both arms, grabs someone tightly in front of its chest, lifts them high up to face level and violently shakes them left and right"*
2. **`Kill_RoarDevour`**: *"a giant monster throws its head back roaring wide open then lunges its head violently forward to bite straight ahead"*
3. **`Tentacle_CastReel`**: *"a monster plants both feet wide, hunches forward straining its shoulders as if violently pulling a heavy rope toward its mouth"*

### C. Tentáculos de Pesadilla (Mejora de Silueta y Curva)
- Usar **curvas Bézier cúbicas** (4 puntos de control: `Garganta → Salida abierta → Curva lateral envolviendo la cámara → Punta enganchada`) con **12 segmentos suaves por tentáculo** y **esferas de unión** entre cilindros para eliminar cortes visibles.
- Añadir **partículas de salpicadura oscura (`DarkSpit`)** saliendo desde las puntas de los tentáculos y un **`PointLight` violeta muy tenue** que refleje brillo húmedo (*wet slime specular*) en la oscuridad.

### D. Lente Sucio, Aberración y Flash de Impacto (UI de Cliente)
- **Viñeta de garras / mordida:** Dos arcos dentados oscuros (superior e inferior) en `ScreenGui` que **se cierran físicamente sobre la pantalla en `0.08s`** en el instante exacto de la mordida (`2.65s`).
- **Estática VHS real en el corte a negro:** 3 capas de franjas horizontales (`Frame` semi-transparentes) con jitter aleatorio en `RenderStepped` + contador de cámara `CAM-04 // SIGNAL LOST` + flash blanco/rojo de 1 frame al impacto.
- **Tensión previa (Último aviso):** Cuando te queda menos de `45 HP` o estás siendo arrastrado por tentáculos, desaturar progresivamente el `ColorCorrectionEffect` (todo se vuelve casi blanco y negro excepto el rojo sangre y el morado del monstruo!).

---

## 4. Diseño de Audio de Terror (Roblox Audio API)

Usando `AudioPlayer → Wire → AudioEmitter / AudioDeviceOutput` + efectos (`AudioDistortion`, `AudioPitchShift`, `AudioReverb`):

| Momento | Capa de Audio | Efecto clave |
|---|---|---|
| **Patrulla cercana** | Melodía infantil de caja musical ralentizada (`PlaybackSpeed = 0.62`) + risita distorsionada | `AudioReverb` tipo almacén vacío, sube volumen al acercarse |
| **Persecución (`Chase`)** | Pisadas sub-graves (`LowPass`) + latido cardíaco acelerado + respiración rasposa | Sincronizado con `HeavyFootstep` camera shake |
| **Agarre / Levantamiento** | Golpe grave + tinnitus agudo + crujido de costuras/plástico | Ducking: baja todo lo demás a `-18 dB` para aislar al jugador |
| **Dislocación de mandíbula** | Crujido seco de huesos + burbujeo húmedo viscoso | Sube justo antes del pico de volumen |
| **Mordida + Corte VHS** | Alarido distorsionado → **0.15s de silencio total** → *CRUNCH* + estática blanca VHS | El micro-silencio hace que la mordida golpee el doble de fuerte |

---

## 5. Mecánica de Contra-Juego (Aumenta el Pánico)
Si el jugador tiene **1 segundo de esperanza**, el jumpscare se vuelve mucho más tenso:
- **Escape del Arrastre (`TentacleGrab`):** Mientras los tentáculos te arrastran por el suelo hacia su boca, aparece un indicador frenético **`[E] / CLICK PARA SOLTARTE`** o un compañero puede iluminarle los ojos con la linterna para cortarte libre **a centímetros de los dientes**.
- Si fallas el forcejeo en `1.7s` → transición directa y sin cortes al **Acto 1 de `DevourJumpscare`**.

---

## 6. Orden Recomendado de Implementación en Roblox Studio

1. **Prioridad 1 (Impacto inmediato):** Coreografía de **5 Actos de `DevourJumpscare`** + **Linterna caída al suelo iluminándolo desde abajo** + **Mandíbula de dientes cerrándose en UI + Estática VHS animada**.
2. **Prioridad 2:** Generar las **3 animaciones dedicadas de muerte/agarre** (`Kill_GrabLift`, `Kill_RoarDevour`, `Tentacle_CastReel`) con `generate_animation`.
3. **Prioridad 3:** **Arrastre por el suelo en `TentacleGrab`** (cámara baja mirando hacia arriba + forcejeo `[E]` para intentar escapar) + **Tentáculos Bézier de 12 segmentos** rodeando los bordes de cámara.
4. **Prioridad 4:** **Variantes contextuales** (Muerte en Conducto + Muerte de Estatua + Desaturación al estar herido) + **Capas de Audio API**.
