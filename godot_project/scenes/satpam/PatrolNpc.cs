using Godot;
using System.Collections.Generic;

public enum ModePatroli
{
	Loop,
	PingPong
}

public partial class PatrolNpc : CharacterBody3D
{
	[ExportGroup("Navigasi")]
	[Export] public NavigationAgent3D NavAgent;
	[Export] public Node3D[] Waypoints = System.Array.Empty<Node3D>();
	[Export] public Node3D WaypointsContainer;
	[Export] public ModePatroli Mode = ModePatroli.Loop;
	[Export] public float JarakSampaiWaypoint = 0.4f;
	[Export] public float WaktuTungguWaypoint = 0.0f;

	[ExportGroup("Gerak & Preset Tipe")]
	[Export] public SatpamSenter SenterRef;
	[Export] public bool GunakanKecepatanPresetTipe = true;
	[Export] public float MoveSpeed = 2.5f;
	[Export] public float KecepatanBiru = 2.5f;
	[Export] public float KecepatanKuning = 1.9f;
	[Export] public float KecepatanMerah = 3.7f;
	[Export] public float TurnSpeed = 8.0f;
	[Export] public bool BerhentiSaatMenangkap = true;

	private readonly List<Node3D> _daftarWaypoint = new();
	private float _gravity;
	private int _sisaFrameTungguNav = 2;
	private bool _navSiap;
	private bool _targetBaruDikirim;
	private int _indexWaypoint;
	private int _arahPingPong = 1;
	private float _sisaWaktuTunggu;
	private bool _berhenti;

	public override void _Ready()
	{
		_gravity = ProjectSettings.GetSetting("physics/3d/default_gravity").AsSingle();

		if (NavAgent == null)
			NavAgent = GetNodeOrNull<NavigationAgent3D>("NavigationAgent3D");

		if (SenterRef == null)
			SenterRef = GetNodeOrNull<SatpamSenter>("Visual/senter_satpam2/FlashlightArea");

		if (SenterRef != null)
		{
			if (GunakanKecepatanPresetTipe)
			{
				MoveSpeed = SenterRef.Tipe switch
				{
					TipeSatpam.Biru => KecepatanBiru,
					TipeSatpam.Kuning => KecepatanKuning,
					TipeSatpam.Merah => KecepatanMerah,
					_ => MoveSpeed
				};
			}

			SenterRef.PlayerCaught += OnPlayerCaught;
		}

		KumpulkanWaypoint();
	}

	public override void _ExitTree()
	{
		if (SenterRef != null)
			SenterRef.PlayerCaught -= OnPlayerCaught;
	}

	public override void _PhysicsProcess(double delta)
	{
		float dt = (float)delta;
		Vector3 velocity = Velocity;

		if (!IsOnFloor())
			velocity.Y -= _gravity * dt;
		else
			velocity.Y = 0.0f;

		if (_berhenti || NavAgent == null || _daftarWaypoint.Count == 0)
		{
			Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
			MoveAndSlide();
			return;
		}

		// Tunggu 2 physics frame agar NavigationServer3D selesai sinkronisasi
		if (!_navSiap)
		{
			_sisaFrameTungguNav--;
			if (_sisaFrameTungguNav <= 0)
			{
				_navSiap = true;
				KirimTargetWaypointAktif();
			}

			Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
			MoveAndSlide();
			return;
		}

		// Tahan gerak jika map navigasi belum punya hasil bake
		if (NavigationServer3D.MapGetIterationId(NavAgent.GetNavigationMap()) == 0)
		{
			Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
			MoveAndSlide();
			return;
		}

		if (_sisaWaktuTunggu > 0.0f)
		{
			_sisaWaktuTunggu -= dt;
			Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
			MoveAndSlide();
			return;
		}

		Vector3 targetAktif = _daftarWaypoint[_indexWaypoint].GlobalPosition;
		Vector3 selisihTarget = targetAktif - GlobalPosition;
		selisihTarget.Y = 0.0f;

		bool sampai = selisihTarget.Length() <= JarakSampaiWaypoint
			|| (!_targetBaruDikirim && NavAgent.IsNavigationFinished());

		if (sampai)
		{
			if (_daftarWaypoint.Count == 1)
			{
				Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
				MoveAndSlide();
				return;
			}

			LanjutKeWaypointBerikutnya();
			KirimTargetWaypointAktif();

			if (WaktuTungguWaypoint > 0.0f)
				_sisaWaktuTunggu = WaktuTungguWaypoint;

			Velocity = new Vector3(0.0f, velocity.Y, 0.0f);
			MoveAndSlide();
			return;
		}

		Vector3 titikBerikut = NavAgent.GetNextPathPosition();
		_targetBaruDikirim = false;

		Vector3 arah = titikBerikut - GlobalPosition;
		arah.Y = 0.0f;

		if (arah.LengthSquared() > 0.0001f)
		{
			arah = arah.Normalized();
			velocity.X = arah.X * MoveSpeed;
			velocity.Z = arah.Z * MoveSpeed;

			// Hadap depan Satpam berada di sumbu -Z lokal
			float targetYaw = Mathf.Atan2(-arah.X, -arah.Z);
			Vector3 rot = Rotation;
			rot.Y = Mathf.LerpAngle(rot.Y, targetYaw, Mathf.Clamp(TurnSpeed * dt, 0.0f, 1.0f));
			Rotation = rot;
		}
		else
		{
			velocity.X = 0.0f;
			velocity.Z = 0.0f;
		}

		Velocity = velocity;
		MoveAndSlide();
	}

	private void KumpulkanWaypoint()
	{
		_daftarWaypoint.Clear();

		if (Waypoints != null && Waypoints.Length > 0)
		{
			foreach (Node3D wp in Waypoints)
			{
				if (wp != null)
					_daftarWaypoint.Add(wp);
			}
		}
		else if (WaypointsContainer != null)
		{
			foreach (Node child in WaypointsContainer.GetChildren())
			{
				if (child is Node3D wp3d)
					_daftarWaypoint.Add(wp3d);
			}
		}
	}

	private void KirimTargetWaypointAktif()
	{
		if (NavAgent == null || _daftarWaypoint.Count == 0) return;

		NavAgent.TargetPosition = _daftarWaypoint[_indexWaypoint].GlobalPosition;
		_targetBaruDikirim = true;
	}

	private void LanjutKeWaypointBerikutnya()
	{
		if (Mode == ModePatroli.Loop)
		{
			_indexWaypoint = (_indexWaypoint + 1) % _daftarWaypoint.Count;
			return;
		}

		if (_indexWaypoint + _arahPingPong >= _daftarWaypoint.Count || _indexWaypoint + _arahPingPong < 0)
			_arahPingPong *= -1;

		_indexWaypoint += _arahPingPong;
	}

	private void OnPlayerCaught()
	{
		if (BerhentiSaatMenangkap)
			_berhenti = true;
	}
}
