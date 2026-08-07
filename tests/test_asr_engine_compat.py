from pathlib import Path

from src.config import UserConfig


def test_legacy_whisperx_engine_is_normalized(tmp_path: Path):
    config_path = tmp_path / "config-user.json5"
    config_path.write_text('{\n  "asr_engine": "whisperX"\n}\n', encoding="utf-8")

    user_config = UserConfig(str(config_path))

    assert user_config.get("asr_engine", "faster-whisper") == "faster-whisper"
    assert user_config.user_config["asr_engine"] == "faster-whisper"
