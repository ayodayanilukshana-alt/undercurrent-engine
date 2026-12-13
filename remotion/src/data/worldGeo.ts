export interface GeoFeature {
  id: string;
  name: string;
  polygons: [number, number][][];
  center: [number, number];
}

export interface GeoCity {
  id: string;
  name: string;
  coords: [number, number]; // [lon, lat]
}

// Offline simplified world landmasses (Natural Earth inspired) + key documentary hubs.
export const WORLD_FEATURES: GeoFeature[] = [
  {
    id: "north_america",
    name: "North America",
    center: [-100, 45],
    polygons: [[
      [-168, 65], [-160, 71], [-136, 69], [-125, 72], [-95, 74], [-78, 70], [-60, 62],
      [-54, 47], [-67, 45], [-75, 36], [-81, 25], [-90, 29], [-97, 26], [-96, 19],
      [-87, 21], [-83, 10], [-78, 8], [-85, 11], [-94, 15], [-105, 20], [-112, 28],
      [-122, 37], [-125, 48], [-137, 58], [-152, 60], [-166, 60], [-168, 65],
    ]],
  },
  {
    id: "south_america",
    name: "South America",
    center: [-60, -15],
    polygons: [[
      [-78, 9], [-71, 12], [-61, 10], [-50, 1], [-35, -6], [-38, -14], [-41, -22],
      [-48, -28], [-54, -34], [-63, -41], [-68, -54], [-73, -53], [-74, -42],
      [-71, -30], [-70, -18], [-77, -12], [-81, -5], [-78, 9],
    ]],
  },
  {
    id: "uk",
    name: "Britain",
    center: [-2, 54],
    polygons: [[
      [-6, 50], [1.5, 51], [1.8, 53], [-1.5, 55.5], [-3, 58.6], [-6.2, 58], [-5.2, 54], [-5.5, 50.5], [-6, 50],
    ]],
  },
  {
    id: "europe",
    name: "Europe",
    center: [12, 50],
    polygons: [[
      [-9, 37], [-9, 43], [-2, 43], [-4, 48], [2, 51], [8, 54], [8, 58], [5, 61],
      [15, 69], [28, 71], [32, 69], [28, 60], [21, 56], [28, 46], [26, 40],
      [20, 38], [16, 38], [12, 42], [9, 44], [3, 42], [-5, 36], [-9, 37],
    ]],
  },
  {
    id: "germany",
    name: "Germany",
    center: [10.4, 51.1],
    polygons: [[
      [6, 47.6], [10, 47.4], [13.5, 48.5], [14.8, 51], [14.2, 53.9], [9.5, 54.8], [7, 53.5], [6, 50.8], [6, 47.6],
    ]],
  },
  {
    id: "france",
    name: "France",
    center: [2.2, 46.5],
    polygons: [[
      [-4.6, 48.4], [2.4, 51], [7.6, 49], [7.2, 44], [3.2, 42.4], [-1.8, 43.3], [-2.2, 47.2], [-4.6, 48.4],
    ]],
  },
  {
    id: "africa",
    name: "Africa",
    center: [20, 4],
    polygons: [[
      [-17, 15], [-13, 28], [-6, 36], [10, 37], [12, 33], [32, 31], [34, 27],
      [43, 12], [51, 11], [41, -2], [40, -15], [35, -26], [28, -33], [18, -34],
      [14, -22], [12, -12], [9, 4], [2, 6], [-8, 5], [-16, 11], [-17, 15],
    ]],
  },
  {
    id: "egypt",
    name: "Egypt & Suez",
    center: [31.5, 27.5],
    polygons: [[
      [25, 31.5], [32.6, 31.3], [34.5, 29.5], [35, 22], [25, 22], [25, 31.5],
    ]],
  },
  {
    id: "asia",
    name: "Asia",
    center: [92, 40],
    polygons: [[
      [28, 41], [35, 36], [36, 30], [44, 13], [59, 22], [56, 26], [62, 25], [68, 23],
      [73, 18], [77, 8], [81, 14], [88, 22], [94, 18], [98, 13], [104, 2], [109, 12],
      [108, 21], [121, 25], [122, 37], [129, 36], [135, 44], [142, 54], [162, 60],
      [178, 66], [140, 73], [100, 76], [70, 72], [55, 68], [45, 45], [28, 41],
    ]],
  },
  {
    id: "india",
    name: "India",
    center: [79, 21],
    polygons: [[
      [68, 24], [74, 34], [80, 31], [88, 27], [96, 28], [93, 22], [88, 22], [80, 13], [77.5, 8], [73, 18], [68, 24],
    ]],
  },
  {
    id: "sri_lanka",
    name: "Sri Lanka",
    center: [80.7, 7.8],
    polygons: [[
      [79.7, 9.7], [80.9, 9.0], [81.8, 7.5], [81.2, 6.0], [80.0, 6.0], [79.6, 7.8], [79.7, 9.7],
    ]],
  },
  {
    id: "japan",
    name: "Japan",
    center: [138, 36],
    polygons: [[
      [130, 32], [136, 34], [141, 38], [145, 44], [141, 45], [137, 39], [132, 34], [130, 32],
    ]],
  },
  {
    id: "australia",
    name: "Australia",
    center: [134, -25],
    polygons: [[
      [114, -22], [123, -16], [136, -12], [143, -11], [149, -20], [153, -28],
      [150, -37], [139, -36], [129, -32], [116, -34], [113, -27], [114, -22],
    ]],
  },
];

export const GEO_CITIES: Record<string, GeoCity> = {
  london: { id: "london", name: "London", coords: [-0.1, 51.5] },
  paris: { id: "paris", name: "Paris", coords: [2.35, 48.85] },
  berlin: { id: "berlin", name: "Berlin", coords: [13.4, 52.5] },
  rotterdam: { id: "rotterdam", name: "Rotterdam", coords: [4.47, 51.9] },
  cairo: { id: "cairo", name: "Cairo", coords: [31.2, 30.0] },
  suez: { id: "suez", name: "Suez", coords: [32.55, 29.97] },
  colombo: { id: "colombo", name: "Colombo", coords: [79.86, 6.92] },
  mumbai: { id: "mumbai", name: "Mumbai", coords: [72.87, 19.07] },
  singapore: { id: "singapore", name: "Singapore", coords: [103.82, 1.35] },
  tokyo: { id: "tokyo", name: "Tokyo", coords: [139.69, 35.68] },
  new_york: { id: "new_york", name: "New York", coords: [-74.0, 40.7] },
  panama: { id: "panama", name: "Panama", coords: [-79.9, 9.1] },
};
