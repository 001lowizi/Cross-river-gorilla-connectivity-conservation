# Environment setup report

**Date:** 25 November 2026
**Scope:** Investigate and resolve the reported `pyproj` / `rasterio` / `rioxarray` import blocker in the shared root virtual environment, without bypassing Windows security or unnecessarily modifying the user's environment.

## 1. Summary

**Resolved — no environment rebuild was required.** The previously reported Windows Application Control (App Control, formerly WDAC) DLL block no longer reproduces. The existing root virtual environment now passes all required import, CRS-transform and raster read/write smoke tests. No security setting was changed, no packages were reinstalled, and no new environment was created.

## 2. Background

The Stage-1 data feasibility report (`data_feasibility_report.md`, §7) recorded that on 22 November 2026 `pyproj`, `rasterio` and `rioxarray` failed to import in the root venv with errors indicating that Windows Application Control had blocked required extension-module DLLs (`.pyd` files), even though `pip show` reported the packages installed.

## 3. Diagnostics performed (25 November 2026)

### 3.1 Import tests

| Package | Version | Import test |
|---|---|---|
| `pyproj` | 3.8.0 | **OK** |
| `rasterio` | 1.5.2 | **OK** |
| `rioxarray` | 0.23.0 | **OK** |
| `geopandas` | 1.2.0 | **OK** |
| `numpy`, `pandas`, `matplotlib`, `requests`, `pyogrio`, `shapely` | present | OK |
| `pystac_client`, `planetary_computer`, `fiona` | not installed | not needed for the approved workflow (see §5) |

The exact DLLs named in the 22 November failure (`pyproj\_network...pyd`, `rasterio\_base...pyd`) both exist on disk and import successfully.

### 3.2 Windows security state (read-only inspection)

Collected with `Get-CimInstance Win32_DeviceGuard` and `winreg` reads — observation only, nothing was modified:

| Setting | Value | Meaning |
|---|---|---|
| `CodeIntegrityPolicyEnforcementStatus` | `2` | App Control/CI policy **is being enforced** (not disabled) |
| `UsermodeCodeIntegrityPolicyEnforcementStatus` | `2` | user-mode enforcement on |
| `CI\Policy\VerifiedAndReputablePolicyState` | `1` | "Verified and Reputable" (Smart App Control) **on** |
| `CI\Policy\SAC_PreviousState` | `2` | SAC was previously in a different state (i.e. it has toggled) |
| `CI\Policy\SAC_EnforcementReason` | `1` | enforcement enabled at boot/policy refresh |
| `CI\Policy\EmodePolicyRequired` / `SkuPolicyRequired` | `0` | no enterprise EMode/Sku policy overlay |

OS build: Windows 11 `26200`.

### 3.3 Signature / MOTW inspection of the blocked files

- `rasterio\_base.cp312-win_amd64.pyd`: exists, size 531,604 bytes, **Authenticode status = NotSigned** (normal for pip wheels), and **no `Zone.Identifier` alternate data stream** (no Mark-of-the-Web).
- Same for the inspected `pyproj` `.pyd` files.

**Conclusion about root cause:** Windows "Verified and Reputable" enforcement blocks *unsigned* code that also carries Mark-of-the-Web (i.e. freshly downloaded/untrusted files). The 22 November failure was consistent with the `.pyd` files still carrying MOTW at that moment (e.g. after a fresh `pip install` or file restore). By 25 November the MOTW is absent, so the same policy lets them load. The policy itself is unchanged and still enforcing — the inputs changed.

This explains why the problem "disappeared" without any action: it was a transient trust-state issue on the binary files, not a package incompatibility or missing DLL.

## 4. Smoke tests run (all passed)

Executed with the root interpreter (`C:\Users\lowizi\Desktop\flood project\.venv\Scripts\python.exe`, Python 3.12.10):

1. **CRS transform (pyproj):** `Transformer.from_crs("EPSG:4326", "EPSG:32632")` → correct easting/northing.
2. **Vector reproject (geopandas):** `to_crs("EPSG:32632")` area check on a known box → 122,280,754.3 m² (matches expectation).
3. **Raster round-trip (rasterio):** write 10×10 `uint16` GeoTIFF in EPSG:32632 → read back identical array, CRS preserved.
4. **Library versions:** rasterio 1.5.2, pyproj 3.8.0, GDAL 3.12.2, shapely 2.2.0 (GEOS 3.14.1, `shapely.concave_hull` available).

Both Stage-2 notebooks (`01_build_working_boundaries.py`, `02_sentinel2_readiness_pilot.py`) have since run end-to-end on this environment, which is the real operational proof.

## 5. Decisions taken

1. **Kept the root venv as the project environment.** No clean/project venv was created and no packages were reinstalled — the environment works, and the task explicitly says not to modify the user's working environment unnecessarily.
2. **Did not bypass or weaken any security control.** No policy edits, no unblocking, no `Set-ExecutionPolicy` changes, no MOTW stripping.
3. **Did not add `pystac-client` / `planetary-computer`.** The pilot uses plain `requests` against the Planetary Computer STAC API and SAS-sign endpoint instead, so the shared environment stays untouched. If the project later prefers those helpers, install them deliberately and record the addition in `requirements.txt`.
4. **No CDSE credentials exist** in this workspace (the root `.env` holds only WEKEO/CDS/EWDS keys), so the pilot obtains pixels via Planetary Computer signed URLs; this is documented in the pilot report and the decision log.

## 6. Residual risk and what to do if it recurs

The block can recur whenever unsigned `.pyd`/`.dll` files gain Mark-of-the-Web (re-downloading wheels, restoring from archive, syncing tools). If imports fail again with an App Control error:

1. **Do not** disable Smart App Control, weaken the CI policy, or strip MOTW to force execution.
2. Re-run the import test — if it passes after a simple retry/reinstall of the package from PyPI (which re-verifies and re-writes the files), the transient MOTW cause is confirmed.
3. If it persists, create a **project-specific venv** (e.g. `.venv-project`) from `requirements.txt` and test there, rather than altering system security or the shared environment.
4. If unsigned binaries remain blocked system-wide, the honest fallback is a **Conda-forge environment** (its binaries are signed/reputable in the same way wheels are not guaranteed to be) or an admin-managed allow-list — both are IT-policy decisions, not something to work around locally.
5. Record whatever was done in this file.

## 7. Environment instructions (current, for README)

```powershell
# from the workspace root
.\.venv\Scripts\python.exe -c "import pyproj, rasterio, rioxarray, geopandas; print('geospatial stack OK')"
.\.venv\Scripts\python.exe "habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/01_build_working_boundaries.py"
.\.venv\Scripts\python.exe "habitat conservation/cross-river-gorilla-forest-connectivity/notebooks/02_sentinel2_readiness_pilot.py"
```

Expected output of the first command: `geospatial stack OK`. No Conda environment and no extra package installation is required for the current stage.

---

## 8. Rebuild on the current machine (27 November 2026)

The workspace was moved to a new machine, so §7's interpreter path no longer exists. Per §6.3 the honest action was a **project workspace venv**, not a security change.

| Item | Value |
|---|---|
| Python | **3.10.11** (installed via winget, user scope, `%LocalAppData%\Programs\Python\Python310`) |
| Venv | `<workspace root>\.venv` (same relative location §7 prescribes) |
| Declared dependencies | `requirements.txt` — 25 entries derived from the imports actually present in `src/`, `notebooks/`, `tests/` + documented Stage-3 needs (`scikit-learn`, `rioxarray`, `netCDF4`, `ipykernel`, `pytest`) |
| Exact versions | `requirements-lock.txt` — 76 frozen packages from `pip freeze` |
| Not installed (deliberately) | `pystac-client`, `planetary-computer` (D4 keeps plain `requests`) |
| Recreate | `python -m venv .venv` then `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` |

**Smoke tests (all passed, run 27 November 2026):**

1. `import pyproj, rasterio, rioxarray, geopandas` → `geospatial stack OK` (rasterio 1.4.4 / GDAL 3.10.3, pyproj 3.7.1, geopandas 1.1.4, rioxarray 0.19.0).
2. `Transformer.from_crs("EPSG:4326","EPSG:32632")` → (168865.0, 830155.1) for the test point.
3. GeoPandas reprojection area check on a known box → 1,260,954 m² (matches expectation for the test geometry).
4. Raster round-trip: 10×10 `uint16` GeoTIFF in EPSG:32632 → read back identical, CRS preserved.
5. `pip check` → `No broken requirements found.`

**Windows security state:** inspected read-only. No policy was disabled, no file was unblocked, no MOTW was stripped, no execution policy changed — §6 remains in force. The App Control/Smart-App-Control DLL block did **not** reproduce on this machine; if it does, follow §6 (retry/reinstall from PyPI first, then a project venv, then IT policy — never weaken controls).

**Known reproducibility defects (not environment issues):**

- The historic `cpython-312` cache files are incompatible with the current Python 3.10 environment. They were not loaded or executed.
- The reconstructed preprocessing, completion and figure helpers pass all 30 available source tests. The missing per-product catalogue, historical manifests and reference scripts/outputs still block full replay. See `classification_readiness_report.md` §5 for the offline verification command and its scope.
