# Purple Dinosaur Mascot Horror — Blender 3D + Roblox Studio World

Proyecto completo de mascota de terror (dinosaurio morado) separado en **2 carpetas principales**:

## Estructura del Repositorio

### 1. [`01-barney-blender-renders/`](./01-barney-blender-renders/)
Modelo 3D esculpido en **Blender 5.3** con Voxel Remesh, rig R15 + 51 huesos custom (mandíbula dislocable, barriga respiratoria, ojos, garras, cola articulada y 5 tentáculos retráctiles), 9 acciones animadas y renders EEVEE:
- `exports/PurpleDinoMascot.blend` — Escena completa de Blender 5.3
- `exports/PurpleDinoMascot_RobloxR15.fbx` — Exportación Skinned Mesh compatible con Roblox R15
- `renders/` — Renders del rostro, cuerpo completo y poses de terror
- `blender_scripts/` — Scripts reproducibles de modelado, rigging, animación y exportación

| Rostro Esculpido | Cuerpo Completo | Agarre con Tentáculos | Trampa Estatua |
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
