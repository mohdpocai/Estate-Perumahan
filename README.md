# Estate Perumahan (LP2)

Worker-housing management. Plain HTML + Firebase (Realtime Database + email login). No build step.
Host it with GitHub Pages: Settings → Pages → `main` / root.

## Pages

| File | What it is |
|---|---|
| `index.html` | Main app: **Senarai** (list) and **Pelan** (map). Building details, doors, checklists, defect ticking, one **Hantar rekod bilik ini ke WhatsApp** button per room (no buttons on individual checklist rows), and a building-level defect report. |
| `kerosakan.html` | **Kerosakan**: all defect records, status actions (Mula Tindakan / Selesai), contractor, notes, evidence photos, **Padam rekod**. |
| `ringkasan.html` | **Ringkasan**: only items that are rosak or need replacing. |
| `bilik.html` | **Rekod Bilik**: the page a room's QR code opens. Shows one room and its two forms: Rekod Kelengkapan and Senarai Semak Kerosakan. |
| `elektrik.html` | **Elektrik (kWh)**: monthly meter readings and charges for every Pintu of the Rumah Pekerja blocks (units come from the Pelan). |
| `gambar.html` | Read-only photo viewer opened from the picture links in the WhatsApp report. |
| `config.js` | `WA_NUMBER` and the room report text (shared by `index.html` and `bilik.html`). |
| `qrcode.js` | QR generator (MIT, Kazuhiko Arase). Runs in the browser, no internet needed. |
| `shared.js` / `shared.css` | Code and styles used by `kerosakan.html`, `ringkasan.html` and `bilik.html` (Firebase, login, layouts, photos, defect records). |

In the building detail window, a bar of door chips at the top (Ringkasan, then each door) lets you jump to any door; Sebelum / Seterusnya at the bottom move one door at a time.

`index.html` keeps its own copy of the Firebase/login/defect-record code, so a change to that part must be made in both `index.html` and `shared.js`.

## QR code for every room

Open a building (Senarai or Pelan) → go to a door → **📱 Kod QR bilik ini** to show, **Cetak**, **Simpan gambar** or **Salin pautan**. On the first page of the building window, **Cetak QR semua bilik** prints one A4 sheet of labels (door name + QR) to stick on each door.

- Link format: `bilik.html?l=<layoutId>&b=<buildingId>&d=<door number, from 0>`. It uses the address the main app was opened on, so open the app from the GitHub Pages address before printing.
- **Rekod Elektrik (kWh) on the QR page**: a card below the checklists records this room's reading for the current month (same record the Elektrik page uses). Bacaan lepas is filled from last month (or the meter's bacaan awal). It is saved by the green button and added to the WhatsApp report. Needs the `elektrik` rules in `firebase-rules.json` to be published.
- **No login on the QR page.** It signs in anonymously (Firebase Anonymous sign-in) and shows only that one room: Rekod Kelengkapan and Senarai Semak Kerosakan, plus **Hantar rekod ke WhatsApp**. There are no links, no menu and no logout, so there is nowhere else to go.
- **Rekod Kelengkapan uses two tick boxes per item**: "Bagus" or "Perlu Diganti / Rosak". Ticking one switches the other off; the date and photo fields appear once ticked.
- Anonymous sessions are refused by `index.html`, `kerosakan.html` and `ringkasan.html` (they sign it out and show the login window), so a QR session can never open the main app.
- **WhatsApp number**: set `WA_NUMBER` once in `config.js` (used by both the QR page and the main app) (e.g. `'0123456789'` or `'60123456789'`). Empty = the person chooses the recipient. WhatsApp links cannot attach pictures, so the message carries a link per photo (`gambar.html?p=<photoId>`, a read-only page that opens without login), so on phones the QR page button opens the share sheet with the real pictures attached (the person picks WhatsApp and the recipient); computers without a share sheet fall back to the WhatsApp link. Anonymous access to `photos/<id>` is already covered by `firebase-rules.json`.
- The room page saves **only that room** (`layouts/<l>/elements/<b>/doors/<d>`) and its defect records, so people filling different rooms of one building never overwrite each other. Selesai dates, photos and the Padam/Buka Semula rules behave exactly as in the main app.
- The door is identified by its position. If the last door of a building is removed and a new one added, the old sticker opens the new door. Removed rooms/buildings/layouts show a clear message.

### One-time Firebase setup for the QR pages

1. Firebase console → **Authentication → Sign-in method** → enable **Anonymous**.
2. **Realtime Database → Rules** → paste `firebase-rules.json` → **Publish**. Anonymous users can then read/write only layout names, building id/name, **doors** and **defect records/photos** (by exact id). They cannot list or read buildings, other layouts, or the layout list. Logged-in staff keep full access.

Limit to know: the QR links and page code are public, so anyone who learns a building id and door number can edit that door's records. Keep stickers on doors only, and use **Authentication → Users** / Rules if you need to tighten it later.

## Data flow (Firebase)

```
layoutNames/<layoutId>                      layout names (LP2, LP3, ...)
layouts/<layoutId>/elements/<id>            buildings and roads (doors, checklists, defects live inside)
layouts/<layoutId>/defectLog/<recordId>     permanent defect records (one per report)
photos/<photoId>                            compressed photos (referenced by id)
```

- Tick a defect in a building (`index.html`) → saved on the building **and** copied to `defectLog`.
- `kerosakan.html` reads `defectLog` + the live buildings. Status changes update both.
- Records are never removed automatically: unticking, completing, repeating a defect, or deleting a door/building keeps the record and its photos. Only **Padam rekod** (or deleting a whole layout) removes them.
- When a defect is marked **Selesai** (Kerosakan page or the Status Tindakan dropdown in the building window) you pick the **completion date** (default today; not before the report date, not in the future) and it is automatically **unticked** in the building, ready for the next inspection. Its record stays as a finished repair, with **Buka Semula** if it needs to be reopened.
- A completed defect that happens again (ticked at the next inspection) becomes a **new** record; the old one stays.

## Export PDF (in the app)

**Eksport Semua (PDF)** (menu) and **Eksport PDF Bangunan Ini** build the same report as the monthly PDF (Ringkasan, Senarai penghuni, Rekod bilik with pictures, permanent defect records, plus the Pelan picture for "Semua") as a printable page. The browser print window opens: choose **Simpan sebagai PDF** as the destination. Needs the pictures from Firebase, so it works online only.

## Monthly report and new-month reset

`backup/` + `.github/workflows/monthly-backup.yml`: on the 1st of each month (Malaysia time) GitHub Actions reads Firebase, builds an Excel + PDF report of the previous month, saves it to a Google Drive folder, and (when `CLEAR_AFTER_BACKUP=true`) clears the senarai semak (kelengkapan ticks and Selesai defects; open defects, buildings, residents and `defectLog` stay). Nothing is cleared unless the Drive upload is verified. Setup steps: `backup/SETUP.md`. Self-test: `python backup/test_backup.py`.

## Elektrik (kWh)

`elektrik.html` (menu → ⚡ Elektrik). Uses the same login, layout and buildings as the main app: **every Pintu in a Rumah Pekerja block is one meter/unit**, so adding a block or door in the Pelan adds the unit here automatically.

- **Rekod**: pick month + unit (◀ ▶ to step). Last month's reading fills in by itself; type the new reading and the kWh, charge and block breakdown show live. Optional meter photo. After saving it jumps to the next unit not yet recorded.
- **Ringkasan**: per-building table for the month, totals, Excel (CSV) and PDF (print).
- **Meter**: No. Meter and **Bacaan Awal** per unit. Fill Bacaan Awal once before the first month.
- **Tarif**: block rates (default: first 200 kWh free, 201–300 RM0.35, 301–400 RM0.45, 401+ RM0.55) and the high-usage warning limit (default 450 kWh). Each block is charged at its own rate.

Data: `layouts/<l>/elektrik/{tarif, meter/<unit>, bacaan/<YYYY-MM>/<unit>}`, with `<unit>` = `<buildingId>__<door number from 0>` (same door-by-position rule as the room QR codes). Meter photos go to `photos/<id>`. Logged-in staff only; no rules change needed.

## Navigation

The dropdown at the top-left switches between Senarai, Pelan, Kerosakan, Ringkasan and Elektrik. All pages share one login and one database, so a change in one shows in the others.


## Elektrik (kWh): Excel at month end
Readings are kept in Firebase only for the current month (so everyone sees them and "bacaan lepas" is right). On the 1st the monthly job writes **Elektrik-YYYY-MM.xlsx** to Google Drive (sheets: Rekod, Ringkasan bangunan, Tarif, Gambar meter) next to the Laporan Excel/PDF. After the upload is verified (and `CLEAR_AFTER_BACKUP=true`), that month's readings and meter pictures are removed from Firebase, and each meter's last reading is saved as its **bacaan awal**, so next month starts from the right number.
