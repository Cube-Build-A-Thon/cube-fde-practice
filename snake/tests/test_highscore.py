import pytest

from highscore import load, save


def test_keeps_the_highest_score(tmp_path):  # R15
    path = tmp_path / "highscore.txt"
    save(path, 100)
    save(path, 50)
    assert load(path) == 100
    save(path, 150)
    assert load(path) == 150


def test_missing_file_gives_zero(tmp_path):  # E1
    assert load(tmp_path / "nothing_here.txt") == 0


@pytest.mark.parametrize("text", ["", "abc", "12.5", "-10"])
def test_bad_file_gives_zero(tmp_path, text):  # E2
    path = tmp_path / "highscore.txt"
    path.write_text(text)
    assert load(path) == 0


def test_unwritable_file_warns_and_does_not_crash(tmp_path, capsys):  # E3
    path = tmp_path / "folder_that_does_not_exist" / "highscore.txt"
    save(path, 50)  # must not raise
    assert "Warning" in capsys.readouterr().out
    assert load(path) == 0
