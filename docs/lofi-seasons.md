# Lofi Seasons

The profile follows the astronomical seasons of the Southern Hemisphere (Brazil).
PyEphem calculates the UTC instants of the March and September equinoxes and
June and December solstices; these map to autumn, spring, winter and summer.
Season boundaries are calculated offline; current weather uses Open-Meteo.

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
- Snow is conditional on weather data; other seasonal scenery remains artistic. The window animations are clipped to the
  exterior; the frame and indoor objects are rendered above them.

## Cozy Developer Studio (historical design)

The four headers show only the name and Software Engineer, with animated desk
ornaments and the original exterior-only seasonal particles. Projects are
shown before development activity, followed by Spotify.

The footer message is selected in America/Sao_Paulo, using four time-of-day
periods and a deterministic daily rotation. Christmas Eve, Christmas Day,
New Year's Eve and New Year's Day have priority messages. Scheduled runs are
at 03:17, 09:17, 15:17 and 21:17 UTC (00:17, 06:17, 12:17 and 18:17 in UTC-3).
The message is updated only when it changes, and the workflow still runs on
qualifying preview-branch pushes. Scheduled runs and image caches may delay
visibility; the footer is not a live clock.

## Living Studio V3 (historical design)

The 4 seasons combine with 4 Brasília time periods (16 scenes). The immutable
SVG templates are rendered on each run; the sky, sun or moon, stars, room
lighting, lamp, seasonal shelf objects, analog clock and desk date change.
Summer has butterflies by day and fireflies in the evening/night. Holiday
ornaments appear on Halloween, Christmas Eve/Day and New Year's Eve/Day.
The calendar uses the real astronomical boundaries even in manual preview
mode (a preview label distinguishes a non-current season). Cards for six
projects and the calendar have CSS light/dark variants; GitHub's rendering
context determines whether the preference is inherited. The artwork remains
seasonal and is independent of the viewer's theme. The clock shows the last
rendered Brasília time, not a live clock. At that version no weather API was used; see later sections.
At that version four daily scheduled runs updated all assets, with no commit if the
resulting files are unchanged. Project links point only to public resources;
private repositories are not linked. The original biography and game media
remain intact.

## Animated clock and simplified layout

The My Projects section (including its gameplay block) is no longer displayed;
all previous project artwork remains in Git history and the assets directory.
The README and its template now reference 21 seasonal assets each.

All four clock faces animate the hour, minute and second hands at the real
rates of 12 hours, 60 minutes and 60 seconds per revolution. Their initial
angles are calculated from Brasília time, including seconds. The small
"Sync HH:MM BRT" label is the last successful render time, not a live digital
clock. Reduced motion disables the hand animations. A scheduled run every
15 minutes refreshes the header, calendar and messages; contribution snakes
refresh only at the original four daily times (and on push/manual runs).
GitHub blocks JavaScript inside README SVG images. Animations advance from the
last synchronization when the image is loaded, not from the visitor's clock.
Workflow delays, image caching and reopening the page can therefore introduce
an offset. A truly synchronized clock on every page load would require a
separately hosted dynamic service; this repository does not deploy one.
Scheduled updates still require merging into the default branch.

## Birthday edition

Every November 3 in America/Sao_Paulo, a pastel garland, subtle animated
sparkles and a small candlelit cake decorate the studio. The footer displays
`Another trip around the sun. Happy birthday, Emanuel!`. The normal season,
clock and day/night cycle continue unchanged. The next scheduled run on
November 4 removes the birthday decorations. No birth year or age is used.

## Festive weeks

Every year in America/Sao_Paulo, December 19–25 is Christmas week: animated
lights, a small decorated tree and a greeting. December 26–January 1 is
New Year week: gold accents, a gift and, during evening/night, animated
firework motifs clipped to the outside window. Each of the 14 days has a
unique footer message, with the original Christmas Eve, Christmas Day,
New Year's Eve and New Year's Day messages preserved. The normal theme
returns January 2. The astronomical season and time-of-day cycle remain
independent. The next successful scheduled run applies each transition;
GitHub scheduling and image caching can delay visibility.

## Programmer and Coffee editions

Programmer's Day is the 256th local calendar day each year (September 13,
or September 12 in leap years). The studio displays a special code screen,
binary ornaments, a 256 desk plaque and a dedicated footer message.
International Coffee Day starts on October 1, with an extended studio
celebration through October 3 inclusive. Coffee beans, a steaming cup and
three distinct daily footer messages mark the occasion. Both events use
the shared rules in scripts/special_dates.py and Brasília time; the normal
season and day/night animations continue, and the regular artwork returns
on the next successful scheduled run after the event ends.

## Real sky and weather

PyEphem computes illuminated lunar fraction and waxing/waning for the render
instant. The phase appears in the status strip all day; the nighttime moon
uses a stylized southern-hemisphere orientation, not its precise position or
visibility above the horizon. Open-Meteo current weather model data for rounded
Araguari, MG city-center coordinates is fetched once per live run (no key,
10-second timeout). The status strip credits Open-Meteo and displays the model
time and temperature. Cloud, rain, fog, snow and thunderstorm motifs respond
to WMO weather codes and cloud coverage, clipped within the window. Winter snow
is conditional, not a fixed seasonal effect. No exact personal location is
used. Failed, stale or malformed responses display Weather unavailable and
retain seasonal scenery without inventing a temperature or precipitation.
Historical --at previews and tests are offline. No new schedules are needed;
the existing 15-minute schedule updates the phase and weather. Model estimates,
GitHub scheduling and caches may lag actual conditions.

## Astronomical solar lighting

The studio uses PyEphem and the same rounded public Araguari coordinates to
calculate local civil dawn (-6 degrees), sunrise and sunset (standard solar
center altitude -50 arcminutes), solar noon, and civil dusk. Morning begins
at civil dawn, afternoon at solar noon, evening 45 minutes before sunset,
and night at civil dusk. The calendar displays the actual solar state and
rise/set times in BRT; the sky and lamp interpolate around sunrise and sunset.
The sun is shown only between sunrise and sunset, with its altitude and daily
progress mapped into the artistic window (not a compass-accurate view).
Clouds/precipitation and holidays still apply. The footer greetings continue
to use conventional local clock hours. Calculations work offline; standard
horizon/refraction assumptions, terrain, and scheduled render/cache delays
limit apparent precision. Civil twilight is the chosen lighting boundary.

## Real wind motion

Open-Meteo current conditions now include 10-metre wind speed, direction
and gusts in km/h. The status strip shows available wind data and the compass
bearing FROM which wind blows. All four window scenes use a stylized east-west
projection (east at right), with bounded wind-driven canopy sway, seasonal
particle drift, cloud motion and precipitation slant. Gusts modulate sway
amplitude. North/south wind has no horizontal component; sway still reflects
speed. The movement is illustrative, not a fluid simulation. Missing/invalid
wind fields do not discard otherwise valid weather; the status indicates wind
unavailable when speed is missing, and lateral drift defaults to zero without
a valid direction. Reduced-motion preferences are respected. No new API call,
secret or schedule is required.

## Real lunar position

The Moon uses topocentric PyEphem altitude and azimuth for the same Araguari
city-center coordinates as solar calculations. It is drawn only when its
center is above the geometric horizon, including daytime, with subdued
daylight contrast. The whole sky is projected onto an artistic east-west
window (east on the right, altitude drives height); this is not the field of
view of a physical window. Terrain and clouds can obscure the Moon. Near the
horizon the seasonal scenery may cover it. The illumination phase remains
astronomical; its orientation is still stylized. The calendar now shows
altitude, azimuth (north=0, east=90), horizon state and the next moonrise and
moonset, each with its own local date and time in BRT. Rise/set calculations
use the geometric center with no atmospheric refraction, not observed limb
contact. All computations work offline and are sampled by existing Actions.

## Rare decorative surprises

Four independent daily draws use SHA-256 of the Brasília calendar date and
an event-specific key: indoor butterfly (5%), decorative shooting star (3%),
small desk robot (2%), and fictional UFO (0.5%). These probabilities describe
daily selection, not the probability per visit or per Actions run. The
butterfly is shown during daylight, the robot all day, and both sky events
only at night and when available weather is not rainy, foggy, snowy or at
least 70% cloudy. If weather is unavailable, the sky events can still render
as fictional decoration. The same day's selections are shared by all four
themes, survive reruns, and reset at local midnight. Multiple events can
coexist; no rainbow or cat event is included. Outdoor events remain behind
the window frame and clouds. The animations honor reduced motion; they
require no extra API or workflow. No astronomical meteor forecast or UFO
observation is implied.

## Responsive room and expanded surprises

Daylight desk shadows use solar altitude and azimuth, with bounded length,
projected east-west direction and reduced opacity under cloud/precipitation.
Open-Meteo relative humidity and dew point are optional current fields.
Condensation is a visual approximation using an estimated glass temperature
(outdoor air minus 1–3.5 °C depending on light/weather), humidity >=80%, and
proximity to dew point. It is not a measurement of indoor conditions.
At outdoor temperatures >=28 °C a desk fan and iced drink replace the neutral
scene; at <=15 °C a heater and steaming coffee appear in every season. Missing
weather retains the default scene. No real devices are controlled.
Seven additional independent daily decorative draws preserve the original four:
airplane 5%, owl 4%, ladybug 3%, balloon 2%, ghost 1%, dragon 0.5%, portal 0.1%.
Airplane, balloon and dragon require daylight and acceptable sky conditions;
owl and portal require night and acceptable sky conditions; ghost requires
night; ladybug can appear all day. Missing weather permits artistic sky events.
No cat or rainbow was added. All effects respect reduced motion; no new
schedule, dependency or weather request is required.

## Integration audit — 2026-12-16

Current behavior overrides historical sections above. Solar and lunar bodies
share the same east-right artistic projection; shadow direction is opposite
the sun. Rain/fog/snow/cloud cover attenuates celestial artwork. Summer
butterflies require daylight; fireflies and festive fireworks require dusk
or night. Condensation requires the estimated glass to be at or below dew
point. Weather timestamps preserve supplied offsets and reject future data
beyond 15 minutes or data older than 90 minutes. The calendar identifies
active-season progress in noncurrent previews. Gust units are explicit.
The legacy output-branch snake schedule is corrected from every minute in two
hours to twice daily, at 00:07 and 12:07 UTC; the four seasonal snakes retain
their existing schedule. Checkout/setup-python use Node-24-compatible v6.
The workflow validates the generated output after rendering; the asset audit
parses all seasonal SVGs and verifies the current README against its template.
The integration matrix forces all rare events across seasons, weather and
celebrations. Browser rendering, external widgets and GitHub cache timing
remain outside the offline validation contract.

## Living Developer

A companion seasonal SVG below development activity summarizes public projects,
primary languages, stars, indexed public commits this calendar year, achievement
thresholds and the next project creation-date anniversary (UTC creation date,
Brasília display date; Feb 29 uses Feb 28 in non-leap years). The plant grows
with indexed public commits toward 1,000; the monitor shows the latest indexed
public commit's repository, short SHA and date, except on Programmer's Day.
These are not the entire GitHub contribution graph. The profile repository is
excluded to avoid counting automation. Forks and private repositories are
excluded from repository/language/star counts. Data comes from public GitHub REST queries using the ephemeral Actions token
when available (with unauthenticated fallback); repository privacy is checked
explicitly and commit search is constrained to public resources. No credentials
or private commit contents are stored. A compact public snapshot is refreshed at most every six hours after
success; previous data may be used for up to 24 hours on API failure, marked
cached. Missing counts show a dash, not a fabricated zero. Offline previews
skip network access. Achievements show current threshold status, not permanent
lifetime unlocks. The turntable is decorative and does not claim Spotify
playback state; the existing Spotify widget remains separate. Lofi Radio is a
clickable README link. The four seasonal developer cards are generated and
validated with the other dynamic SVGs.

## Minimal profile layout

The public README no longer embeds the seasonal countdown/calendar panel.
The header no longer shows the technical weather/wind/lunar status strip or
clock sync label. All astronomical, weather, clock and seasonal calculations
continue unchanged. The diagnostic calendar asset is still generated for
internal validation and can be restored later. The Living Developer card,
physical desk calendar and analog clock remain visible. The README references
21 seasonal assets again.

## EvS Studio workstation

The Living Developer panel and its public GitHub API synchronization were
removed from the active profile. Historical code/assets are available in Git
history. The desk plant is decorative again. The workstation is shared by
all four seasonal themes: a larger thin-bezel monitor, editor tabs, file tree,
syntax-colored sample code, two alternating editor scenes, blinking cursor,
keyboard lighting and mouse. Programmer's Day retains a dedicated editor
scene without the previous overlay. The code is decorative, not executed.
Reduced-motion users see a stable editor. The Lofi Radio link and original
activity widgets remain. The README now references 20 seasonal assets.

## EvS Workstation Scenes

Ten eight-second decorative scenes rotate in an 80-second CSS loop. The first
scene advances with each Brasília 15-minute slot, so reloads after a generation
can start at a different scene. Six project-inspired screens (Lofi Radio,
Deckfall, Square Waves, Café Sacoman, CodeBucket, Earth Jukebox), generic code,
a fictional terminal and two daily phrases are included. On a deterministic
10% of local dates, the terminal slot is replaced by one of six rare screens
(Pong, Snake, DOS, Matrix, Jarvis, glitch); probabilities refer to days, not
visits. Festive dates override the loop with a dedicated message. Reduced
motion freezes the first scene. Project code, terminal and player are artistic
illustrations, not executable code, real logs or live music playback. All
four themes use the same local selection and seasonal accents.

## Cozy layout refinement

All four studio templates retain the 900 × 270 viewport, window geometry,
monitor scene engine, seasonal palettes and identical dynamic token sets.
The desk gains a subtle layered finish and stitched mat, the lamp uses a
soft gradient rather than solid light, the clock has a small wall shadow,
and the calendar and plant have grounded bases. Changes are visual only;
weather, astronomy, events, monitor content and schedules are unchanged.

## Lofi Studio V2 (experimental)

The viewport is 900 × 300. A wood tabletop, extended shelf, larger workstation,
articulated lamp, larger window, supported calendar and flower pot follow the
approved vector concept. The window retains its internal 320 × 190 coordinate
space and scales to 320 × 216, preserving all weather and astronomical layers.
Indoor event positions, thermal props and solar shadow anchors are adjusted to
the new tabletop. The existing generators, date rules, probabilities and
monitor scenes remain unchanged. The feature branch has its own push-triggered
validation and generated previews; scheduled production stays on main.

### Seasonal interior variants

All four V2 themes share the same desktop geometry and dynamic token contract.
The potted plant is a pink blossom in spring, a sunflower in summer, copper
foliage in autumn and a miniature evergreen in winter. A small supported
seasonal ornament remains on the shelf. Indoor hanging plants keep natural
muted green hues even in autumn and winter. Snow remains weather-driven;
seasonal objects are decorative and do not override real weather data.

### Seasonal hanging shelf plant

The shelf plant remains in its existing pot and location. Its leaves and
silhouette vary by season: light green with small pink buds in spring, fuller
green foliage in summer, olive and amber accents in autumn, and compact cool
green foliage in winter. This is decorative only; no weather or time logic
changes. Tests verify the seasonal group and its shelf placement.

## Environment V3
- PyEphem bright-star asterisms and five classical planets use local topocentric positions above 5 degrees; dark sky only. Same artistic whole-sky east/west projection, not a camera FOV or exact IAU chart. No artificial star positions.
- Solar/lunar eclipse overlays are approximate geometric estimates (not authoritative contact times). Seasonal meteor animation is decorative and uses approximate annual activity windows; it never claims a real meteor was observed. Sources: https://rhodesmill.org/pyephem/radec.html, https://www.imo.net/calendar/, https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade2021.html.
- Open-Meteo extended current fields, bounded recent hourly precipitation (no future samples), optional CAMS AOD and fallback to original request. Sources: https://open-meteo.com/en/docs and https://open-meteo.com/en/docs/air-quality-api.
- Feels-like temperature drives thermal props when available. Radiation and cloud cover modulate decorative beams; UV and pressure are informational only. Aerosol haze, ground moisture tint and residual puddles are artistic proxies, not actual local observations. Wetness is reconstructed from the last 12 hours of model precipitation with exponential decay, not persisted observations. No data means no new weather-dependent effect. No external API calls in rendering or offline --at.
- Optional collapsed Sky Observatory shows timestamped local astronomical and model data; header remains free of diagnostic labels. Existing calendar stays internal.
- Birds and dew are illustrative, weather-gated; no real animal activity or audio. All effects bounded, reduced-motion CSS, no scripts, no secrets.

Review additions: next four lunar phases, moonrise/moonset, a miniature surface-pressure gauge, simulated nocturnal crickets and warm/humid fireflies. Solar overlap regression fixture: 2023-10-14 19:47 UTC, Araguari partial eclipse (https://en.tutiempo.net/solar-eclipse/araguari/14-october-2023.html). Eclipse overlays are approximate, not predicted contact timings. UV remains informational rather than being incorrectly equated with visible light intensity.

## Senior audit hardening

The observatory uses a time-versus-altitude solar graph; the window remains a decorative east-west projection. Above-horizon planets are not guaranteed observable. Model precipitation is labeled with its interval when supplied, and CAMS timestamps are separate. The SVG gate rejects active elements, external references, CSS imports, entity declarations and dynamic assets over 256 KB. Optional model values are range checked, including malformed input and oversized integers. No new network calls during offline tests. Browser visual inspection remains a separate check from structural validation.

## Adaptive rendering performance

Desktop and narrow image viewports share the same environmental data, geometry and seasonal assets. Rain and snow retain their density and slant but use four staggered animated layers; condensation uses four layers; keyboard uses two groups and the equalizer four. Hidden monitor scenes also use visibility, and narrow viewports keep scene changes while freezing decorative key/equalizer/cursor/dust effects. Reduced motion remains supported. The contribution snake keeps all contribution colors on narrow viewports or reduced motion, with a static grid instead of the animated snake/progress bar. Wide viewports retain the original snake animation. The patch is idempotent and reapplied after every snake refresh. Media queries refer to the embedded image viewport; GitHub app/WebView behavior and actual phone FPS require device testing. No meteorological, astronomical, schedule or event-selection logic changes.
