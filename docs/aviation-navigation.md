# Aviation navigation

The site-wide Aviation menu links to The Briefing Room (`/fs2020/briefing-room/`)
and Maintenance Hangar (`/fs2020/maintenance-hangar/`) and retains direct links
to the existing public tools. The Briefing Room groups aircraft, flights, NOTAMS,
and the O2 calculator; Maintenance Hangar groups rudder travel and prop sync.
All existing URLs remain unchanged, including the worksheet under `/resume/`.
The hubs reuse the site's responsive card grid and Bootstrap navigation.

Regression tests: `python python_anywhere_website/manage.py test fs2020.test_navigation`.
For browser review, open either hub, use Aviation on desktop, then at 375px open
Toggle navigation and Aviation. Follow both section links and each tool link;
check for horizontal overflow and that the dropdown remains inside the viewport.

Optional automated browser regression: start the development server on port 8765,
then run `python tools/check_aviation_navigation.py` with Playwright/Chromium
installed in a temporary development environment. It exercises Bootstrap collapse,
dropdown bounds, both hubs and the worksheet link at 1440, 768, 375 and 320px.
