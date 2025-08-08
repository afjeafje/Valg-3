# Valgresultat-app (stortingsvalg, alltid på polling)

En Streamlit-app som henter kommuneresultater for stortingsvalg fra valgresultat.no API.

## Funksjoner
- Henter data automatisk med jevne intervaller (default 60 sek).
- Endre intervall via URL, f.eks. `?interval=120` for 2 minutter.
- Last ned resultater som CSV.

## Kjør lokalt
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy på Streamlit Cloud
1. Opprett et GitHub-repo og last opp filene.
2. Gå til https://streamlit.io/cloud
3. Velg repo, branch, og `app.py` som startfil.
4. Klikk Deploy.
