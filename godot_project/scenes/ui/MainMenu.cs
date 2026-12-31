using Godot;
using System.Collections.Generic;

public partial class MainMenu : Control
{
	[ExportGroup("Scene Per Level")]
	[Export(PropertyHint.File, "*.tscn")] public string Level1ScenePath = "res://scenes/cutscene/IntroCutscene.tscn";
	[Export(PropertyHint.File, "*.tscn")] public string Level2ScenePath = "";
	[Export(PropertyHint.File, "*.tscn")] public string Level3ScenePath = "";

	[ExportGroup("Visual & Transisi")]
	[Export] public float DurasiFade = 0.45f;
	[Export] public bool AktifkanZoomBg = true;
	[Export] public string TeksJam = "23:57";

	private static readonly Color Emas = Color.FromHtml("#ffd05c");
	private static readonly Color Putih = Color.FromHtml("#eef1f7");
	private static readonly Color Normal = Color.FromHtml("#d0d7e6");
	private static readonly Color Muted = Color.FromHtml("#8d99b3");
	private static readonly Color BgCard = new(0.024f, 0.047f, 0.094f, 0.90f);

	private TextureRect _background;
	private ColorRect _fadeRect;
	private AudioStreamPlayer _bgmAudio;
	private MarginContainer _contentMargin;

	private VBoxContainer _menuPanel;
	private VBoxContainer _levelPanel;
	private VBoxContainer _aboutPanel;
	private VBoxContainer _tutorialPanel;
	private VBoxContainer _settingsPanel;

	private Button _startButton;
	private Button _tutorialButton;
	private Button _settingsButton;
	private Button _aboutButton;
	private Button _quitButton;
	private Button _level1Button;
	private Button _level2Button;
	private Button _level3Button;
	private Button _levelBackButton;
	private Button _aboutBackButton;
	private Button _tutorialBackButton;
	private Button _settingsBackButton;
	private Label _levelStatusLabel;

	private HSlider _bgmSlider;
	private HSlider _sfxSlider;
	private Label _bgmValue;
	private Label _sfxValue;

	private readonly List<Button> _menuButtons = new();
	private readonly Dictionary<Button, string> _originalTexts = new();
	private bool _sedangTransisi;
	private Tween _panelTween;

	public override void _Ready()
	{
		AudioSettings.MuatDanTerapkan();

		_background = GetNode<TextureRect>("Background");
		_fadeRect = GetNode<ColorRect>("FadeRect");
		_bgmAudio = GetNodeOrNull<AudioStreamPlayer>("BgmAudio");
		_contentMargin = GetNodeOrNull<MarginContainer>("ContentMargin");

		if (_bgmAudio != null)
			_bgmAudio.Bus = AudioSettings.BusBgm;

		_menuPanel = GetNode<VBoxContainer>("ContentMargin/MenuPanel");
		_levelPanel = GetNode<VBoxContainer>("ContentMargin/LevelPanel");
		_aboutPanel = GetNode<VBoxContainer>("ContentMargin/AboutPanel");
		_tutorialPanel = GetNode<VBoxContainer>("ContentMargin/TutorialPanel");
		_settingsPanel = GetNode<VBoxContainer>("ContentMargin/SettingsPanel");

		_startButton = GetNode<Button>("ContentMargin/MenuPanel/ButtonBox/StartButton");
		_tutorialButton = GetNode<Button>("ContentMargin/MenuPanel/ButtonBox/TutorialButton");
		_settingsButton = GetNode<Button>("ContentMargin/MenuPanel/ButtonBox/SettingsButton");
		_aboutButton = GetNode<Button>("ContentMargin/MenuPanel/ButtonBox/AboutButton");
		_quitButton = GetNode<Button>("ContentMargin/MenuPanel/ButtonBox/QuitButton");

		_level1Button = GetNode<Button>("ContentMargin/LevelPanel/LevelRow/Level1Button");
		_level2Button = GetNode<Button>("ContentMargin/LevelPanel/LevelRow/Level2Button");
		_level3Button = GetNode<Button>("ContentMargin/LevelPanel/LevelRow/Level3Button");
		_levelBackButton = GetNode<Button>("ContentMargin/LevelPanel/LevelBackButton");
		_levelStatusLabel = GetNodeOrNull<Label>("ContentMargin/LevelPanel/LevelStatusLabel");

		_aboutBackButton = GetNode<Button>("ContentMargin/AboutPanel/AboutBackButton");
		_tutorialBackButton = GetNode<Button>("ContentMargin/TutorialPanel/TutorialBackButton");
		_settingsBackButton = GetNode<Button>("ContentMargin/SettingsPanel/SettingsBackButton");

		_bgmSlider = GetNode<HSlider>("ContentMargin/SettingsPanel/SettingsCard/SettingsBox/BgmRow/BgmSlider");
		_sfxSlider = GetNode<HSlider>("ContentMargin/SettingsPanel/SettingsCard/SettingsBox/SfxRow/SfxSlider");
		_bgmValue = GetNode<Label>("ContentMargin/SettingsPanel/SettingsCard/SettingsBox/BgmRow/BgmHeader/BgmValue");
		_sfxValue = GetNode<Label>("ContentMargin/SettingsPanel/SettingsCard/SettingsBox/SfxRow/SfxHeader/SfxValue");

		_fadeRect.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
		_fadeRect.MouseFilter = MouseFilterEnum.Ignore;

		TerapkanGayaStealthPoster();

		_startButton.Pressed += () => TukarPanel(_levelPanel);
		_tutorialButton.Pressed += () => TukarPanel(_tutorialPanel);
		_settingsButton.Pressed += () => TukarPanel(_settingsPanel);
		_aboutButton.Pressed += () => TukarPanel(_aboutPanel);
		_quitButton.Pressed += OnQuitPressed;

		_level1Button.Pressed += () => PilihLevel(1, Level1ScenePath);
		_level2Button.Pressed += () => PilihLevel(2, Level2ScenePath);
		_level3Button.Pressed += () => PilihLevel(3, Level3ScenePath);

		_levelBackButton.Pressed += () => TukarPanel(_menuPanel);
		_aboutBackButton.Pressed += () => TukarPanel(_menuPanel);
		_tutorialBackButton.Pressed += () => TukarPanel(_menuPanel);
		_settingsBackButton.Pressed += () => TukarPanel(_menuPanel);

		_bgmSlider.ValueChanged += val =>
		{
			float f = (float)val;
			AudioSettings.SetBgmVolume(f);
			_bgmValue.Text = $"{Mathf.RoundToInt(f * 100)}%";
		};

		_sfxSlider.ValueChanged += val =>
		{
			float f = (float)val;
			AudioSettings.SetSfxVolume(f);
			_sfxValue.Text = $"{Mathf.RoundToInt(f * 100)}%";
		};

		SinkronkanSlider();

		_menuPanel.Visible = true;
		_levelPanel.Visible = false;
		_aboutPanel.Visible = false;
		_tutorialPanel.Visible = false;
		_settingsPanel.Visible = false;
		SetMenuAktif(_startButton);

		if (_bgmAudio != null && _bgmAudio.Stream != null && !_bgmAudio.Playing)
			_bgmAudio.Play();

		if (AktifkanZoomBg && _background != null)
			MulaiZoomBackground();

		_fadeRect.Modulate = new Color(1, 1, 1, 1.0f);
		Tween fadeIn = CreateTween();
		fadeIn.TweenProperty(_fadeRect, "modulate:a", 0.0f, DurasiFade);
	}

	public override void _UnhandledInput(InputEvent @event)
	{
		if (_sedangTransisi) return;

		bool diSubPanel = _levelPanel.Visible
			|| _aboutPanel.Visible
			|| _tutorialPanel.Visible
			|| _settingsPanel.Visible;

		if (@event.IsActionPressed("ui_cancel") && diSubPanel)
			TukarPanel(_menuPanel);
	}

	private void TerapkanGayaStealthPoster()
	{
		Font titleFont = MuatFont("res://assets/fonts/title.ttf");
		Font uiFont = MuatFont("res://assets/fonts/ui.ttf");
		Font monoFont = MuatFont("res://assets/fonts/mono.ttf") ?? uiFont;

		BuatGradienKiri();

		if (_contentMargin != null)
		{
			_contentMargin.AddThemeConstantOverride("margin_left", 72);
			_contentMargin.AddThemeConstantOverride("margin_top", 56);
			_contentMargin.AddThemeConstantOverride("margin_right", 72);
			_contentMargin.AddThemeConstantOverride("margin_bottom", 64);
		}

		_menuPanel.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
		_menuPanel.CustomMinimumSize = new Vector2(420, 0);
		_menuPanel.Alignment = BoxContainer.AlignmentMode.Center;
		_menuPanel.AddThemeConstantOverride("separation", 34);

		_levelPanel.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
		_levelPanel.CustomMinimumSize = new Vector2(420, 0);
		_levelPanel.Alignment = BoxContainer.AlignmentMode.Center;
		_levelPanel.AddThemeConstantOverride("separation", 20);

		_aboutPanel.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
		_aboutPanel.CustomMinimumSize = new Vector2(460, 0);
		_aboutPanel.Alignment = BoxContainer.AlignmentMode.Center;
		_aboutPanel.AddThemeConstantOverride("separation", 20);

		var headerBox = GetNodeOrNull<VBoxContainer>("ContentMargin/MenuPanel/HeaderBox");
		if (headerBox != null)
		{
			headerBox.SizeFlagsHorizontal = SizeFlags.Fill;
			headerBox.AddThemeConstantOverride("separation", 6);

			var deadlineBox = new HBoxContainer();
			deadlineBox.AddThemeConstantOverride("separation", 10);

			deadlineBox.AddChild(new ColorRect
			{
				Color = Emas,
				CustomMinimumSize = new Vector2(10, 10),
				SizeFlagsVertical = SizeFlags.ShrinkCenter,
				MouseFilter = MouseFilterEnum.Ignore
			});

			var clockLabel = new Label { Text = TeksJam };
			if (monoFont != null) clockLabel.AddThemeFontOverride("font", monoFont);
			clockLabel.AddThemeFontSizeOverride("font_size", 17);
			clockLabel.AddThemeColorOverride("font_color", Putih);
			deadlineBox.AddChild(clockLabel);

			headerBox.AddChild(deadlineBox);
			headerBox.MoveChild(deadlineBox, 0);

			var divider = new ColorRect
			{
				Color = new Color(1, 1, 1, 0.16f),
				CustomMinimumSize = new Vector2(280, 1),
				SizeFlagsHorizontal = SizeFlags.ShrinkBegin,
				MouseFilter = MouseFilterEnum.Ignore
			};
			headerBox.AddChild(divider);
			headerBox.MoveChild(divider, 1);
		}

		var titleLabel = GetNodeOrNull<Label>("ContentMargin/MenuPanel/HeaderBox/TitleLabel");
		if (titleLabel != null)
		{
			if (titleFont != null) titleLabel.AddThemeFontOverride("font", titleFont);
			titleLabel.HorizontalAlignment = HorizontalAlignment.Left;
			titleLabel.AddThemeFontSizeOverride("font_size", 82);
			titleLabel.AddThemeColorOverride("font_color", Emas);
			titleLabel.AddThemeColorOverride("font_shadow_color", new Color(0, 0, 0, 0.45f));
			titleLabel.AddThemeConstantOverride("shadow_offset_x", 0);
			titleLabel.AddThemeConstantOverride("shadow_offset_y", 4);
		}

		var subtitleLabel = GetNodeOrNull<Label>("ContentMargin/MenuPanel/HeaderBox/SubtitleLabel");
		if (subtitleLabel != null)
		{
			if (uiFont != null) subtitleLabel.AddThemeFontOverride("font", uiFont);
			subtitleLabel.HorizontalAlignment = HorizontalAlignment.Left;
			subtitleLabel.AddThemeFontSizeOverride("font_size", 16);
			subtitleLabel.AddThemeColorOverride("font_color", new Color(Putih, 0.9f));
		}

		var buttonBox = GetNode<VBoxContainer>("ContentMargin/MenuPanel/ButtonBox");
		buttonBox.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
		buttonBox.CustomMinimumSize = new Vector2(260, 0);
		buttonBox.AddThemeConstantOverride("separation", 8);

		_menuButtons.Clear();
		foreach (Button btn in new[] { _startButton, _tutorialButton, _settingsButton, _aboutButton, _quitButton })
		{
			_menuButtons.Add(btn);
			_originalTexts[btn] = btn.Text;

			btn.Alignment = HorizontalAlignment.Left;
			btn.SizeFlagsHorizontal = SizeFlags.Fill;
			btn.MouseDefaultCursorShape = CursorShape.PointingHand;
			btn.AddThemeStyleboxOverride("focus", new StyleBoxEmpty());
			btn.AddThemeFontSizeOverride("font_size", 21);
			if (uiFont != null) btn.AddThemeFontOverride("font", uiFont);

			Button b = btn;
			b.MouseEntered += () => SetMenuAktif(b);
			b.FocusEntered += () => SetMenuAktif(b);
		}

		var levelTitle = GetNodeOrNull<Label>("ContentMargin/LevelPanel/LevelTitle");
		if (levelTitle != null)
		{
			if (titleFont != null) levelTitle.AddThemeFontOverride("font", titleFont);
			levelTitle.HorizontalAlignment = HorizontalAlignment.Left;
			levelTitle.AddThemeFontSizeOverride("font_size", 46);
			levelTitle.AddThemeColorOverride("font_color", Emas);
		}

		var levelRow = GetNodeOrNull<HBoxContainer>("ContentMargin/LevelPanel/LevelRow");
		if (levelRow != null)
		{
			levelRow.Alignment = BoxContainer.AlignmentMode.Begin;
			levelRow.AddThemeConstantOverride("separation", 12);
		}

		foreach (Button btn in new[] { _level1Button, _level2Button, _level3Button })
			HiasTombolLevel(btn, uiFont);

		if (_levelStatusLabel != null)
		{
			if (uiFont != null) _levelStatusLabel.AddThemeFontOverride("font", uiFont);
			_levelStatusLabel.HorizontalAlignment = HorizontalAlignment.Left;
			_levelStatusLabel.AddThemeFontSizeOverride("font_size", 14);
			_levelStatusLabel.AddThemeColorOverride("font_color", Emas);
		}

		var aboutCard = GetNodeOrNull<PanelContainer>("ContentMargin/AboutPanel/AboutCard");
		if (aboutCard != null)
		{
			aboutCard.SizeFlagsHorizontal = SizeFlags.Fill;
			aboutCard.AddThemeStyleboxOverride("panel", BuatBoxTajam(BgCard, Emas, 3, 0, 0, 0));
		}

		var cardMargin = GetNodeOrNull<MarginContainer>("ContentMargin/AboutPanel/AboutCard/CardMargin");
		if (cardMargin != null)
		{
			cardMargin.AddThemeConstantOverride("margin_left", 24);
			cardMargin.AddThemeConstantOverride("margin_right", 24);
			cardMargin.AddThemeConstantOverride("margin_top", 22);
			cardMargin.AddThemeConstantOverride("margin_bottom", 22);
		}

		var aboutTitle = GetNodeOrNull<Label>("ContentMargin/AboutPanel/AboutCard/CardMargin/AboutBox/AboutTitle");
		if (aboutTitle != null)
		{
			if (titleFont != null) aboutTitle.AddThemeFontOverride("font", titleFont);
			aboutTitle.HorizontalAlignment = HorizontalAlignment.Left;
			aboutTitle.AddThemeFontSizeOverride("font_size", 36);
			aboutTitle.AddThemeColorOverride("font_color", Emas);
		}

		var aboutBody = GetNodeOrNull<Label>("ContentMargin/AboutPanel/AboutCard/CardMargin/AboutBox/AboutBody");
		if (aboutBody != null)
		{
			if (uiFont != null) aboutBody.AddThemeFontOverride("font", uiFont);
			aboutBody.HorizontalAlignment = HorizontalAlignment.Left;
			aboutBody.AutowrapMode = TextServer.AutowrapMode.WordSmart;
			aboutBody.CustomMinimumSize = new Vector2(390, 0);
			aboutBody.AddThemeFontSizeOverride("font_size", 15);
			aboutBody.AddThemeColorOverride("font_color", Putih);
			aboutBody.AddThemeConstantOverride("line_spacing", 4);
		}

		foreach (Button btn in new[] { _levelBackButton, _aboutBackButton, _tutorialBackButton, _settingsBackButton })
			PasangTombolSekunder(btn, uiFont);

		var footer = GetNodeOrNull<Label>("FooterLabel");
		if (footer != null)
		{
			if (monoFont != null) footer.AddThemeFontOverride("font", monoFont);
			footer.HorizontalAlignment = HorizontalAlignment.Left;
			footer.AddThemeFontSizeOverride("font_size", 13);
			footer.AddThemeColorOverride("font_color", new Color(Muted, 0.78f));
			footer.SetAnchorsAndOffsetsPreset(LayoutPreset.BottomLeft);
			footer.OffsetLeft = 72;
			footer.OffsetRight = 420;
			footer.OffsetTop = -44;
			footer.OffsetBottom = -20;
		}
	}

	private static Font MuatFont(string path)
	{
		return ResourceLoader.Exists(path) ? ResourceLoader.Load<Font>(path) : null;
	}

	private static StyleBoxFlat BuatBoxTajam(Color bg, Color borderColor, int borderLeft, int borderOther, int padH, int padV)
	{
		var box = new StyleBoxFlat
		{
			BgColor = bg,
			BorderColor = borderColor,
			BorderWidthLeft = borderLeft,
			BorderWidthTop = borderOther,
			BorderWidthRight = borderOther,
			BorderWidthBottom = borderOther,
			ContentMarginLeft = padH,
			ContentMarginRight = padH,
			ContentMarginTop = padV,
			ContentMarginBottom = padV
		};
		box.SetCornerRadiusAll(0);
		return box;
	}

	private static StyleBoxFlat BuatStyleMenu(bool aktif)
	{
		return new StyleBoxFlat
		{
			BgColor = new Color(0, 0, 0, 0),
			BorderColor = Emas,
			BorderWidthLeft = aktif ? 3 : 0,
			BorderWidthTop = 0,
			BorderWidthRight = 0,
			BorderWidthBottom = 0,
			ContentMarginLeft = aktif ? 18 : 4,
			ContentMarginRight = 12,
			ContentMarginTop = 6,
			ContentMarginBottom = 6
		};
	}

	private void BuatGradienKiri()
	{
		var overlay = GetNodeOrNull<ColorRect>("Overlay");
		if (overlay != null)
		{
			overlay.Color = new Color(0.02f, 0.04f, 0.09f, 0.14f);
			overlay.MouseFilter = MouseFilterEnum.Ignore;
		}

		var grad = new Gradient
		{
			Offsets = new float[] { 0.0f, 0.28f, 0.56f, 1.0f },
			Colors = new Color[]
			{
				new Color(0.02f, 0.04f, 0.09f, 0.90f),
				new Color(0.02f, 0.04f, 0.09f, 0.62f),
				new Color(0.02f, 0.04f, 0.09f, 0.12f),
				new Color(0.02f, 0.04f, 0.09f, 0.00f)
			}
		};

		var gradTex = new GradientTexture2D
		{
			Gradient = grad,
			Fill = GradientTexture2D.FillEnum.Linear,
			FillFrom = new Vector2(0.0f, 0.5f),
			FillTo = new Vector2(1.0f, 0.5f),
			Width = 512,
			Height = 16
		};

		var gradRect = new TextureRect
		{
			Name = "LeftGradient",
			Texture = gradTex,
			ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
			StretchMode = TextureRect.StretchModeEnum.Scale,
			MouseFilter = MouseFilterEnum.Ignore
		};
		gradRect.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);

		AddChild(gradRect);
		if (overlay != null)
			MoveChild(gradRect, overlay.GetIndex() + 1);
	}

	private void SetMenuAktif(Button target)
	{
		foreach (Button btn in _menuButtons)
		{
			if (!IsInstanceValid(btn)) continue;
			bool aktif = btn == target;

			btn.Text = aktif ? $"▸  {_originalTexts[btn]}" : _originalTexts[btn];
			btn.AddThemeStyleboxOverride("normal", BuatStyleMenu(aktif));
			btn.AddThemeStyleboxOverride("hover", BuatStyleMenu(true));
			btn.AddThemeStyleboxOverride("pressed", BuatStyleMenu(true));
			btn.AddThemeColorOverride("font_color", aktif ? Emas : Normal);
			btn.AddThemeColorOverride("font_hover_color", Emas);
			btn.AddThemeColorOverride("font_pressed_color", Emas);
		}
	}

	private void HiasTombolLevel(Button btn, Font uiFont)
	{
		btn.Text = btn.Text.Trim();
		btn.CustomMinimumSize = new Vector2(124, 84);
		btn.MouseDefaultCursorShape = CursorShape.PointingHand;
		btn.AddThemeFontSizeOverride("font_size", 17);
		if (uiFont != null) btn.AddThemeFontOverride("font", uiFont);

		btn.AddThemeStyleboxOverride("normal", BuatBoxTajam(new Color(0.03f, 0.06f, 0.12f, 0.84f), new Color(1, 1, 1, 0.22f), 3, 1, 12, 10));
		btn.AddThemeStyleboxOverride("hover", BuatBoxTajam(new Color(0.07f, 0.12f, 0.23f, 0.94f), Emas, 4, 1, 12, 10));
		btn.AddThemeStyleboxOverride("pressed", BuatBoxTajam(new Color(0.05f, 0.09f, 0.18f, 0.95f), Emas, 4, 1, 12, 10));
		btn.AddThemeStyleboxOverride("focus", new StyleBoxEmpty());

		btn.AddThemeColorOverride("font_color", Putih);
		btn.AddThemeColorOverride("font_hover_color", Emas);
		btn.AddThemeColorOverride("font_pressed_color", Emas);
	}

	private void PasangTombolSekunder(Button btn, Font uiFont)
	{
		_originalTexts[btn] = btn.Text;
		btn.Alignment = HorizontalAlignment.Left;
		btn.SizeFlagsHorizontal = SizeFlags.ShrinkBegin;
		btn.CustomMinimumSize = new Vector2(180, 0);
		btn.MouseDefaultCursorShape = CursorShape.PointingHand;
		btn.AddThemeFontSizeOverride("font_size", 18);
		if (uiFont != null) btn.AddThemeFontOverride("font", uiFont);

		btn.AddThemeStyleboxOverride("normal", BuatStyleMenu(false));
		btn.AddThemeStyleboxOverride("hover", BuatStyleMenu(true));
		btn.AddThemeStyleboxOverride("pressed", BuatStyleMenu(true));
		btn.AddThemeStyleboxOverride("focus", new StyleBoxEmpty());

		btn.AddThemeColorOverride("font_color", Normal);
		btn.AddThemeColorOverride("font_hover_color", Emas);
		btn.AddThemeColorOverride("font_pressed_color", Emas);

		Button b = btn;
		b.MouseEntered += () => b.Text = $"▸  {_originalTexts[b]}";
		b.MouseExited += () => b.Text = _originalTexts[b];
	}

	private void SinkronkanSlider()
	{
		AudioSettings.MuatDanTerapkan();
		_bgmSlider.SetValueNoSignal(AudioSettings.BgmVolume);
		_bgmValue.Text = $"{Mathf.RoundToInt(AudioSettings.BgmVolume * 100)}%";
		_sfxSlider.SetValueNoSignal(AudioSettings.SfxVolume);
		_sfxValue.Text = $"{Mathf.RoundToInt(AudioSettings.SfxVolume * 100)}%";
	}

	private void TukarPanel(VBoxContainer target)
	{
		if (_sedangTransisi || target == null) return;

		if (_levelStatusLabel != null)
			_levelStatusLabel.Text = "";

		if (target == _settingsPanel)
			SinkronkanSlider();

		_menuPanel.Visible = target == _menuPanel;
		_levelPanel.Visible = target == _levelPanel;
		_aboutPanel.Visible = target == _aboutPanel;
		_tutorialPanel.Visible = target == _tutorialPanel;
		_settingsPanel.Visible = target == _settingsPanel;

		if (target == _menuPanel)
			SetMenuAktif(_startButton);

		if (_panelTween != null && GodotObject.IsInstanceValid(_panelTween) && _panelTween.IsValid())
			_panelTween.Kill();

		target.Modulate = new Color(1, 1, 1, 0.0f);
		_panelTween = CreateTween();
		_panelTween.SetTrans(Tween.TransitionType.Quad).SetEase(Tween.EaseType.Out);
		_panelTween.TweenProperty(target, "modulate:a", 1.0f, 0.2f);
	}

	private void PilihLevel(int nomorLevel, string scenePath)
	{
		if (_sedangTransisi) return;

		if (string.IsNullOrEmpty(scenePath))
		{
			if (_levelStatusLabel != null)
				_levelStatusLabel.Text = $"Level {nomorLevel} belum tersedia.";
			return;
		}

		PindahKeScene(scenePath);
	}

	private async void PindahKeScene(string scenePath)
	{
		_sedangTransisi = true;

		foreach (Button btn in new[]
		{
			_startButton, _tutorialButton, _settingsButton, _aboutButton, _quitButton,
			_level1Button, _level2Button, _level3Button,
			_levelBackButton, _aboutBackButton, _tutorialBackButton, _settingsBackButton
		})
		{
			if (btn != null && IsInstanceValid(btn)) btn.Disabled = true;
		}

		Tween tween = CreateTween().SetParallel(true);
		tween.TweenProperty(_fadeRect, "modulate:a", 1.0f, DurasiFade);

		if (_bgmAudio != null && _bgmAudio.Playing)
			tween.TweenProperty(_bgmAudio, "volume_db", -50.0f, DurasiFade);

		await ToSignal(tween, Tween.SignalName.Finished);
		if (!IsInsideTree()) return;

		GetTree().ChangeSceneToFile(scenePath);
	}

	private void MulaiZoomBackground()
	{
		_background.Resized += UpdateBgPivot;
		CallDeferred(nameof(UpdateBgPivot));

		Tween bgTween = CreateTween().SetLoops();
		bgTween.SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
		bgTween.TweenProperty(_background, "scale", new Vector2(1.05f, 1.05f), 12.0f);
		bgTween.TweenProperty(_background, "scale", Vector2.One, 12.0f);
	}

	private void UpdateBgPivot()
	{
		if (IsInstanceValid(_background))
			_background.PivotOffset = _background.Size / 2.0f;
	}

	private void OnQuitPressed()
	{
		if (_sedangTransisi) return;
		_sedangTransisi = true;
		GetTree().Quit();
	}
}