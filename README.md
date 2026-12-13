# Greek election maps

Interactive maps of Greece's last five parliamentary elections — January 2015, September 2015, July 2019, May 2023 and June 2023 — by municipality (332), constituency (59) and region (13).

Some twenty map types: winning party, winners sized by votes (Dorling cartogram), support for one party, turnout, votes for nobody, seats in Parliament (hexagon cartogram and tiles), party strongholds (Demers cartogram), the ND–SYRIZA–PASOK ternary blend, striped circles and pies, dot density, area cartogram, flips between ND and SYRIZA, and swing-o-meters (SYRIZA–ND, and left–right blocs), each with comparison to the election before.

**Live site:** enable GitHub Pages for this repository (Settings → Pages → deploy from the `main` branch, root folder); the site is static and needs no build.

## Credits

- **Interface, map types and code:** adapted from [Spanish election maps](https://github.com/joewdavies/spanish-election-map) by Joseph Davies ([@joewdavies](https://bsky.app/profile/joewdavies.bsky.social)), built with [eurostat-map](https://github.com/eurostat/eurostat-map). Licensed EUPL-1.2 (see `LICENSE`); this adaptation keeps that licence.
- **Results:** Hellenic Ministry of Interior (ekloges.ypes.gr), via [GrigorisLionis/Elektion-Data-Scraper](https://github.com/GrigorisLionis/Elektion-Data-Scraper) (2019, 2023) and [ppetoumenos/election_data_gr](https://github.com/ppetoumenos/election_data_gr) (2015).
- **Boundaries:** Kleisthenis municipalities, via [vasileios-sarigiannis/Greek_Electoral_Analysis_2023_2024](https://github.com/vasileios-sarigiannis/Greek_Electoral_Analysis_2023_2024). Constituencies and regions are built by merging municipalities.
- **Font:** Source Sans 3 (SIL Open Font License).

## Notes on the data

- National vote shares and turnout match the official results for every election.
- Seats by constituency are shown for 2023 only. May 2023 seats come from the ministry; June 2023 seats are counted from the MPs elected (Wikipedia's list of members, `scripts/june2023_mps_by_constituency.txt`, with corrections), checked against each constituency's size and each party's total. The 15 nationwide (State) list seats are added to the national totals.
- 2015 and 2019 used different constituencies (a single Athens B and Attica), so for those years the maps show votes and the national seat totals are listed under the map.
- All elections are drawn on today's divisions. The 2015 results are by the 325 municipalities of the time, so Corfu, Kefalonia, Lesvos, Samos and Servia–Velvento are drawn as one for 2015; special polling stations are added to their constituency (shared by registered voters where one old constituency is now several).
- Municipal figures cover each municipality's polling stations; constituency and region figures are the ministry's totals. Mount Athos does not vote.
- The dots of "Where the votes are" are spread evenly within each municipality (no population grid).
- `scripts/` holds the Python used to build `data/` from the sources above; paths in them point to local copies of those repositories.
