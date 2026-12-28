using Godot;
using System.Collections.Generic;

public enum TipeSatpam
{
	Biru,   // Tipe A: jarak pendek, kecepatan sedang
	Kuning, // Tipe B: jarak luas, kecepatan lambat
	Merah   // Tipe C: jarak luas, kecepatan cepat
}

public partial class SatpamSenter : Area3D
{
	private const string MetaPlayerTertangkap = "player_caught";

	[Signal]
	public delegate void PlayerCaughtEventHandler();

	[Export] public TipeSatpam Tipe = TipeSatpam.Biru;
	[Export] public Node3D TopiNode;
	[Export] public SpotLight3D SpotLight;
	[Export] public CollisionShape3D AreaCollisionShape;

	[ExportGroup("Preset Senter Per Tipe")]
	[Export] public bool GunakanPresetTipe = true;
	[Export] public float JarakBiru = 4.0f;
	[Export] public float JarakKuning = 8.0f;
	[Export] public float JarakMerah = 8.0f;
	[Export] public float SudutSenterBiru = 30.0f;
	[Export] public float SudutSenterKuning = 30.0f;
	[Export] public float SudutSenterMerah = 30.0f;
	[Export] public float TinggiAreaDeteksi = 2.2f;
	[Export] public float PaddingLebarArea = 0.1f;

	[ExportGroup("Warna Topi & Cahaya")]
	[Export] public Color WarnaBiru = new(0.15f, 0.42f, 0.90f);
	[Export] public Color WarnaKuning = new(0.95f, 0.78f, 0.15f);
	[Export] public Color WarnaMerah = new(0.88f, 0.20f, 0.20f);
	[Export] public bool GantiSemuaSurfaceTopi = false;
	[Export] public bool SesuaikanWarnaCahaya = false;

	[ExportGroup("Outline Zona Bahaya")]
	[Export] public bool TampilkanOutline = true;
	[Export] public bool TampilkanIsiZona = true;
	[Export] public bool GunakanWarnaTipeUntukOutline = true;
	[Export] public Color WarnaOutlineCustom = new(1.0f, 0.22f, 0.18f);
	[Export] public float LebarGarisOutline = 0.06f;
	[Export] public float AlphaOutline = 0.90f;
	[Export] public float AlphaIsiZona = 0.14f;
	[Export] public float TinggiOutlineDariLantai = 0.05f;
	[Export] public int SegmenBusurOutline = 24;
	[Export] public bool PotongOutlineDenganTembok = true;

	[ExportGroup("Deteksi Senter")]
	[Export] public uint WorldCollisionMask = 1; // Layer bit 1 (World)
	[Export] public float TinggiTargetPlayer = 0.8f;
	[Export] public float DelayUlangDetik = 0.8f;
	[Export] public bool AutoReloadSaatTertangkap = true;

	private readonly List<Vector3> _titikZona = new();
	private Node3D _playerDiArea;
	private Node3D _rootSatpam;
	private bool _sudahTertangkap;

	private MeshInstance3D _outlineMeshInstance;
	private MeshInstance3D _isiMeshInstance;
	private ImmediateMesh _outlineMesh;
	private ImmediateMesh _isiMesh;
	private StandardMaterial3D _outlineMaterial;
	private StandardMaterial3D _isiMaterial;

	public override void _Ready()
	{
		if (AreaCollisionShape == null)
			AreaCollisionShape = GetNodeOrNull<CollisionShape3D>("CollisionShape3D");

		CariRootSatpam();
		TerapkanPresetSenter();
		TerapkanWarnaTopi();
		SiapkanVisualOutline();

		BodyEntered += OnBodyEntered;
		BodyExited += OnBodyExited;
	}

	public override void _PhysicsProcess(double delta)
	{
		PerbaruiOutlineZona();

		if (_sudahTertangkap || _playerDiArea == null || SpotLight == null)
			return;

		Node sceneAktif = GetTree()?.CurrentScene;
		if (sceneAktif != null && sceneAktif.HasMeta(MetaPlayerTertangkap))
			return;

		if (ApakahPlayerSedangSembunyi(_playerDiArea))
			return;

		if (ApakahTersorotJelas(_playerDiArea))
		{
			_sudahTertangkap = true;
			sceneAktif?.SetMeta(MetaPlayerTertangkap, true);

			GD.Print($"Tertangkap Satpam! (Tipe: {Tipe})");
			EmitSignal(SignalName.PlayerCaught);

			if (AutoReloadSaatTertangkap)
			{
				SceneTreeTimer timer = GetTree().CreateTimer(DelayUlangDetik);
				timer.Timeout += () =>
				{
					if (IsInsideTree())
						GetTree().ReloadCurrentScene();
				};
			}
		}
	}

	public void TerapkanPresetSenter()
	{
		if (SpotLight == null) return;

		if (GunakanPresetTipe)
		{
			(float range, float angle) = Tipe switch
			{
				TipeSatpam.Biru => (JarakBiru, SudutSenterBiru),
				TipeSatpam.Kuning => (JarakKuning, SudutSenterKuning),
				TipeSatpam.Merah => (JarakMerah, SudutSenterMerah),
				_ => (JarakBiru, SudutSenterBiru)
			};

			SpotLight.SpotRange = Mathf.Max(0.5f, range);
			SpotLight.SpotAngle = Mathf.Clamp(angle, 1.0f, 80.0f);

			if (SesuaikanWarnaCahaya)
				SpotLight.LightColor = AmbilWarnaTipe();
		}

		SinkronkanAreaDeteksi();
	}

	private void SinkronkanAreaDeteksi()
	{
		if (AreaCollisionShape == null || SpotLight == null) return;

		float range = Mathf.Max(0.5f, SpotLight.SpotRange);
		float angleRad = Mathf.DegToRad(Mathf.Clamp(SpotLight.SpotAngle, 1.0f, 80.0f));
		float lebarPenuh = 2.0f * range * Mathf.Tan(angleRad) + PaddingLebarArea;

		BoxShape3D box = AreaCollisionShape.Shape is BoxShape3D existing
			? (BoxShape3D)existing.Duplicate()
			: new BoxShape3D();

		box.Size = new Vector3(lebarPenuh, TinggiAreaDeteksi, range);
		AreaCollisionShape.Shape = box;
		AreaCollisionShape.Position = new Vector3(0.0f, 0.0f, -range * 0.5f);
	}

	public void TerapkanWarnaTopi()
	{
		if (TopiNode == null) return;

		Color warnaTarget = AmbilWarnaTipe();

		foreach (Node child in TopiNode.FindChildren("*", "MeshInstance3D", true, false))
		{
			if (child is not MeshInstance3D meshInstance || meshInstance.Mesh == null)
				continue;

			int surfaceCount = meshInstance.Mesh.GetSurfaceCount();
			for (int i = 0; i < surfaceCount; i++)
			{
				if (meshInstance.GetActiveMaterial(i) is not StandardMaterial3D mat)
					continue;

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

	private void CariRootSatpam()
	{
		Node parent = GetParent();
		while (parent != null)
		{
			if (parent is CharacterBody3D body)
			{
				_rootSatpam = body;
				return;
			}
			parent = parent.GetParent();
		}
	}

	private Color AmbilWarnaTipe() => Tipe switch
	{
		TipeSatpam.Biru => WarnaBiru,
		TipeSatpam.Kuning => WarnaKuning,
		TipeSatpam.Merah => WarnaMerah,
		_ => WarnaBiru
	};

	private Color AmbilWarnaOutline() => GunakanWarnaTipeUntukOutline ? AmbilWarnaTipe() : WarnaOutlineCustom;

	private void SiapkanVisualOutline()
	{
		Color warna = AmbilWarnaOutline();

		_isiMaterial = BuatMaterialZona(new Color(warna.R, warna.G, warna.B, Mathf.Clamp(AlphaIsiZona, 0.0f, 1.0f)), 1);
		_isiMesh = new ImmediateMesh();
		_isiMeshInstance = new MeshInstance3D
		{
			Name = "ZonaSenterIsi",
			Mesh = _isiMesh,
			MaterialOverride = _isiMaterial,
			CastShadow = GeometryInstance3D.ShadowCastingSetting.Off
		};
		AddChild(_isiMeshInstance);
		_isiMeshInstance.TopLevel = true;
		_isiMeshInstance.GlobalTransform = Transform3D.Identity;

		_outlineMaterial = BuatMaterialZona(new Color(warna.R, warna.G, warna.B, Mathf.Clamp(AlphaOutline, 0.0f, 1.0f)), 2);
		_outlineMesh = new ImmediateMesh();
		_outlineMeshInstance = new MeshInstance3D
		{
			Name = "ZonaSenterOutline",
			Mesh = _outlineMesh,
			MaterialOverride = _outlineMaterial,
			CastShadow = GeometryInstance3D.ShadowCastingSetting.Off
		};
		AddChild(_outlineMeshInstance);
		_outlineMeshInstance.TopLevel = true;
		_outlineMeshInstance.GlobalTransform = Transform3D.Identity;
	}

	private static StandardMaterial3D BuatMaterialZona(Color warna, int renderPriority)
	{
		return new StandardMaterial3D
		{
			ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
			Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
			CullMode = BaseMaterial3D.CullModeEnum.Disabled,
			DepthDrawMode = BaseMaterial3D.DepthDrawModeEnum.Disabled,
			AlbedoColor = warna,
			RenderPriority = renderPriority
		};
	}

	private void PerbaruiOutlineZona()
	{
		if (_outlineMesh == null || _isiMesh == null)
			return;

		_outlineMesh.ClearSurfaces();
		_isiMesh.ClearSurfaces();

		if ((!TampilkanOutline && !TampilkanIsiZona) || SpotLight == null)
			return;

		Color warna = AmbilWarnaOutline();
		_outlineMaterial.AlbedoColor = new Color(warna.R, warna.G, warna.B, Mathf.Clamp(AlphaOutline, 0.0f, 1.0f));
		_isiMaterial.AlbedoColor = new Color(warna.R, warna.G, warna.B, Mathf.Clamp(AlphaIsiZona, 0.0f, 1.0f));

		float range = Mathf.Max(0.5f, SpotLight.SpotRange);
		float angleRad = Mathf.DegToRad(Mathf.Clamp(SpotLight.SpotAngle, 1.0f, 80.0f));
		int segmen = Mathf.Max(4, SegmenBusurOutline);

		Vector3 asal = SpotLight.GlobalPosition;
		Vector3 arahSenter = -SpotLight.GlobalTransform.Basis.Z;
		Vector3 forwardXZ = new(arahSenter.X, 0.0f, arahSenter.Z);
		forwardXZ = forwardXZ.LengthSquared() > 0.0001f ? forwardXZ.Normalized() : Vector3.Forward;

		float yDasar = _rootSatpam != null ? _rootSatpam.GlobalPosition.Y : 0.0f;
		float yIsi = yDasar + TinggiOutlineDariLantai;
		float yGaris = yIsi + 0.01f;

		_titikZona.Clear();
		_titikZona.Add(new Vector3(asal.X, yIsi, asal.Z));

		PhysicsDirectSpaceState3D spaceState = PotongOutlineDenganTembok ? GetWorld3D().DirectSpaceState : null;

		for (int i = 0; i <= segmen; i++)
		{
			float t = (float)i / segmen;
			float sudut = Mathf.Lerp(-angleRad, angleRad, t);
			Vector3 dirXZ = forwardXZ.Rotated(Vector3.Up, sudut);
			Vector3 ujung = asal + dirXZ * range;
			Vector3 titikAkhir = ujung;

			if (spaceState != null)
			{
				var query = PhysicsRayQueryParameters3D.Create(asal, ujung, WorldCollisionMask);
				var hasil = spaceState.IntersectRay(query);
				if (hasil.Count > 0)
					titikAkhir = hasil["position"].AsVector3();
			}

			_titikZona.Add(new Vector3(titikAkhir.X, yIsi, titikAkhir.Z));
		}

		if (_titikZona.Count < 3)
			return;

		if (TampilkanIsiZona)
		{
			_isiMesh.SurfaceBegin(Mesh.PrimitiveType.Triangles);
			Vector3 pusat = _titikZona[0];
			for (int i = 1; i < _titikZona.Count - 1; i++)
			{
				_isiMesh.SurfaceAddVertex(pusat);
				_isiMesh.SurfaceAddVertex(_titikZona[i]);
				_isiMesh.SurfaceAddVertex(_titikZona[i + 1]);
			}
			_isiMesh.SurfaceEnd();
		}

		if (TampilkanOutline)
		{
			float halfWidth = Mathf.Max(0.01f, LebarGarisOutline * 0.5f);
			_outlineMesh.SurfaceBegin(Mesh.PrimitiveType.Triangles);

			for (int i = 0; i < _titikZona.Count; i++)
			{
				Vector3 a = _titikZona[i];
				Vector3 b = _titikZona[(i + 1) % _titikZona.Count];
				a.Y = yGaris;
				b.Y = yGaris;

				TambahGarisTebal(_outlineMesh, a, b, halfWidth);
				TambahCapLingkaran(_outlineMesh, a, halfWidth, 6);
			}

			_outlineMesh.SurfaceEnd();
		}
	}

	private static void TambahGarisTebal(ImmediateMesh mesh, Vector3 a, Vector3 b, float halfWidth)
	{
		Vector3 dir = b - a;
		dir.Y = 0.0f;
		if (dir.LengthSquared() < 0.00001f)
			return;

		dir = dir.Normalized();
		Vector3 perp = new Vector3(-dir.Z, 0.0f, dir.X) * halfWidth;

		Vector3 v0 = a - perp;
		Vector3 v1 = a + perp;
		Vector3 v2 = b + perp;
		Vector3 v3 = b - perp;

		mesh.SurfaceAddVertex(v0);
		mesh.SurfaceAddVertex(v1);
		mesh.SurfaceAddVertex(v2);

		mesh.SurfaceAddVertex(v0);
		mesh.SurfaceAddVertex(v2);
		mesh.SurfaceAddVertex(v3);
	}

	private static void TambahCapLingkaran(ImmediateMesh mesh, Vector3 pusat, float radius, int segmen)
	{
		float step = Mathf.Tau / segmen;
		for (int i = 0; i < segmen; i++)
		{
			float a0 = i * step;
			float a1 = (i + 1) * step;
			Vector3 p0 = new(pusat.X + Mathf.Cos(a0) * radius, pusat.Y, pusat.Z + Mathf.Sin(a0) * radius);
			Vector3 p1 = new(pusat.X + Mathf.Cos(a1) * radius, pusat.Y, pusat.Z + Mathf.Sin(a1) * radius);

			mesh.SurfaceAddVertex(pusat);
			mesh.SurfaceAddVertex(p0);
			mesh.SurfaceAddVertex(p1);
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

	private static bool ApakahPlayer(Node3D body)
	{
		return body.IsInGroup("player") || body.Name == "Player";
	}

	private static bool ApakahPlayerSedangSembunyi(Node3D player)
	{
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

		Vector3 arahSenter = (-SpotLight.GlobalTransform.Basis.Z).Normalized();
		float sudutDerajat = Mathf.RadToDeg(arahSenter.AngleTo(arahKePlayer.Normalized()));
		if (sudutDerajat > SpotLight.SpotAngle)
			return false;

		var query = PhysicsRayQueryParameters3D.Create(asal, target, WorldCollisionMask);
		var hasil = GetWorld3D().DirectSpaceState.IntersectRay(query);
		return hasil.Count == 0;
	}
}
