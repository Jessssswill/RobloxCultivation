// Bentuk orbit aura pedang es (desain: Assets/SkySword_v10/aura/SkySword_Aura.blend). Cuma matematika, tanpa Instance.
// Satuan: "stud desain" di sepanjang bilah; pangkal bilah = BASE_Z, ujung = TIP_Z. Dikali skala bilah asli saat jalan.

export const BASE_Z = 0.98;
export const TIP_Z = 5.35;

/** Satu titik kendali helaian: sudut (derajat), jarak dari bilah, tinggi, setengah lebar. */
export type Key = readonly [angle: number, radius: number, z: number, half: number];

export interface Stream {
	keys: Key[];
	/** Putaran penuh per 4 detik waktu tenang. */
	turn: number;
	sway: number;
	/** Pengali terang helaian ini. */
	light: number;
}

export const STREAMS: Stream[] = [
	{
		turn: 1,
		sway: 0.11,
		light: 1,
		keys: [
			[0, 0.2, 0.86, 0.03],
			[55, 0.52, 1.12, 0.13],
			[125, 1.02, 1.72, 0.25],
			[205, 1.14, 2.2, 0.26],
			[280, 0.86, 3.05, 0.2],
			[350, 0.66, 3.62, 0.18],
			[420, 0.78, 4.3, 0.2],
			[480, 0.86, 5.05, 0.17],
			[530, 0.66, 5.7, 0.1],
		],
	},
	{
		turn: 1,
		sway: 0.1,
		light: 0.85,
		keys: [
			[180, 0.2, 0.9, 0.03],
			[235, 0.62, 1.0, 0.12],
			[300, 1.1, 1.42, 0.2],
			[360, 1.24, 1.36, 0.21],
			[420, 1.12, 1.78, 0.19],
			[475, 1.2, 2.36, 0.14],
		],
	},
	{
		turn: 2,
		sway: 0.07,
		light: 0.75,
		keys: [
			[100, 0.22, 3.1, 0.03],
			[160, 0.6, 3.3, 0.12],
			[230, 0.86, 3.95, 0.17],
			[300, 0.72, 4.42, 0.16],
			[365, 0.74, 5.02, 0.13],
			[420, 0.95, 5.42, 0.1],
		],
	},
];

function catmull(a: number, b: number, c: number, d: number, f: number) {
	return (
		0.5 *
		(2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f)
	);
}

/** Titik di helaian pada t = 0 (dekat guard) sampai 1 (ujung bebas). */
export function sample(keys: Key[], t: number): LuaTuple<[angle: number, radius: number, z: number, half: number]> {
	const last = keys.size() - 1;
	const q = math.clamp(t, 0, 1) * last;
	const i = math.min(math.floor(q), last - 1);
	const f = q - i;
	const a = keys[math.max(i - 1, 0)];
	const b = keys[i];
	const c = keys[i + 1];
	const d = keys[math.min(i + 2, last)];
	return $tuple(
		math.rad(catmull(a[0], b[0], c[0], d[0], f)),
		math.max(catmull(a[1], b[1], c[1], d[1], f), 0.05),
		catmull(a[2], b[2], c[2], d[2], f),
		math.max(catmull(a[3], b[3], c[3], d[3], f), 0.01),
	);
}

export function smooth(a: number, b: number, x: number) {
	const t = math.clamp((x - a) / (b - a), 0, 1);
	return t * t * (3 - 2 * t);
}
