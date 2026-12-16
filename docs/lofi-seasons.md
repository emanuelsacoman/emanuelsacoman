# Lofi Seasons

The profile follows the astronomical seasons of the Southern Hemisphere (Brazil).
PyEphem calculates the UTC instants of the March and September equinoxes and
June and December solstices; these map to autumn, spring, winter and summer.
No fixed day-of-month or remote weather API is used.

- Source: `templates/README.template.md` and `scripts/palettes.json`.
- Themes: `assets/seasons/{spring,summer,autumn,winter}`.
- Generate locally: `python -m pip install -r requirements-seasons.txt`,
  then `python scripts/update_theme.py --season auto`.
- Preview manually: `python scripts/update_theme.py --season winter`.
- Tests: `python -m unittest discover -s tests -v`.
- A manual Actions dispatch selects a season for that execution; the next
  automatic run restores the astronomical season.
- Scheduled runs execute only on the default branch after merge. The preview
  branch can run on qualifying pushes and manual dispatches.
- The workflow validates all SVGs, refreshes the four contribution animations,
  renders the README and commits only actual changes. Failed validation leaves
  the previous published README intact.
- GitHub may delay scheduled runs and cache images. A transition is not
  guaranteed to display at the exact astronomical instant.
- The winter snow and other scenery are artistic seasonal motifs, not
  predictions of Brazilian weather. The window animations are clipped to the
  exterior; the frame and indoor objects are rendered above them.
