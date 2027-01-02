using Godot;
using System.Collections.Generic;

public partial class MainMenu : Control
{
	[ExportGroup("Scene Per Level")]
	[Export(PropertyHint.File, "*.tscn")] public string Level1ScenePath = "res://scenes/cutscene/IntroCutscene.tscn";
	[Export(PropertyHint.File, "*.tscn")] public string Level2ScenePath = "res://scenes/levels/Level2.tscn";
	[Export(PropertyHint.File, "*.tscn")] public string Level3ScenePath = "res://scenes/levels/Level3.tscn";

	[ExportGroup("Visual & Transisi")]
	[Export] public float DurasiFade = 0.45f;
	[Export] public bool AktifkanZoomBg = true;

	private TextureRect _background;
	private ColorRect _fadeRect;
	private AudioStreamPlayer _bgmAudio;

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

	private StyleBox _styleMenuNormal;
	private StyleBox _styleMenuActive;
	private Color _warnaMenuNormal;
	private Color _warnaMenuAktif;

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

		_styleMenuNormal = _tutorialButton.GetThemeStylebox("normal");
		_styleMenuActive = _startButton.GetThemeStylebox("hover");
		_warnaMenuNormal = _tutorialButton.GetThemeColor("font_color");
		_warnaMenuAktif = _startButton.GetThemeColor("font_hover_color");

		foreach (Button btn in new[] { _startButton, _tutorialButton, _settingsButton, _aboutButton, _quitButton })
		{
			_menuButtons.Add(btn);
			_originalTexts[btn] = btn.Text;
			btn.MouseEntered += () => SetMenuAktif(btn);
			btn.FocusEntered += () => SetMenuAktif(btn);
		}

		foreach (Button btn in new[] { _levelBackButton, _aboutBackButton, _tutorialBackButton, _settingsBackButton })
		{
			_originalTexts[btn] = btn.Text;
			btn.MouseEntered += () => btn.Text = $"▸  {_originalTexts[btn]}";
			btn.MouseExited += () => btn.Text = _originalTexts[btn];
		}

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

		_fadeRect.Visible = true;
		_fadeRect.Modulate = new Color(1, 1, 1, 1.0f);
		Tween fadeIn = CreateTween();
		fadeIn.TweenProperty(_fadeRect, "modulate:a", 0.0f, DurasiFade);
		fadeIn.Finished += () =>
		{
			if (IsInstanceValid(_fadeRect))
				_fadeRect.Visible = false;
		};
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

	private void SetMenuAktif(Button target)
	{
		foreach (Button btn in _menuButtons)
		{
			if (!IsInstanceValid(btn)) continue;
			bool aktif = btn == target;

			btn.Text = aktif ? $"▸  {_originalTexts[btn]}" : _originalTexts[btn];
			btn.AddThemeStyleboxOverride("normal", aktif ? _styleMenuActive : _styleMenuNormal);
			btn.AddThemeColorOverride("font_color", aktif ? _warnaMenuAktif : _warnaMenuNormal);
		}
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

		_fadeRect.Modulate = new Color(1, 1, 1, 0.0f);
		_fadeRect.Visible = true;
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