# access-om3-live

Nightly evaluation website for ACCESS-OM3 runs in progress. Each night, GitHub Actions
logs in to Gadi, re-runs a few [access-om3-paper-1](https://github.com/ACCESS-Community-Hub/access-om3-paper-1)
notebooks for every run listed in `experiments.yml` that has new output, and publishes the
latest figures and rendered notebooks to GitHub Pages. Nothing is kept from previous nights.

Started from [COSIMA-recipes-workflow](https://github.com/ACCESS-NRI/COSIMA-recipes-workflow)
(commit 7024289); its SSH set-up step is reused unchanged.

## Bring a run in or out of focus

Edit `experiments.yml`: add or remove the full path to a run's archive folder
(on `/scratch` or `/g/data`). The folder name is shown as the experiment name, and
the folder's project is added to the PBS storage flags automatically.

## How it works

| File | What it does |
|---|---|
| `.github/workflows/live.yml` | Midnight (or manual) run: submit a Gadi job per changed experiment, wait for them (up to 5 h 20 min), copy the results back, build and publish the site |
| `gadi/submit.sh` | On a Gadi login node: update the paper repo, pick runs with new `.nc` output, `qsub` the job |
| `gadi/mkfigs_live.sh` | The PBS job (one per experiment): builds a temporary datastore, runs `plot_sypd.py` and `mkfigs.run` (as `mkfigs.sh` does), then copies the results to `results/` |
| `gadi/run_status.py` | On the login node: snapshot each run's payu records (job history, latest log tails) for its status page |
| `scripts/build_site.py` | Lays out the pages and menu; the theme files come from access-om3-paper-1 |
| `scripts/config_diff_data.py`, `pages/config_diff.*`, `pages/config-diff.md` | The **Config Diff** page: compares any two experiments of the Experiments table (the MOM6 parameters that differ, and how each one's settings changed during its runs); the data is read from `access-om3-experiments` at build time |
| `Experiments.md`, `experiments.yaml`, `experiments-table.js`, `experiments.css` (fetched, not kept) | From access-om3-configs: its Experiments page is a template filled from `experiments.yaml`; `build_site.py` renders it for the **Evaluation Summary** and the Config Diff page, and its filter bar is copied above the **OM3 Monitor** table, with each run's values taken from its row on that page, or else (resolution, forcing, components) from its name. The Monitor leaves out the tick boxes (Type, Show deleted), which describe the runs on that page rather than the runs it follows, and has no filter bar if access-om3-configs has no `experiments-table.js` (before ACCESS-NRI/access-om3-configs#1923) |
| `mkdocs.yml` | Website settings, copied from access-om3-paper-1 |

A run is skipped when it has no new `.nc` files since its last run and the notebooks have not
changed. The site is only rebuilt when something ran, the list of runs changed, or the
[Experiments page](https://access-om3-configs.access-hive.org.au/latest/Experiments/) changed.
Use **Run workflow → force** to re-run everything.

## Previewing a pull request

Read the Docs builds a preview of every pull request (see `.readthedocs.yaml`); the link is in a comment on the pull
request. It has everything except the OM3 Monitor's results, which need the nightly Gadi run. To build the same preview
yourself:

```bash
pip install -r requirements.txt
bash scripts/build_preview.sh
python3 -m http.server -d build/site     # then open http://localhost:8000/
```

### Preview a change in access-om3-configs

Once this workflow is on the default branch, go to **Actions → Preview build → Run workflow**.
Choose the Live branch that contains the preview changes. Enter a branch, tag, commit or
`refs/pull/1923/head` in `configs_ref`. Automatic PR previews and blank inputs use `main`.
The summary records the requested ref and the exact configs commit used for all four downloads.
Use that SHA to repeat the test even if the branch moves.

Download and unzip **preview-site**, then run `python3 -m http.server --bind 127.0.0.1` in the
folder containing `index.html`. Open [Evaluation Summary](http://localhost:8000/evaluation-summary/)
and [OM3 Monitor](http://localhost:8000/live/). This builds static pages without submitting jobs
or changing the nightly site or Read the Docs preview.

To run the same check locally after installing the requirements, use a clean checkout.
The build replaces `build/`, `theme/` and the downloaded catalogue files. Relative output paths
are resolved from the repository root. Use an empty directory or a previous preview.

```bash
python3 -m pip install beautifulsoup4
CONFIGS_REF=699afcb6b9ee233e80cead9d749c9a774d8f9ec3 bash scripts/build_preview.sh
python3 scripts/check_preview.py
```

The check supports the older static table. For YAML catalogues it checks the experiment names,
filter controls and local assets. It does not exercise JavaScript in a browser.

## Set-up

Repository secrets: `GADI_USER`, `GADI_KEY` (and `GADI_KEY_PASSPHRASE` if the key has one),
`GADI_WORK_DIR` (a folder on Gadi the service user can write to).
Settings → Pages → Source: **GitHub Actions**.
