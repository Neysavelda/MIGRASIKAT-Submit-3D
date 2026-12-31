using Godot;

public partial class PauseMenu : CanvasLayer
{
    [Export(PropertyHint.File, "*.tscn")] public string MainMenuScenePath = "res://scenes/ui/MainMenu.tscn";
    [Export] public bool Aktif = true;

    private Control _rootOverlay;
    private VBoxContainer _menuView;
    private VBoxContainer _settingsView;

    private Button _resumeButton;
    private Button _settingsButton;
    private Button _restartButton;
    private Button _mainMenuButton;
    private Button _backButton;

    private HSlider _bgmSlider;
    private HSlider _sfxSlider;
    private Label _bgmValue;
    private Label _sfxValue;

    private Tween _fadeTween;
    private bool _sedangPause;

    public override void _Ready()
    {
        Layer = 50;
        ProcessMode = ProcessModeEnum.Always;
        AudioSettings.MuatDanTerapkan();

        _rootOverlay = GetNode<Control>("PauseOverlay");
        _menuView = GetNode<VBoxContainer>("PauseOverlay/Center/Card/MenuView");
        _settingsView = GetNode<VBoxContainer>("PauseOverlay/Center/Card/SettingsView");

        _resumeButton = GetNode<Button>("PauseOverlay/Center/Card/MenuView/ResumeButton");
        _settingsButton = GetNode<Button>("PauseOverlay/Center/Card/MenuView/SettingsButton");
        _restartButton = GetNode<Button>("PauseOverlay/Center/Card/MenuView/RestartButton");
        _mainMenuButton = GetNode<Button>("PauseOverlay/Center/Card/MenuView/MainMenuButton");

        _backButton = GetNode<Button>("PauseOverlay/Center/Card/SettingsView/BackButton");
        _bgmSlider = GetNode<HSlider>("PauseOverlay/Center/Card/SettingsView/BgmRow/BgmSlider");
        _sfxSlider = GetNode<HSlider>("PauseOverlay/Center/Card/SettingsView/SfxRow/SfxSlider");
        _bgmValue = GetNode<Label>("PauseOverlay/Center/Card/SettingsView/BgmRow/BgmHeader/BgmValue");
        _sfxValue = GetNode<Label>("PauseOverlay/Center/Card/SettingsView/SfxRow/SfxHeader/SfxValue");

        _resumeButton.Pressed += () => SetPause(false);
        _settingsButton.Pressed += TampilkanViewPengaturan;
        _restartButton.Pressed += OnUlangLevel;
        _mainMenuButton.Pressed += OnKeMenuUtama;
        _backButton.Pressed += TampilkanViewMenu;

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
        _rootOverlay.Visible = false;
    }

    public override void _ExitTree()
    {
        if (_sedangPause && GetTree() is SceneTree tree)
            tree.Paused = false;
    }

    public override void _UnhandledInput(InputEvent @event)
    {
        if (!Aktif || !@event.IsActionPressed("ui_cancel"))
            return;

        Node sceneAktif = GetTree()?.CurrentScene;
        if (sceneAktif != null && (sceneAktif.HasMeta("player_caught") || sceneAktif.HasMeta("level_completed")))
            return;

        if (_sedangPause && _settingsView.Visible)
        {
            TampilkanViewMenu();
            GetViewport().SetInputAsHandled();
            return;
        }

        SetPause(!_sedangPause);
        GetViewport().SetInputAsHandled();
    }

    public void SetPause(bool pause)
    {
        if (_sedangPause == pause) return;

        _sedangPause = pause;
        GetTree().Paused = pause;
        _rootOverlay.Visible = pause;

        if (!pause) return;

        TampilkanViewMenu();

        if (_fadeTween != null && GodotObject.IsInstanceValid(_fadeTween) && _fadeTween.IsValid())
            _fadeTween.Kill();

        _rootOverlay.Modulate = new Color(1, 1, 1, 0.0f);
        _fadeTween = CreateTween().SetPauseMode(Tween.TweenPauseMode.Process);
        _fadeTween.TweenProperty(_rootOverlay, "modulate:a", 1.0f, 0.15f);
    }

    private void TampilkanViewMenu()
    {
        _menuView.Visible = true;
        _settingsView.Visible = false;
    }

    private void TampilkanViewPengaturan()
    {
        SinkronkanSlider();
        _menuView.Visible = false;
        _settingsView.Visible = true;
    }

    private void SinkronkanSlider()
    {
        AudioSettings.MuatDanTerapkan();
        _bgmSlider.SetValueNoSignal(AudioSettings.BgmVolume);
        _bgmValue.Text = $"{Mathf.RoundToInt(AudioSettings.BgmVolume * 100)}%";
        _sfxSlider.SetValueNoSignal(AudioSettings.SfxVolume);
        _sfxValue.Text = $"{Mathf.RoundToInt(AudioSettings.SfxVolume * 100)}%";
    }

    private void OnUlangLevel()
    {
        _sedangPause = false;
        GetTree().Paused = false;
        GetTree().ReloadCurrentScene();
    }

    private void OnKeMenuUtama()
    {
        _sedangPause = false;
        GetTree().Paused = false;
        if (ResourceLoader.Exists(MainMenuScenePath))
            GetTree().ChangeSceneToFile(MainMenuScenePath);
        else
            GD.PrintErr($"Scene Main Menu tidak ditemukan: {MainMenuScenePath}");
    }
}
