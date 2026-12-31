// Mode tes langkah 5: orang baru langsung berdiri di hutan, pegang pedang es, ngadep kawanan serigala.
// Nyalain/matiin: Workspace > Attributes > TestMode (centang). Bawaannya mati, dan kalau mati skrip ini nggak ngapa-ngapain.
// Semua perubahan cuma hidup selama Play, jadi map dan StarterPack aslinya nggak keubah.
// Pasangannya: src/client/testMode.client.ts (petunjuk tombol) dan CombatCore.load (origin dilewatin, data nggak disimpan).

const Players = game.GetService("Players");
const StarterPack = game.GetService("StarterPack");
const Workspace = game.GetService("Workspace");

const SWORD = "Sky Sword";
// 48 stud dari titik kawanan 3 serigala (jarak sadar mereka 35). Dari kamera pemain semuanya kelihatan, nggak ketutup pohon.
const SPAWN = new Vector3(2089, 1.8, -654);
const WOLVES = new Vector3(2065.5, 1.8, -612);

function findSword(player: Player): Tool | undefined {
	const tool = player.FindFirstChildOfClass("Backpack")?.FindFirstChild(SWORD);
	return tool?.IsA("Tool") ? tool : undefined;
}

function holdSword(player: Player, char: Model) {
	const hum = char.WaitForChild("Humanoid") as Humanoid;
	task.wait(0.5); // sarung dan skala pedang dipasang dulu
	for (let i = 0; i < 50 && char.Parent && hum.Health > 0; i++) {
		if (char.FindFirstChild(SWORD)) return;
		const sword = findSword(player);
		if (sword) return hum.EquipTool(sword);
		task.wait(0.2);
	}
}

function onPlayer(player: Player) {
	player.CharacterAdded.Connect((char) => holdSword(player, char));
	if (player.Character) task.spawn(holdSword, player, player.Character);
}

// musuhnya cuma serigala: titik celeng ada di belakang tempat mulai
function dropBoar(m: Instance) {
	if (m.Name === "StoneBoar") task.defer(() => m.Destroy());
}

if (Workspace.GetAttribute("TestMode") === true) {
	for (const tool of StarterPack.GetChildren()) if (tool.Name !== SWORD) tool.Destroy();

	const hub = Workspace.FindFirstChildOfClass("SpawnLocation");
	if (hub) hub.Enabled = false;
	const pad = new Instance("SpawnLocation");
	pad.Name = "TestSpawn";
	pad.Size = new Vector3(6, 1, 6);
	pad.CFrame = CFrame.lookAt(SPAWN, WOLVES);
	pad.Transparency = 1;
	pad.Anchored = true;
	pad.CanCollide = false;
	pad.CanQuery = false;
	pad.Duration = 0;
	pad.Parent = Workspace;

	const monsters = Workspace.WaitForChild("Monsters");
	monsters.ChildAdded.Connect(dropBoar);
	monsters.GetChildren().forEach(dropBoar);

	Players.PlayerAdded.Connect(onPlayer);
	for (const p of Players.GetPlayers()) onPlayer(p);
	print("[TestMode] ON: testers start next to the wolves, nothing is saved");
}
