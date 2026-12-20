# Resuming the ERA5 extremes download

The [Earth Data Hub comparison](earthhub.md) now covers all 30 years. The NCAR service is disabled and retained as a fallback.

The user service `highres-era5-extremes.service` retrieves only the NCAR
MN2T and MX2T fields. The separate GeeseWind service is unrelated.
A completed cache has 721 files per field, including the second half
of December 1989. See [field definitions](era5.md).

## Operation

```bash
systemctl --user status highres-era5-extremes.service
journalctl --user -u highres-era5-extremes.service -n 20 --no-pager
systemctl --user stop highres-era5-extremes.service
systemctl --user start highres-era5-extremes.service
```

The last two commands pause and resume the worker. To stop it and remove
automatic startup, run `systemctl --user disable --now highres-era5-extremes.service`.
The service runs one request at a time. It checks cached files before
downloading, reads new files back after atomic replacement and verifies
the entire cache before exiting successfully. The journal reports remaining
files. An enabled service checks the cache again on the next boot. It exits
without network requests if all files are valid. User lingering is enabled
on this machine. Downloads pause during system sleep.

After an error the worker waits at least 60 seconds, respects Retry-After,
and revisits the failed file after at most four other requests. Repeated
failures increase the wait up to 15 minutes or longer if requested by
the server. Persistent errors need investigation in the journal. Avoid
running the standalone NCAR downloader at the same time.

## Installation from this repository

Use the existing project environment at `~/data/highres/.venv`. The
installed copy is independent of the Git worktree. Repeat these commands
after updating the worker, stopping the service first if it is active.

```bash
base="$HOME/.local/share/highres-era5"
mkdir -p "$base/src/highres_variability" "$HOME/.config/systemd/user"
install -m 644 src/highres_variability/{__init__,download,era5,era5_audit,extremes}.py "$base/src/highres_variability/"
install -m 644 deploy/highres-era5-extremes.service "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now highres-era5-extremes.service
```
