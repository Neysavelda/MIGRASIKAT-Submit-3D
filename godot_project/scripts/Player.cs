using Godot;

public partial class Player : CharacterBody3D
{
	[Export] public float WalkSpeed = 5.0f;
	[Export] public float SprintSpeed = 8.5f;
	[Export] public float TurnSpeed = 12.0f;

	public override void _PhysicsProcess(double delta)
	{
		Vector3 velocity = Velocity;

		if (!IsOnFloor())
		{
			velocity += GetGravity() * (float)delta;
		}

		Vector2 inputDir = Input.GetVector("move_left", "move_right", "move_forward", "move_backward");
		Vector3 direction = new Vector3(inputDir.X, 0.0f, inputDir.Y);

		float speed = Input.IsActionPressed("sprint") ? SprintSpeed : WalkSpeed;

		if (direction != Vector3.Zero)
		{
			velocity.X = direction.X * speed;
			velocity.Z = direction.Z * speed;

			// Rotasi halus menghadap arah gerak (-Z sebagai arah depan)
			float targetAngle = Mathf.Atan2(-direction.X, -direction.Z);
			Vector3 rot = Rotation;
			rot.Y = Mathf.LerpAngle(rot.Y, targetAngle, Mathf.Clamp(TurnSpeed * (float)delta, 0.0f, 1.0f));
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
}
