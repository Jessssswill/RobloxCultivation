// Efek serangan binatang buas, digambar di layar pemain: garis peringatan, debu, gumpalan tanah, bekas seret, mata, cakar.
// Warna debu ngikutin tanahnya. Jumlahnya ikut tier SwordFX (3 penuh, 2 sedang, 1 HP). Garis merahnya selalu ada di semua tier,
// karena itu informasi, bukan hiasan.

import { Debris, Players, RunService, Workspace } from "@rbxts/services";
import type { Rig } from "client/beast/rig";

const RED = Color3.fromRGB(255, 50, 50);
const HOT = Color3.fromRGB(255, 120, 80);
const SMOKE = "rbxassetid://128189018436398"; // flipbook 4x4 punya SwordFX
const SPARK = "rbxasset://textures/particles/sparkles_main.dds";

export const folder = new Instance("Folder");
folder.Name = "BeastFX";
folder.Parent = Workspace;

const pin = Workspace.Terrain;
const seq = (...points: [number, number][]) => new NumberSequence(points.map(([t, v]) => new NumberSequenceKeypoint(t, v)));

function point(cf: CFrame): Attachment {
	const a = new Instance("Attachment");
	a.WorldCFrame = cf;
	a.Parent = pin;
	return a;
}

// ---------------------------------------------------------------- tanah
const ray = new RaycastParams();
ray.FilterType = Enum.RaycastFilterType.Exclude;
let filteredAt = -10;

export function floorAt(pos: Vector3, up = 4, down = 14): RaycastResult | undefined {
	if (os.clock() - filteredAt > 1) {
		filteredAt = os.clock();
		const skip: Instance[] = [folder];
		for (const n of ["Monsters", "FX", "SwordAuraFX", "IceLotusFX"]) {
			const f = Workspace.FindFirstChild(n);
			if (f) skip.push(f);
		}
		for (const p of Players.GetPlayers()) if (p.Character) skip.push(p.Character);
		ray.FilterDescendantsInstances = skip;
	}
	return Workspace.Raycast(pos.add(new Vector3(0, up, 0)), new Vector3(0, -up - down, 0), ray);
}

export function groundColor(hit?: RaycastResult): Color3 {
	if (!hit) return Color3.fromRGB(120, 105, 85);
	if (hit.Instance.IsA("Terrain")) {
		// rumput: yang kelempar itu tanah di bawahnya, campur dikit hijau
		if (hit.Material === Enum.Material.Grass || hit.Material === Enum.Material.LeafyGrass)
			return Color3.fromRGB(112, 92, 68).Lerp(Workspace.Terrain.GetMaterialColor(hit.Material), 0.25);
		return Workspace.Terrain.GetMaterialColor(hit.Material);
	}
	return (hit.Instance as BasePart).Color;
}

// ---------------------------------------------------------------- garis peringatan
const PARTS = 5;
/** Beam rebah di tanah: ruasnya ngikutin naik turunnya tanah. Garis tepi = batas kenanya, isi = hitung mundur. */
export class Warning {
	private readonly mid: Attachment[] = [];
	private readonly left: Attachment[] = [];
	private readonly right: Attachment[] = [];
	private readonly tip: Attachment;
	private readonly fill: Beam[] = [];
	private readonly edge: Beam[] = [];
	private readonly head?: Beam;
	private from = Vector3.zero;
	private to?: Vector3;
	private goal = Vector3.zero;
	private flash = 0;
	private gone = false;

	constructor(
		private readonly width: number,
		arrow: boolean,
	) {
		for (let i = 0; i <= PARTS; i++) {
			this.mid.push(point(new CFrame()));
			this.left.push(point(new CFrame()));
			this.right.push(point(new CFrame()));
		}
		this.tip = point(new CFrame());
		const beam = (a: Attachment, b: Attachment, w0: number, w1: number) => {
			const e = new Instance("Beam");
			e.Attachment0 = a;
			e.Attachment1 = b;
			e.Width0 = w0;
			e.Width1 = w1;
			e.FaceCamera = false;
			e.Segments = 1;
			e.CurveSize0 = 0;
			e.CurveSize1 = 0;
			e.LightEmission = 0.35;
			e.LightInfluence = 0;
			e.Brightness = 1.3;
			e.ZOffset = 1.6; // di atas helai rumput, tetap di belakang badan yang lebih dekat ke kamera
			e.Color = new ColorSequence(RED);
			e.Parent = folder;
			return e;
		};
		for (let i = 0; i < PARTS; i++) {
			this.fill.push(beam(this.mid[i], this.mid[i + 1], width, width));
			this.edge.push(beam(this.left[i], this.left[i + 1], 0.2, 0.2));
			this.edge.push(beam(this.right[i], this.right[i + 1], 0.2, 0.2));
		}
		if (arrow) this.head = beam(this.mid[PARTS], this.tip, width * 1.75, 0);
	}

	aim(from: Vector3, to: Vector3): void {
		this.from = from;
		this.goal = to;
		if (!this.to) this.to = to;
	}

	lock(): void {
		this.flash = 1;
	}

	/** full: 0..1, seberapa penuh isinya (penuh = serangannya datang) */
	update(dt: number, full: number, hidden: boolean): void {
		if (this.gone || !this.to) return;
		this.to = this.to.Lerp(this.goal, 1 - math.exp(-22 * dt));
		this.flash = math.max(0, this.flash - dt * 5);
		const along = this.to.sub(this.from);
		const dir = new Vector3(along.X, 0, along.Z);
		if (dir.Magnitude < 0.5) return;
		const right = dir.Unit.Cross(Vector3.yAxis);
		const spots: Vector3[] = [];
		for (let i = 0; i <= PARTS; i++) {
			const at = this.from.add(along.mul(i / PARTS));
			spots.push((floorAt(at, 3)?.Position ?? at).add(new Vector3(0, 0.12, 0)));
		}
		for (let i = 0; i <= PARTS; i++) {
			const ahead = i < PARTS ? spots[i + 1].sub(spots[i]) : spots[i].sub(spots[i - 1]);
			const cf = CFrame.fromMatrix(spots[i], ahead.Unit, right); // lebar Beam ngikut sumbu Y attachment, jadi Y-nya direbahin
			this.mid[i].WorldCFrame = cf;
			this.left[i].WorldCFrame = cf.sub(right.mul(this.width / 2 - 0.1));
			this.right[i].WorldCFrame = cf.add(right.mul(this.width / 2 - 0.1));
		}
		this.tip.WorldCFrame = this.mid[PARTS].WorldCFrame.add(dir.Unit.mul(this.width * 0.75));
		const color = new ColorSequence(RED.Lerp(HOT, this.flash));
		this.fill.forEach((b, i) => {
			// isinya makin pekat ke ujung depan, jadi kebaca ngalir ke arah lompatan, bukan balok merah rata
			const f = math.clamp(full * PARTS - i, 0, 1);
			const off = 0.87;
			const shade = (part: number) => 0.86 - (0.36 + this.flash * 0.2) * math.clamp((i + part) / PARTS / math.max(full, 0.05), 0, 1) ** 1.5;
			b.Transparency = f <= 0.01 ? new NumberSequence(off) : f >= 0.99 ? seq([0, shade(0)], [1, shade(1)]) : seq([0, shade(0)], [f, shade(f)], [math.min(f + 0.005, 0.995), off], [1, off]);
			b.Color = color;
			b.Enabled = !hidden;
		});
		for (const b of this.edge) {
			b.Transparency = new NumberSequence(0.2);
			b.Color = color;
			b.Enabled = !hidden;
		}
		if (this.head) {
			this.head.Transparency = new NumberSequence(full >= 0.99 ? 0.5 : 0.7 - this.flash * 0.3);
			this.head.Color = color;
			this.head.Enabled = !hidden;
		}
	}

	destroy(): void {
		if (this.gone) return;
		this.gone = true;
		for (const list of [this.fill, this.edge]) for (const b of list) b.Destroy();
		this.head?.Destroy();
		for (const list of [this.mid, this.left, this.right]) for (const a of list) a.Destroy();
		this.tip.Destroy();
	}
}

// ---------------------------------------------------------------- debu dan gumpalan tanah
/** dir = arah debunya kelempar (boleh nol: nyebar rata) */
export function dust(hit: RaycastResult | undefined, dir: Vector3, count: number, size: number, tier: number): void {
	if (!hit || tier <= 0) return;
	const color = groundColor(hit).Lerp(new Color3(1, 0.97, 0.92), 0.35);
	const up = dir.Magnitude > 0.1 ? dir.Unit.mul(0.8).add(new Vector3(0, 0.6, 0)).Unit : Vector3.yAxis;
	const a = point(CFrame.lookAt(hit.Position.add(new Vector3(0, 0.4, 0)), hit.Position.add(new Vector3(0, 0.4, 0)).add(up)));
	const e = new Instance("ParticleEmitter");
	e.Texture = SMOKE;
	e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4;
	e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot;
	e.Color = new ColorSequence(color);
	e.LightInfluence = 1;
	e.LightEmission = 0;
	e.EmissionDirection = Enum.NormalId.Front;
	e.SpreadAngle = dir.Magnitude > 0.1 ? new Vector2(38, 38) : new Vector2(85, 85);
	e.Speed = new NumberRange(size * 3, size * 7);
	e.Drag = 5;
	e.Acceleration = new Vector3(0, 1.5, 0);
	e.Lifetime = new NumberRange(0.45, 0.85);
	e.Rotation = new NumberRange(0, 360);
	e.RotSpeed = new NumberRange(-40, 40);
	e.Size = seq([0, size * 0.5], [0.3, size], [1, size * 1.5]);
	e.Transparency = seq([0, 0.35], [0.35, 0.55], [1, 1]);
	e.Rate = 0;
	e.Parent = a;
	e.Emit(math.max(2, math.floor(count * (tier >= 3 ? 1 : tier === 2 ? 0.7 : 0.4))));
	Debris.AddItem(a, 1.2);
}

interface Clod {
	part: Part;
	v: Vector3;
	spin: Vector3;
	born: number;
	floor: number;
}
const clods: Clod[] = [];
export function chunks(hit: RaycastResult | undefined, dir: Vector3, count: number, tier: number): void {
	if (!hit || tier < 2) return;
	const color = groundColor(hit);
	for (let i = 0; i < (tier >= 3 ? count : math.ceil(count / 2)); i++) {
		const p = new Instance("Part");
		const s = 0.14 + math.random() * 0.24;
		p.Size = new Vector3(s, s * 0.8, s * 1.2);
		p.Color = color.Lerp(new Color3(0, 0, 0), math.random() * 0.25);
		p.Material = Enum.Material.Ground;
		p.Anchored = true;
		p.CanCollide = false;
		p.CanQuery = false;
		p.CanTouch = false;
		p.CastShadow = false;
		p.Position = hit.Position.add(new Vector3((math.random() - 0.5) * 1.6, 0.2, (math.random() - 0.5) * 1.6));
		p.Parent = folder;
		const side = new Vector3(math.random() - 0.5, 0, math.random() - 0.5).mul(9);
		clods.push({
			part: p,
			v: dir.mul(5 + math.random() * 9).add(side).add(new Vector3(0, 9 + math.random() * 11, 0)),
			spin: new Vector3(math.random(), math.random(), math.random()).mul(14),
			born: os.clock(),
			floor: hit.Position.Y,
		});
	}
}
RunService.PreRender.Connect((dt) => {
	for (let i = clods.size() - 1; i >= 0; i--) {
		const c = clods[i];
		const age = os.clock() - c.born;
		if (age > 0.9) {
			c.part.Destroy();
			clods.remove(i);
			continue;
		}
		c.v = c.v.sub(new Vector3(0, 62 * dt, 0));
		const at = c.part.Position.add(c.v.mul(dt));
		if (at.Y < c.floor + 0.08) c.v = new Vector3(c.v.X * 0.4, math.abs(c.v.Y) * 0.25, c.v.Z * 0.4);
		c.part.CFrame = new CFrame(at.X, math.max(at.Y, c.floor + 0.08), at.Z)
			.mul(c.part.CFrame.Rotation)
			.mul(CFrame.Angles(c.spin.X * dt, c.spin.Y * dt, c.spin.Z * dt));
		c.part.Transparency = math.clamp((age - 0.6) / 0.3, 0, 1);
	}
});

// ---------------------------------------------------------------- nempel di badan
const EYE = Color3.fromRGB(255, 45, 35);
const CLAW = Color3.fromRGB(120, 215, 255);

/** Jejak di antara dua titik yang udah nempel di badannya. */
function trail(holder: BasePart, p0: Attachment, p1: Attachment, color: Color3, life: number, alpha: NumberSequence): Trail {
	const t = new Instance("Trail");
	t.Attachment0 = p0;
	t.Attachment1 = p1;
	t.Color = new ColorSequence(color);
	t.Transparency = alpha;
	t.Lifetime = life;
	t.LightInfluence = 0;
	t.LightEmission = 0.8;
	t.MinLength = 0.05;
	t.Enabled = false;
	t.Parent = holder;
	return t;
}
function dot(part: BasePart, at: Vector3): Attachment {
	const a = new Instance("Attachment");
	a.Position = at;
	a.Parent = part;
	return a;
}

/** Mata, jejak mata, jejak cakar, bekas seret, dan cahaya qi di bulu satu serigala. */
export class Body {
	private readonly eyes: BasePart[] = [];
	private readonly calm: Color3;
	private readonly eyeTrails: Trail[] = [];
	private readonly clawTrails: Trail[] = [];
	private readonly drags: Trail[] = [];
	private readonly glints: ParticleEmitter[] = [];
	private readonly fur?: SurfaceAppearance;
	private readonly glow: number = 1;
	private readonly skin: BasePart[] = [];
	private ghost = 0;
	private anger = 0;
	private wasAnger = -1;

	constructor(
		model: Model,
		private readonly rig: Rig,
	) {
		for (const d of model.GetDescendants()) {
			if (!d.IsA("BasePart")) continue;
			this.skin.push(d);
			if (d.Name === "Eye") this.eyes.push(d);
		}
		this.calm = this.eyes[0]?.Color ?? new Color3(1, 1, 1);
		for (const eye of this.eyes) {
			this.eyeTrails.push(trail(eye, dot(eye, new Vector3(0, 0.1, 0)), dot(eye, new Vector3(0, -0.1, 0)), EYE, 0.06, seq([0, 0.15], [1, 1])));
			const g = new Instance("ParticleEmitter");
			g.Texture = SPARK;
			g.Color = new ColorSequence(Color3.fromRGB(255, 120, 95));
			g.LightEmission = 1;
			g.LightInfluence = 0;
			g.Speed = new NumberRange(0);
			g.Lifetime = new NumberRange(0.2);
			g.Size = seq([0, 0.4], [0.35, 2.4], [1, 0]);
			g.ZOffset = 1;
			g.LockedToPart = true;
			g.Rate = 0;
			g.Parent = eye;
			this.glints.push(g);
		}
		for (const paw of ["Paw1", "Paw2"]) {
			// tiga cakar tengah, di ujung depan telapaknya
			for (const s of [-1, 0, 1]) {
				const [a, b] = [rig.pin(paw, new Vector3(0.2 * s - 0.09, -0.28, -0.64)), rig.pin(paw, new Vector3(0.2 * s + 0.09, -0.28, -0.64))];
				const cut = trail(rig.mesh, a, b, CLAW, 0.2, seq([0, 0.2], [0.5, 0.45], [1, 1]));
				cut.FaceCamera = true; // dari samping pitanya tipis banget kalau nggak ngadep kamera
				cut.WidthScale = seq([0, 1], [1, 0.1]);
				cut.LightEmission = 0.5;
				this.clawTrails.push(cut);
			}
			const mark = trail(rig.mesh, rig.pin(paw, new Vector3(-0.26, -0.36, -0.1)), rig.pin(paw, new Vector3(0.26, -0.36, -0.1)), Color3.fromRGB(58, 44, 32), 1.7, seq([0, 0.35], [0.7, 0.5], [1, 1]));
			mark.LightInfluence = 1;
			mark.LightEmission = 0;
			this.drags.push(mark);
		}
		this.fur = rig.mesh.FindFirstChildOfClass("SurfaceAppearance");
		if (this.fur) {
			this.glow = this.fur.EmissiveStrength;
			// biar sekawanan nggak kembar: tiap ekor beda terang dikit
			const shade = 0.84 + math.random() * 0.16;
			this.fur.Color = new Color3(shade * (0.97 + math.random() * 0.03), shade * 0.99, shade);
		}
	}

	glint(): void {
		for (const g of this.glints) g.Emit(1);
	}

	/** Jejak cakar dan mata pas nerjang; bekas seret pas nyungsep. */
	streaks(on: boolean, tier: number): void {
		for (const t of this.eyeTrails) t.Enabled = on && tier > 0;
		for (const t of this.clawTrails) t.Enabled = on && tier > 1;
	}
	drag(on: boolean, tier: number): void {
		for (const t of this.drags) t.Enabled = on && tier > 0;
	}

	/** Tembus pandang pas lewat di depan kamera (0 utuh .. 1 hilang). */
	fade(dt: number, goal: number): void {
		if (goal === 0 && this.ghost === 0) return;
		this.ghost += (goal - this.ghost) * (1 - math.exp(-12 * dt));
		if (goal === 0 && this.ghost < 0.02) this.ghost = 0;
		for (const p of this.skin) p.LocalTransparencyModifier = this.ghost;
		this.shine();
	}

	/** Tanda qi: makin terang pas siap nyerang, ikut pudar pas badannya tembus pandang (nyalanya nggak ikut transparan sendiri). */
	private shine(): void {
		if (this.fur) this.fur.EmissiveStrength = this.glow * (1 + this.anger * 1.2) * (1 - this.ghost);
	}

	/** angry: 0 biasa (cyan) .. 1 siap nyerang (mata merah, tengkuk berdiri, tanda qi-nya menyala) */
	update(dt: number, angry: number): void {
		this.anger += (angry - this.anger) * (1 - math.exp(-(angry > this.anger ? 16 : 5) * dt));
		if (math.abs(this.anger - this.wasAnger) < 0.01) return;
		this.wasAnger = this.anger;
		for (const e of this.eyes) e.Color = this.calm.Lerp(EYE, this.anger);
		this.rig.hackle = this.anger;
		this.shine();
	}
}
