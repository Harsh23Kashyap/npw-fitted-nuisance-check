# Third-party notices

## NPW reference code

The estimators in src/npw_study/ are reimplemented from MLD3/NPW (https://github.com/MLD3/NPW, commit a398bede5c6155949735a52244075e7dcb928835), licensed under the Apache License, Version 2.0. A copy of that license, taken verbatim from the upstream LICENSE file, is at src/LICENSE-NPW, which src/npw_study/dgp.py names. No other upstream file is copied verbatim into the public package.

## unslop

The website's visual review (website/UNSLOP_REVIEW.md) follows unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). The checklist and the list of signs were applied to this site's screenshots; no unslop text or code is copied into the site.

## Site build tools

The website is built with Vite (MIT License) and TypeScript (Apache License, Version 2.0), installed from npm as development dependencies listed in website/package.json and website/package-lock.json.

## Python packages

The environment installs numpy, pandas, scipy, scikit-learn, xgboost and pytest from PyPI at the versions pinned in environment/pyproject.toml and environment/uv.lock. None of their code is copied into this package; their licenses are listed in DATA_AND_LICENSES.md.
