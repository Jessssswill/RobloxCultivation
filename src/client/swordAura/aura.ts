// Satu aura "helaian angin" di satu pedang. Client-only, nggak ada yang direplikasi.
// Tiap helaian = rantai titik yang ngorbit bilah. Titik ngejar posisinya lewat pegas, makin ke ujung makin telat, jadi
// belok, lompat, dan tebasan otomatis narik helaiannya. Pas jalan/lari helaiannya nyusut ke gagang (kalau nggak, jadi rumbai),
// gantinya bayangan bilah di belakang pedang. Nggak nyentuh kode combat: semua dibaca dari gerak pedang.

import { ContentProvider, ReplicatedStorage, Workspace } from "@rbxts/services";
import { BASE_Z, sample, smooth, STREAMS, TIP_Z } from "./orbit";

export const TUNE = {
	/** Detik per putaran pas diam. */
	period: 4,
	/** Tambahan kecepatan putar pas nebas (kali lipat). */
	slashSpin: 3,
	/** Tebasan ngebuka helaian. */
	slashFlare: 0.3,
	/** stud/detik badan: helaian mulai nyusut, dan hilang total (jalan 17, sprint 28). */
	moveFrom: 4,
	moveFull: 15,
	/** Seberapa cepat helaian nyusut pas mulai gerak, dan kebuka lagi pas berhenti (per detik). */
	hide: 7,
	reveal: 2.2,
	/** Bayangan bilah pas gerak: jarak antar bayangan (stud, rapat biar nyatu, nggak kayak sisir) dan terang bayangan pertama. */
	ghostGap: 0.3,
	ghostLight: 0.9,
	/** Kilat yang lewat sekali di bilah pas helaian nyusut: lamanya (detik). */
	glintTime: 0.32,
	/** stud/detik ujung bilah relatif ke badan: mulai kehitung tebasan, dan penuh. */
	slashFrom: 28,
	slashFull: 75,
	/** Seberapa cepat efek tebasan reda (per detik). */
	slashFade: 2.4,
	/** Pegas titik: guard kaku, ujung bebas lentur. damp < 1 = kebablasan dikit pas berhenti. */
	stiffRoot: 30,
	stiffTip: 10,
	damp: 0.62,
	/** Titik paling jauh ketinggalan segini (stud). */
	maxLag: 2,
	/** Sisa tarikan yang searah bilah, biar helaian nggak melorot ke tangan pas lari dengan pedang nunjuk ke depan. */
	slide: 0.25,
	/** Jeda minimal antar semburan salju. */
	burstEvery: 0.24,
	flakes: 10,
	beads: 22,
};

/** Waktu penting skill V (detik sejak dipencet), dari ReplicatedStorage.IceLotus.EVENTS. */
export interface SkillBeats {
	wipe: number;
	wipeEnd: number;
	flick: number;
}
/** Aura kebuka lagi segini detik habis kibasan mulai, selama segini. Sama kayak preview Blender (VFX/IceSkill/gabungan). */
const REOPEN = { after: 0.27, over: 1.15 };

/** Titik di tinggi h bilah (0 guard, 1 ujung): 1 = helaian kebuka, 0 = udah masuk ke bilah. */
function openAt(h: number, t: number, b: SkillBeats) {
	const back = b.flick + REOPEN.after;
	if (t < back - 0.2) return 1 - smooth(0, 0.28, ((t - b.wipe) / (b.wipeEnd - b.wipe)) * 1.28 - h);
	return smooth(0, 0.35, ((t - back) / REOPEN.over) * 1.35 - h);
}

interface Detail {
	streams: number;
	nodes: number;
	layers: number;
	particles: number;
	ghosts: number;
}
/** 1 = HP, 2 = sedang, 3 = penuh (tier dari SwordFX). */
const DETAIL: Record<number, Detail> = {
	1: { streams: 1, nodes: 6, layers: 1, particles: 0.35, ghosts: 2 },
	2: { streams: 2, nodes: 7, layers: 1, particles: 0.65, ghosts: 4 },
	3: { streams: 3, nodes: 8, layers: 2, particles: 1, ghosts: 6 },
};

const TAU = math.pi * 2;
const UP = new Vector3(0, 1, 0);

const seq = (...points: [number, number][]) =>
	new NumberSequence(points.map(([t, v]) => new NumberSequenceKeypoint(t, v)));

/** Tekstur: SwordAuraAssets (punya aura, diisi habis upload) dulu, terus FrozenDomainAssets yang udah ada di game. */
function texture(name: string, fallback?: string): string {
	const own = ReplicatedStorage.FindFirstChild("SwordAuraAssets")?.GetAttribute(name);
	if (typeIs(own, "string") && own !== "") return own;
	const old = fallback !== undefined ? ReplicatedStorage.FindFirstChild("FrozenDomainAssets")?.GetAttribute(fallback) : undefined;
	return typeIs(old, "string") ? old : "";
}

/** Tekstur yang udah beneran ke-load. Sebelum itu Beam digambar putih polos, jadi pitanya ditahan dulu. */
const loaded = new Set<string>();
const asked = new Set<string>();
function ready(tex: string): boolean {
	if (tex === "" || loaded.has(tex)) return true;
	if (!asked.has(tex)) {
		asked.add(tex);
		task.spawn(() => {
			while (!loaded.has(tex)) {
				ContentProvider.PreloadAsync([tex], (_, status) => {
					if (status === Enum.AssetFetchStatus.Success) loaded.add(tex);
				});
				if (!loaded.has(tex)) task.wait(3);
			}
		});
	}
	return false;
}

interface Node {
	at: Attachment;
	t: number;
	/** Bentuk helaian di titik ini (orbit.ts), dihitung sekali: t-nya nggak pernah berubah. */
	ang: number;
	r: number;
	z: number;
	base: number;
	sway: number;
	height: number;
	pos: Vector3;
	vel: Vector3;
	/** Posisi yang digambar: pos dengan tarikan searah bilah dikurangi. */
	draw: Vector3;
	half: number;
	/** Kebuka/nyusut total (skill V dan gerak). */
	open: number;
	/** Bagian skill V-nya doang, buat partikel. */
	skillOpen: number;
}
/** Bayangan bilah: pita sepanjang bilah di posisi beberapa saat yang lalu. */
interface Ghost {
	beam: Beam;
	a0: Attachment;
	a1: Attachment;
	last: number;
}
interface Past {
	at: number;
	base: Vector3;
	tip: Vector3;
}
interface Ribbon {
	beam: Beam;
	tex: string;
	/** Nilai terakhir yang ditulis: nulis properti Beam mahal, jadi yang nggak berubah dilewatin. */
	on: boolean;
	curve: number;
	w0: number;
	w1: number;
	bright: number;
	seg: number;
	segs: number;
	layer: number;
	light: number;
	/** Tekstur sutra belum ada: gambar garis tipis polos. */
	plain: boolean;
	/** Pudar bawaan di dua ujung segmen (0 = hilang, 1 = penuh). */
	a0: number;
	a1: number;
}
interface Strand {
	index: number;
	nodes: Node[];
	ribbons: Ribbon[];
}

export class SwordAura {
	private readonly holder: Part;
	private readonly strands: Strand[] = [];
	private readonly steady: ParticleEmitter[] = [];
	private readonly rates: number[] = [];
	/** Titik tempat tiap emitter nempel, biar partikelnya ikut berhenti pas helaiannya masuk ke bilah. */
	private readonly owner: Node[] = [];
	private readonly burstAt: Attachment[] = [];
	private readonly bursts: ParticleEmitter[] = [];
	private readonly glow: Beam;
	private readonly glow0: Attachment;
	private readonly glow1: Attachment;
	private readonly detail: Detail;
	private phase = math.random() * TAU;
	private clock = math.random() * 100;
	/** 0 = diam, 1 = lari: helaian ilang, bayangan bilah penuh. */
	private move = 0;
	private readonly ghosts: Ghost[] = [];
	private past: Past[] = [];
	/** Kecepatan badan yang dihalusin, buat jarak bayangan. */
	private pace = 16;
	private readonly glint: Beam;
	private glintAt = -10;
	private glintReady = true;
	private slash = 0;
	private shown = 0;
	private lastShown = -1;
	private lastBurst = 0;
	private armed = true;
	private lastTip?: Vector3;
	private lastRoot?: Vector3;
	private started = false;
	/** Semua helaian lagi masuk ke bilah (lari): nggak dihitung sama sekali. */
	private folded = false;

	constructor(
		readonly tier: number,
		parent: Instance,
	) {
		this.detail = DETAIL[tier] ?? DETAIL[1];
		const holder = new Instance("Part");
		holder.Name = "SwordAura";
		holder.Size = new Vector3(0.05, 0.05, 0.05);
		holder.Transparency = 1;
		holder.Anchored = true;
		holder.CanCollide = false;
		holder.CanQuery = false;
		holder.CanTouch = false;
		holder.CastShadow = false;
		this.holder = holder;

		const silk = texture("silk");
		for (let s = 0; s < this.detail.streams; s++) this.strands.push(this.buildStrand(s, silk));

		this.glow0 = this.point();
		this.glow1 = this.point();
		this.glow = this.beam(this.glow0, this.glow1, texture("glow_blade"));
		this.glow.Segments = 8;
		this.glow.ZOffset = -0.3;
		this.glow.Color = new ColorSequence(Color3.fromRGB(120, 195, 255));

		this.glint = this.beam(this.glow0, this.glow1, texture("glow_blade"));
		this.glint.Segments = 12;
		this.glint.ZOffset = 0.15;
		this.glint.Color = new ColorSequence(Color3.fromRGB(190, 230, 255));
		this.glint.Enabled = false;
		for (let i = 0; i < this.detail.ghosts; i++) {
			const a0 = this.point();
			const a1 = this.point();
			const beam = this.beam(a0, a1, texture("glow_blade"));
			beam.Segments = 8; // transparansi cuma dibaca di ujung ruas: 1 ruas = nggak kelihatan sama sekali
			beam.ZOffset = -0.35;
			beam.Color = new ColorSequence(Color3.fromRGB(150, 210, 255), Color3.fromRGB(95, 165, 255));
			beam.Enabled = false;
			this.ghosts.push({ beam, a0, a1, last: 0 });
		}

		this.buildParticles();
		holder.Parent = parent;
	}

	private point(): Attachment {
		const a = new Instance("Attachment");
		a.Parent = this.holder;
		return a;
	}

	private beam(a0: Attachment, a1: Attachment, tex: string): Beam {
		const b = new Instance("Beam");
		b.Attachment0 = a0;
		b.Attachment1 = a1;
		b.FaceCamera = true;
		b.LightEmission = 1;
		b.LightInfluence = 0;
		b.Texture = tex;
		b.TextureMode = Enum.TextureMode.Stretch;
		b.TextureLength = 1;
		b.TextureSpeed = 0;
		b.Transparency = new NumberSequence(1);
		b.Parent = this.holder;
		return b;
	}

	private buildStrand(index: number, silk: string): Strand {
		const nodes: Node[] = [];
		const n = this.detail.nodes;
		for (let i = 0; i < n; i++) {
			const t = i / (n - 1);
			const [ang, r, z, half] = sample(STREAMS[index].keys, t);
			nodes.push({
				at: this.point(),
				t,
				ang,
				r,
				z,
				base: half,
				sway: STREAMS[index].sway * smooth(0.06, 0.45, t),
				height: math.clamp((z - BASE_Z) / (TIP_Z - BASE_Z), 0, 1),
				pos: Vector3.zero,
				vel: Vector3.zero,
				draw: Vector3.zero,
				half: 0.1,
				open: 1,
				skillOpen: 1,
			});
		}
		const ribbons: Ribbon[] = [];
		const fade = (t: number) => smooth(0, 0.16, t) * (1 - smooth(0.68, 1, t));
		for (let layer = 0; layer < this.detail.layers; layer++) {
			for (let i = 0; i < n - 1; i++) {
				const b = this.beam(nodes[i].at, nodes[i + 1].at, layer === 0 ? silk : texture("silk2"));
				// FaceCamera muter tiap segmen sendiri-sendiri: sambungannya kebuka jadi celah segitiga. Arah lebarnya diatur di update().
				b.FaceCamera = false;
				b.Segments = this.tier === 1 ? 6 : 10;
				b.TextureLength = 1 / (n - 1);
				// tanpa tekstur sutra (belum di-upload) helaiannya jadi pita polos tipis
				const plain = b.Texture === "";
				if (plain) b.Color = new ColorSequence(Color3.fromRGB(150, 210, 255));
				b.Enabled = false;
				ribbons.push({
					beam: b,
					tex: b.Texture,
					on: false,
					curve: -1,
					w0: -1,
					w1: -1,
					bright: -1,
					seg: i,
					segs: n - 1,
					layer,
					plain,
					light: STREAMS[index].light * (layer === 0 ? 1 : 0.6),
					a0: fade(nodes[i].t),
					a1: fade(nodes[i + 1].t),
				});
			}
		}
		return { index, nodes, ribbons };
	}

	private emitter(parent: Attachment, tex: string, size: NumberSequence, props: Partial<WritableInstanceProperties<ParticleEmitter>>) {
		const e = new Instance("ParticleEmitter");
		e.Texture = tex;
		e.Size = size;
		e.LightEmission = 0.45;
		e.Color = new ColorSequence(Color3.fromRGB(175, 215, 255));
		e.LightInfluence = 0;
		e.Rotation = new NumberRange(0, 360);
		e.Enabled = false;
		for (const [k, v] of pairs(props)) (e as unknown as Record<string, unknown>)[k as string] = v;
		e.Parent = parent;
		return e;
	}

	private buildParticles() {
		const flake = texture("flake", "snowflake");
		const bead = texture("bead", "glow");
		const petal = texture("petal");
		const k = this.detail.particles;
		const float = seq([0, 1], [0.15, 0.25], [0.75, 0.35], [1, 1]);
		const steady = (node: Node, tex: string, size: number, rate: number, life: number, spin: number) => {
			if (tex === "") return;
			this.steady.push(
				this.emitter(node.at, tex, seq([0, size * 0.4], [0.2, size], [1, size * 0.7]), {
					Transparency: float,
					Lifetime: new NumberRange(life * 0.7, life),
					Speed: new NumberRange(0.1, 0.5),
					SpreadAngle: new Vector2(180, 180),
					RotSpeed: new NumberRange(-spin, spin),
					Acceleration: new Vector3(0, -0.35, 0),
					Drag: 1.5,
				}),
			);
			this.rates.push(rate * k);
			this.owner.push(node);
		};
		for (const s of this.strands) {
			const n = s.nodes.size();
			steady(s.nodes[math.floor(n * 0.35)], bead, 0.13, 9, 1.3, 0);
			steady(s.nodes[math.floor(n * 0.7)], bead, 0.1, 9, 1.1, 0);
			steady(s.nodes[math.floor(n * 0.5)], flake, 0.13, 2.4, 1.7, 50);
			steady(s.nodes[math.floor(n * 0.6)], petal, 0.15, 1.4, 1.8, 90);
		}
		// semburan tebasan, dari ujung dan tengah bilah
		for (let i = 0; i < 2; i++) {
			const at = this.point();
			this.burstAt.push(at);
			const base = {
				SpreadAngle: new Vector2(24, 24),
				Drag: 4,
				Acceleration: new Vector3(0, -3, 0),
				Transparency: seq([0, 0], [0.6, 0.15], [1, 1]),
			};
			this.bursts.push(
				this.emitter(at, flake, seq([0, 0.08], [0.25, 0.2], [1, 0.1]), {
					...base,
					Lifetime: new NumberRange(0.5, 1),
					Speed: new NumberRange(6, 15),
					RotSpeed: new NumberRange(-200, 200),
				}),
				this.emitter(at, bead, seq([0, 0.22], [1, 0]), {
					...base,
					Lifetime: new NumberRange(0.35, 0.8),
					Speed: new NumberRange(8, 20),
				}),
			);
		}
	}

	/**
	 * Dipanggil tiap frame. visible = false: memudar (pedang disarungin).
	 * skill = detik sejak skill V mulai: helaian kesedot ke bilah ngikutin usapan jari, kebuka lagi habis kibasan.
	 */
	update(dt: number, sword: BasePart, base: Vector3, tip: Vector3, root: BasePart, visible: boolean, skill?: number, beats?: SkillBeats) {
		const axis = tip.sub(base);
		const length = axis.Magnitude;
		if (length < 0.1 || dt <= 0) return;
		const up = axis.Unit;
		let side = sword.CFrame.LookVector;
		side = side.sub(up.mul(side.Dot(up)));
		if (side.Magnitude < 0.05) side = sword.CFrame.RightVector;
		side = side.Unit;
		const front = up.Cross(side).Unit;
		const scale = length / (TIP_Z - BASE_Z);
		this.clock += dt;

		// ---- baca gerakan
		const rootPos = root.Position;
		const moved = this.lastRoot ? rootPos.sub(this.lastRoot) : Vector3.zero;
		const jumped = moved.Magnitude > 12; // teleport / dash skill: jangan digambar sebagai tarikan
		const flat = new Vector3(moved.X, 0, moved.Z).Magnitude / dt;
		const tipRel = tip.sub(rootPos);
		const swing = this.lastTip && !jumped ? tipRel.sub(this.lastTip).div(dt) : Vector3.zero;
		const hit = math.clamp((swing.Magnitude - TUNE.slashFrom) / (TUNE.slashFull - TUNE.slashFrom), 0, 1);
		this.slash = math.max(this.slash * math.exp(-TUNE.slashFade * dt), hit);
		this.lastRoot = rootPos;
		this.lastTip = tipRel;
		// nebas atau skill sambil lari: auranya tetap keluar
		const wantMove = jumped || skill !== undefined ? 0 : smooth(TUNE.moveFrom, TUNE.moveFull, flat) * (1 - smooth(0.4, 0.8, this.slash));
		const rate = wantMove > this.move ? TUNE.hide : TUNE.reveal + 9 * this.slash;
		this.move += (wantMove - this.move) * (1 - math.exp(-rate * dt));
		const calm = 1 - this.move;

		this.shown += ((visible ? 1 : 0) - this.shown) * (1 - math.exp(-(visible ? 5 : 12) * dt));
		if (this.shown < 0.01 && !visible) this.shown = 0;

		// ---- putaran
		let pace = 1 + TUNE.slashSpin * this.slash;
		let swell = 1;
		if (skill !== undefined && beats) {
			// V dipencet: makin cepat dan agak ngembang sebelum kesedot, terus muter kencang pas kebuka lagi
			const back = beats.flick + REOPEN.after;
			if (skill < back - 0.2) {
				pace = 1 + 2.6 * smooth(0, 0.5, skill) * (1 - smooth(beats.wipeEnd, beats.wipeEnd + 0.3, skill));
				swell = 1 + 0.16 * smooth(0, 0.45, skill);
			} else pace += 1.2 * (1 - smooth(back, back + 1.6, skill));
		}
		this.phase += (TAU / TUNE.period) * pace * dt;
		const breathe = 1 + 0.04 * math.sin(this.clock * 1.5);
		const reach = scale * breathe * swell * (1 + TUNE.slashFlare * this.slash);

		const cam = Workspace.CurrentCamera;
		const look = cam ? cam.CFrame.LookVector : UP;
		const eye = cam ? cam.CFrame.Position : base.add(front.mul(20));
		const steps = dt > 1 / 45 ? 2 : 1;
		const h = math.min(dt, 1 / 15) / steps;
		// calm <= 0,1 = openAt buat gerak 0 di semua tinggi: helaiannya nggak kelihatan, jadi cukup titik partikelnya yang ikut bilah
		if (calm <= 0.1 && skill === undefined) {
			for (const s of this.strands) {
				for (const n of s.nodes) {
					n.open = 0;
					n.skillOpen = 1;
					n.at.Position = base.add(up.mul((n.z - BASE_Z) * scale));
				}
				if (!this.folded) for (const rb of s.ribbons) this.showRibbon(rb, false);
			}
			this.folded = true;
			this.started = false;
		} else this.folded = false;
		for (const s of this.folded ? [] : this.strands) {
			const turn = this.phase * STREAMS[s.index].turn;
			for (const n of s.nodes) {
				const { r, z, height } = n;
				const wave = n.sway * math.sin(TAU * 1.15 * n.t - this.phase);
				const a = n.ang + turn;
				const out = side.mul(math.cos(a)).add(front.mul(math.sin(a)));
				n.skillOpen = skill !== undefined && beats ? openAt(height, skill, beats) : 1;
				// gerak: nyusut dari ujung ke gagang, pas berhenti tumbuh lagi dari gagang ke ujung
				n.open = n.skillOpen * smooth(0, 0.35, (calm - 0.1) * 1.5 - height);
				const goal = base
					.add(up.mul((z - BASE_Z + wave * 0.8) * scale))
					.add(out.mul((r + wave * 0.6) * reach * (0.1 + 0.9 * n.open)));
				n.half = n.base * scale * n.open ** 0.7;
				if (!this.started || jumped || n.open < 0.01) {
					n.pos = goal;
					n.vel = Vector3.zero;
				} else {
					const w = TUNE.stiffRoot + (TUNE.stiffTip - TUNE.stiffRoot) * n.t;
					for (let k = 0; k < steps; k++) {
						n.vel = n.vel.add(goal.sub(n.pos).mul(w * w).sub(n.vel.mul(2 * TUNE.damp * w)).mul(h));
						n.pos = n.pos.add(n.vel.mul(h));
					}
					const lag = n.pos.sub(goal);
					if (lag.Magnitude > TUNE.maxLag) n.pos = goal.add(lag.Unit.mul(TUNE.maxLag));
				}
				const off = n.pos.sub(goal);
				n.draw = n.pos.sub(up.mul(off.Dot(up) * (1 - TUNE.slide)));
			}
			// garis singgung dan arah lebar (sumbu Y) bareng di tiap titik, jadi dua segmen ketemu di tepi yang sama persis
			const last = s.nodes.size() - 1;
			let wide: Vector3 | undefined;
			for (let i = 0; i <= last; i++) {
				const tangent = s.nodes[math.min(i + 1, last)].draw.sub(s.nodes[math.max(i - 1, 0)].draw);
				const dir = tangent.Magnitude > 1e-3 ? tangent.Unit : up;
				// ngadep kamera; kalau pitanya nunjuk ke kamera, terusin arah titik sebelumnya biar nggak keplintir mendadak
				let across = dir.Cross(eye.sub(s.nodes[i].draw).Unit);
				if (wide) {
					if (across.Dot(wide) < 0) across = across.mul(-1);
					across = across.add(wide.mul(0.35));
				}
				across = across.sub(dir.mul(across.Dot(dir)));
				if (across.Magnitude < 0.02) {
					const ref = math.abs(dir.Dot(up)) > 0.95 ? side : up;
					across = ref.sub(dir.mul(ref.Dot(dir)));
				}
				wide = across.Unit;
				s.nodes[i].at.CFrame = CFrame.fromMatrix(s.nodes[i].draw, dir, wide);
			}
			for (const rb of s.ribbons) {
				const n0 = s.nodes[rb.seg];
				const n1 = s.nodes[rb.seg + 1];
				const span = n1.draw.sub(n0.draw).Magnitude / 3;
				const b = rb.beam;
				this.showRibbon(rb, this.shown > 0 && n0.open + n1.open > 0.02 && ready(rb.tex));
				if (!rb.on) continue;
				if (math.abs(span - rb.curve) > 0.004) {
					rb.curve = span;
					b.CurveSize0 = span;
					b.CurveSize1 = span;
				}
				const spread = rb.layer === 0 ? 2 : 3;
				const thin = rb.plain ? 0.06 : 1;
				const w0 = n0.half * spread * thin;
				const w1 = n1.half * spread * thin;
				if (math.abs(w0 - rb.w0) > 0.002) {
					rb.w0 = w0;
					b.Width0 = w0;
				}
				if (math.abs(w1 - rb.w1) > 0.002) {
					rb.w1 = w1;
					b.Width1 = w1;
				}
				// yang lewat depan bilah lebih terang dari yang di belakang
				const mid = n0.draw.add(n1.draw).mul(0.5).sub(base);
				const depth = mid.sub(up.mul(mid.Dot(up))).Dot(look) / scale;
				const bright = rb.light * (0.95 - 0.4 * math.clamp(depth, -1, 1) + 0.9 * this.slash) * 1.05;
				if (math.abs(bright - rb.bright) > 0.015) {
					rb.bright = bright;
					b.Brightness = bright;
				}
				b.SetTextureOffset((rb.seg / rb.segs - (this.phase / TAU) * (rb.layer + 1)) % 1);
			}
		}
		this.started = !this.folded;

		// ---- cahaya tipis di tepi bilah
		this.glow0.WorldPosition = base;
		this.glow1.WorldPosition = tip.add(up.mul(0.12 * scale));
		this.glow.Enabled = this.shown > 0 && ready(this.glow.Texture);
		this.glow.Width0 = 0.62 * scale;
		this.glow.Width1 = 0.2 * scale;
		const body = skill !== undefined && beats ? openAt(0.5, skill, beats) : 1;
		this.glow.Brightness = 0.5 * this.slash * body; // cuma pas nebas: kalau nyala terus bilahnya jadi putih rata

		if (math.abs(this.shown - this.lastShown) > 0.02 || (this.shown === 0 && this.lastShown !== 0)) this.applyFade();
		this.afterimage(base, tip, scale, jumped, this.move * this.shown * body, flat);

		// ---- partikel: pas diam pelan, pas lari tinggal sedikit di belakang, pas nebas nyembur
		const live = this.shown > 0.4;
		const flow = 1 - 0.55 * this.move + 1.2 * this.slash;
		this.steady.forEach((e, i) => {
			e.Enabled = live && this.owner[i].skillOpen > 0.5;
			e.Rate = this.rates[i] * flow;
		});
		if (hit < 0.12) this.armed = true;
		if (live && body > 0.5 && this.armed && hit > 0.45 && this.clock - this.lastBurst > TUNE.burstEvery) {
			this.armed = false;
			this.lastBurst = this.clock;
			this.burst(tip, base, swing);
		}
	}

	private showRibbon(rb: Ribbon, on: boolean) {
		if (rb.on === on) return;
		rb.on = on;
		rb.beam.Enabled = on;
	}

	/** Pas gerak: kilat sekali dari gagang ke ujung, terus bayangan bilah yang makin ke belakang makin pudar. */
	private afterimage(base: Vector3, tip: Vector3, scale: number, jumped: boolean, amount: number, speed: number) {
		const now = this.clock;
		this.pace += (math.clamp(speed, 12, 40) - this.pace) * 0.2;
		const gap = (TUNE.ghostGap * scale) / this.pace;
		if (jumped) this.past = [];
		this.past.unshift({ at: now, base, tip });
		const reach = gap * (this.ghosts.size() + 1);
		while (this.past.size() > 2 && this.past[this.past.size() - 2].at < now - reach) this.past.pop();

		this.ghosts.forEach((g, i) => {
			const want = now - gap * (i + 1);
			const k = this.past.findIndex((p) => p.at <= want);
			const on = amount > 0.03 && k > 0 && ready(g.beam.Texture);
			g.beam.Enabled = on;
			if (!on) return;
			const newer = this.past[k - 1];
			const older = this.past[k];
			const f = (newer.at - want) / math.max(newer.at - older.at, 1e-4);
			g.a0.WorldPosition = newer.base.Lerp(older.base, f);
			g.a1.WorldPosition = newer.tip.Lerp(older.tip, f);
			g.beam.Width0 = 0.75 * scale;
			g.beam.Width1 = 0.55 * scale;
			const left = 1 - i / this.ghosts.size();
			g.beam.Brightness = TUNE.ghostLight * left;
			const alpha = amount * left;
			if (math.abs(alpha - g.last) < 0.015) return;
			g.last = alpha;
			// pangkal kosong biar nggak nutup tangan, paling kelihatan di ujung
			g.beam.Transparency = seq([0, 1], [0.2, 1 - 0.35 * alpha], [0.8, 1 - 0.9 * alpha], [1, 1]);
		});

		if (this.move < 0.12) this.glintReady = true;
		if (this.glintReady && this.move > 0.3 && amount > 0) {
			this.glintReady = false;
			this.glintAt = now;
		}
		const t = (now - this.glintAt) / TUNE.glintTime;
		this.glint.Enabled = t < 1 && this.shown > 0.4 && ready(this.glint.Texture);
		if (!this.glint.Enabled) return;
		const at = math.clamp(0.08 + 0.84 * t, 0.08, 0.92);
		const peak = 0.95 * math.sin(math.pi * math.clamp(t, 0.12, 1));
		this.glint.Width0 = 0.9 * scale;
		this.glint.Width1 = 0.6 * scale;
		this.glint.Brightness = 1.6;
		this.glint.Transparency = seq([0, 1], [math.max(at - 0.3, 0.01), 1], [at, 1 - peak], [math.min(at + 0.07, 0.99), 1], [1, 1]);
	}

	private burst(tip: Vector3, base: Vector3, swing: Vector3) {
		const dir = swing.Magnitude > 1 ? swing.Unit : UP;
		const ref = math.abs(dir.Dot(UP)) > 0.95 ? new Vector3(1, 0, 0) : UP;
		const right = dir.Cross(ref).Unit;
		const k = this.detail.particles;
		this.burstAt.forEach((at, i) => {
			// partikel keluar ke sumbu Y attachment = searah tebasan
			at.WorldCFrame = CFrame.fromMatrix(i === 0 ? tip : base.Lerp(tip, 0.55), right, dir);
			const share = i === 0 ? 0.6 : 0.4;
			this.bursts[i * 2].Emit(math.ceil(TUNE.flakes * share * k));
			this.bursts[i * 2 + 1].Emit(math.ceil(TUNE.beads * share * k));
		});
	}

	private applyFade() {
		const s = this.shown;
		this.lastShown = s;
		for (const strand of this.strands) {
			for (const rb of strand.ribbons) {
				rb.beam.Transparency = seq([0, 1 - rb.a0 * s], [1, 1 - rb.a1 * s]);
			}
		}
		this.glow.Transparency = seq([0, 1], [0.25, 1 - 0.3 * s], [0.8, 1 - 0.3 * s], [1, 1]);
	}

	destroy() {
		// partikel yang udah keluar dibiarin selesai dulu
		for (const e of this.steady) e.Enabled = false;
		for (const st of this.strands) for (const rb of st.ribbons) rb.beam.Destroy();
		this.glow.Destroy();
		this.glint.Destroy();
		for (const g of this.ghosts) g.beam.Destroy();
		task.delay(2, () => this.holder.Destroy());
	}
}
