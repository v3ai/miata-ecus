# Boards

| Folder | What | Edit it? |
|---|---|---|
| [`daughter/`](daughter/) | The daughterboard, the same for every year. The only place its design is kept | Yes |
| [`mother/`](mother/) | A motherboard for each year range: [1989-95](mother/1989-95/), [1996-97](mother/1996-97/), [1999-2000](mother/1999-2000/), [2001-05](mother/2001-05/) | Yes |
| [`merged/`](merged/) | Both on one PCB, for each year range. Made from the other two folders by `scripts/merged_build.sh` ([how](merged/README.md)) | No: change the halves and build again |
| [`drafts/`](drafts/) | Drafts: the aligned mother and daughterboards for all years (current direction), and four simpler layouts for the 1996-97 one-board ECU. Work in progress, not for ordering | Yes |
| `3dmodels/` | 3D models of the parts KiCad's library has none for, used by all of them | `scripts/models3d_make.py` |

Each board folder is a KiCad project with its fab files in `fab/`. The boards as ordered in November 2026 are in
[`ordered-boards/2026-11/`](../ordered-boards/2026-11/), unchanged.
