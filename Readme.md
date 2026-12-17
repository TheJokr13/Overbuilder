# Overbuilder
A first-person sandbox building game made with **Unreal Engine 5.7** (Blueprints only). You collect building pieces from crates, pick them from a hotbar, preview them on a grid, rotate and scale them, then place or delete them.

---

## Game Purpose & Features

The goal of the project is a small sandbox where the player gathers building pieces in a blockout level and uses them to build structures freely.

### Key Gameplay Mechanics
- **First-person controls**: walk, jump and mouse/gamepad look (Enhanced Input, based on the UE5 First Person template).
- **Build mode** (`IA_BuildMode`):
  - Toggle build mode on and off.
  - Cycle the selected hotbar slot with `IA_NextItem` / `IA_PreviousItem`.
  - A preview actor follows the aim point and turns green (`M_ValidPlacement`) or red (`M_InvalidPlacement`) depending on whether the spot is free.
  - Rotate the piece before placing it (`IA_RotateInput`).
  - Change the piece's size between preset scales (`IA_SizePlus` / `IA_SizeMinus`).
  - Place the piece (`IA_PlaceDown`), which uses one item from the active slot.
  - Delete a placed piece (`IA_DeleteBlock`).
- **Pickups**: crates in the level (`BP_PickupItem`) each give a fixed item and quantity when the player interacts with them (`IA_Interact`).
- **Hotbar**: 9 slots showing each item's icon and count, with the active slot highlighted.
- **Context hints**: the HUD shows different control hints in normal mode and in build mode.
- **Blockout level**: `Lvl_FirstPerson`, built from prototype meshes, with a map asset and 8 crates (2 of each item).

### Items
Items are defined in the data table `DT_Items` (row struct `F_ItemData`):

| Row | Item | Mesh |
|---|---|---|
| `BWR` | Brick wall (red) | `SM_ChamferCube` |
| `CWG` | Cement wall (grey) | `SM_Cube` |
| `SLWR` | Stone low wall | Fab scan `Castle_Wall_scuhi_Raw` |
| `WPO` | Wood palisade | Fab scan `Military_Trenches_Wall_Wood_02` |

Each row holds an ID, display name, hotbar icon, world mesh, build mesh, max stack (64) and an `IsBuildable` flag. To add a new building piece, add a row.

---

## Short Technical Documentation

### 1. Overall Project Architecture
Everything is in Blueprints. The data flows like this:

`DT_Items` (item definitions) → `BPC_Inventory` (what the player holds) → `WBP_HUD` (what the player sees), with `BP_FirstPersonCharacter` driving input, traces and spawning.

| Asset | Role |
|---|---|
| `BP_FirstPersonCharacter` | Player pawn. Handles input, build mode, the placement trace, preview updates, rotation/scale, spawning and deleting pieces, picking up crates, and refreshing the HUD. |
| `BPC_Inventory` | Actor component on the character. Holds the `Slots` array (`F_InventorySlot`: `ItemID` + `Quantity`) and the active slot index. Exposes `AddItem` and `PlaceItem`. |
| `BP_BuildPreview` | Ghost actor shown in build mode. Has no collision; `SetPreviewValid` swaps the green/red material; `UpdatePreviewMesh` sets the mesh from the selected item. |
| `BP_BuildObject` | A placed building piece. Spawned with its `ItemID` (exposed on spawn), reads its mesh from `DT_Items`, and checks for support underneath (`CheckHasSupport`). |
| `BP_PickupItem` | Crate in the level with an `ItemID` and `Quantity`. |
| `WBP_HUD` | Hotbar (9 slots) and control hints: `RefreshHotbarUI`, `UpdateActiveSLot`, `UpdateControlsDisplay`. |
| `BP_FirstPersonGameMode` / `BP_FirstPersonPlayerController` | Set the pawn and controller; the controller adds `IMC_Default` and `IMC_MouseLook`. |
| `BP_Ground` | Large scalable ground blocks used in the blockout. |
| `BP_WorldItem` | Earlier prototype of a placed piece (physics + stability check). Not used in the level at the moment. |

### 2. Placement
- While in build mode, the character traces from the camera every tick to find the aim point and surface normal.
- The location is snapped to a grid (`GridSize`), then rotation (`PreviewRotation`) and the selected scale (`SizeScales`) are applied.
- `CanPlaceObject` uses a box trace at the target transform to check for overlaps; the result drives the preview colour and whether placing is allowed.
- On place, the character spawns `BP_BuildObject` with the item's ID and removes one item from the active slot.

### 3. Inventory and HUD
- Interacting with a crate calls `AddItem` on `BPC_Inventory`, which stacks into a matching slot or fills an empty one, up to the item's `MaxStack`.
- Placing calls `PlaceItem`, which lowers the count and empties the slot at zero.
- After each change the character calls `RefreshHotbarUI` so the icons and counts stay in sync.

### 4. Materials and Art
- Prototype pieces use the template's grid materials.
- The two Fab scan walls use `M_ScanSurface` (base colour, normal, roughness, AO) through `MI_StoneWall` and `MI_WoodPalisade`. Their 8K textures are capped at 2048 in-engine.
- Raw source files (`.glb`, `.fbx`, `.blend`) live in `SourceArt/` and are not committed.

### 5. Main Technical Choices
- **Blueprints only**, for fast iteration and easy UMG integration.
- **Data-driven items**: one data table describes every item, so the inventory, HUD and placement code never hard-code item types.
- **Inventory as a component** (`BPC_Inventory`) instead of variables on the character.
- **Enhanced Input** with one input action per verb.

### Known Limitations / Next Steps
- Most build logic still lives in `BP_FirstPersonCharacter`; moving it into a builder component would mirror `BPC_Inventory`.
- The hotbar uses nine hand-placed slot widgets; a reusable slot widget would remove the duplication.
- Crates give a fixed item; there are no random drops yet.
- `BP_WorldItem` duplicates part of `BP_BuildObject` and should be merged or removed.

---

## AI Statement of Intent

### Overview
During the development of this project, Artificial Intelligence tools (specifically Large Language Models) were utilized as a collaborative assistant to accelerate problem-solving, clarify technical concepts, and optimize blueprint architecture.

> **Important Statement**: AI was used partly as a technical advisor and brainstorming facilitator to streamline implementation, and partly as an assistant in debugging and repetitive tasks clearing. The AI **did** perform few parts of the work in my place, but nearly every system, blueprint, logic flow, lootbox/hotbar interaction, and asset configuration was implemented, tested, and fully comprehended by myself.

---

### 1. Tools Used
- **Claude AI**: Used for technical guidance, Blueprint architecture planning, mathematical formula verification (location/rotation offsets), inventory/hotbar array management, and UI workflow optimization within Unreal Engine 5.

---

### 2. Where AI Was Used
AI assistance was integrated across the following areas:
- **UI Architecture & Hotbar Management**: Designing the logic for dynamic hotbar slot highlighting (`UpdateActiveSlot`), state updates for adding/placing/emptying slots (`UpdateSlotState`), and context-based control toggles (`UpdateControlsDisplay`).
- **Blueprint Architecture plans**: Planning modular interaction systems and data flow between `BP_Crate`, player inventory arrays, and HUD elements.
- **Troubleshooting & Debugging**: Resolving Blueprint execution flow issues, variable reference passing, loot item state sync,  material opacity/color setting issues, etc...
- **Documentation**: Structuring and refining technical explanations for this README file.

---

### 3. Why AI Was Used
- To speed up technical research regarding Unreal Engine 5 API, UMG best practices, and actor interaction mechanics.
- To serve as a sounding board for architectural decisions (e.g., deciding whether to store container inventory data inside individual `BP_Crate` instances or a central manager).
- To overcome technical roadblocks quickly without spending hours browsing outdated forum threads.

---

### 4. How AI Was Used
- **Prompt-Based Technical Inquiries**: Asking specific questions such as *"How do I highlight a specific slot in an Horizontal Box in UMG based on an integer index?"*, *"How do I update hotbar slot icons when an item is added or placed?"*, or *"How to toggle UI visibility based on a boolean state?"*.
- **MCPs for automation of asset creation and implementation**: Assets are created using Blender MCP, and implemented using EngineWire for Unreal connection. 
- **Code & Logic Review**: Describing planned Blueprint node chains to verify logic correctness before implementation.
- **Iterative Refinement**: Using AI feedback to break complex features down into step-by-step implementation phases.

---

### 5. Benefits Obtained
- **Accelerated Learning**: Gained a deeper understanding of Unreal Engine 5 UMG functions, variable promotion, event-driven communication between Character, Lootbox Crates, and HUD.
- **Cleaner Blueprint Architecture**: Avoided redundant code by implementing modular functions rather than cluttering the Event Graph.
- **Improved UI/UX & Gameplay Mechanics**: Developed a cleaner and more responsive HUD through structured UI design guidelines and seamless hotbar state updates.

---

### 6. Limitations Encountered
- **Visual Blueprint Context**: AI models operate on text and cannot directly "see" Unreal Engine Blueprint graphs or editor windows. All node setups had to be translated verbally or via screenshots, requiring precise technical communication.
- **Outdated API References**: Occasionally, AI tools suggested legacy Unreal Engine 4 methods (e.g., legacy input bindings) that had to be manually adapted to Unreal Engine 5's Enhanced Input System.
- **No Direct Execution**: The AI could only explain *how* to build something; the manual execution, node wiring, testing, and debugging remained 100% my responsibility.

### Verification & Understanding Statement
All logic, Blueprint nodes, functions, and systems present in this project have been built, thoroughly tested, verified, and fully understood. I am completely capable of explaining, modifying, or extending any part of the codebase independently.
