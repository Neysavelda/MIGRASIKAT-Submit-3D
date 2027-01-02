using Godot;

public partial class BaseLevel : Node3D
{
	[ExportGroup("Identitas Level")]
	[Export] public string LevelLabel = "Level 1";
	[Export] public int TargetTugas = 1;

	[ExportGroup("Transisi & Titik Spawn")]
	[Export(PropertyHint.File, "*.tscn")] public string NextLevelScenePath = "";
	[Export] public NodePath PlayerPath;
	[Export] public NodePath SpawnPointPath;
	[Export] public NodePath ResetPointPath;
	[Export] public NodePath WinScreenPath = "WinScreen";

	private Node3D _player;
	private Node3D _spawnPoint;
	private Node3D _resetPoint;
	private WinScreen _winScreen;

	public override void _Ready()
	{
		_player = AmbilNode<Node3D>(PlayerPath);
		_spawnPoint = AmbilNode<Node3D>(SpawnPointPath);
		_resetPoint = AmbilNode<Node3D>(ResetPointPath);
		_winScreen = AmbilNode<WinScreen>(WinScreenPath);

		PindahkanPlayerKeSpawn();
	}

	public void PindahkanPlayerKeSpawn()
	{
		if (_player == null || _spawnPoint == null) return;

		_player.GlobalPosition = _spawnPoint.GlobalPosition;
		if (_player is CharacterBody3D body)
			body.Velocity = Vector3.Zero;
	}

	public Vector3 AmbilPosisiReset()
	{
		if (_resetPoint != null)
			return _resetPoint.GlobalPosition;

		return _spawnPoint != null ? _spawnPoint.GlobalPosition : Vector3.Zero;
	}

	public void SelesaikanLevel(string waktuSelesai, string infoTugas = "")
	{
		if (_winScreen == null) return;

		string teksTugas = string.IsNullOrEmpty(infoTugas)
			? $"{TargetTugas} / {TargetTugas}"
			: infoTugas;

		_winScreen.Tampilkan(waktuSelesai, teksTugas, NextLevelScenePath);
	}

	private T AmbilNode<T>(NodePath path) where T : Node
	{
		if (path == null || path.IsEmpty) return null;
		return GetNodeOrNull<T>(path);
	}
}