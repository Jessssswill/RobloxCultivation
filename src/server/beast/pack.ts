// Giliran nyerang. Tiap pemain punya satu lingkaran: paling banyak MAX penyerang sekaligus, sisanya ngitarin sambil nunggu.
// Mulai serangannya juga dikasih jeda, biar dua serangan nggak pernah berangkat di detik yang sama (selalu bisa dihindari satu-satu).

const MAX = 2;
const GAP = 0.55;

interface Ring {
	members: Set<Model>;
	attackers: Set<Model>;
	lastStrike: number;
}
const rings = new Map<Model, Ring>();

function alive(m: Model): boolean {
	const h = m.FindFirstChildOfClass("Humanoid");
	return m.Parent !== undefined && h !== undefined && h.Health > 0;
}

/** Gabung ke lingkaran pemain ini. Balikannya: berapa kawan yang udah duluan di situ. */
export function join(prey: Model, m: Model): number {
	// karakter lama (udah respawn/keluar) dibuang di sini, jadi daftarnya nggak numpuk
	for (const [p] of rings) if (!p.Parent) rings.delete(p);
	let ring = rings.get(prey);
	if (!ring) {
		ring = { members: new Set(), attackers: new Set(), lastStrike: 0 };
		rings.set(prey, ring);
	}
	for (const other of ring.members) if (!alive(other)) ring.members.delete(other);
	const before = ring.members.size();
	ring.members.add(m);
	return before;
}

export function leave(prey: Model, m: Model): void {
	const ring = rings.get(prey);
	if (!ring) return;
	ring.members.delete(m);
	ring.attackers.delete(m);
	if (ring.members.size() === 0) rings.delete(prey);
}

/** Minta giliran nyerang. */
export function takeTurn(prey: Model, m: Model): boolean {
	const ring = rings.get(prey);
	if (!ring) return false;
	if (ring.attackers.has(m)) return true;
	for (const other of ring.attackers) if (!alive(other)) ring.attackers.delete(other);
	if (ring.attackers.size() >= MAX) return false;
	ring.attackers.add(m);
	return true;
}

/** Boleh mulai ancang-ancang sekarang? false = kawan baru aja mulai, tunggu sebentar. */
export function strike(prey: Model): boolean {
	const ring = rings.get(prey);
	if (!ring || os.clock() - ring.lastStrike < GAP) return false;
	ring.lastStrike = os.clock();
	return true;
}

export function endTurn(prey: Model, m: Model): void {
	rings.get(prey)?.attackers.delete(m);
}

/** Kawan yang lagi ngincer pemain yang sama. */
export function mates(prey: Model, m: Model): Model[] {
	const list: Model[] = [];
	const ring = rings.get(prey);
	if (ring) for (const other of ring.members) if (other !== m && alive(other)) list.push(other);
	return list;
}
