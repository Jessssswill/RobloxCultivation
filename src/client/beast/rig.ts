// Kerangka gerak binatang kaki empat. Client-only: server cuma ngasih tahu lagi ngapain (attribute Act), posenya dihitung di sini
// tiap frame lewat Motor6D.Transform. Kakinya dua ruas dan telapaknya dikunci ke tanah (IK), jadi pas badan jongkok, miring, atau
// keseret, lututnya nekuk sendiri dan kakinya nggak nembus tanah.
// Sendi yang dipakai (dirakit tools/studio/rig-serigala.lua): Body, Neck, Jaw, EarL, EarR, Tail, Hip1-4, Knee1-4, Paw1-4.
// Kaki 1-2 depan (kiri, kanan), 3-4 belakang.

import { Workspace } from "@rbxts/services";

/** Sudut dalam derajat, jarak dalam stud. pitch/np positif = hidung naik. z positif = mundur. */
export interface Pose {
	y: number;
	z: number;
	pitch: number;
	roll: number;
	np: number;
	ny: number;
	nr: number;
	jaw: number;
	/** Ekor: positif = turun. */
	tp: number;
	ty: number;
	/** Telinga: 0 tegak, 1 rebah ke belakang. */
	ear: number;
	/** Kaki depan / belakang: maju, dan angkat. */
	ff: number;
	fl: number;
	bf: number;
	bl: number;
}
const KEYS: (keyof Pose)[] = ["y", "z", "pitch", "roll", "np", "ny", "nr", "jaw", "tp", "ty", "ear", "ff", "fl", "bf", "bl"];
const rest = (): Pose => ({ y: 0, z: 0, pitch: 0, roll: 0, np: 0, ny: 0, nr: 0, jaw: 0, tp: 0, ty: 0, ear: 0, ff: 0, fl: 0, bf: 0, bl: 0 });

const rad = math.rad;
const clamp = math.clamp;
/** 0..1 mulus di antara a dan b */
export const ease = (a: number, b: number, x: number) => {
	const k = clamp((x - a) / (b - a), 0, 1);
	return k * k * (3 - 2 * k);
};
const mix = (a: number, b: number, k: number) => a + (b - a) * k;

/** Pose tiap keadaan. t = detik sejak mulai, k = t / lamanya (0..1). rate = seberapa cepat badannya nyusul pose itu. */
type Act = (t: number, k: number) => Partial<Pose> & { rate: number };
const ACTS: Record<string, Act> = {
	Idle: (t) => ({ y: -0.12 + math.sin(t * 2.1) * 0.05, np: math.sin(t * 1.1) * 4, ny: math.sin(t * 0.47) * 14, jaw: 3, tp: 4, ty: math.sin(t * 1.7) * 14, rate: 6 }),
	// kepala rendah, bahu naik turun, mata nggak lepas dari mangsa
	Prowl: (t) => ({ y: -0.32, pitch: -3, np: -4, ear: 0.45, jaw: 5 + math.sin(t * 3) * 3, tp: 8, ty: math.sin(t * 2.2) * 10, rate: 7 }),
	Chase: () => ({ y: -0.22, np: 6, ear: 0.75, jaw: 9, tp: -12, rate: 9 }),
	Alert: (_, k) => ({ y: 0.08, pitch: 4, np: 16, jaw: k > 0.5 ? 12 : 0, tp: -30, rate: 16 }),
	Howl: (t, k) =>
		k < 0.78
			? { y: -0.05, pitch: 11, np: 52, jaw: 26 + math.sin(t * 26) * 4, ear: 1, tp: 14, rate: 11 }
			: { y: -0.3, np: -4, ear: 0.6, jaw: 10, rate: 14 },
	// jongkok: dada turun, berat pindah ke belakang, pantat goyang nyari pijakan
	Crouch: (t, k) =>
		({ y: mix(-0.5, -1, k), z: mix(0.1, 0.55, k), pitch: -9, roll: math.sin(t * 21) * 3.2 * k, np: 15, jaw: 13, ear: 1, tp: -16, ty: math.sin(t * 19) * 13, ff: 0.45, rate: 15 }),
	// sepersekian detik sebelum lompat: makin rendah, diam total, rahang nutup
	Lock: (t) => ({ y: -1.2, z: 0.95, pitch: -5, roll: math.sin(t * 60) * 0.8, np: 12, jaw: 2, ear: 1, tp: -26, ff: 0.5, bf: 0.2, rate: 24 }),
	Leap: (_, k) =>
		k < 0.3
			? { y: 0.1, z: -0.3, pitch: 26, np: 0, jaw: 20, ear: 1, tp: 16, ff: 0.7, fl: 1.1, bf: -1.35, bl: 0.1, rate: 30 }
			: k < 0.68
				? { y: 0.1, z: -0.45, pitch: 4, np: 12, jaw: 38, ear: 1, tp: 8, ff: 1.5, fl: 1.05, bf: -1.45, bl: 0.9, rate: 18 }
				: { z: -0.35, pitch: -19, np: 22, jaw: 42, ear: 1, tp: -14, ff: 1.35, fl: 0.45, bf: 0.35, bl: 1.05, rate: 16 },
	Land: (_, k) => ({ y: mix(-0.95, 0, ease(0.25, 1, k)), pitch: mix(-9, 0, ease(0.2, 0.9, k)), np: 12, jaw: mix(0, 8, k), ear: 0.9, ff: 0.3, tp: -10, rate: k < 0.2 ? 30 : 10 }),
	// nyungsep: dagu kena tanah, pantat kelempar ke atas, keseret, terus geleng-geleng dan bangun
	Skid: (t, k) => {
		if (t < 0.36) {
			const up = math.sin(clamp(t / 0.36, 0, 1) * math.pi);
			return { y: -0.85, z: -0.2, pitch: -25 - up * 7, roll: 9, np: -20, nr: 16, jaw: 0, ear: 1, tp: -40 * up, ff: 1.15, fl: 0.1, bf: 0.1, bl: 0.75 * up, rate: 34 };
		}
		if (k < 0.62) return { y: -1.2, pitch: -7, roll: 7, np: -24, nr: 20, jaw: 6, ear: 1, tp: 26, ff: 1.05, bf: 0.35, rate: 11 };
		if (k < 0.9) return { y: -0.6, pitch: 3, np: 2, ny: math.sin(t * 34) * 26, nr: math.sin(t * 34 + 1) * 14, jaw: 8, ear: 0.6, tp: 8, ff: 0.3, rate: 26 };
		return { y: -0.2, np: 0, jaw: 8, ear: 0.6, rate: 12 };
	},
	// ditangkis: kepala mental ke atas, kaki depan kelepas dari tanah
	Rebound: (t, k) =>
		k < 0.55
			? { y: 0.05, z: 0.4, pitch: 27, roll: -8, np: 26, nr: -14, jaw: 26, ear: 1, tp: 22, ff: 0.5, fl: 1.25, bf: 0.35, rate: 28 }
			: { y: -0.6, pitch: -4, np: -8, ny: math.sin(t * 30) * 12, ear: 0.8, jaw: 6, rate: 13 },
	// ancang-ancang gigit: kepala ketarik ke belakang, mulut kebuka lebar
	Wind: (t, k) => ({ y: mix(-0.2, -0.45, k), z: mix(0.2, 0.75, k), pitch: 8, roll: math.sin(t * 40) * 0.8 * k, np: mix(10, 24, k), jaw: mix(10, 40, k), ear: 1, tp: -18, ff: 0.35, rate: 13 }),
	Snap: (_, k) =>
		k < 0.28
			? { y: -0.35, z: -1.15, pitch: -7, np: 4, jaw: k < 0.12 ? 44 : -2, ear: 1, tp: 12, ff: 0.75, bf: -0.45, rate: 42 }
			: { y: -0.3, z: -0.2, np: -6, nr: math.sin(k * 24) * 10 * (1 - k), jaw: 2, ear: 0.8, rate: 10 },
	Flinch: () => ({ y: -0.25, np: -12, jaw: 14, ear: 1, tp: 24, rate: 20 }),
	Stun: (t) =>
		({ y: -0.55, pitch: -3, roll: math.sin(t * 2.6) * 6, np: -22 + math.sin(t * 5.2) * 5, ny: math.sin(t * 2.6 + 0.8) * 20, nr: 12, jaw: 16, ear: 0.85, tp: 30, ff: 0.2, rate: 8 }),
	Dead: () => ({ np: -16, nr: 10, jaw: 18, ear: 0.7, tp: 20, rate: 12 }),
};

interface Leg {
	hip: Motor6D;
	knee: Motor6D;
	paw: Motor6D;
	/** Titik pangkal kaki di badan, dan telapak pas berdiri biasa di ruang root. */
	from: Vector3;
	stand: Vector3;
	upper: number;
	lower: number;
	/** Arah lutut: 1 depan, -1 belakang. */
	bend: number;
	front: boolean;
	phase: number;
}

const JOINTS = ["Body", "Neck", "Jaw", "EarL", "EarR", "Tail"] as const;

export class Rig {
	readonly root: BasePart;
	readonly body: BasePart;
	readonly head: BasePart;
	readonly hum: Humanoid;
	/** Tinggi titik tengah root dari tanah. */
	readonly height: number;
	/** Lantai di bawahnya (dari raycast), buat debu dan garis. */
	floor?: RaycastResult;
	private readonly joints = new Map<string, Motor6D>();
	private readonly legs: Leg[] = [];
	private readonly now = rest();
	private act = "Idle";
	private actAt = os.clock();
	private actFor = 0;
	private stride = math.random();
	private slope = new CFrame();
	private lookAt?: Vector3;
	private look = 0;
	private kickAt = -10;
	private kick = Vector3.zero;
	private nextRay = 0;
	private readonly ray = new RaycastParams();
	private deadAt?: number;
	private readonly fall = math.random() < 0.5 ? 1 : -1;

	/** undefined = modelnya belum lengkap (streaming) atau bukan model yang dirakit buat ini */
	static from(model: Model): Rig | undefined {
		const hum = model.FindFirstChildOfClass("Humanoid");
		const root = model.FindFirstChild("HumanoidRootPart");
		const body = model.FindFirstChild("Body");
		const head = model.FindFirstChild("Head");
		if (!hum || !root?.IsA("BasePart") || !body?.IsA("BasePart") || !head?.IsA("BasePart")) return undefined;
		const found = new Map<string, Motor6D>();
		for (const d of model.GetDescendants()) if (d.IsA("Motor6D") && d.Part0 && d.Part1) found.set(d.Name, d);
		for (const n of JOINTS) if (!found.has(n)) return undefined;
		for (let i = 1; i <= 4; i++) for (const n of ["Hip", "Knee", "Paw"]) if (!found.has(n + i)) return undefined;
		return new Rig(model, hum, root, body, head, found);
	}

	private constructor(model: Model, hum: Humanoid, root: BasePart, body: BasePart, head: BasePart, found: Map<string, Motor6D>) {
		this.hum = hum;
		this.root = root;
		this.body = body;
		this.head = head;
		this.height = hum.HipHeight + root.Size.Y / 2;
		for (const n of JOINTS) this.joints.set(n, found.get(n)!);
		for (let i = 1; i <= 4; i++) {
			const [hip, knee, paw] = [found.get("Hip" + i)!, found.get("Knee" + i)!, found.get("Paw" + i)!];
			const from = hip.C0.Position;
			const front = i <= 2;
			// tinggi mata kaki dari tanah pas berdiri
			const ankle = paw.Part1!.Size.Y / 2 + paw.C1.Y;
			this.legs.push({
				hip,
				knee,
				paw,
				from,
				stand: new Vector3(from.X * 1.08, -this.height + ankle, from.Z),
				upper: hip.C1.Y - knee.C0.Y,
				lower: knee.C1.Y - paw.C0.Y,
				bend: front ? -1 : 1,
				front,
				phase: i === 1 ? 0 : i === 2 ? 0.5 : i === 3 ? 0.5 : 0,
			});
		}
		this.ray.FilterType = Enum.RaycastFilterType.Exclude;
		const skip: Instance[] = [];
		for (const n of ["Monsters", "FX", "BeastFX"]) {
			const f = Workspace.FindFirstChild(n);
			if (f) skip.push(f);
		}
		this.ray.FilterDescendantsInstances = skip;
	}

	alive(): boolean {
		return this.root.IsDescendantOf(Workspace) && this.body.Parent !== undefined && this.joints.get("Body")!.Parent !== undefined;
	}

	play(act: string, time: number): void {
		this.act = ACTS[act] ? act : "Idle";
		this.actAt = os.clock();
		this.actFor = time;
	}

	/** Lagi di keadaan ini, dan udah berapa detik. */
	doing(): LuaTuple<[string, number]> {
		return $tuple(this.act, os.clock() - this.actAt);
	}

	watch(at?: Vector3): void {
		this.lookAt = at;
	}

	/** Kena pukul dari arah ini: badannya kesentak, terus balik. */
	hit(from: Vector3, power: number): void {
		const away = this.root.Position.sub(from);
		const inRoot = this.root.CFrame.VectorToObjectSpace(new Vector3(away.X, 0, away.Z));
		if (inRoot.Magnitude < 0.05) return;
		this.kick = inRoot.Unit.mul(power);
		this.kickAt = os.clock();
	}

	footOf(i: number): Vector3 {
		return this.legs[i].paw.Part1!.Position;
	}
	pawOf(i: number): BasePart {
		return this.legs[i].paw.Part1!;
	}

	update(dt: number): void {
		const clock = os.clock();
		const t = clock - this.actAt;
		const goal = ACTS[this.act](t, this.actFor > 0 ? clamp(t / this.actFor, 0, 1) : 0);
		const blend = 1 - math.exp(-goal.rate * dt);
		const p = this.now;
		for (const key of KEYS) p[key] += ((goal[key] ?? 0) - p[key]) * blend;

		const root = this.root.CFrame;
		const dead = this.hum.Health <= 0;
		if (dead && this.deadAt === undefined) this.deadAt = clock;
		const airborne = this.act === "Leap";

		// tanah di bawahnya: badan dan kaki ikut miringnya
		if (clock > this.nextRay) {
			this.nextRay = clock + 0.08;
			this.floor = Workspace.Raycast(root.Position, new Vector3(0, -12, 0), this.ray);
		}
		let slope = new CFrame();
		if (this.floor && !airborne && !dead) {
			const n = root.VectorToObjectSpace(this.floor.Normal);
			if (n.Y > 0.8) slope = CFrame.Angles(math.atan2(n.Z, n.Y), 0, -math.atan2(n.X, n.Y));
		}
		this.slope = this.slope.Lerp(slope, 1 - math.exp(-10 * dt));

		// langkah: telapak yang napak mundur secepat badan maju, jadi nggak kelihatan seluncuran
		const v = root.VectorToObjectSpace(this.root.AssemblyLinearVelocity);
		const speed = airborne || dead ? 0 : new Vector2(v.X, v.Z).Magnitude;
		const moving = ease(1, 4, speed);
		const run = ease(11, 16, speed);
		const half = mix(0.62, 0.95, run);
		const duty = mix(0.6, 0.42, run);
		const sliding = this.act === "Skid" || this.act === "Snap" || this.act === "Rebound" || this.act === "Flinch" || this.act === "Stun";
		if (speed > 0.5) this.stride = (this.stride + (dt * speed * duty) / (2 * half)) % 1;
		const gait = sliding ? 0 : moving;
		const bounce = math.sin(this.stride * math.pi * 2);
		const heading = speed > 0.5 ? new Vector3(v.X, 0, v.Z).Unit : new Vector3(0, 0, -1);

		// sentakan kena pukul
		const since = clock - this.kickAt;
		const jolt = since < 0.6 ? math.min(1, since * 45) * math.exp(-since * 9) : 0;
		const jx = this.kick.X * jolt;
		const jz = this.kick.Z * jolt;

		// kepala ngikutin mangsa, dibatasin biar lehernya nggak muter
		let lookGoal = 0;
		if (this.lookAt && (this.act === "Prowl" || this.act === "Idle" || this.act === "Chase" || this.act === "Alert")) {
			const to = root.PointToObjectSpace(this.lookAt);
			if (to.Magnitude > 1) lookGoal = clamp(math.deg(math.atan2(-to.X, -to.Z)), -72, 72);
		}
		this.look += (lookGoal - this.look) * (1 - math.exp(-9 * dt));

		let bodyCF = this.slope.mul(
			new CFrame(jx * 0.55, p.y + math.abs(bounce) * 0.1 * gait * (1 - run) + bounce * 0.2 * run * gait, p.z + jz * 0.6).mul(
				CFrame.Angles(rad(p.pitch + jz * 13 + math.sin(this.stride * math.pi * 2 + 1) * 6 * run * gait), 0, rad(p.roll - jx * 15 + bounce * 2.5 * (1 - run) * gait)),
			),
		);
		let limp = 0;
		if (dead) {
			// rebah ke samping, dihitung dari arah dunia biar tetap rebah walau kotaknya ikut keguling
			limp = ease(0, 0.34, clock - this.deadAt!);
			const [, yaw] = root.ToOrientation();
			const down = this.floor ? this.floor.Position.Y + this.body.Size.X / 2 + 0.05 : root.Position.Y;
			const lying = new CFrame(root.X, mix(root.Y, down, limp), root.Z).mul(CFrame.Angles(0, yaw, 0)).mul(CFrame.Angles(0, 0, rad(86 * limp * this.fall)));
			bodyCF = root.ToObjectSpace(lying);
		}
		const set = (name: string, cf: CFrame) => (this.joints.get(name)!.Transform = cf);
		set("Body", bodyCF);
		set(
			"Neck",
			CFrame.Angles(0, rad(this.look * 0.85 + p.ny - jx * 26), 0).mul(CFrame.Angles(rad(p.np + jz * 20 + bounce * 3 * gait), 0, rad(p.nr + jx * 12))),
		);
		set("Jaw", CFrame.Angles(rad(-math.max(p.jaw + jolt * 16, -2)), 0, 0));
		set("Tail", CFrame.Angles(rad(p.tp + bounce * 6 * gait), rad(p.ty + jx * 30 - v.X * 1.2), 0));
		const twitch = this.act === "Idle" && clock % 3.7 < 0.12 ? 18 : 0;
		set("EarL", CFrame.Angles(rad(p.ear * 62 + twitch), 0, rad(p.ear * 14)));
		set("EarR", CFrame.Angles(rad(p.ear * 62), 0, rad(-p.ear * 14)));

		// kaki
		const inBody = bodyCF.Inverse();
		for (const leg of this.legs) {
			const reach = leg.front ? p.ff : p.bf;
			let lift = leg.front ? p.fl : p.bl;
			let along = 0;
			if (gait > 0) {
				// jalan: selang-seling silang. lari: depan bareng, belakang bareng, beda setengah putaran
				const gallop = leg.front ? (leg.stand.X < 0 ? 0 : 0.12) : leg.stand.X < 0 ? 0.5 : 0.62;
				const u = (this.stride + mix(leg.phase, gallop, run)) % 1;
				if (u < duty) along = half * (1 - (2 * u) / duty);
				else {
					const s = (u - duty) / (1 - duty);
					along = half * (-1 + 2 * ease(0, 1, s));
					lift += math.sin(s * math.pi) * mix(0.42, 0.7, run) * gait;
				}
				along *= gait;
			}
			const foot = this.slope.mul(leg.stand.add(heading.mul(along)).add(new Vector3(0, lift, -reach)));
			const to = inBody.mul(foot).sub(leg.from);
			const reachMax = leg.upper + leg.lower - 0.02;
			const d = clamp(to.Magnitude, 0.45, reachMax);
			const aim = math.atan2(-to.Z, -to.Y);
			const side = clamp(math.atan2(to.X, math.sqrt(to.Y * to.Y + to.Z * to.Z)), -0.5, 0.5);
			const atHip = math.acos(clamp((leg.upper ** 2 + d * d - leg.lower ** 2) / (2 * leg.upper * d), -1, 1));
			const atKnee = math.acos(clamp((leg.upper ** 2 + leg.lower ** 2 - d * d) / (2 * leg.upper * leg.lower), -1, 1));
			let hip = aim + leg.bend * atHip;
			let knee = -leg.bend * (math.pi - atKnee);
			let level = -(hip + knee) - rad(p.pitch) * (airborne ? 0 : 1);
			if (airborne || lift > 0.05) level = mix(level, leg.front ? 0.5 : -0.7, clamp(lift, 0, 1));
			if (limp > 0) {
				hip = mix(hip, (leg.front ? 0.5 : -0.45) + leg.stand.X * 0.12, limp);
				knee = mix(knee, leg.bend * -0.55, limp);
				level = mix(level, -0.4, limp);
			}
			leg.hip.Transform = CFrame.Angles(0, 0, side * (1 - limp)).mul(CFrame.Angles(hip, 0, 0));
			leg.knee.Transform = CFrame.Angles(knee, 0, 0);
			leg.paw.Transform = CFrame.Angles(level, 0, 0);
		}
	}
}
