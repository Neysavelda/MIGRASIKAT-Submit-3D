using Godot;
using Godot.Collections;

public partial class IntroCutscene : Control
{
	[Export] public Array<Texture2D> Slides = new();
	[Export] public Array<string> Subtitles = new();
	[Export] public float DurasiPerSlide = 4.0f;
	[Export] public float DurasiFade = 0.5f;
	[Export] public float DurasiAlarm = 3.0f;
	[Export] public int StopAlarmDiSlide = 1;
	[Export(PropertyHint.File, "*.tscn")] public string NextScenePath = "res://scenes/levels/Level1.tscn";

	private TextureRect _slideImage;
	private Label _subtitleLabel;
	private ColorRect _fadeRect;
	private Button _skipButton;
	private AudioStreamPlayer _alarmAudio;
	private AudioStreamPlayer _bgmAudio;
	private Tween _alarmTween;
	private float _volumeAwalAlarm;
	private bool _sudahSelesai;

	public override void _Ready()
	{
		_slideImage = GetNode<TextureRect>("SlideImage");
		_subtitleLabel = GetNode<Label>("SubtitleLabel");
		_fadeRect = GetNode<ColorRect>("FadeRect");
		_skipButton = GetNode<Button>("SkipButton");
		_alarmAudio = GetNodeOrNull<AudioStreamPlayer>("AlarmAudio");
		_bgmAudio = GetNodeOrNull<AudioStreamPlayer>("BgmAudio");


		AudioSettings.MuatDanTerapkan();
		if (_bgmAudio != null)
			_bgmAudio.Bus = AudioSettings.BusBgm;
		if (_alarmAudio != null)
			_alarmAudio.Bus = AudioSettings.BusSfx;
			
		TerapkanGayaSkip(_skipButton);

		if (_alarmAudio != null)
			_volumeAwalAlarm = _alarmAudio.VolumeDb;

		_skipButton.Pressed += LanjutKeGame;

		if (Slides.Count == 0)
		{
			LanjutKeGame();
			return;
		}

		if (_bgmAudio != null && _bgmAudio.Stream != null && !_bgmAudio.Playing)
			_bgmAudio.Play();

		JalankanCutscene();
	}

	private void TerapkanGayaSkip(Button btn)
	{
		if (btn == null) return;

		Color emas = Color.FromHtml("#ffd05c");
		Color putih = Color.FromHtml("#eef1f7");
		Color bgNormal = new Color(0.02f, 0.04f, 0.09f, 0.52f);
		Color bgHover = new Color(0.05f, 0.09f, 0.17f, 0.85f);

		Font font = ResourceLoader.Exists("res://assets/fonts/mono.ttf")
			? ResourceLoader.Load<Font>("res://assets/fonts/mono.ttf")
			: (ResourceLoader.Exists("res://assets/fonts/ui.ttf")
				? ResourceLoader.Load<Font>("res://assets/fonts/ui.ttf")
				: null);

		StyleBoxFlat BuatBox(Color bg, Color warnaGaris, int tebalKanan)
		{
			var box = new StyleBoxFlat
			{
				BgColor = bg,
				BorderColor = warnaGaris,
				BorderWidthLeft = 0,
				BorderWidthTop = 0,
				BorderWidthRight = tebalKanan,
				BorderWidthBottom = 0,
				ContentMarginLeft = 18,
				ContentMarginRight = 14,
				ContentMarginTop = 8,
				ContentMarginBottom = 8
			};
			box.SetCornerRadiusAll(0);
			return box;
		}

		btn.Text = "SKIP";
		btn.Alignment = HorizontalAlignment.Right;
		btn.CustomMinimumSize = new Vector2(116, 36);
		btn.MouseDefaultCursorShape = CursorShape.PointingHand;

		btn.AddThemeStyleboxOverride("normal", BuatBox(bgNormal, new Color(1, 1, 1, 0.35f), 2));
		btn.AddThemeStyleboxOverride("hover", BuatBox(bgHover, emas, 3));
		btn.AddThemeStyleboxOverride("pressed", BuatBox(bgHover, emas, 3));
		btn.AddThemeStyleboxOverride("focus", new StyleBoxEmpty());

		btn.AddThemeColorOverride("font_color", putih);
		btn.AddThemeColorOverride("font_hover_color", emas);
		btn.AddThemeColorOverride("font_pressed_color", emas);
		btn.AddThemeFontSizeOverride("font_size", 15);
		if (font != null) btn.AddThemeFontOverride("font", font);

		btn.MouseEntered += () => { if (!btn.Disabled) btn.Text = "SKIP  ▸"; };
		btn.MouseExited += () => { if (!btn.Disabled) btn.Text = "SKIP"; };
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (_sudahSelesai) return;

		if (@event.IsActionPressed("ui_accept") || @event.IsActionPressed("ui_cancel"))
			LanjutKeGame();
	}

	private async void JalankanCutscene()
	{
		Color c = _fadeRect.Modulate;
		c.A = 1.0f;
		_fadeRect.Modulate = c;

		for (int i = 0; i < Slides.Count; i++)
		{
			if (_sudahSelesai || !IsInsideTree()) return;

			_slideImage.Texture = Slides[i];
			_subtitleLabel.Text = i < Subtitles.Count ? Subtitles[i] : "";

			// Alarm bunyi di panel 1
			if (i == 0 && _alarmAudio != null && _alarmAudio.Stream != null)
			{
				_alarmAudio.VolumeDb = _volumeAwalAlarm;
				_alarmAudio.Play();

				if (DurasiAlarm > 0f)
					HentikanAlarmSetelah(DurasiAlarm);
			}

			// Jaga-jaga jika DurasiAlarm = 0 atau lebih panjang dari durasi slide
			if (i > 0 && i == StopAlarmDiSlide)
				HentikanAlarm();

			await FadeKe(0.0f);
			if (_sudahSelesai || !IsInsideTree()) return;

			await ToSignal(GetTree().CreateTimer(DurasiPerSlide), SceneTreeTimer.SignalName.Timeout);
			if (_sudahSelesai || !IsInsideTree()) return;

			await FadeKe(1.0f);
			if (_sudahSelesai || !IsInsideTree()) return;
		}

		LanjutKeGame();
	}

	private async void HentikanAlarmSetelah(float detik)
	{
		await ToSignal(GetTree().CreateTimer(detik), SceneTreeTimer.SignalName.Timeout);
		if (!_sudahSelesai && IsInsideTree())
			HentikanAlarm();
	}

	private void HentikanAlarm(bool langsung = false)
	{
		if (_alarmAudio == null || !_alarmAudio.Playing)
			return;

		_alarmTween?.Kill();

		if (langsung)
		{
			_alarmAudio.Stop();
			_alarmAudio.VolumeDb = _volumeAwalAlarm;
			return;
		}

		_alarmTween = CreateTween();
		_alarmTween.TweenProperty(_alarmAudio, "volume_db", -40.0f, 0.35f);
		_alarmTween.TweenCallback(Callable.From(() =>
		{
			if (IsInstanceValid(_alarmAudio))
			{
				_alarmAudio.Stop();
				_alarmAudio.VolumeDb = _volumeAwalAlarm;
			}
		}));
	}

	private async System.Threading.Tasks.Task FadeKe(float targetAlpha)
	{
		Tween tween = CreateTween();
		tween.TweenProperty(_fadeRect, "modulate:a", targetAlpha, DurasiFade);
		await ToSignal(tween, Tween.SignalName.Finished);
	}

	private async void LanjutKeGame()
	{
		if (_sudahSelesai) return;
		_sudahSelesai = true;

		if (_skipButton != null)
		{
			_skipButton.Disabled = true;
			_skipButton.Visible = false;
		}

		HentikanAlarm();

		bool adaBgm = _bgmAudio != null && _bgmAudio.Playing;
		bool perluFadeLayar = _fadeRect != null && _fadeRect.Modulate.A < 0.99f;

		if (adaBgm || perluFadeLayar)
		{
			Tween tween = CreateTween().SetParallel(true);

			if (adaBgm)
				tween.TweenProperty(_bgmAudio, "volume_db", -50.0f, DurasiFade);

			if (perluFadeLayar)
				tween.TweenProperty(_fadeRect, "modulate:a", 1.0f, DurasiFade);

			await ToSignal(tween, Tween.SignalName.Finished);
		}

		if (!IsInsideTree()) return;

		if (_bgmAudio != null && _bgmAudio.Playing)
			_bgmAudio.Stop();

		if (!string.IsNullOrEmpty(NextScenePath))
			GetTree().ChangeSceneToFile(NextScenePath);
		else
			GD.Print("Cutscene selesai! (NextScenePath belum diisi)");
	}
}
