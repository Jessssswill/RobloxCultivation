// Aura pedang es (Tool dengan attribute Element = "Ice") buat semua karakter di layar pemain ini.
// Reaksinya: diam = muter pelan, jalan/lari = nyusut ke gagang, gantinya bayangan bilah, nebas = muter cepat + nyembur salju, skill V = kesedot ke bilah, kebuka lagi habis kibasan.
// Nggak berat: jumlah helaian dan partikel ikut tier SwordFX (attribute FXQuality 1-3 di Player).

import { Players, ReplicatedStorage, RunService, Workspace } from "@rbxts/services";
import { SkillBeats, SwordAura } from "client/swordAura/aura";

interface SwordFX {
	/** 3 = penuh, 2 = sedang, 1 = HP, 0 = kejauhan. */
	TierFor(this: void, character: Model): number;
}
const swordFX = require(ReplicatedStorage.WaitForChild("SwordFX") as ModuleScript) as SwordFX;

/** Skill V. Kalau modulnya nggak ada (place tes), pakai angka yang sama. */
const iceLotus = ReplicatedStorage.FindFirstChild("IceLotus");
const beats: SkillBeats = iceLotus?.IsA("ModuleScript")
	? (require(iceLotus) as { EVENTS: SkillBeats }).EVENTS
	: { wipe: 0.55, wipeEnd: 1.4, flick: 6.88 };
/** Aura udah kebuka penuh lagi segini detik sejak V. */
const SKILL_OVER = beats.flick + 2.2;

const folder = new Instance("Folder");
folder.Name = "SwordAuraFX";
folder.Parent = Workspace;

interface Entry {
	tool: Tool;
	aura?: SwordAura;
	tier: number;
	checkAt: number;
	/** os.clock() pas skill V mulai. */
	skillFrom?: number;
}
const entries = new Map<Model, Entry>();

function iceSword(character: Model): Tool | undefined {
	const tool = character.FindFirstChildOfClass("Tool");
	return tool && tool.GetAttribute("Element") === "Ice" ? tool : undefined;
}

/** Detik sejak skill V mulai, undefined kalau lagi nggak skill. Skill V bikin model ini di tiap client pas mulai. */
function skillTime(entry: Entry, player: Player, now: number): number | undefined {
	const running = Workspace.FindFirstChild("IceLotusFX")?.FindFirstChild(`IceLotus_${player.Name}`) !== undefined;
	if (entry.skillFrom === undefined) {
		if (!running) return undefined;
		entry.skillFrom = now;
	}
	const t = now - entry.skillFrom;
	if (t < SKILL_OVER) {
		// keputus di tengah (mati, dibatalin): langsung kebuka lagi
		if (!running && t < beats.flick) entry.skillFrom = now - beats.flick;
		return now - entry.skillFrom;
	}
	if (!running) entry.skillFrom = undefined;
	return undefined;
}

function drop(character: Model) {
	entries.get(character)?.aura?.destroy();
	entries.delete(character);
}

function step(player: Player, character: Model, dt: number) {
	const tool = iceSword(character);
	let entry = entries.get(character);
	if (entry && entry.tool !== tool) {
		drop(character);
		entry = undefined;
	}
	if (!tool) return;
	const sword = tool.FindFirstChild("Sword");
	const base = sword?.FindFirstChild("BladeBase");
	const tip = sword?.FindFirstChild("BladeTip");
	const root = character.FindFirstChild("HumanoidRootPart");
	if (!sword?.IsA("BasePart") || !base?.IsA("Attachment") || !tip?.IsA("Attachment") || !root?.IsA("BasePart")) return;

	if (!entry) {
		entry = { tool, tier: -1, checkAt: 0 };
		entries.set(character, entry);
	}
	const now = os.clock();
	if (now >= entry.checkAt) {
		entry.checkAt = now + 0.5;
		const tier = swordFX.TierFor(character);
		if (tier !== entry.tier) {
			entry.aura?.destroy();
			entry.tier = tier;
			entry.aura = tier > 0 ? new SwordAura(tier, folder) : undefined;
		}
	}
	const visible = sword.LocalTransparencyModifier < 0.5 && sword.Transparency < 0.9;
	entry.aura?.update(dt, sword, base.WorldPosition, tip.WorldPosition, root, visible, skillTime(entry, player, now), beats);
}

RunService.PreRender.Connect((dt) => {
	for (const player of Players.GetPlayers()) {
		const character = player.Character;
		if (character) step(player, character, dt);
	}
	// karakter yang udah hilang (mati, keluar)
	for (const [character] of entries) if (!character.IsDescendantOf(Workspace)) drop(character);
});
