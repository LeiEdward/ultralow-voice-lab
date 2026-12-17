/**
 * Zero-dependency offline emergency & mountain rescue country resolver.
 * Uses WGS84 point-in-polygon ray casting with zero network or geocoding API calls.
 */

export interface EmergencyNumberEntry {
  readonly number: string;
  readonly service: string;
  readonly localizedService: string;
}

export interface EmergencyRegionRecord {
  readonly isoCode: string;
  readonly name: string;
  readonly localizedName: string;
  readonly geoPolygons: ReadonlyArray<ReadonlyArray<readonly number[]>>;
  readonly primary: EmergencyNumberEntry;
  readonly secondary: ReadonlyArray<EmergencyNumberEntry>;
  readonly mountainRescueNote: string;
}

export interface EmergencyDataset {
  readonly schemaVersion: number;
  readonly license: string;
  readonly description?: string;
  readonly defaultIsoCode: string;
  readonly regions: ReadonlyArray<EmergencyRegionRecord>;
}

const EPSILON = 1e-12;

function pointOnSegment(
  lat: number,
  lon: number,
  aLat: number,
  aLon: number,
  bLat: number,
  bLon: number,
): boolean {
  const cross = (lon - aLon) * (bLat - aLat) - (lat - aLat) * (bLon - aLon);
  if (Math.abs(cross) > EPSILON) return false;
  const minLat = aLat <= bLat ? aLat : bLat;
  const maxLat = aLat <= bLat ? bLat : aLat;
  const minLon = aLon <= bLon ? aLon : bLon;
  const maxLon = aLon <= bLon ? bLon : aLon;
  return (
    lat >= minLat - EPSILON &&
    lat <= maxLat + EPSILON &&
    lon >= minLon - EPSILON &&
    lon <= maxLon + EPSILON
  );
}

/**
 * Return true when (lat, lon) lies inside or on an edge/vertex of a simple polygon.
 */
export function pointInPolygon(
  lat: number,
  lon: number,
  polygon: ReadonlyArray<readonly number[]>,
): boolean {
  const n = polygon.length;
  if (n < 3) return false;

  let minLat = Infinity;
  let maxLat = -Infinity;
  let minLon = Infinity;
  let maxLon = -Infinity;
  for (let i = 0; i < n; i++) {
    const pt = polygon[i];
    if (pt.length < 2) return false;
    const pLat = pt[0];
    const pLon = pt[1];
    if (pLat < minLat) minLat = pLat;
    if (pLat > maxLat) maxLat = pLat;
    if (pLon < minLon) minLon = pLon;
    if (pLon > maxLon) maxLon = pLon;
  }
  if (
    lat < minLat - EPSILON ||
    lat > maxLat + EPSILON ||
    lon < minLon - EPSILON ||
    lon > maxLon + EPSILON
  ) {
    return false;
  }

  let inside = false;
  for (let i = 0, j = n - 1; i < n; j = i++) {
    const yi = polygon[i][0];
    const xi = polygon[i][1];
    const yj = polygon[j][0];
    const xj = polygon[j][1];
    if (pointOnSegment(lat, lon, yi, xi, yj, xj)) {
      return true;
    }
    const intersects =
      (yi > lat) !== (yj > lat) &&
      lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi;
    if (intersects) inside = !inside;
  }
  return inside;
}

function getFallbackRegion(dataset: EmergencyDataset): EmergencyRegionRecord {
  if (dataset.regions.length === 0) {
    throw new Error("Dataset contains no regions.");
  }
  return (
    dataset.regions.find((r) => r.isoCode === dataset.defaultIsoCode) ??
    dataset.regions[dataset.regions.length - 1]
  );
}

export function resolveEmergencyRegion(
  latitude: number,
  longitude: number,
  dataset: EmergencyDataset,
): EmergencyRegionRecord {
  const fallback = getFallbackRegion(dataset);

  if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
    return fallback;
  }
  if (latitude < -90 || latitude > 90 || longitude < -180 || longitude > 180) {
    return fallback;
  }

  for (const region of dataset.regions) {
    for (const polygon of region.geoPolygons) {
      if (pointInPolygon(latitude, longitude, polygon)) {
        return region;
      }
    }
  }
  return fallback;
}

export function resolveEmergencyByIso(
  isoCode: string,
  dataset: EmergencyDataset,
): EmergencyRegionRecord {
  const fallback = getFallbackRegion(dataset);
  const normalized = isoCode.trim().toUpperCase();
  return dataset.regions.find((r) => r.isoCode === normalized) ?? fallback;
}
