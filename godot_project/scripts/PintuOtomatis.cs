using Godot;

public partial class PintuOtomatis : Node3D
{
	[Export] public float SudutBuka = 95.0f;   // Derajat ayunan pintu
	[Export] public float DurasiBuka = 0.25f;  // Cepat saat terdorong
	[Export] public float DurasiTutup = 0.45f; // Lebih pelan saat menutup sendiri
	[Export] public float JedaTutup = 1.2f;    // Jeda detik sebelum menutup otomatis

	private Node3D _daunTunggal;
	private Node3D _daunKiri;
	private Node3D _daunKanan;
	private Area3D _sensor;
	private CollisionShape3D _penghalangShape;
	private Timer _timerTutup;
	private Tween _tween;

	private bool _terbuka = false;
	private int _jumlahAktor = 0;

	public override void _Ready()
	{
		// Ambil mesh daun pintu langsung dari dalam Model (tanpa perlu edit Blender)
		_daunTunggal = GetNodeOrNull<Node3D>("Model/DaunPintu");
		_daunKiri = GetNodeOrNull<Node3D>("Model/DaunPintuKiri");
		_daunKanan = GetNodeOrNull<Node3D>("Model/DaunPintuKanan");

		_sensor = GetNode<Area3D>("SensorPintu");
		_penghalangShape = GetNodeOrNull<CollisionShape3D>("PenghalangDaun/Shape");
		_timerTutup = GetNode<Timer>("TimerTutup");

		_timerTutup.WaitTime = JedaTutup;
		_timerTutup.OneShot = true;

		_sensor.BodyEntered += OnBodyEntered;
		_sensor.BodyExited += OnBodyExited;
		_timerTutup.Timeout += TutupPintu;
	}

	private bool AdalahPembuka(Node3D body)
	{
		// Aman walau Player/Satpam belum sempat dimasukkan ke group
		string nama = body.Name.ToString();
		return body.IsInGroup("player")
			|| body.IsInGroup("enemy")
			|| nama == "Player"
			|| nama.Contains("Satpam");
	}

	private void OnBodyEntered(Node3D body)
	{
		GD.Print($"Pintu mendeteksi: {body.Name}");
	if (!AdalahPembuka(body)) return;

		_jumlahAktor++;
		_timerTutup.Stop();

		if (!_terbuka)
		{
			BukaPintu(body);
		}
	}

	private void OnBodyExited(Node3D body)
	{
		if (!AdalahPembuka(body)) return;

		_jumlahAktor = Mathf.Max(0, _jumlahAktor - 1);

		if (_jumlahAktor == 0 && _terbuka)
		{
			_timerTutup.Start();
		}
	}

	private void BukaPintu(Node3D pembuka)
	{
		_terbuka = true;

		// Tentukan sisi kedatangan player agar pintu selalu terdorong menjauh
		Vector3 arahKePembuka = (pembuka.GlobalPosition - GlobalPosition).Normalized();
		float dot = GlobalBasis.Z.Normalized().Dot(arahKePembuka);
		float arahPutar = (dot >= 0.0f) ? -1.0f : 1.0f;

		// Matikan collision penghalang sementara supaya player tidak nyangkut
		if (_penghalangShape != null)
			_penghalangShape.SetDeferred(CollisionShape3D.PropertyName.Disabled, true);

		_tween?.Kill();
		_tween = CreateTween().SetParallel(true);
		_tween.SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Cubic);

		if (_daunTunggal != null)
		{
			float target = Mathf.DegToRad(SudutBuka * arahPutar);
			_tween.TweenProperty(_daunTunggal, "rotation:y", target, DurasiBuka);
		}
		else if (_daunKiri != null && _daunKanan != null)
		{
			float targetKiri = Mathf.DegToRad(SudutBuka * arahPutar);
			float targetKanan = Mathf.DegToRad(-SudutBuka * arahPutar);
			_tween.TweenProperty(_daunKiri, "rotation:y", targetKiri, DurasiBuka);
			_tween.TweenProperty(_daunKanan, "rotation:y", targetKanan, DurasiBuka);
		}
	}

	private void TutupPintu()
	{
		if (_jumlahAktor > 0) return;

		_terbuka = false;

		_tween?.Kill();
		_tween = CreateTween().SetParallel(true);
		_tween.SetEase(Tween.EaseType.InOut).SetTrans(Tween.TransitionType.Quad);

		if (_daunTunggal != null)
		{
			_tween.TweenProperty(_daunTunggal, "rotation:y", 0.0f, DurasiTutup);
		}
		else if (_daunKiri != null && _daunKanan != null)
		{
			_tween.TweenProperty(_daunKiri, "rotation:y", 0.0f, DurasiTutup);
			_tween.TweenProperty(_daunKanan, "rotation:y", 0.0f, DurasiTutup);
		}

		_tween.Chain().TweenCallback(Callable.From(() =>
		{
			if (!_terbuka && _penghalangShape != null)
				_penghalangShape.SetDeferred(CollisionShape3D.PropertyName.Disabled, false);
		}));
	}
}
