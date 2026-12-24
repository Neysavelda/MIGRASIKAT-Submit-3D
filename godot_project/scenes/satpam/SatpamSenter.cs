using Godot;

public enum TipeSatpam
{
	Biru,   // Tipe A
	Kuning, // Tipe B
	Merah   // Tipe C
}

public partial class SatpamSenter : Area3D
{
	[Signal]
	public delegate void PlayerCaughtEventHandler();

	[Export] public TipeSatpam Tipe = TipeSatpam.Biru;
	[Export] public Node3D TopiNode;
	[Export] public SpotLight3D SpotLight;

	[ExportGroup("Warna Topi")]
	[Export] public Color WarnaBiru = new(0.15f, 0.42f, 0.90f);
	[Export] public Color WarnaKuning = new(0.95f, 0.78f, 0.15f);
	[Export] public Color WarnaMerah = new(0.88f, 0.20f, 0.20f);
	[Export] public bool GantiSemuaSurfaceTopi = false;

	[ExportGroup("Deteksi Senter")]
	[Export] public uint WorldCollisionMask = 1; // Layer bit 1 (World)
	[Export] public float TinggiTargetPlayer = 0.8f;
	[Export] public float DelayUlangDetik = 0.8f;

	private Node3D _playerDiArea;
	private bool _sudahTertangkap;

	public override void _Ready()
	{
		TerapkanWarnaTopi();
		BodyEntered += OnBodyEntered;
		BodyExited += OnBodyExited;
	}

	public override void _PhysicsProcess(double delta)
	{
		if (_sudahTertangkap || _playerDiArea == null || SpotLight == null)
			return;

		if (ApakahPlayerSedangSembunyi(_playerDiArea))
			return;

		if (ApakahTersorotJelas(_playerDiArea))
		{
			_sudahTertangkap = true;
			GD.Print($"Tertangkap Satpam! (Tipe: {Tipe})");
			EmitSignal(SignalName.PlayerCaught);

			SceneTreeTimer timer = GetTree().CreateTimer(DelayUlangDetik);
			timer.Timeout += () =>
			{
				if (IsInsideTree())
					GetTree().ReloadCurrentScene();
			};
		}
	}

	public void TerapkanWarnaTopi()
	{
		if (TopiNode == null) return;

		Color warnaTarget = Tipe switch
		{
			TipeSatpam.Biru => WarnaBiru,
			TipeSatpam.Kuning => WarnaKuning,
			TipeSatpam.Merah => WarnaMerah,
			_ => WarnaBiru
		};

		foreach (Node child in TopiNode.FindChildren("*", "MeshInstance3D", true, false))
		{
			if (child is not MeshInstance3D meshInstance || meshInstance.Mesh == null)
				continue;

			int surfaceCount = meshInstance.Mesh.GetSurfaceCount();
			for (int i = 0; i < surfaceCount; i++)
			{
				if (meshInstance.GetActiveMaterial(i) is not StandardMaterial3D mat)
					continue;

				// Biarkan bagian visor hitam tetap gelap (kecuali dipaksa ganti semua)
				bool bukanHitam = mat.AlbedoColor.V > 0.12f;
				if (GantiSemuaSurfaceTopi || bukanHitam)
				{
					var matBaru = (StandardMaterial3D)mat.Duplicate();
					matBaru.AlbedoColor = warnaTarget;
					meshInstance.SetSurfaceOverrideMaterial(i, matBaru);
				}
			}
		}
	}

	private void OnBodyEntered(Node3D body)
	{
		if (ApakahPlayer(body))
			_playerDiArea = body;
	}

	private void OnBodyExited(Node3D body)
	{
		if (body == _playerDiArea)
			_playerDiArea = null;
	}

	private bool ApakahPlayer(Node3D body)
	{
		return body.IsInGroup("player") || body.Name == "Player";
	}

	private bool ApakahPlayerSedangSembunyi(Node3D player)
	{
		// Sepakati nanti dengan Tania (T-13): saat masuk loker, set group "hiding" atau meta "is_hiding" = true
		if (player.IsInGroup("hiding"))
			return true;

		return player.HasMeta("is_hiding") && player.GetMeta("is_hiding").AsBool();
	}

	private bool ApakahTersorotJelas(Node3D player)
	{
		Vector3 asal = SpotLight.GlobalPosition;
		Vector3 target = player.GlobalPosition + Vector3.Up * TinggiTargetPlayer;
		Vector3 arahKePlayer = target - asal;
		float jarak = arahKePlayer.Length();

		if (jarak > SpotLight.SpotRange || jarak < 0.01f)
			return false;

		// SpotLight3D menyorot ke arah -Z lokal; SpotAngle = setengah sudut kerucut (derajat)
		Vector3 arahSenter = (-SpotLight.GlobalTransform.Basis.Z).Normalized();
		float sudutDerajat = Mathf.RadToDeg(arahSenter.AngleTo(arahKePlayer.Normalized()));
		if (sudutDerajat > SpotLight.SpotAngle)
			return false;

		// Cek penghalang dinding (layer World) agar senter tidak tembus tembok
		var query = PhysicsRayQueryParameters3D.Create(asal, target, WorldCollisionMask);
		var hasil = GetWorld3D().DirectSpaceState.IntersectRay(query);
		return hasil.Count == 0;
	}
}
