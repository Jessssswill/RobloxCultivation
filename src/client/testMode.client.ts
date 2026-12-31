// Mode tes langkah 5, bagian layar pemain (nyala bareng Workspace.TestMode, lihat src/server/testMode.server.ts):
// empat baris petunjuk yang hilang satu-satu begitu dilakuin, dan sistem yang nggak lagi dites disembunyiin.

const ContextActionService = game.GetService("ContextActionService");
const Players = game.GetService("Players");
const ReplicatedStorage = game.GetService("ReplicatedStorage");
const RunService = game.GetService("RunService");
const TweenService = game.GetService("TweenService");
const UserInputService = game.GetService("UserInputService");
const Workspace = game.GetService("Workspace");

const lp = Players.LocalPlayer;
const Key = Enum.KeyCode;

// skill lama, tunggangan, wujud iblis, meditasi, terbang, gulungan skill, tombol uji: bukan yang lagi dites
const OFF_KEYS = [
	Key.Z, Key.X, Key.C, Key.G, Key.H, Key.U, // jurus lama
	Key.T, Key.J, Key.B, Key.M, Key.K, // tunggangan, armor, terbang, meditasi, gulungan
	Key.Y, Key.Zero, Key.F7, // tombol uji
];
const OFF_GUIS = new Set(["DevFastTravelGui", "SteedGui", "SwordGui", "DemonFormGui", "SkillScroll"]);

function hideGui(g: Instance) {
	if (!g.IsA("ScreenGui") || !OFF_GUIS.has(g.Name)) return;
	g.Enabled = false;
	g.GetPropertyChangedSignal("Enabled").Connect(() => {
		if (g.Enabled) g.Enabled = false;
	});
}

// Habis mati, kamera Roblox ngambil arah badan sebelum badannya kepindah ke tempat mulai, jadi serigalanya ada di belakang.
function lookAhead(char: Model) {
	const root = char.WaitForChild("HumanoidRootPart") as BasePart;
	const untilTime = os.clock() + 0.35;
	while (os.clock() < untilTime) {
		RunService.PreRender.Wait();
		const cam = Workspace.CurrentCamera;
		if (!cam || cam.CameraType !== Enum.CameraType.Custom) continue;
		const look = root.CFrame.mul(CFrame.Angles(math.rad(-15), 0, 0)).LookVector;
		cam.CFrame = CFrame.lookAlong(cam.Focus.Position.sub(look.mul(12.5)), look);
	}
}

function makeHints(parent: Instance) {
	const gui = new Instance("ScreenGui");
	gui.Name = "TestHints";
	gui.ResetOnSpawn = false;
	const list = new Instance("Frame");
	list.AnchorPoint = new Vector2(0.5, 1);
	list.Position = new UDim2(0.5, 0, 1, -90); // di atas kotak senjata
	list.Size = UDim2.fromOffset(520, 120);
	list.BackgroundTransparency = 1;
	list.Parent = gui;
	const layout = new Instance("UIListLayout");
	layout.VerticalAlignment = Enum.VerticalAlignment.Bottom;
	layout.HorizontalAlignment = Enum.HorizontalAlignment.Center;
	layout.SortOrder = Enum.SortOrder.LayoutOrder;
	layout.Parent = list;

	let order = 0;
	// balikannya: panggil sekali buat ngilangin barisnya
	const line = (text: string) => {
		const l = new Instance("TextLabel");
		l.LayoutOrder = order++;
		l.Size = new UDim2(1, 0, 0, 28);
		l.BackgroundTransparency = 1;
		l.Font = Enum.Font.GothamMedium;
		l.TextSize = 20;
		l.TextColor3 = new Color3(1, 1, 1);
		l.TextStrokeTransparency = 0.4;
		l.Text = text;
		l.Parent = list;
		let gone = false;
		return () => {
			if (gone) return;
			gone = true;
			const fade = TweenService.Create(l, new TweenInfo(0.4), { TextTransparency: 1, TextStrokeTransparency: 1 });
			fade.Completed.Once(() => l.Destroy());
			fade.Play();
		};
	};
	const name = (k: Enum.KeyCode) => {
		const s = UserInputService.GetStringForKeyCode(k);
		return s === "" ? k.Name : s;
	};
	const attacked = line("Left click: attack");
	const dashed = line(`${name(Key.Q)}: dash`);
	const parried = line(`${name(Key.F)}: parry, right when a wolf's eyes flash`);
	const casted = line(`${name(Key.V)}: ice skill`);

	const holding = () => lp.Character?.FindFirstChildOfClass("Tool") !== undefined;
	UserInputService.InputBegan.Connect((input, busy) => {
		if (busy || !holding()) return;
		if (input.UserInputType === Enum.UserInputType.MouseButton1) attacked();
		else if (input.KeyCode === Key.Q) dashed();
	});
	// parry baru dianggap paham kalau beneran kena, bukan asal pencet
	const fx = ReplicatedStorage.WaitForChild("QiRemotes").WaitForChild("Fx") as RemoteEvent;
	fx.OnClientEvent.Connect((kind: unknown) => {
		if (kind === "Parry") parried();
	});

	const refresh = () => {
		const casting = lp.GetAttribute("SkillLock") === true;
		if (casting) casted();
		gui.Enabled = !casting && UserInputService.PreferredInput === Enum.PreferredInput.KeyboardAndMouse;
	};
	lp.GetAttributeChangedSignal("SkillLock").Connect(refresh);
	UserInputService.GetPropertyChangedSignal("PreferredInput").Connect(refresh);
	refresh();
	gui.Parent = parent;
}

if (Workspace.GetAttribute("TestMode") === true) {
	ContextActionService.BindActionAtPriority(
		"TestModeOffKeys",
		() => Enum.ContextActionResult.Sink,
		false,
		Enum.ContextActionPriority.High.Value + 1000,
		...OFF_KEYS,
	);
	const pg = lp.WaitForChild("PlayerGui");
	pg.ChildAdded.Connect(hideGui);
	pg.GetChildren().forEach(hideGui);
	makeHints(pg);
	lp.CharacterAdded.Connect(lookAhead);
}
