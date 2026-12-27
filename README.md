# Purple Dinosaur Mascot Horror — Blender 3D + Roblox Studio World

🕹️ **[Abrir Visor 3D Interactivo en el Navegador (`index.html`)](https://calebcondor.github.io/barney-horror-roblox-blender/)** — Rota 360°, apunta la linterna con el mouse y prueba las 6 animaciones (incluyendo los 6 tentáculos y cámara 1ª persona).

Proyecto completo de mascota de terror (dinosaurio morado) separado en **2 carpetas principales** + visor web `index.html`:

## Estructura del Repositorio

### 1. [`01-barney-blender-renders/`](./01-barney-blender-renders/)
Incluye **AMBAS versiones 3D en Blender 5.3**:
- **Versión Exacta de Roblox en Blender (1:1 con el Barney de Roblox Studio):**
  - `exports/Barney_RobloxExact.blend` — Escena completa de Blender 5.3 con los **15 MeshParts exactos de Roblox** (38,400 vértices, 44,425 triángulos), sus **30 texturas PBR empaquetadas** (`ColorMap` + `RoughnessMap`), **rig R15 + 77 huesos** (incluyendo 24 huesos de dedos, `Jaw_Lower` y **6 tentáculos orgánicos articulados** de garganta) y **6 acciones de terror**
  - `exports/Barney_RobloxExact_Rigged.fbx` — Exportación FBX rigged con texturas embebidas
  - `blender_scripts/05_import_exact_roblox_barney.py` — Script de ensamblaje, rigging, tentáculos y render
- **Versión Esculpida Procedural en Blender:**
  - `exports/PurpleDinoMascot.blend` y `exports/PurpleDinoMascot_RobloxR15.fbx`
  - `blender_scripts/01..04_*.py` — Scripts reproducibles de modelado, rigging, animación y exportación

| Barney Exacto (Cuerpo Completo) | Barney Exacto (Rostro PBR) | Jumpscare con 6 Tentáculos | Vista Trasera |
|---|---|---|---|
| ![Exact Full](./01-barney-blender-renders/renders/roblox_exact_full.png) | ![Exact Face](./01-barney-blender-renders/renders/roblox_exact_face_closeup.png) | ![Exact Devour](./01-barney-blender-renders/renders/roblox_exact_tentacle_devour.png) | ![Exact Back](./01-barney-blender-renders/renders/roblox_exact_back_tail.png) |

| Esculpido Procedural — Rostro | Esculpido — Cuerpo | Agarre con Tentáculos | Trampa Estatua |
|---|---|---|---|
| ![Face](./01-barney-blender-renders/renders/sculpt_face_closeup_v4.png) | ![Full](./01-barney-blender-renders/renders/sculpt_full_v4.png) | ![Tentacles](./01-barney-blender-renders/renders/pose_06_tentacle_grab.png) | ![Statue](./01-barney-blender-renders/renders/pose_08_friendly_statue.png) |

---

### 2. [`02-roblox-world/`](./02-roblox-world/)
Mundo jugable de **Roblox Studio (`Barney (beta)`, PlaceId `129673815732405`)** con **15 animaciones R15+ publicadas**, **6 muertes únicas** con Kill Director anti-repetición, **6 tentáculos Bézier orgánicos**, linterna aturdidora, conducto de gateo, sprint con estamina y cámara alternable **1ª / 3ª persona (`[V]`)**:
- `src/` — Scripts Luau exactos del mundo (`DinoHorrorConfig`, `DinoHorrorAI`, `DinoHorrorClient`, `FlashlightToggle`, `FlickerLights`) + `BuildHorrorArena.command.luau` (Command Bar builder para reconstruir la arena, iluminación, waypoints y linterna)
- `screenshots/` — Capturas en vivo desde 1ª persona y 3ª persona cinematográfica
- `docs/` — Planes de diseño y `place_metadata.json`

| 1ª Persona — El Festín | 1ª Persona — Abrazo Triturador | 3ª Persona — El Festín | 3ª Persona — El Martillo |
|---|---|---|---|
| ![1st Devour](./02-roblox-world/screenshots/pov_1st_classic_devour.jpg) | ![1st Belly](./02-roblox-world/screenshots/pov_1st_belly_hug.jpg) | ![3rd Devour](./02-roblox-world/screenshots/pov_3rd_classic_devour.jpg) | ![3rd Stomp](./02-roblox-world/screenshots/pov_3rd_stomp_crush.jpg) |

### Controles de Prueba en Roblox Studio
- **`[Shift]`** Sprint con Estamina · **`[V]`** Alternar 1ª / 3ª Persona · **`[1]`** Linterna (apunta a los ojos para aturdir)
- **6 Muertes Únicas:** **`[J]`** El Festín · **`[H]`** Abrazo Triturador · **`[B]`** El Martillo (Stomp) · **`[N]`** El Desgarro · **`[K]`** Teatro de Títeres · **`[M]`** Garganta Abisal
- **Habilidades:** **`[T]`** Tentacle Grab (mash **`[E]`** para escapar) · **`[F]`** Friendly Statue · **`[C]`** Claw Swipe · **`[R]`** Stun Recoil · **`[P]`** Congelar IA
