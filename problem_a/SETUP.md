# Setup

Nothing to install.

The program uses only the Python 3 standard library. No third-party packages,
no network access, no compilation step. Python 3.6 or newer works; it was
developed and tested on 3.9 and 3.13.

## Run it

```sh
./run.sh register_a.csv register_b.csv matches.csv
```

`run.sh` calls `python3` (falling back to `python`) on `src/reconcile.py`.
If neither is on the PATH, call the script directly:

```sh
/usr/bin/python3 src/reconcile.py register_a.csv register_b.csv matches.csv
```

## Check the output

```sh
python3 check_format.py matches.csv        # the checker you supplied
python3 src/evaluate.py matches.csv sample_key.csv
```

## Resources

On the supplied 50,000 x 50,000 files it runs in about 7 seconds on one core
of an M-series laptop and peaks around 400 MB of memory. The limit is 90
seconds, so there is roughly a twelve-fold margin.
