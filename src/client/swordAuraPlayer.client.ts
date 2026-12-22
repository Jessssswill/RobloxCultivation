// Aura pedang es (Tool dengan attribute Element = "Ice") buat semua karakter di layar pemain ini.
// Reaksinya: diam = muter pelan, lari = ketarik ke belakang, nebas = muter cepat + nyembur salju, skill V = mati dulu.
// Nggak berat: jumlah helaian dan partikel ikut tier SwordFX (attribute FXQuality 1-3 di Player).

import { Players, ReplicatedStorage, RunService, Workspace } from "@rbxts/services";
import { SwordAura } from "client/swordAura/aura";

interface SwordFX {
	/** 3 = penuh, 2 = sedang, 1 = HP, 0 = kejauhan. */
	TierFor(this: void, character: Model): number;
}
const swordFX = require(ReplicatedStorage.WaitForChild("SwordFX") as ModuleScript) as SwordFX;

const folder = new Instance("Folder");
folder.Name = "SwordAuraFX";
folder.Parent = Workspace;

interface Entry {
	tool: Tool;
	aura?: SwordAura;
	tier: number;
	checkAt: number;
}
const entries = new Map<Model, Entry>();

function iceSword(character: Model): Tool | undefined {
	const tool = character.FindFirstChildOfClass("Tool");
	return tool && tool.GetAttribute("Element") === "Ice" ? tool : undefined;
}

/** Skill V (Frozen Domain) bikin model ini di tiap client selama jalan; aura minggir dulu. */
function inFrozenDomain(player: Player) {
	return Workspace.FindFirstChild("IceLotusFX")?.FindFirstChild(`IceLotus_${player.Name}`) !== undefined;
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
	const visible = sword.LocalTransparencyModifier < 0.5 && sword.Transparency < 0.9 && !inFrozenDomain(player);
	entry.aura?.update(dt, sword, base.WorldPosition, tip.WorldPosition, root, visible);
}

RunService.PreRender.Connect((dt) => {
	for (const player of Players.GetPlayers()) {
		const character = player.Character;
		if (character) step(player, character, dt);
	}
	// karakter yang udah hilang (mati, keluar)
	for (const [character] of entries) if (!character.IsDescendantOf(Workspace)) drop(character);
});
