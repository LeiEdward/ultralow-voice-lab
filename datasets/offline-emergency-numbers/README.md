# Offline Emergency & Mountain Rescue Numbers Dataset (MIT)

When cellular towers fail or you hike across borders with no SIM card, online reverse-geocoding APIs fail. A phone or smartwatch still has raw WGS84 latitude and longitude directly from GNSS satellites.

This MIT-licensed dataset covers **16 mapped countries and regions plus an international GSM `112` fallback (17 records total)** with compact ray-casting geographic polygons and **outdoor / mountain rescue dialing nuances** that generic phone lists often miss:

- **Japan (`JP`)**: Mountain search and rescue is coordinated by prefectural police (`110`), while medical and fire emergencies dial `119` and maritime emergencies dial `118`.
- **Switzerland (`CH`)**: Alpine helicopter rescue connects directly via Rega (`1414`), alongside medical (`144`) and EU `112`.
- **Austria (`AT`)**: Alpine mountain rescue (`Bergrettung`) connects directly via `140`.
- **Taiwan (`TW`)**: Fire, ambulance, and mountain search and rescue dial `119`, with cross-carrier / zero-SIM fallback via `112`.
- **United Kingdom (`GB`)**: Dial `999` or `112` and request Police, then Mountain Rescue.

## Files

| File | Purpose |
| :--- | :--- |
| [`emergency_numbers.json`](./emergency_numbers.json) | 16 mapped regions + international `112` fallback (17 records) with WGS84 polygons |
| [`schema.json`](./schema.json) | JSON Schema (Draft 2020-12) for CI validation |
| [`resolver.py`](./resolver.py) | Zero-dependency Python 3.10+ ray-casting resolver & CLI |
| [`resolver.ts`](./resolver.ts) | Zero-dependency TypeScript ray-casting resolver |
| [`test_resolver.py`](./test_resolver.py) | Automated tests across 20 coordinate cases (19 landmarks + Pacific fallback), boundary edges, invalid inputs & schema validation |

## Quick Usage

### CLI (Python)

```bash
python3 datasets/offline-emergency-numbers/resolver.py 23.4700 120.9573
```

### Python

```python
from resolver import resolve_by_coordinates

record = resolve_by_coordinates(45.9766, 7.6586)  # Matterhorn / Zermatt
print(record["isoCode"], record["primary"]["number"], record["primary"]["service"])
# -> CH 1414 Rega Alpine Air Rescue
```

### TypeScript

```ts
import dataset from "./emergency_numbers.json";
import { resolveEmergencyRegion } from "./resolver";

const region = resolveEmergencyRegion(35.3606, 138.7274, dataset);
console.log(region.isoCode, region.primary.number); // JP 119 (mountain SAR: 110)
```

### Run Verification Tests

```bash
python3 -m unittest discover -s datasets/offline-emergency-numbers -v
```

## Contributing New Countries

Pull requests adding more countries, islands, or verified mountain-rescue hotlines are welcome! Please:
1. Keep polygons concise and ordered with smaller enclaves/states before surrounding territories (e.g., `SG` before `MY`, `CH` before larger Alpine neighbors).
2. Add at least one landmark or peak coordinate test case in `test_resolver.py`.
3. Cite an official national rescue agency or government source in your PR description.

> **Disclaimer**: Coarse polygons are designed for fast, zero-dependency offline hints on phones, smartwatches, and embedded devices. Near international borders, always verify local dialing instructions and fall back to GSM `112` when outside home-carrier coverage.
