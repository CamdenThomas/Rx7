# 00-CAR/photos - his photographs of the car

*Rev 2026-10-18 · owns: what this folder holds and how a photo is named and recorded. The folder is
out of git (its size; the photos are backed up elsewhere, his word of 2026-10-18); the record of each
photo is the `photos` table in `00-CAR/data` (tidy.md §6), and a part's `photo` column names the one
that shows it.*

**What is here today:** 113 HEIC photographs taken 2026-10-16 (`IMG_2656` to `IMG_2768`), the day
the car was looked at after its breakdown (00-CAR issues K-022, K-025): the bay, the fuse boxes, the
plugs, the Ionic pack in the battery's place - and, since 2026-10-18, their 113 jpg copies, filed as
`photos` rows PX-001 to PX-113 (each row's note names its HEIC). Three are cited by an issue: `IMG_2685`,
`IMG_2757` and `IMG_2758`, the melted WASHER / R.WIPER fuse (K-025). They are unsorted until the
photos table is filled.

**Naming, once filed:** `YYYY-MM-DD_<zone>_<subject>.jpg`, the zone one of 00-CAR `zones` (engine_bay,
front, dash, cabin, doors, cargo, rear, underbody, corners) - for example
`2026-10-16_engine_bay_wideband-tap.jpg`. The HEIC originals stay as they are; a filed photo is a jpg
copy at about 2,000 px on its long side (`sips -s format jpeg -Z 2000` on the Mac), because the
app's export lists jpg, jpeg, png and webp and the phone's WebView cannot show HEIC.

**Every photo is a row:** `photos` (id, file, taken, zone, subject, shows, parts, answers, note) -
`parts` the 00-CAR parts it shows, `answers` the work rows it answers (engine M20, M26, M30, K4,
BD20, CP11; electrical V-115, V-116; luxury B02; or an issue's photo survey, K-001, K-002). A row
of his that asks for a photo says in its brief where to copy it and what to name it; the apply run
files it here and writes the row.

**Take more than you think you need.** Wide shot first, then every connector close enough to read
the wire colours; a tape measure or a ruler in frame whenever a size matters (R11). The factory
harness comes out once and does not come back: before it does, every connector, splice, ground stud
(X-13, X-14, X-15) and bracket gets a photo (electrical V-115, V-116, S1).
