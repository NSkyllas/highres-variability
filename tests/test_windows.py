import numpy as np

from src.highres_variability import windows


def test_six_hour_shift(tmp_path, monkeypatch):
    folder = tmp_path / "hourly24"
    folder.mkdir()
    with (folder/"2019.txt").open("w") as out:
        for i in range(30):
            day = 20190101 + i//24
            print(260, day, i%24+1, 10*i, sep=",", file=out)
    monkeypatch.setattr(windows, "ROOT", tmp_path)
    monkeypatch.setattr(windows, "SITES", [260])
    base, shifted = windows.windows(2019)
    assert base[0, 0] == 0 and shifted[0, 0] == 6
    assert np.isnan(base[1, 0])
