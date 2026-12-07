"""Download only the images needed for your 4-MoA/16-compound/DMSO subset,
for plates you haven't already downloaded -- without pulling each plate's
full ~800MB zip.

Uses HTTP range requests (via the `remotezip` package) to read just the
zip's directory listing and extract only the specific DAPI/Tubulin/Actin
files for wells in the curated metadata, for each plate that:
  - is NOT one of the 12 plates you already have under --existing_root
  - DOES contain at least one of your 16 target compounds (not a
    DMSO-only plate -- those add replicate DMSO wells but no new signal
    for the compounds you're trying to get more replicates of)

Each plate's images are saved flat under --out\\images_<plate_id>\\ (same
layout as the source zip), ready to run through your existing
illum.cppipe + analysis.cppipe CellProfiler pipelines -- this script only
downloads raw images, it does not run CellProfiler.

Run:  python filtered_download.py --dry_run     (see what would be downloaded first)
      python filtered_download.py                (actually download)
Needs: pip install pandas remotezip requests
"""
import argparse
from pathlib import Path

import pandas as pd
from remotezip import RemoteZip

p = argparse.ArgumentParser()
p.add_argument("--curated", default=r"D:\BamH1\BamH1_workshop_cellimaging\BBBC021_moa_ge4_compounds_with_DMSO.csv")
p.add_argument("--existing_root", default=r"F:\BamH1",
                help="folder containing your already-downloaded measurements_* plate folders")
p.add_argument("--base_url", default="https://data.broadinstitute.org/bbbc/BBBC021")
p.add_argument("--out", default=r"D:\BamH1\remaining", help="where to save images_<plate_id> folders")
p.add_argument("--dry_run", action="store_true", help="list what would be downloaded, don't fetch anything")
args = p.parse_args()

EXISTING_ROOT, OUT = Path(args.existing_root), Path(args.out)

curated = pd.read_csv(args.curated)
curated = curated.drop_duplicates(["Image_Metadata_Plate_DAPI", "Image_Metadata_Well_DAPI"])

already_downloaded = {d.name.removeprefix("measurements_") for d in EXISTING_ROOT.glob("measurements_*")}
print(f"Skipping {len(already_downloaded)} already-downloaded plate(s): {sorted(already_downloaded)}")

non_dmso = curated[curated["Image_Metadata_Compound"] != "DMSO"]
plates_with_target_compound = set(non_dmso["Image_Metadata_Plate_DAPI"].unique())
all_plates = set(curated["Image_Metadata_Plate_DAPI"].unique())
dmso_only_plates = all_plates - plates_with_target_compound

to_download = sorted(plates_with_target_compound - already_downloaded)
print(f"{len(dmso_only_plates)} DMSO-only plate(s) skipped (no target compound).")
print(f"{len(to_download)} plate(s) to download: {to_download}")

CHANNEL_COLS = [("Image_FileName_DAPI",), ("Image_FileName_Tubulin",), ("Image_FileName_Actin",)]

total_files, total_bytes = 0, 0
for plate_id in to_download:
    plate_rows = curated[curated["Image_Metadata_Plate_DAPI"] == plate_id]
    filenames = sorted(set(plate_rows["Image_FileName_DAPI"]) |
                         set(plate_rows["Image_FileName_Tubulin"]) |
                         set(plate_rows["Image_FileName_Actin"]))
    members = [f"{plate_id}/{fn}" for fn in filenames]

    url = f"{args.base_url}/BBBC021_v1_images_{plate_id}.zip"
    dest = OUT / f"images_{plate_id}"

    print(f"\n{plate_id}: {len(plate_rows)} wells, {len(members)} files "
          f"(DAPI+Tubulin+Actin) from {url}")

    if args.dry_run:
        total_files += len(members)
        continue

    dest.mkdir(parents=True, exist_ok=True)
    with RemoteZip(url) as z:
        info_by_name = {i.filename: i for i in z.infolist()}
        missing = [m for m in members if m not in info_by_name]
        if missing:
            print(f"  WARNING: {len(missing)} file(s) not found in zip, e.g. {missing[:3]}")
        present = [m for m in members if m in info_by_name]
        plate_bytes = sum(info_by_name[m].file_size for m in present)
        print(f"  Downloading {len(present)} files, ~{plate_bytes / 1e6:.0f} MB "
              f"(vs. {z.infolist()[0].file_size and 'full zip much larger' or ''})")
        for member in present:
            z.extract(member, path=dest)
        # Flatten: extract() recreates the "<plate_id>/" subfolder; move files up.
        sub = dest / plate_id
        if sub.exists():
            for f in sub.iterdir():
                f.rename(dest / f.name)
            sub.rmdir()
        total_files += len(present)
        total_bytes += plate_bytes

if args.dry_run:
    print(f"\n[dry run] Would download {total_files} files total across {len(to_download)} plates.")
else:
    print(f"\nDownloaded {total_files} files, ~{total_bytes / 1e6:.0f} MB total, "
           f"across {len(to_download)} plates, into {OUT}\\images_<plate_id>\\")
    print("Next step: run illum.cppipe then analysis.cppipe on each images_<plate_id> "
           "folder to produce measurements_<plate_id> CSVs, then re-run build_well_vectors.py.")
