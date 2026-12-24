// Keeps the view of EVERY skill camera clear (rule from will, 22 Dec 2026): monsters, trees, leaves, bushes and posts between the
// lens and the caster fade out, only on this player's screen, and the lens never sits inside the terrain grass.
// Works by itself whenever a script films the local character (CameraType Scriptable). A skill can say more with attributes on the
// LocalPlayer: SkillCam = true (keep it on, also while gliding back on the normal camera), SkillCamRadius = how much around the
// caster must stay visible in studs (default 4), SkillCamDepth = how far behind the caster it must be clear too (default 0).
// SkillCamSolo = true: only the caster is in the picture (close-up of the sword), all monsters and people are gone for a moment.
// SkillCamKeep = true on a monster: part of the shot (being cut right now), only fades when the lens is about to enter it.
// Basic attacks count too, on the normal camera: while swinging and FIGHT seconds after, only the plants the Roblox camera cannot
// push itself out of (CanQuery or CanCollide off) turn into ghosts. Monsters and walls stay as they are.
// Most of the map's plants have CanQuery off, so rays and normal overlap queries never see them.

const Players = game.GetService("Players");
const RunService = game.GetService("RunService");
const Workspace = game.GetService("Workspace");

const lp = Players.LocalPlayer;
const SCAN = new Vector3(150, 80, 150);
const FADE_IN = 14; // per second
const FADE_OUT = 3.5;
const FADE_OUT_PERSON = 7;
const PERSON = 2.4; // people and monsters only go when they cover the caster himself, not when they stand beside the ice

const FIGHT = 2.5; // seconds
const FIGHT_RADIUS = 2.2;
const FIGHT_NEAR = 5;
const FIGHT_GHOST = 0.88; // a trace of the trunk stays, it is still something you walk around
const FIGHT_EVERY = 0.1; // seconds between looks

type Fadeable = BasePart | Decal;
interface Unit {
	parts: BasePart[];
	person: boolean;
	k: number;
	want: boolean;
	was?: Map<Fadeable, number>;
	guis?: BillboardGui[];
}

const units = new Map<Instance, Unit>();
const owned = new Set<BasePart>(); // a part belongs to ONE unit: leaves inside a tree model would otherwise be faded twice and never come back
let scannedAt: Vector3 | undefined;
let lift = 0;
const TAIL = 5; // seconds after the skill, at most
const TAIL_PERSON = 1.2; // wolves biting the caster keep covering him: without this limit they stayed invisible until they were dead
let filmedAt = 0;
let fightUntil = 0;
let nextLook = 0;
let tail = false; // the skill is over, but the normal camera landed behind a tree: stay on until the player can be seen again

const GRASS = (Workspace.Terrain as Terrain & { GrassLength: number }).GrassLength * 3; // studs; game scripts may read it, only plugins may change it

function isEffect(p: Instance): boolean {
	let top = p;
	while (top.Parent && top.Parent !== Workspace) top = top.Parent;
	return top.Name.find("FX")[0] !== undefined || top.Name.find("Effect")[0] !== undefined;
}

function personOf(p: Instance): Model | undefined {
	let m = p.FindFirstAncestorOfClass("Model");
	while (m) {
		if (m.FindFirstChildOfClass("Humanoid")) return m;
		m = m.FindFirstAncestorOfClass("Model");
	}
	return undefined;
}

function partsOf(m: Instance): BasePart[] {
	const list: BasePart[] = [];
	for (const d of m.GetDescendants()) if (d.IsA("BasePart") && d.Transparency < 0.95) list.push(d);
	return list;
}

function addUnit(key: Instance, list: BasePart[], person: boolean): void {
	const parts = list.filter((p) => !owned.has(p));
	for (const p of parts) owned.add(p);
	units.set(key, { parts, person, k: 0, want: false });
}

/** whole tree / bush / monster at once; giants and buildings part by part */
function addModel(m: Model, person: boolean): void {
	if (units.has(m)) return;
	const parts = partsOf(m);
	if (m.GetExtentsSize().Magnitude > (person ? 45 : 110) || parts.size() > 60) {
		for (const p of parts) if (!owned.has(p)) addUnit(p, [p], person);
	} else addUnit(m, parts, person);
}

function scan(center: Vector3, feet: number, char: Model): void {
	scannedAt = center;
	const ov = new OverlapParams();
	ov.FilterType = Enum.RaycastFilterType.Exclude;
	ov.FilterDescendantsInstances = [char, Workspace.Terrain];
	ov.BruteForceAllSlow = true; // the only query that sees CanQuery = false; once per skill, about 0.5 ms on the full map
	for (const p of Workspace.GetPartBoundsInBox(new CFrame(center), SCAN, ov)) {
		if (p.Transparency >= 0.95 || owned.has(p) || isEffect(p)) continue;
		const person = personOf(p);
		if (person) {
			addModel(person, true);
			continue;
		}
		if (p.Position.Y + p.Size.Y / 2 < feet + 1 || p.Size.Magnitude > 160) continue; // floors, roads, cliffs
		const m = p.FindFirstAncestorOfClass("Model");
		if (m && m.GetExtentsSize().Magnitude <= 110) addModel(m, false);
		else addUnit(p, [p], false);
	}
}

/** monsters walk and spawn while the skill runs */
function addPeople(char: Model, near: Vector3): void {
	const look = (m: Instance) => {
		if (m.IsA("Model") && m !== char && !units.has(m) && m.GetPivot().Position.sub(near).Magnitude < 90) addModel(m, true);
	};
	const monsters = Workspace.FindFirstChild("Monsters");
	if (monsters) for (const m of monsters.GetChildren()) look(m);
	for (const p of Players.GetPlayers()) if (p.Character) look(p.Character);
}

function setFade(u: Unit, k: number): void {
	if (!u.was) {
		u.was = new Map();
		u.guis = [];
		for (const p of u.parts) {
			u.was.set(p, p.LocalTransparencyModifier);
			for (const d of p.GetDescendants()) {
				if (d.IsA("Decal")) u.was.set(d, d.LocalTransparencyModifier);
				else if (u.person && d.IsA("BillboardGui") && d.Enabled) u.guis.push(d);
			}
		}
	}
	for (const [p, was] of u.was) p.LocalTransparencyModifier = was + (1 - was) * k;
	for (const g of u.guis!) g.Enabled = k < 0.5;
	if (k <= 0) {
		u.was = undefined;
		u.guis = undefined;
	}
}

/** does this part cover anything between the lens and the subject? */
function blocks(p: BasePart, person: boolean, from: Vector3, dir: Vector3, reach: number, radius: number, spread: number, near = person ? 6 : 12): boolean {
	const size = p.Size.div(2);
	const bound = size.Magnitude;
	const to = p.Position.sub(from);
	const along = to.Dot(dir);
	if (along < -bound || along > reach + bound) return false;
	// near: this close to the lens the whole picture must be free
	const widest = math.max(radius, near * spread) + 1.5;
	if (to.sub(dir.mul(along)).Magnitude > bound + widest) return false;
	const cf = p.CFrame;
	const steps = math.clamp(math.ceil(reach / 2.5), 3, 22);
	for (let i = 0; i <= steps; i++) {
		const d = 0.4 + (reach - 0.4) * (i / steps);
		const r = math.max(1.2 + (radius - 1.2) * (d / reach), d < near ? d * spread + 0.4 : 0);
		const at = from.add(dir.mul(d));
		const l = cf.PointToObjectSpace(at);
		const c = cf.PointToWorldSpace(
			new Vector3(math.clamp(l.X, -size.X, size.X), math.clamp(l.Y, -size.Y, size.Y), math.clamp(l.Z, -size.Z, size.Z)),
		);
		const depth = c.sub(from).Dot(dir);
		if (depth > -0.5 && depth < reach && c.sub(at).Magnitude <= r) return true;
	}
	return false;
}

const groundRay = new RaycastParams();
groundRay.FilterType = Enum.RaycastFilterType.Include;
groundRay.FilterDescendantsInstances = [Workspace.Terrain];

/** how much the lens must rise to look over the grass instead of through it */
function grassLift(at: Vector3): number {
	const hit = Workspace.Raycast(at.add(new Vector3(0, 6, 0)), new Vector3(0, -40, 0), groundRay);
	if (!hit) return 0;
	const grassy = hit.Material === Enum.Material.Grass || hit.Material === Enum.Material.LeafyGrass;
	return math.max(0, hit.Position.Y + (grassy ? GRASS + 1.3 : 0.8) - at.Y);
}

RunService.BindToRenderStep("SkillCameraGuard", Enum.RenderPriority.Camera.Value + 60, (dt) => {
	const cam = Workspace.CurrentCamera;
	const char = lp.Character;
	const root = char?.FindFirstChild("HumanoidRootPart") as BasePart | undefined;
	const now = os.clock();
	let on = false;
	let fight = false;
	if (cam && char && root) {
		const cf = cam.CFrame;
		const to = root.Position.sub(cf.Position);
		const asked = lp.GetAttribute("SkillCam") === true;
		const filming = asked || (cam.CameraType === Enum.CameraType.Scriptable && to.Magnitude < 75 && to.Magnitude > 2 && to.Unit.Dot(cf.LookVector) > 0.6);
		if (filming) {
			tail = true;
			filmedAt = now;
		} else if (tail) tail = now - filmedAt < TAIL && to.Magnitude > 2 && to.Magnitude < 75 && scannedAt !== undefined && scannedAt.sub(root.Position).Magnitude < 35;
		if (char.GetAttribute("SwordAttacking") === true) fightUntil = now + FIGHT;
		fight = !filming && !tail && now < fightUntil;
		on = filming || tail || fight;
		if (on && !(fight && now < nextLook)) {
			nextLook = now + FIGHT_EVERY;
			let covered = false;
			const radius = fight ? FIGHT_RADIUS : ((lp.GetAttribute("SkillCamRadius") as number | undefined) ?? 4);
			const depth = fight ? 0 : ((lp.GetAttribute("SkillCamDepth") as number | undefined) ?? 0);
			const scripted = cam.CameraType === Enum.CameraType.Scriptable;
			const wantLift = scripted ? grassLift(cf.Position) : 0;
			lift += (wantLift - lift) * (1 - math.exp(-9 * dt));
			let from = cf.Position;
			let dir = cf.LookVector;
			if (lift > 0.02) {
				const aim = from.add(dir.mul(math.max(4, to.Dot(dir))));
				from = from.add(new Vector3(0, lift, 0));
				dir = aim.sub(from).Unit;
				cam.CFrame = CFrame.lookAt(from, aim);
			}
			if (!scannedAt || scannedAt.sub(root.Position).Magnitude > 35) scan(root.Position, root.Position.Y - 3, char);
			const crowd = !fight && now - filmedAt < TAIL_PERSON;
			if (crowd) addPeople(char, root.Position);
			const reach = math.max(1, root.Position.sub(from).Dot(dir) - 1);
			const v = cam.ViewportSize;
			const t = math.tan(math.rad(cam.FieldOfView) / 2);
			const spread = t * math.sqrt(1 + (v.X / math.max(1, v.Y)) ** 2);
			const solo = lp.GetAttribute("SkillCamSolo") === true;
			for (const [key, u] of units) {
				u.want = solo && u.person;
				if (u.want || (u.person && !crowd)) continue;
				const keep = u.person && key.GetAttribute("SkillCamKeep") === true;
				for (const p of u.parts) {
					if (fight && p.CanQuery && p.CanCollide) continue;
					if (blocks(p, u.person, from, dir, keep ? math.min(reach, 5) : u.person ? reach : reach + depth, u.person ? PERSON : radius, spread, fight ? FIGHT_NEAR : undefined)) {
						u.want = true;
						covered = true;
						break;
					}
				}
			}
			if (!filming && !covered) tail = false;
		}
	} else tail = false;
	if (!on) {
		if (units.size() === 0) return;
		lift = 0;
	}
	let busy = on;
	for (const [key, u] of units) {
		const goal = on && u.want ? (fight ? FIGHT_GHOST : 1) : 0;
		if (u.k !== goal) {
			u.k = goal > u.k ? math.min(goal, u.k + FADE_IN * dt) : math.max(goal, u.k - (u.person ? FADE_OUT_PERSON : FADE_OUT) * dt);
			setFade(u, u.k);
		}
		if (u.k > 0) busy = true;
		if (!key.IsDescendantOf(Workspace)) {
			if (u.k > 0) setFade(u, 0); // streamed out or dead: give it back untouched
			for (const p of u.parts) owned.delete(p);
			units.delete(key);
		}
	}
	if (!busy) {
		units.clear();
		owned.clear();
		scannedAt = undefined;
	}
});
