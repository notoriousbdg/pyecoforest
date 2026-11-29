# Home Assistant custom integration: `ecoforest`

`custom_components/ecoforest/` is the integration Home Assistant actually runs
for the stove. It overrides HA's built-in `ecoforest` integration (same domain,
so the config entry and entity IDs are shared). It has its own small stove client
(`api.py`) and does **not** depend on the `pyecoforest` library in `src/`.

## Alarms

- `sensor.ecoforest_alarm`: an enum (none / air_depression / pellets /
  cpu_overheating / other), with the raw code in the `code` attribute. The
  catch-all is `other`, not `unknown`: HA reserves `unknown` to mean "no value".
- Alarm code sensor: the raw code itself, e.g. `A008`, or `none`.
- `sensor.ecoforest_alarm_description`: plain English, e.g. "Maximum water
  pressure", with `code` and `solutions` attributes. The texts are in
  `alarms.py`, transcribed from the manual's alarm table
  (`docs/manuals/20210716_Manual_electronica_WiFI_display_2016_rev._2021.pdf`).
- `sensor.ecoforest_status` has a `raw_state` attribute with the stove's numeric
  `estado`, so a value that isn't in `const.STATE_CODES` can be identified.

## Deploy

Copy the folder to the HA config share, without `__pycache__`, then restart HA:

```bash
umask 077; CRED=$(mktemp)
{ echo "username = $(labsecret get homeassistant-samba username)"; printf 'password = '; labsecret get homeassistant-samba; echo; } > "$CRED"
cd ha/custom_components/ecoforest
smbclient //192.168.1.109/config -A "$CRED" -c 'cd custom_components/ecoforest; prompt OFF; mput *.py manifest.json; cd translations; lcd translations; mput en.json'
rm -f "$CRED"
```

Afterwards, list the remote folder and check the file sizes, because a past
write over this share was reported as successful but hadn't landed.

## Roll back

Restore the previous version from git and deploy it again, or delete
`/config/custom_components/ecoforest` and restart to go back to HA's built-in
integration. The built-in one has fewer entities (no climate, water or hydro
sensors).

## Tests

`tests/test_ha_alarms.py` loads `alarms.py` by path, so it runs without Home
Assistant installed.
