using Godot;

public partial class WinScreen : CanvasLayer
{
    [Signal]
    public delegate void NextLevelRequestedEventHandler();

    [Export] public int NomorLevel = 1;
    [Export(PropertyHint.File, "*.tscn")] public string NextLevelScenePath = "";
    [Export(PropertyHint.File, "*.tscn")] public string MainMenuScenePath = "res://scenes/ui/MainMenu.tscn";

    private Control _rootOverlay;
    private Label _subtitleLabel;
    private Label _infoLabel;
    private Button _nextButton;
    private Button _retryButton;
    private Button _mainMenuButton;

    private string _activeNextPath = "";
    private bool _memegangPause;

    public override void _Ready()
    {
        Layer = 60;
        ProcessMode = ProcessModeEnum.Always;

        _rootOverlay = GetNode<Control>("WinOverlay");
        _subtitleLabel = GetNode<Label>("WinOverlay/Center/Card/Content/SubtitleLabel");
        _infoLabel = GetNode<Label>("WinOverlay/Center/Card/Content/InfoLabel");
        _nextButton = GetNode<Button>("WinOverlay/Center/Card/Content/NextButton");
        _retryButton = GetNode<Button>("WinOverlay/Center/Card/Content/RetryButton");
        _mainMenuButton = GetNode<Button>("WinOverlay/Center/Card/Content/MainMenuButton");

        _nextButton.Pressed += OnNextPressed;
        _retryButton.Pressed += OnRetryPressed;
        _mainMenuButton.Pressed += OnMainMenuPressed;

        _rootOverlay.Visible = false;

    }

    public override void _ExitTree()
    {
        if (_memegangPause && GetTree() is SceneTree tree)
            tree.Paused = false;
    }

    public void Tampilkan(string waktuSelesai = "", string infoTugas = "", string nextLevelPath = null)
    {
        _activeNextPath = nextLevelPath ?? NextLevelScenePath;

        GetTree().CurrentScene?.SetMeta("level_completed", true);
        GetTree().Paused = true;
        _memegangPause = true;

        bool adaNext = !string.IsNullOrEmpty(_activeNextPath);
        _nextButton.Visible = adaNext;
        _subtitleLabel.Text = adaNext
            ? $"Level {NomorLevel} selesai tepat waktu."
            : "Semua tugas berhasil dikumpulkan tepat waktu!";

        string detail = "";
        if (!string.IsNullOrEmpty(waktuSelesai)) detail += $"WAKTU  {waktuSelesai}";
        if (!string.IsNullOrEmpty(infoTugas))
            detail += (detail.Length > 0 ? "   ·   " : "") + $"TUGAS  {infoTugas}";

        _infoLabel.Text = detail;
        _infoLabel.Visible = detail.Length > 0;

        _rootOverlay.Visible = true;
        _rootOverlay.Modulate = new Color(1, 1, 1, 0.0f);
        Tween tween = CreateTween().SetPauseMode(Tween.TweenPauseMode.Process);
        tween.TweenProperty(_rootOverlay, "modulate:a", 1.0f, 0.25f);
    }

    private void OnNextPressed()
    {
        EmitSignal(SignalName.NextLevelRequested);
        _memegangPause = false;
        GetTree().Paused = false;

        if (!string.IsNullOrEmpty(_activeNextPath) && ResourceLoader.Exists(_activeNextPath))
            GetTree().ChangeSceneToFile(_activeNextPath);
        else
            GD.PrintErr($"NextLevelScenePath tidak valid: {_activeNextPath}");
    }

    private void OnRetryPressed()
    {
        _memegangPause = false;
        GetTree().Paused = false;
        GetTree().ReloadCurrentScene();
    }

    private void OnMainMenuPressed()
    {
        _memegangPause = false;
        GetTree().Paused = false;
        if (ResourceLoader.Exists(MainMenuScenePath))
            GetTree().ChangeSceneToFile(MainMenuScenePath);
        else
            GD.PrintErr($"Scene Main Menu tidak ditemukan: {MainMenuScenePath}");
    }
}
