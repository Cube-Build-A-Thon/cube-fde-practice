from storage import load_high_score, save_high_score


def test_saved_score_is_loaded_back(tmp_path):
    path = tmp_path / "highscore.txt"
    save_high_score(path, 120)
    assert load_high_score(path) == 120


def test_missing_file_gives_zero(tmp_path):
    assert load_high_score(tmp_path / "nothing_here.txt") == 0


def test_damaged_file_gives_zero(tmp_path):
    path = tmp_path / "highscore.txt"
    path.write_text("abc", encoding="utf-8")
    assert load_high_score(path) == 0


def test_saving_to_an_unwritable_place_does_not_crash(tmp_path):
    # A path whose parent folder does not exist cannot be written.
    path = tmp_path / "no_such_folder" / "highscore.txt"
    save_high_score(path, 50)  # must not raise
    assert load_high_score(path) == 0
