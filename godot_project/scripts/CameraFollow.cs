using Godot;

public partial class CameraFollow : Camera3D
{
	[Export] public Node3D Target;
	[Export] public Vector3 Offset = new Vector3(0.0f, 8.0f, 7.0f);
	[Export] public float SmoothSpeed = 6.0f;

	public override void _Ready()
	{
		if (Target != null)
		{
			GlobalPosition = Target.GlobalPosition + Offset;
		}
	}

	public override void _PhysicsProcess(double delta)
	{
		if (Target == null)
		{
			return;
		}

		Vector3 desiredPosition = Target.GlobalPosition + Offset;
		float weight = Mathf.Clamp(SmoothSpeed * (float)delta, 0.0f, 1.0f);
		GlobalPosition = GlobalPosition.Lerp(desiredPosition, weight);
	}
}
