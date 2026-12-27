// Gerak dan efek binatang buas di layar pemain ini. Server (src/server/beast) cuma nulis attribute di modelnya:
//   Act = lagi ngapain, ActFor = lamanya, ActN = nomor urut, Aim = titik mendarat terkaman, Prey = UserId pemain yang diincer
// Semua model di workspace.Monsters yang punya sendi "Body" otomatis dapat gerakan ini.

import { Players, ReplicatedStorage, RunService, Workspace } from "@rbxts/services";
import { Body, chunks, dust, floorAt, Warning } from "client/beast/fx";
import { Rig } from "client/beast/rig";

interface SwordFX {
	/** 3 = penuh, 2 = sedang, 1 = HP, 0 = kejauhan. */
	TierFor(this: void, character: Model): number;
}
const swordFX = require(ReplicatedStorage.WaitForChild("SwordFX") as ModuleScript) as SwordFX;
const lp = Players.LocalPlayer;
const monsters = Workspace.WaitForChild("Monsters");
/** Lebih jauh dari ini nggak dianimasiin. */
const FAR = 190;
/** Setengah lebar jalur terkaman (sama dengan TUNE.half di src/server/beast/brain.ts). */
const HALF = 2.3;
const ANGRY = new Set(["Crouch", "Lock", "Leap", "Wind", "Snap"]);

interface Beast {
	model: Model;
	rig: Rig;
	body: Body;
	warning?: Warning;
	/** lama seluruh ancang-ancang yang lagi diperingatkan, dan kapan mulainya */
	warnFrom: number;
	warnFor: number;
	lastAct: string;
	health: number;
	nextPuff: number;
	/** Pose mendarat yang nunggu badannya beneran sampai tanah, paling lama sampai jam segini. */
	landBy?: number;
	touched: boolean;
	links: RBXScriptConnection[];
}
const beasts = new Map<Model, Beast>();
const waiting = new Set<Model>();

const flat = (v: Vector3) => new Vector3(v.X, 0, v.Z);
const tierOf = (b: Beast) => swordFX.TierFor(b.model);
const attr = <T>(m: Model, name: string) => m.GetAttribute(name) as T | undefined;

function endWarning(b: Beast): void {
	b.warning?.destroy();
	b.warning = undefined;
}

/** Posisi badan nyampe ke layar pemain sedikit lebih telat daripada attribute, jadi pose mendarat ditahan sampai kakinya nyentuh. */
const LANDINGS = new Set(["Skid", "Land"]);
const HOLD = 0.25;

function onAct(b: Beast): void {
	if (LANDINGS.has(attr<string>(b.model, "Act") ?? "") && b.lastAct === "Leap") b.landBy = os.clock() + HOLD;
	else {
		b.landBy = undefined;
		apply(b);
	}
}

function apply(b: Beast): void {
	const act = attr<string>(b.model, "Act") ?? "Idle";
	const time = attr<number>(b.model, "ActFor") ?? 0;
	const was = b.lastAct;
	b.lastAct = act;
	b.rig.play(act, time);
	const tier = tierOf(b);
	const look = flat(b.rig.root.CFrame.LookVector);
	b.touched = false;

	if (act === "Crouch") {
		endWarning(b);
		b.warning = new Warning(HALF * 2, true);
		b.warnFrom = os.clock();
		b.warnFor = time + 0.22;
	} else if (act === "Lock") {
		b.warning?.lock();
		b.warnFor = os.clock() - b.warnFrom + time;
		b.body.glint();
	} else if (act === "Wind") {
		endWarning(b);
		b.warning = new Warning(b.rig.root.Size.X + 4, false);
		b.warnFrom = os.clock();
		b.warnFor = time;
		b.body.glint();
	} else if (act !== "Leap") endWarning(b);

	b.body.streaks(act === "Leap" || act === "Snap", tier);
	b.body.drag(act === "Skid", tier);
	if (act === "Leap") {
		// tolakan: debu kelempar ke belakang
		dust(b.rig.floor, look.mul(-1), 9, 2.1, tier);
		chunks(b.rig.floor, look.mul(-1), 7, tier);
	} else if (act === "Snap") {
		dust(b.rig.floor, look.mul(-1), 4, 1.3, tier);
	} else if (act === "Rebound" || (act === "Stun" && was === "Leap")) {
		endWarning(b);
		dust(b.rig.floor, Vector3.zero, 5, 1.6, tier);
	}
}

function add(model: Model): boolean {
	const rig = Rig.from(model);
	if (!rig) return false;
	const b: Beast = {
		model,
		rig,
		body: new Body(model, [rig.pawOf(0), rig.pawOf(1)]),
		warnFrom: 0,
		warnFor: 1,
		lastAct: "Idle",
		health: rig.hum.Health,
		nextPuff: 0,
		touched: true,
		links: [],
	};
	b.links.push(model.GetAttributeChangedSignal("ActN").Connect(() => onAct(b)));
	b.links.push(
		rig.hum.HealthChanged.Connect((h) => {
			const lost = b.health - h;
			b.health = h;
			if (lost <= 0) return;
			const by = Players.GetPlayerByUserId(attr<number>(model, "LastHitBy") ?? 0)?.Character?.FindFirstChild("HumanoidRootPart");
			if (by?.IsA("BasePart")) rig.hit(by.Position, h <= 0 ? 1.6 : 1);
		}),
	);
	beasts.set(model, b);
	const act = attr<string>(model, "Act");
	if (act !== undefined && (attr<number>(model, "ActFor") ?? 0) === 0) rig.play(act, 0);
	return true;
}

function drop(b: Beast): void {
	endWarning(b);
	for (const l of b.links) l.Disconnect();
	beasts.delete(b.model);
}

monsters.ChildAdded.Connect((m) => m.IsA("Model") && waiting.add(m));
for (const m of monsters.GetChildren()) if (m.IsA("Model")) waiting.add(m);

// model baru (atau yang baru ke-stream) dicoba lagi sampai lengkap
task.spawn(() => {
	while (true) {
		for (const m of waiting) if (!m.Parent || add(m)) waiting.delete(m);
		for (const [m, b] of beasts) {
			if (b.rig.alive()) continue;
			drop(b);
			if (m.Parent) waiting.add(m);
		}
		task.wait(0.25);
	}
});

RunService.PreSimulation.Connect((dt) => {
	const cam = Workspace.CurrentCamera;
	if (!cam) return;
	for (const [, b] of beasts) {
		if (!b.rig.alive() || b.rig.root.Position.sub(cam.CFrame.Position).Magnitude > FAR) continue;
		const prey = Players.GetPlayerByUserId(attr<number>(b.model, "Prey") ?? 0)?.Character?.FindFirstChild("Head");
		b.rig.watch(prey?.IsA("BasePart") ? prey.Position : undefined);
		b.rig.update(dt);
	}
});

/** Serigala yang ngitar lewat di antara kamera dan pemain jangan nutupin layar. Yang lagi nyerang tetap utuh, kecuali nempel lensa. */
function cover(b: Beast, eye: Vector3, me: Vector3): number {
	const to = me.sub(eye);
	const reach = to.Magnitude;
	const off = b.rig.root.Position.sub(eye);
	const [act] = b.rig.doing();
	const fighting = ANGRY.has(act) || act === "Skid";
	if (off.Magnitude < (fighting ? 5.5 : 7.5)) return 0.85;
	if (fighting || reach < 8 || reach > 40) return 0;
	const along = off.Dot(to.Unit);
	if (along < 0 || along > reach - 5) return 0;
	return off.sub(to.Unit.mul(along)).Magnitude < 4.5 ? 0.7 : 0;
}

RunService.PreRender.Connect((dt) => {
	const cam = Workspace.CurrentCamera;
	const mine = lp.Character?.FindFirstChild("Head");
	const hidden = lp.GetAttribute("SkillCam") === true; // skill V: peringatan merah nggak kebawa ke adegannya
	const now = os.clock();
	for (const [, b] of beasts) {
		if (!b.rig.alive()) continue;
		if (b.landBy !== undefined) {
			const floor = floorAt(b.rig.root.Position, 1);
			if (os.clock() > b.landBy || (floor && b.rig.root.Position.Y - floor.Position.Y < b.rig.height + 0.45)) {
				b.landBy = undefined;
				apply(b);
			}
		}
		const [act, t] = b.rig.doing();
		if (b.rig.hum.Health <= 0) endWarning(b);
		b.body.update(dt, ANGRY.has(act) && b.rig.hum.Health > 0 ? 1 : 0);
		const root = b.rig.root;
		// kamera skill punya penjaga sendiri (skillCameraGuard), jangan rebutan
		if (cam && !hidden && cam.CameraType !== Enum.CameraType.Scriptable)
			b.body.fade(dt, mine?.IsA("BasePart") ? cover(b, cam.CFrame.Position, mine.Position) : 0);
		if (b.warning) {
			const foot = root.Position.sub(new Vector3(0, b.rig.height, 0));
			if (act === "Wind") {
				const reach = (attr<number>(b.model, "AttackRange") ?? 6) + 3;
				b.warning.aim(foot, foot.add(flat(root.CFrame.LookVector).Unit.mul(reach)));
			} else if (act !== "Leap") {
				const aim = attr<Vector3>(b.model, "Aim");
				if (aim) b.warning.aim(foot, aim);
			}
			if (act === "Leap" && t > (attr<number>(b.model, "ActFor") ?? 0.5) * 0.85) endWarning(b);
			else b.warning.update(dt, math.clamp((now - b.warnFrom) / b.warnFor, 0, 1), hidden);
		}
		if (hidden) continue;
		const v = flat(root.AssemblyLinearVelocity);
		if ((act === "Skid" || act === "Land") && !b.touched) {
			b.touched = true;
			const tier = tierOf(b);
			const hit = floorAt(root.Position.add(flat(root.CFrame.LookVector).mul(2.4)));
			dust(hit, act === "Skid" ? flat(root.CFrame.LookVector) : Vector3.zero, act === "Skid" ? 11 : 6, act === "Skid" ? 2.6 : 1.8, tier);
			if (act === "Skid") chunks(hit, flat(root.CFrame.LookVector), 9, tier);
		}
		// keseret atau lari kencang: debu kecil dari kaki
		if (now > b.nextPuff && ((act === "Skid" && t < 0.36) || (act === "Chase" && v.Magnitude > 13))) {
			b.nextPuff = now + (act === "Skid" ? 0.05 : 0.2);
			const tier = tierOf(b);
			if (act === "Skid" || tier > 1) dust(b.rig.floor, v.Magnitude > 1 ? v.Unit.mul(-1) : Vector3.zero, act === "Skid" ? 3 : 2, act === "Skid" ? 1.7 : 0.9, tier);
		}
	}
});
