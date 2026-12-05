# website

Static Vite site for this study. Design notes: UI-SPEC.md; visual review: UNSLOP_REVIEW.md.

```
npm ci
npm run build
npm run check
npm run preview
```

- `npm run build` runs build/project_data.py, which writes public/data.json from the package's results files, then builds dist/.
- `npm run check` runs build/check_projection.py, which compares data.json back to the results files.
- `npm run preview` serves dist/ on 127.0.0.1.
- `SITE_BASE` sets the path the host serves the site under (default `./`); rebuild after changing it.
- tools/check_export.py checks a JSON export from the bench against data.json.
- claims-allow.txt lists the numbers allowed on the page beyond claims.json.
