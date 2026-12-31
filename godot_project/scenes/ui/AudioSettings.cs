using Godot;

public static class AudioSettings
{
	public const string BusBgm = "BGM";
	public const string BusSfx = "SFX";

	private const string ConfigPath = "user://audio_settings.cfg";
	private const string Section = "audio";

	public static float BgmVolume { get; private set; } = 1.0f;
	public static float SfxVolume { get; private set; } = 1.0f;

	private static bool _sudahDimuat;

	public static void MuatDanTerapkan(bool paksaMuat = false)
	{
		if (!_sudahDimuat || paksaMuat)
		{
			var cfg = new ConfigFile();
			if (cfg.Load(ConfigPath) == Error.Ok)
			{
				BgmVolume = Mathf.Clamp(cfg.GetValue(Section, "bgm", 1.0f).AsSingle(), 0.0f, 1.0f);
				SfxVolume = Mathf.Clamp(cfg.GetValue(Section, "sfx", 1.0f).AsSingle(), 0.0f, 1.0f);
			}
			_sudahDimuat = true;
		}

		TerapkanKeBus(BusBgm, BgmVolume);
		TerapkanKeBus(BusSfx, SfxVolume);
	}

	public static void SetBgmVolume(float nilai)
	{
		BgmVolume = Mathf.Clamp(nilai, 0.0f, 1.0f);
		TerapkanKeBus(BusBgm, BgmVolume);
		Simpan();
	}

	public static void SetSfxVolume(float nilai)
	{
		SfxVolume = Mathf.Clamp(nilai, 0.0f, 1.0f);
		TerapkanKeBus(BusSfx, SfxVolume);
		Simpan();
	}

	private static void TerapkanKeBus(string namaBus, float linear)
	{
		int idx = AudioServer.GetBusIndex(namaBus);
		if (idx < 0) return;

		float clamped = Mathf.Clamp(linear, 0.0f, 1.0f);
		AudioServer.SetBusMute(idx, clamped <= 0.001f);
		AudioServer.SetBusVolumeDb(idx, Mathf.LinearToDb(Mathf.Max(clamped, 0.0001f)));
	}

	private static void Simpan()
	{
		var cfg = new ConfigFile();
		cfg.SetValue(Section, "bgm", BgmVolume);
		cfg.SetValue(Section, "sfx", SfxVolume);
		cfg.Save(ConfigPath);
	}
}
