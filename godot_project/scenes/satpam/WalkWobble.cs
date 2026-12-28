using Godot;

public partial class WalkWobble : Node3D
{
	[Export] public CharacterBody3D TargetBody;
	[Export] public float FrekuensiLangkah = 10.0f;
	[Export] public float TinggiBobbing = 0.05f;
	[Export] public float SudutGoyangDerajat = 5.0f;
	[Export] public float KecepatanMinimal = 0.1f;
	[Export] public float KecepatanTransisi = 12.0f;
	[Export] public float AcuanKecepatanNormal = 3.5f;

	private Vector3 _posisiAwal;
	private Vector3 _rotasiAwal;
	private float _waktu;
	private float _bobotGerak;

	public override void _Ready()
	{
		_posisiAwal = Position;
		_rotasiAwal = Rotation;

		if (TargetBody == null)
			TargetBody = CariAncestorBody();
	}

	public override void _Process(double delta)
	{
		if (TargetBody == null)
			return;

		float dt = (float)delta;
		Vector3 velXZ = new(TargetBody.Velocity.X, 0.0f, TargetBody.Velocity.Z);
		float speed = velXZ.Length();
		bool sedangGerak = speed > KecepatanMinimal;

		_bobotGerak = Mathf.MoveToward(_bobotGerak, sedangGerak ? 1.0f : 0.0f, KecepatanTransisi * dt);

		if (sedangGerak)
		{
			float skalaSpeed = Mathf.Clamp(speed / Mathf.Max(0.1f, AcuanKecepatanNormal), 0.6f, 1.8f);
			_waktu += dt * FrekuensiLangkah * skalaSpeed;
		}
		else if (_bobotGerak < 0.01f)
		{
			_waktu = 0.0f;
		}

		float bobY = Mathf.Abs(Mathf.Sin(_waktu)) * TinggiBobbing * _bobotGerak;
		float rollRad = Mathf.DegToRad(SudutGoyangDerajat) * Mathf.Sin(_waktu) * _bobotGerak;

		Position = _posisiAwal + new Vector3(0.0f, bobY, 0.0f);
		Rotation = _rotasiAwal + new Vector3(0.0f, 0.0f, rollRad);
	}

	private CharacterBody3D CariAncestorBody()
	{
		Node parent = GetParent();
		while (parent != null)
		{
			if (parent is CharacterBody3D body)
				return body;
			parent = parent.GetParent();
		}
		return null;
	}
}
