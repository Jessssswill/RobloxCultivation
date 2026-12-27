// Otak binatang buas yang nyerang bareng (sekarang cuma SpiritWolf). Dipanggil dari MonsterAI di dalam modelnya.
//   ngitarin -> dapat giliran -> terkam (jongkok, garis merah, lompat) atau gigit kalau dekat -> balik ngitarin
// Terkaman yang dihindari bikin dia nyungsep dan kebuka. Yang di-parry pusing (StunUntil, dari CombatCore).
// Server cuma nentuin gerak dan siapa yang kena. Pose, garis merah, debu, dan mata menyala digambar di layar pemain
// (src/client/beast) dari attribute Act / ActFor / ActN / Aim / Prey, jadi mulus dan nggak makan jaringan.
// Angka per monster tetap dari attribute template: Damage, Cooldown, AttackRange, Windup, Aggro, Leash.

import { Players, RunService, ServerScriptService, Workspace } from "@rbxts/services";

// lewat script.Parent, bukan import biasa: import di server jadi jalur tetap ServerScriptService.TS, sedangkan ice.project.json
// naruh folder ini di ServerScriptService.Beast
const pack = require(script.Parent!.WaitForChild("pack") as ModuleScript) as typeof import("./pack");

interface CombatCore {
	ground(this: void, pos: Vector3, up?: number): Vector3;
	damagePlayer(this: void, char: Model, dmg: number, src?: Model, heavy?: boolean): "none" | "dodge" | "parry" | "hit";
	shakeNear(this: void, pos: Vector3, power: number, time: number, radius: number): void;
}
const Core = require(ServerScriptService.WaitForChild("CombatCore") as ModuleScript) as CombatCore;

export const TUNE = {
	/** Terkaman: jongkok sambil ngikutin pemain, terus arahnya dikunci sebentar sebelum lompat. */
	crouch: 0.4,
	lock: 0.22,
	/** Jarak yang bikin dia milih nerkam, dan jarak lompat paling jauh. */
	pounceMin: 9,
	pounceMax: 23,
	leapMax: 27,
	/** Kecepatan lompat (stud/detik) dan batas lamanya. */
	leapSpeed: 44,
	leapTime: [0.36, 0.56] as const,
	/** Nebak arah lari pemain segini detik ke depan: lari lurus tetap kena, belok atau dash lolos. */
	lead: 0.3,
	leadMax: 6,
	/** Mendarat segini stud lewat dari pemain. */
	past: 2.5,
	/** Setengah lebar jalur terkaman. Garis merahnya digambar selebar ini juga. */
	half: 2.3,
	/** Nyungsep: lamanya kebuka, dan kebuka lebih lama kalau nabrak pohon atau tembok. */
	open: 1.05,
	openWall: 1.4,
	slide: 24,
	/** Segini kemungkinannya milih nerkam. Sisanya lari mendekat buat gigit. */
	pounceOdds: 0.85,
	/** Mau nerkam tapi jalurnya kehalang pohon atau kawan: ngitar dulu nyari celah segini detik, baru nyerah dan lari gigit. */
	patience: 2.2,
	/** Jarak titik tengah badan ke ujung moncong. */
	nose: 4.8,
	/** Habis gigit, diam sebentar dekat pemain sebelum balik ngitarin. */
	linger: 0.7,
	/** Ngitarin: jarak dan kecepatan (kali WalkSpeed). */
	ring: [10.5, 13] as const,
	prowl: 0.5,
	/** Jarak antar kawan pas ngitarin (badannya 8 stud dari moncong ke ekor). */
	apart: 9,
	/** Kena pukul: gerakannya kepotong segini detik, dan kedorong sekitar 1 stud (lebih jauh = pukulan combo berikutnya meleset). */
	flinch: 0.32,
	push: 9,
	pushTime: 0.1,
	/** Habis kena pukul dia tetap ngadepin pemain segini detik, nggak kabur ngitar di tengah combo. */
	stand: 0.8,
};

type Act =
	| "Idle"
	| "Prowl"
	| "Chase"
	| "Howl"
	| "Alert"
	| "Crouch"
	| "Lock"
	| "Leap"
	| "Land"
	| "Skid"
	| "Rebound"
	| "Wind"
	| "Snap"
	| "Flinch"
	| "Stun"
	| "Dead";

const flat = (v: Vector3) => new Vector3(v.X, 0, v.Z);
const between = (r: readonly [number, number]) => r[0] + math.random() * (r[1] - r[0]);

function bodyOf(char: Model): BasePart | undefined {
	const h = char.FindFirstChildOfClass("Humanoid");
	const r = char.FindFirstChild("HumanoidRootPart");
	return h && h.Health > 0 && r?.IsA("BasePart") ? r : undefined;
}

export function run(m: Model): void {
	const hum = m.WaitForChild("Humanoid") as Humanoid;
	const root = m.WaitForChild("HumanoidRootPart") as BasePart;
	const center = root.WaitForChild("RootAttachment") as Attachment;
	pcall(() => root.SetNetworkOwner(undefined));
	const home = root.Position;
	const num = (name: string, other: number) => (m.GetAttribute(name) as number | undefined) ?? other;

	// ---------------------------------------------------------------- gerak
	const align = new Instance("AlignOrientation");
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment;
	align.Attachment0 = center;
	align.MaxTorque = 1e6;
	align.Responsiveness = 28;
	align.Enabled = false;
	align.Parent = root;
	const thrust = new Instance("LinearVelocity");
	thrust.Attachment0 = center;
	thrust.VelocityConstraintMode = Enum.VelocityConstraintMode.Plane;
	thrust.PrimaryTangentAxis = new Vector3(1, 0, 0);
	thrust.SecondaryTangentAxis = new Vector3(0, 0, 1);
	thrust.MaxForce = 1e5;
	thrust.Enabled = false;
	thrust.Parent = root;

	const face = (at: Vector3) => {
		const d = flat(at.sub(root.Position));
		if (d.Magnitude < 0.1) return;
		align.CFrame = CFrame.lookAt(Vector3.zero, d);
		align.Enabled = true;
		hum.AutoRotate = false;
	};
	const walk = (to: Vector3, speed: number) => {
		align.Enabled = false;
		hum.AutoRotate = true;
		const d = flat(to);
		hum.Move(d.Magnitude > 0.01 ? d.Unit.mul(speed) : Vector3.zero);
	};
	const halt = () => hum.Move(Vector3.zero);
	let shoved = 0;
	const drive = (v: Vector3) => {
		shoved += 1;
		thrust.PlaneVelocity = new Vector2(v.X, v.Z);
		thrust.Enabled = true;
	};
	const coast = () => {
		shoved += 1;
		thrust.Enabled = false;
	};
	const shove = (v: Vector3, time: number) => {
		drive(v);
		const mine = shoved;
		task.delay(time, () => {
			if (shoved === mine) coast();
		});
	};

	// ---------------------------------------------------------------- keadaan
	let act: Act | undefined;
	let acts = 0;
	/** Kasih tahu layar pemain lagi ngapain. ActN selalu berubah, jadi dua gigitan berturut-turut tetap kebaca dua kali. */
	const show = (name: Act, time = 0) => {
		if (act === name && time === 0) return;
		act = name;
		acts += 1;
		m.SetAttribute("Act", name);
		m.SetAttribute("ActFor", time);
		m.SetAttribute("ActN", acts);
	};
	const stunned = () => num("StunUntil", 0) > os.clock();
	let flinchUntil = 0;
	let airborne = false;
	const flinching = () => flinchUntil > os.clock();
	/** Serangan yang lagi disiapin harus batal? */
	const broken = () => hum.Health <= 0 || stunned() || flinching();
	const hurt = (char: Model) => Core.damagePlayer(char, num("Damage", 10), m);

	const findPrey = (): Model | undefined => {
		let best: Model | undefined;
		let bestD = num("Aggro", 35);
		for (const p of Players.GetPlayers()) {
			const char = p.Character;
			const r = char && bodyOf(char);
			if (!char || !r || r.Position.sub(home).Magnitude > num("Leash", 60)) continue;
			const d = r.Position.sub(root.Position).Magnitude;
			if (d < bestD) [best, bestD] = [char, d];
		}
		return best;
	};

	let lastHealth = hum.Health;
	hum.HealthChanged.Connect((h) => {
		const lost = lastHealth - h;
		lastHealth = h;
		if (lost <= 0 || h <= 0 || airborne || stunned() || m.GetAttribute("Heavy")) return;
		flinchUntil = os.clock() + TUNE.flinch;
		const by = Players.GetPlayerByUserId(num("LastHitBy", 0));
		const from = by?.Character && bodyOf(by.Character);
		if (!from) return;
		const away = flat(root.Position.sub(from.Position));
		// pukulan berat udah ngelempar sendiri (CombatCore), jangan ditahan
		if (away.Magnitude > 0.1 && flat(root.AssemblyLinearVelocity).Magnitude < 25) shove(away.Unit.mul(TUNE.push), TUNE.pushTime);
	});

	// ---------------------------------------------------------------- terkaman
	const sight = new RaycastParams();
	sight.FilterType = Enum.RaycastFilterType.Exclude;
	sight.RespectCanCollide = true; // daun dan semak yang bisa ditembus badan nggak ngehalangin

	const canPounce = (prey: Model, r: BasePart): boolean => {
		const to = r.Position.sub(root.Position);
		const dist = flat(to).Magnitude;
		if (dist < TUNE.pounceMin || dist > TUNE.pounceMax || math.abs(to.Y) > 7) return false;
		const skip: Instance[] = [];
		for (const n of ["FX", "Monsters"]) {
			const f = Workspace.FindFirstChild(n);
			if (f) skip.push(f);
		}
		for (const p of Players.GetPlayers()) if (p.Character) skip.push(p.Character);
		sight.FilterDescendantsInstances = skip;
		if (Workspace.Spherecast(root.Position.add(new Vector3(0, 1.5, 0)), 1.2, to, sight)) return false;
		// jangan nerkam lewat badan kawan
		const dir = flat(to).Unit;
		for (const mate of pack.mates(prey, m)) {
			const off = flat(mate.GetPivot().Position.sub(root.Position));
			const along = off.Dot(dir);
			if (along > 0 && along < dist && off.sub(dir.mul(along)).Magnitude < 4) return false;
		}
		return true;
	};

	const landingFor = (r: BasePart): Vector3 => {
		let lead = flat(r.AssemblyLinearVelocity).mul(TUNE.lead);
		if (lead.Magnitude > TUNE.leadMax) lead = lead.Unit.mul(TUNE.leadMax);
		const to = flat(r.Position.add(lead).sub(root.Position));
		const len = math.clamp(to.Magnitude + TUNE.past, 8, TUNE.leapMax);
		const spot = root.Position.add((to.Magnitude > 0.1 ? to.Unit : root.CFrame.LookVector).mul(len));
		return Core.ground(new Vector3(spot.X, math.max(root.Position.Y, r.Position.Y), spot.Z), 4);
	};

	/** true = serangannya jadi (kena atau meleset), false = batal di tengah jongkok */
	const pounce = (r: BasePart): boolean => {
		halt();
		let aim = landingFor(r);
		m.SetAttribute("Aim", aim);
		show("Crouch", TUNE.crouch);
		let sent = 0;
		for (let t = 0; t < TUNE.crouch; t += RunService.Heartbeat.Wait()[0]) {
			if (broken()) return false;
			if (r.Parent) aim = landingFor(r);
			face(aim);
			if (t - sent > 0.06) {
				sent = t;
				m.SetAttribute("Aim", aim);
			}
		}
		m.SetAttribute("Aim", aim);
		show("Lock", TUNE.lock);
		face(aim);
		for (let t = 0; t < TUNE.lock; t += RunService.Heartbeat.Wait()[0]) if (broken()) return false;

		const from = root.Position;
		const path = flat(aim.sub(from));
		const dir = path.Unit;
		const time = math.clamp(path.Magnitude / TUNE.leapSpeed, TUNE.leapTime[0], TUNE.leapTime[1]);
		const speed = path.Magnitude / time;
		const rise = aim.Y + hum.HipHeight + root.Size.Y / 2 - from.Y;
		show("Leap", time);
		airborne = true;
		hum.ChangeState(Enum.HumanoidStateType.Freefall);
		drive(dir.mul(speed));
		root.AssemblyLinearVelocity = dir.mul(speed).add(new Vector3(0, rise / time + (Workspace.Gravity * time) / 2, 0));

		const tried = new Set<Model>();
		let outcome: "miss" | "hit" | "guard" | "parry" | "wall" = "miss";
		let blocked = 0;
		for (let t = 0; t < time + 0.3; ) {
			const dt = RunService.Heartbeat.Wait()[0];
			t += dt;
			if (hum.Health <= 0 || stunned()) break;
			for (const p of Players.GetPlayers()) {
				const char = p.Character;
				const body = char && bodyOf(char);
				if (!char || !body || tried.has(char)) continue;
				const off = body.Position.sub(root.Position);
				const along = flat(off).Dot(dir);
				if (along < -1.5 || along > 4.5 || math.abs(off.Y) > 7 || flat(off).sub(dir.mul(along)).Magnitude > TUNE.half) continue;
				tried.add(char);
				const guarding = char.GetAttribute("Blocking") === true;
				const got = hurt(char);
				if (got === "parry") outcome = "parry";
				else if (got === "hit") {
					outcome = guarding ? "guard" : "hit";
					if (!guarding) body.AssemblyLinearVelocity = dir.mul(24).add(new Vector3(0, 12, 0));
				}
			}
			if (outcome !== "miss") break;
			blocked = flat(root.AssemblyLinearVelocity).Dot(dir) < speed * 0.35 ? blocked + dt : 0;
			if (blocked > 0.07) {
				outcome = "wall";
				break;
			}
			if (t > time * 0.8 && hum.FloorMaterial !== Enum.Material.Air) break;
		}
		airborne = false;
		coast();
		if (hum.Health <= 0) return true;
		if (outcome === "parry" || outcome === "guard") {
			// mental balik dari pedang / tameng (dia lagi di udara, jadi dorongan ke atasnya kecil aja)
			root.AssemblyLinearVelocity = dir.mul(-20).add(new Vector3(0, 3, 0));
			if (outcome === "guard") {
				show("Rebound", 0.55);
				task.wait(0.55);
			}
		} else if (stunned()) {
			root.AssemblyLinearVelocity = Vector3.zero;
		} else if (outcome === "hit") {
			root.AssemblyLinearVelocity = dir.mul(6).add(new Vector3(0, -10, 0));
			show("Land", 0.4);
			task.wait(0.4);
		} else {
			// meleset: muka duluan, keseret, terus kebuka
			const open = outcome === "wall" ? TUNE.openWall : TUNE.open;
			show("Skid", open);
			Core.shakeNear(root.Position, 0.22, 0.12, 22);
			for (let t = 0; t < open; t += RunService.Heartbeat.Wait()[0]) {
				if (hum.Health <= 0 || stunned()) break;
				if (outcome === "miss" && !flinching()) {
					if (t < 0.32) drive(dir.mul(TUNE.slide * (1 - t / 0.32)));
					else if (thrust.Enabled) coast();
				}
			}
			if (!flinching()) coast();
		}
		return true;
	};

	// ---------------------------------------------------------------- gigitan
	const reach = () => num("AttackRange", 6) + 3;
	const bite = (r: BasePart): boolean => {
		const wind = num("Windup", 0.5);
		halt();
		face(r.Position);
		show("Wind", wind);
		for (let t = 0; t < wind; t += RunService.Heartbeat.Wait()[0]) {
			if (broken()) return false;
			if (t < wind * 0.5 && r.Parent) face(r.Position);
		}
		const cf = CFrame.lookAt(root.Position, root.Position.add(flat(root.CFrame.LookVector)));
		show("Snap", 0.4);
		// maju secukupnya: moncongnya sampai ke pemain, badannya nggak masuk ke badan pemain
		const gap = r.Parent ? flat(r.Position.sub(root.Position)).Magnitude - TUNE.nose : 0;
		if (gap > 0.3) shove(cf.LookVector.mul(28), math.min(gap / 28, 0.12));
		const wide = root.Size.X + 4;
		for (const p of Players.GetPlayers()) {
			const body = p.Character && bodyOf(p.Character);
			if (!body) continue;
			const at = cf.PointToObjectSpace(body.Position);
			if (math.abs(at.X) <= wide / 2 && math.abs(at.Y) <= 6 && at.Z <= 0 && at.Z >= -reach()) hurt(p.Character!);
		}
		task.wait(0.4);
		return true;
	};

	// ---------------------------------------------------------------- label pusing
	const dizzy = new Instance("BillboardGui");
	dizzy.Size = UDim2.fromOffset(90, 26);
	dizzy.StudsOffsetWorldSpace = new Vector3(0, root.Size.Y + 4, 0);
	dizzy.AlwaysOnTop = true;
	dizzy.Enabled = false;
	dizzy.Adornee = root;
	const text = new Instance("TextLabel");
	text.Size = UDim2.fromScale(1, 1);
	text.BackgroundTransparency = 1;
	text.Text = "STUNNED";
	text.TextColor3 = Color3.fromRGB(255, 230, 90);
	text.TextStrokeTransparency = 0.2;
	text.Font = Enum.Font.FredokaOne;
	text.TextScaled = true;
	text.Parent = dizzy;
	dizzy.Parent = root;

	// ---------------------------------------------------------------- loop utama
	let prey: Model | undefined;
	let turn = false;
	let turnUntil = 0;
	let leap = math.random() < TUNE.pounceOdds;
	let readyAt = os.clock() + math.random() * 0.8;
	let lingerUntil = 0;
	let side = math.random() < 0.5 ? 1 : -1;
	let radius = between(TUNE.ring);
	let stuck = 0;

	const drop = () => {
		if (prey) pack.leave(prey, m);
		prey = undefined;
		turn = false;
	};
	hum.Died.Connect(() => {
		dizzy.Enabled = false;
		align.Enabled = false;
		coast();
		drop();
		show("Dead");
	});

	/** Diam ngadepin pemain. */
	const brace = (r: BasePart) => {
		halt();
		face(r.Position);
		show("Idle");
	};
	/** Jalan muter di sekitar pemain, sambil jaga jarak sama kawan. */
	const prowl = (target: Model, r: BasePart, dist: number) => {
		const out = flat(root.Position.sub(r.Position));
		const swing = CFrame.Angles(0, side * math.rad(38), 0).mul(out.Magnitude > 0.1 ? out.Unit : new Vector3(1, 0, 0));
		let go = r.Position.add(swing.mul(radius)).sub(root.Position);
		go = flat(go).Unit;
		for (const mate of pack.mates(target, m)) {
			const off = flat(root.Position.sub(mate.GetPivot().Position));
			if (off.Magnitude < TUNE.apart && off.Magnitude > 0.05) go = go.add(off.Unit.mul((TUNE.apart - off.Magnitude) / 5));
		}
		const far = dist > radius + 6;
		walk(go, far ? 1 : TUNE.prowl);
		show(far ? "Chase" : "Prowl");
		// kehalang pohon atau kawan: balik arah
		stuck = flat(root.AssemblyLinearVelocity).Magnitude < 1.5 ? stuck + 1 : 0;
		if (stuck > 5) {
			stuck = 0;
			side = -side;
			radius = between(TUNE.ring);
		}
	};

	while (hum.Health > 0 && m.Parent) {
		task.wait(0.1);
		if (hum.Health <= 0) break;
		if (stunned()) {
			if (!dizzy.Enabled) {
				dizzy.Enabled = true;
				if (prey) pack.endTurn(prey, m);
				turn = false;
				readyAt = os.clock() + num("Cooldown", 2);
			}
			align.Enabled = false;
			halt();
			show("Stun");
			continue;
		}
		if (dizzy.Enabled) dizzy.Enabled = false;
		if (flinching()) {
			halt();
			const from = prey && bodyOf(prey);
			if (from) face(from.Position);
			show("Flinch");
			readyAt = math.max(readyAt, os.clock() + 0.45);
			lingerUntil = os.clock() + TUNE.stand;
			continue;
		}

		const target = findPrey();
		if (target !== prey) {
			drop();
			prey = target;
			m.SetAttribute("Prey", target && Players.GetPlayerFromCharacter(target)?.UserId);
			const r = target && bodyOf(target);
			if (target && r) {
				const first = pack.join(target, m) === 0;
				halt();
				face(r.Position);
				const time = first ? 0.85 : 0.4;
				show(first ? "Howl" : "Alert", time);
				for (let t = 0; t < time && !broken(); ) t += task.wait();
				continue;
			}
		}
		const r = target && bodyOf(target);
		if (!target || !r) {
			const back = home.sub(root.Position);
			if (flat(back).Magnitude > 6) {
				walk(back, 0.8);
				show("Chase");
			} else {
				halt();
				show("Idle");
			}
			if (hum.Health < hum.MaxHealth) hum.Health = math.min(hum.MaxHealth, hum.Health + hum.MaxHealth * 0.02);
			continue;
		}

		const now = os.clock();
		const dist = flat(r.Position.sub(root.Position)).Magnitude;
		const near = dist <= num("AttackRange", 6) + 1;
		if (now >= readyAt && !turn) {
			// yang mau nerkam nunggu celah dulu, jadi nggak makan giliran kawan
			const go = near || !leap || now > readyAt + TUNE.patience || canPounce(target, r);
			if (go && pack.takeTurn(target, m)) {
				turn = true;
				turnUntil = now + 3.5;
			}
		}
		if (turn) {
			let done = false;
			if (near) {
				if (pack.strike(target)) {
					done = true;
					if (bite(r)) lingerUntil = os.clock() + TUNE.linger;
				} else brace(r);
			} else if (leap && canPounce(target, r)) {
				if (pack.strike(target)) {
					done = true;
					pounce(r);
				} else brace(r);
			} else if (now > turnUntil) {
				done = true;
			} else {
				walk(r.Position.sub(root.Position), 1);
				show("Chase");
			}
			if (done) {
				turn = false;
				pack.endTurn(target, m);
				leap = math.random() < TUNE.pounceOdds;
				// sendirian = lebih sering, biar nggak kelamaan muter-muter
				const alone = pack.mates(target, m).size() === 0;
				readyAt = os.clock() + num("Cooldown", 2) * (alone ? 0.55 : 1) * (0.8 + math.random() * 0.4);
				radius = between(TUNE.ring);
				if (math.random() < 0.5) side = -side;
			}
		} else if (now < lingerUntil) brace(r);
		else {
			prowl(target, r, dist);
		}
	}
}
