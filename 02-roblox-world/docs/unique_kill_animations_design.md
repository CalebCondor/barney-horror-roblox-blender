# 6 Animaciones de Muerte Únicas y Aterradoras — Purple Dinosaur Mascot

> [!IMPORTANT]
> **Objetivo:** Que morir contra el dinosaurio **NUNCA se sienta repetitivo**. Cada muerte cambia por completo la **animación corporal R15+**, el **ángulo de cámara**, los **efectos en pantalla** y el **tipo de terror** (claustrofobia, brutalidad física, horror psicológico o terror corporal), controlados por un **Kill Director anti-repetición** que elige según el contexto y sin repetir la última muerte.

---

## Resumen de las 6 Muertes Distintas

| # | Nombre | Estilo de Terror | Cuándo se dispara (Prioridad / Contexto) | Final Visual en Pantalla |
|---|---|---|---|---|
| **1** | **El Festín (Classic Devour)** | Clásico Mascot Horror | Captura frontal normal | Dientes cerrándose en `0.08s` + estática VHS `CAM-04` |
| **2** | **El Abrazo Triturador (Belly-Rip Hug)** | Horror Corporal / Asfixia | Captura por la espalda o a quemarropa | Costura de la barriga verde abriéndose + negrura orgánica |
| **3** | **El Martillo (Slam & Stomp)** | Brutalidad / Peso Gigante | Si te atrapa sin estamina (`Stamina < 15%`) | **Lente de cámara destrozado** bajo la pata gigante con garras |
| **4** | **El Desgarro (Slash & Shadow Drag)** | Slasher Rápido / Pánico | Si te alcanza mientras estás corriendo (`Sprint`) | **3 zarpazos sangrientos** cruzando la pantalla + arrastre a la oscuridad |
| **5** | **El Teatro de Títeres (Puppet Twist)** | Horror Psicológico | Emboscada desde `FriendlyStatue` | **Giro violento de cámara 145°** (*crack* de cuello) + corte seco |
| **6** | **La Garganta Abisal (Spider Swallow)** | Claustrofobia Extrema | Al fallar el forcejeo `[E]` en `TentacleGrab` o dentro del conducto | Boca bajando lentamente desde arriba hasta tragarte entero |

---

## 1. Muerte #1 — "El Festín" *(Classic Devour — Ya implementada como base)*
- **Sensación:** El jumpscare icónico de la mascota.
- **Coreografía:** Te levanta `3.5 studs` del suelo → micro-congelamiento de `0.4s` con inclinación de cabeza `38°` → mandíbula dislocada en 2 tirones + luz rojo-violeta interna → 6 tentáculos Bézier rodean la cámara → *dolly-zoom* hacia la boca → dientes cerrándose + estática VHS.

---

## 2. Muerte #2 — "El Abrazo Triturador" *(Belly-Rip Hug — Sin mordida clásica)*
- **Sensación:** Un abrazo infantil de Barney convertido en pesadilla claustrofóbica.
- **Coreografía (`3.5s`):**
  1. **`0.00s – 0.65s` (El Abrazo):** El monstruo abre los brazos de par en par y te jala violentamente **contra su pecho/barriga verde sucia** (cámara enterrada a `0.9 studs` del torso escuchando su respiración pesada y una risita infantil ralentizada).
  2. **`0.65s – 1.75s` (Asfixia):** Los brazos gigantes te envuelven apretándote con fuerza; la cámara se inclina lateralmente (`Roll ±28°`), el `FOV` baja a `46` (asfixia) y la pantalla parpadea oscuro en los bordes como si perdieras el oxígeno.
  3. **`1.75s – 2.75s` (El Giro Horroroso):** Te suelta un instante (`2.2 studs` atrás) para que mires hacia abajo a su **barriga verde cosida** — **las costuras negras de la barriga se abren** (luz oscura interior + humo negro) y **tentáculos salen DESDE SU ESTÓMAGO** en lugar de la boca, agarrándote la cara y metiéndote dentro del traje de mascota!
  4. **`2.75s – 3.50s` (Corte):** Oscuridad húmeda + texto distorsionado: `COME INSIDE... STAY FOREVER`.
- **Animación R15+ a generar (`Kill_BearHug`):** *"a giant monster opens both arms wide welcomingly, grabs someone tightly in a crushing bear hug against its chest, squeezes hard swaying side to side then pulls back slightly"*

---

## 3. Muerte #3 — "El Martillo de Mascota" *(Slam & Stomp — Peso descomunal)*
- **Sensación:** Sentir que mide **14.3 studs** y pesa media tonelada.
- **Coreografía (`3.1s`):**
  1. **`0.00s – 0.60s` (Azote contra el Concreto):** Te golpea con el revés de la garra y te lanza **de espaldas al piso** — la cámara cae de `5 studs` a **`1.1 studs` del suelo** con un golpe brutal (`Roll = 18°`, sacudida fuerte, mirando **recto hacia arriba**).
  2. **`0.60s – 1.55s` (La Sombra Gigante):** Desde el piso ves al dinosaurio gigante caminar sobre ti tapando las luces fluorescentes del techo; inclina su cabeza enorme hacia abajo mirándote fijamente con sonrisa congelada (`FOV 86` gran angular para que se vea gigantesco).
  3. **`1.55s – 2.35s` (El Pisotón):** Levanta su **pata derecha gigante con garras** bloqueando todo el cielo/techo y la mantiene suspendida `0.25s` (puro terror de anticipación) → luego **BAJA DE GOLPE A TODA VELOCIDAD DIRECTO SOBRE LA CÁMARA**.
  4. **`2.35s – 3.10s` (Lente Roto):** En el impacto aparece una **malla de grietas blancas/rojas de vidrio roto (`ShatteredLensUI`)** + flash blanco de `0.06s` → corte a negro con estática muerta.
- **Animación R15+ a generar (`Kill_StompCrush`):** *"a giant heavy monster looks straight down at the floor, raises its right leg high up in the air and stomps down brutally with full weight onto the ground"*

---

## 4. Muerte #4 — "El Desgarro" *(Slash & Shadow Drag — Rápida y brutal)*
- **Sensación:** Violencia instantánea tipo slasher mientras intentas escapar corriendo.
- **Coreografía (`3.0s`):**
  1. **`0.00s – 0.40s` (Zarpazo a la Cara):** Sin pausa previa, te corta el rostro con un zarpazo diagonal (`ClawSwipe` acelerado a `1.7x`). En pantalla aparecen **3 líneas diagonales rojas brillantes de garras rasgando el lente** (`ClawSlashUI`) + desaturación casi total.
  2. **`0.40s – 1.20s` (Caída Lateral):** La cámara cae **de costado sobre el concreto (`Roll = 82°`, altura `1.0 stud`)**, visión borrosa (`BlurEffect` sube a `10` y baja a `3` simulando conmoción cerebral). Ves los pies gigantes del dinosaurio acercándose y agachándose frente a tu cara.
  3. **`1.20s – 2.60s` (Arrastre a la Oscuridad):** El dinosaurio te agarra con las manos/mandíbula y la cámara es **arrastrada de costado hacia atrás por el suelo** alejándose de la luz del pasillo hacia las sombras negras mientras su rostro permanece a `3 studs` mirándote sin parpadear.
  4. **`2.60s – 3.00s` (Fade a Oscuridad Total):** La luz desaparece completamente mientras se oye un último crujido seco.
- **Animación R15+ a generar (`Kill_GrabDragBack`):** *"a crouching predator monster reaches down to the ground with both hands, grabs something heavy on the floor and walks backward dragging it across the ground"*

---

## 5. Muerte #5 — "El Teatro de Títeres" *(Puppet Twist — Terror Psicológico)*
- **Sensación:** La más perturbadora psicológicamente (contraste extremo entre mascota "feliz" y asesinato frío).
- **Coreografía (`3.6s`):**
  1. **`0.00s – 1.30s` (Inmovilizado ante el Show):** Los tentáculos salen del suelo/boca y te atan los brazos dejándote flotando a `4 studs` mirando al dinosaurio a `8 studs` de distancia. **Él NO te ataca todavía:** se queda bajo el foco **aplaudiendo lentamente y saludando con alegría (`Kill_MascotClap`)** mientras su cabeza tiembla de forma antinatural.
  2. **`1.30s – 2.15s` (Acercamiento Silencioso):** Deja de aplaudir de golpe. Camina dos pasos lentos y pesados directo hasta que su cara llena toda la cámara (`2.4 studs`), ojos completamente inmóviles.
  3. **`2.15s – 2.65s` (Manos en las Sienes + Quiebre):** Coloca sus dos manos grandes a ambos lados de tu cabeza — pausa tensa de `0.3s` → **LA CÁMARA GIRA VIOLENTAMENTE `145°` EN `0.10s`** (`Roll: 0° → 145°`) simulando el quiebre instantáneo de cuello!
  4. **`2.65s – 3.60s` (Corte Seco):** La cámara cae al piso boca abajo (`Roll = 145°`) por `0.5s` viendo sus pies alejarse tranquilamente saludando → corte a pantalla negra `THANKS FOR PLAYING!`.
- **Animación R15+ a generar (`Kill_MascotClap`):** *"a creepy mascot character stands in place clapping its hands slowly and cheerfully like a children show host, then suddenly stops and reaches both hands straight forward"*

---

## 6. Muerte #6 — "La Garganta Abisal" *(Spider Swallow — Claustrofobia Total)*
- **Sensación:** Ser tragado vivo lentamente en el suelo o dentro del conducto de ventilación.
- **Coreografía (`3.3s`):**
  1. **`0.00s – 0.90s` (Acorralado en el Suelo):** Al perder el forcejeo `[E]` (o ser atrapado en el conducto), caes boca arriba mirando el techo rojo/oscuro. El dinosaurio **se agacha sobre ti en 4 patas** (`StalkCrawl` detenido encima tuyo) bloqueando cualquier escape izquierda o derecha.
  2. **`0.90s – 2.20s` (Descenso de la Boca):** Su cabeza desciende **lenta e inexorablemente directo hacia tu rostro** desde `5 studs` hasta `0.8 studs` mientras `FaceControls.JawDrop` abre al máximo `1.0`, la luz roja interna ilumina la garganta y gotas oscuras caen sobre la cámara.
  3. **`2.20s – 2.90s` (Engullido):** La cámara entra completamente dentro de la oscuridad roja de la boca (viñeta circular cerrándose en iris como una garganta estrechándose alrededor de tu visión) mientras los tentáculos rodean todo el campo visual.
  4. **`2.90s – 3.30s` (Cierre):** Cierre total + estática VHS.
- **Animación R15+ a generar (`Kill_LoomOver`):** *"a monster drops low on all fours leaning heavily forward and slowly lowers its head straight down toward the ground as if devouring prey beneath it"*

---

## Arquitectura del "Kill Director" (Selector Inteligente Anti-Repetición)

```mermaid
flowchart TD
    Catch["El monstruo atrapa al jugador"] --> Q1{"¿Dentro de Conducto\no falló forcejeo [E]?"}
    Q1 -->|Sí| K6["Muerte #6: La Garganta Abisal"]
    Q1 -->|No| Q2{"¿Desde Friendly Statue?"}
    Q2 -->|Sí| K5["Muerte #5: Teatro de Títeres"]
    Q2 -->|No| Q3{"¿Jugador sin Estamina (<15%)?"}
    Q3 -->|Sí| K3["Muerte #3: El Martillo (Stomp)"]
    Q3 -->|No| Q4{"¿Atrapado por la espalda?"}
    Q4 -->|Sí| K2["Muerte #2: Abrazo Triturador"]
    Q4 -->|No| Pool["Pool Aleatorio Anti-Repetición:\n#1 Festín / #2 Abrazo / #3 Stomp / #4 Desgarro"]
    Pool --> CheckLast["Excluye LastKillId para nunca repetir 2 veces seguidas"]
```

### Teclas Rápidas de Prueba (para probar las 6 muertes al instante)
Cuando lo implementemos en Roblox Studio, podrás disparar **cada una de las 6 muertes** directamente desde el teclado en Playtest:
- **`[1]`** Linterna · **`[Shift]`** Sprint · **`[V]`** 1ª/3ª Persona
- **`[F1]` / `[J]`** → Muerte #1 (*El Festín*)
- **`[F2]` / `[H]`** → Muerte #2 (*El Abrazo Triturador*)
- **`[F3]` / `[B]`** → Muerte #3 (*El Martillo / Stomp*)
- **`[F4]` / `[N]`** → Muerte #4 (*El Desgarro / Slash & Drag*)
- **`[F5]` / `[K]`** → Muerte #5 (*El Teatro de Títeres / Neck Twist*)
- **`[F6]` / `[M]`** → Muerte #6 (*La Garganta Abisal*)

---

## Plan de Implementación Técnica (4 Pasos)
1. **Generar las 5 animaciones R15+ nuevas** con `generate_animation` (`Kill_BearHug`, `Kill_StompCrush`, `Kill_GrabDragBack`, `Kill_MascotClap`, `Kill_LoomOver`) y registrar sus `rbxassetid://...` en `DinoHorrorConfig`.
2. **Crear el módulo `KillDirector`** dentro de `ServerScriptService.DinoHorrorAI` con la lógica contextual + anti-repetición + efectos físicos por variante (tentáculos de barriga en #2, linterna caída en #1/#3, arrastre real de `HumanoidRootPart` en #4).
3. **Ampliar `StarterPlayerScripts.DinoHorrorClient`** con las **6 coreografías de cámara distintas** y los **4 overlays finales únicos** (`ClosingTeeth + VHS`, `ShatteredLensUI`, `ClawSlashBloodUI + Blur`, `BellyDarkness`, `PuppetTwist + ThanksForPlaying`).
4. **Probar y verificar en vivo en Playtest** sin errores en consola.
